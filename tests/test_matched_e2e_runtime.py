import json
from pathlib import Path

from scripts.matched_e2e_runtime import CorpusReader,RequestCache,prepare_offsets


def test_byte_offsets_preserve_unicode_and_last_record(tmp_path):
    corpus=tmp_path/"corpus.jsonl"
    rows=[{"id":"a","contents":"Title\nCaf\u00e9."},{"id":"b","contents":"Other\nSecond fact."}]
    corpus.write_text("\n".join(json.dumps(r,ensure_ascii=False) for r in rows)+"\n",encoding="utf-8")
    offsets=tmp_path/"offsets.npy"
    metadata=prepare_offsets(corpus,offsets,2)
    assert metadata["count"]==2
    reader=CorpusReader(corpus,offsets)
    assert reader.get(0)==rows[0] and reader.get(1)==rows[1]
    reader.close()
    corpus.write_text(corpus.read_text()+"\n")
    try:prepare_offsets(corpus,offsets,2)
    except ValueError:pass
    else:raise AssertionError("Changed corpus must invalidate old byte offsets")


def test_request_cache_roundtrip_without_cross_key_leakage(tmp_path):
    cache=RequestCache(tmp_path/"cache.sqlite")
    assert cache.get("missing") is None
    cache.put("prompt-a",{"output":"A","total_tokens":3})
    cache.put("prompt-b",{"output":"B","total_tokens":5})
    assert cache.get("prompt-a")=={"output":"A","total_tokens":3}
    assert cache.get("prompt-b")["output"]=="B"


def test_mixed_topk_batch_preserves_top3_cache_keys_and_slices_each_result(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from types import SimpleNamespace
    import hashlib
    import queue
    import threading
    import faiss
    import numpy as np
    import pytest
    from scripts.matched_e2e_runtime import BatchedRetriever

    retriever=BatchedRetriever.__new__(BatchedRetriever)
    retriever.index=faiss.IndexFlatIP(2)
    retriever.index.add(np.array([[1,i/25] for i in range(25)],dtype=np.float32))
    retriever.encoder=SimpleNamespace(encode=lambda texts,**kwargs:np.array([[0,1]]*len(texts),dtype=np.float32))
    retriever.reader=SimpleNamespace(get=lambda index:{'contents':f'Title{index}\nA source sentence.'})
    retriever.cache=RequestCache(tmp_path/'mixed.sqlite');retriever.contract='fixture'
    retriever.queue=queue.Queue();retriever.lock=threading.Lock();retriever.pending={};retriever.physical_queries=0
    retriever.worker=threading.Thread(target=retriever._run,daemon=True);retriever.worker.start()
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            short=pool.submit(retriever.search,'same',3)
            long=pool.submit(retriever.search,'same',20)
            a,_,key3=short.result(timeout=5);b,_,key20=long.result(timeout=5)
        assert len(a)==3 and len(b)==20
        assert [hit['corpus_index'] for hit in a]==[hit['corpus_index'] for hit in b[:3]]
        assert key3==hashlib.sha256(b'fixtureretrieval_top3:same').hexdigest()
        assert key3!=key20
        assert retriever.search('same',3)[1] is True
        with pytest.raises(ValueError):retriever.search('same',0)
    finally:retriever.close()
    assert retriever.physical_queries==2


def test_frozen_retrieval_requires_exact_query_and_runtime(tmp_path):
    import hashlib
    import pytest
    from scripts.matched_e2e_runtime import FrozenRetriever, RequestCache
    cache=RequestCache(tmp_path/"seed.sqlite")
    key=hashlib.sha256(b"contractretrieval_top3:Alice").hexdigest()
    cache.put(key,[{"corpus_index":17}])
    frozen=FrozenRetriever(cache,"contract")
    assert frozen.search("Alice")==([{"corpus_index":17}],True,key)
    with pytest.raises(ValueError):frozen.search("Bob")
    with pytest.raises(ValueError):FrozenRetriever(cache,"other").search("Alice")
