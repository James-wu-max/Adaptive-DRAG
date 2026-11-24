"""Shared local inference/retrieval runtime for matched DRAG experiments."""
from __future__ import annotations
import asyncio
from concurrent.futures import Future
import functools
import hashlib
import json
import os
from pathlib import Path
import queue
import sqlite3
import threading
import time


def fingerprint(path):
    path=Path(path);s=path.stat()
    return {"path":str(path.resolve()),"bytes":s.st_size,"mtime_ns":s.st_mtime_ns}


def prepare_offsets(corpus, destination, expected_count=21015324):
    import numpy as np
    destination=Path(destination);metadata=destination.with_suffix(".json")
    identity=fingerprint(corpus)
    if destination.exists():
        saved=json.loads(metadata.read_text())
        if saved["corpus"]!=identity or saved["count"]!=expected_count:
            raise ValueError("Existing offsets do not match the corpus")
        return saved
    destination.parent.mkdir(parents=True,exist_ok=True)
    offsets=np.empty(expected_count+1,dtype=np.uint64)
    position=0;count=0
    with Path(corpus).open("rb") as source:
        for line in source:
            if count>=expected_count:raise ValueError("Corpus has too many rows")
            offsets[count]=position;position+=len(line);count+=1
    if count!=expected_count:raise ValueError(f"Expected {expected_count} corpus rows, found {count}")
    offsets[count]=position
    temporary=destination.with_suffix(".tmp.npy")
    np.save(temporary,offsets);temporary.replace(destination)
    saved={"corpus":identity,"count":count,"offset_dtype":"uint64","offset_bytes":destination.stat().st_size}
    metadata.write_text(json.dumps(saved,indent=2)+"\n")
    return saved


class CorpusReader:
    def __init__(self, corpus, offsets):
        import numpy as np
        self.corpus=Path(corpus);self.offsets=np.load(offsets,mmap_mode="r")
        self.fd=os.open(self.corpus,os.O_RDONLY)

    @functools.lru_cache(maxsize=100000)
    def get(self,index):
        if not 0<=index<len(self.offsets)-1:raise IndexError(index)
        start,end=int(self.offsets[index]),int(self.offsets[index+1])
        return json.loads(os.pread(self.fd,end-start,start))

    def close(self):
        os.close(self.fd)


class RequestCache:
    def __init__(self,path):
        self.lock=threading.RLock()
        self.connection=sqlite3.connect(path,check_same_thread=False,timeout=60)
        self.connection.execute("PRAGMA journal_mode=DELETE")
        self.connection.execute("PRAGMA synchronous=NORMAL")
        self.connection.execute("CREATE TABLE IF NOT EXISTS requests (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        self.connection.commit()

    def get(self,key):
        with self.lock:
            row=self.connection.execute("SELECT value FROM requests WHERE key=?",(key,)).fetchone()
            return json.loads(row[0]) if row else None

    def put(self,key,value):
        with self.lock:
            self.connection.execute("INSERT OR REPLACE INTO requests VALUES (?,?)",
                                    (key,json.dumps(value,ensure_ascii=False)))
            self.connection.commit()


class AsyncGeneration:
    def __init__(self,model_path,cache,contract):
        from transformers import AutoTokenizer
        self.tokenizer=AutoTokenizer.from_pretrained(model_path)
        self.cache=cache;self.contract=contract;self.pending={};self.lock=threading.Lock()
        self.physical_calls=0;self.physical_tokens=0
        self.loop=asyncio.new_event_loop()
        self.thread=threading.Thread(target=self._loop,daemon=True)
        self.thread.start()
        asyncio.run_coroutine_threadsafe(self._initialize(model_path),self.loop).result()

    def _loop(self):
        asyncio.set_event_loop(self.loop);self.loop.run_forever()

    async def _initialize(self,model_path):
        from vllm import AsyncLLMEngine,AsyncEngineArgs,SamplingParams
        self.params=SamplingParams(temperature=0,top_p=1,max_tokens=256,seed=2024)
        args=AsyncEngineArgs(model=str(model_path),dtype="half",tensor_parallel_size=1,seed=2024,
            gpu_memory_utilization=0.70,max_model_len=4352,max_num_seqs=16,
            max_num_batched_tokens=8192,enforce_eager=True,enable_prefix_caching=True,
            disable_custom_all_reduce=True,disable_log_requests=True)
        self.engine=AsyncLLMEngine.from_engine_args(args)

    async def _generate(self,key,prompt,ids,clipped):
        started=time.perf_counter();last=None
        async for result in self.engine.generate({"prompt_token_ids":ids},self.params,key):
            last=result
        output=last.outputs[0]
        event={"key":key,"prompt":prompt,"output":output.text,"prompt_tokens":len(ids),
               "completion_tokens":len(output.token_ids),"total_tokens":len(ids)+len(output.token_ids),
               "latency_seconds":time.perf_counter()-started,"finish_reason":output.finish_reason,
               "input_truncated":clipped,"attempt":1}
        await asyncio.to_thread(self.cache.put,key,event)
        with self.lock:
            self.physical_calls+=1;self.physical_tokens+=event["total_tokens"]
        return event

    def request(self,prompt):
        ids=self.tokenizer.encode(prompt)
        clipped=len(ids)>4096
        if clipped:ids=ids[:2048]+ids[-2048:]
        key=hashlib.sha256((self.contract+json.dumps(ids)).encode()).hexdigest()
        with self.lock:
            if key in self.pending:future=self.pending[key];hit=True
            else:
                saved=self.cache.get(key);hit=saved is not None
                if saved is not None:
                    future=Future();future.set_result(saved)
                else:future=asyncio.run_coroutine_threadsafe(self._generate(key,prompt,ids,clipped),self.loop)
                self.pending[key]=future
        return dict(future.result()),hit

    def close(self):
        def shutdown():
            self.engine.shutdown_background_loop()
            self.loop.stop()
        self.loop.call_soon_threadsafe(shutdown)
        self.thread.join(timeout=10)


class FrozenRetriever:
    """Serve exact B3 retrieval requests from a verified cache without allocating a second flat index."""
    physical_queries = 0

    def __init__(self, cache, contract):
        self.cache = cache
        self.contract = contract

    def search(self, query, topk=3):
        key = hashlib.sha256((self.contract+f"retrieval_top{topk}:"+query).encode()).hexdigest()
        hits = self.cache.get(key)
        if hits is None:
            raise ValueError("Missing matching frozen retrieval for query: "+query)
        return [dict(h) for h in hits], True, key

    def close(self):
        pass


class BatchedRetriever:
    def __init__(self,model_path,index_path,reader,cache,contract):
        import faiss
        from sentence_transformers import SentenceTransformer
        faiss.omp_set_num_threads(8)
        faiss.cvar.distance_compute_blas_threshold=1
        self.index=faiss.read_index(str(index_path))
        if self.index.ntotal!=len(reader.offsets)-1:raise ValueError("Index/corpus row mismatch")
        self.encoder=SentenceTransformer(str(model_path),device="cuda")
        self.encoder.max_seq_length=128
        self.reader=reader;self.cache=cache;self.contract=contract
        self.queue=queue.Queue();self.lock=threading.Lock();self.pending={};self.physical_queries=0
        self.worker=threading.Thread(target=self._run,daemon=True);self.worker.start()

    def search(self,query,topk=3):
        if type(topk) is not int or topk<=0:raise ValueError("topk must be a positive integer")
        key=hashlib.sha256((self.contract+f"retrieval_top{topk}:"+query).encode()).hexdigest()
        with self.lock:
            if key in self.pending:future=self.pending[key];hit=True
            else:
                saved=self.cache.get(key);hit=saved is not None;future=Future();self.pending[key]=future
                if saved is not None:future.set_result(saved)
                else:self.queue.put((key,query,future,topk))
        return [dict(h) for h in future.result()],hit,key

    def _run(self):
        import faiss
        import numpy as np
        faiss.omp_set_num_threads(8)
        while True:
            first=self.queue.get()
            if first is None:return
            batch=[first]
            deadline=time.monotonic()+0.03
            while len(batch)<64:
                try:batch.append(self.queue.get(timeout=max(0.001,deadline-time.monotonic())))
                except queue.Empty:break
                if time.monotonic()>=deadline:break
            try:
                embeddings=self.encoder.encode(["query: "+q for _,q,_,_ in batch],batch_size=64,
                    normalize_embeddings=True,convert_to_numpy=True,show_progress_bar=False).astype(np.float32,copy=False)
                scores,indices=self.index.search(embeddings,max(request[3] for request in batch))
                for (key,query,future,topk),values,positions in zip(batch,scores,indices):
                    hits=[]
                    for rank,(score,index) in enumerate(zip(values[:topk],positions[:topk]),1):
                        if index<0:continue
                        document=self.reader.get(int(index))
                        contents=str(document["contents"])
                        hits.append(dict(document,corpus_index=int(index),rank=rank,score=float(score),
                                         title=contents.split("\n",1)[0].strip().strip('"')))
                    self.cache.put(key,hits);future.set_result(hits);self.physical_queries+=1
            except BaseException as error:
                for _,_,future,_ in batch:future.set_exception(error)

    def close(self):
        self.queue.put(None);self.worker.join(timeout=10)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--corpus",required=True);parser.add_argument("--offsets",required=True)
    args=parser.parse_args()
    print(json.dumps(prepare_offsets(args.corpus,args.offsets)),flush=True)
