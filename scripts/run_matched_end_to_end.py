"""Matched end-to-end evaluation of existing DRAG variants on frozen sample IDs."""
from __future__ import annotations
import argparse
import copy
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import statistics
import sqlite3
import sys
import time
import traceback
import types

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/"scripts"))
from model.drag import DebateAugmentedRAG
from model.adaptive_drag import AdaptiveDebateAugmentedRAG
from model.evidence_controlled_drag import EvidenceControlledDRAG
from model.response_control import extract_answer
from model.s2g_drag import S2GDRAG
from model.gap_controlled_drag import GapControlledDRAG
from model.ecad_evidence import EvidenceProcessedDRAG
from model.ecad_retrieval import LedgerDebateDRAG
from model.ecad_response import adaptive_response
from model.retrieval_reranking import rerank_e5_candidates
from model.coverage_budget_drag import CoverageBudgetDRAG,C_SETTINGS
from model.merged_coverage_drag import MergedCoverageDRAG
from flashrag.prompt import PromptTemplate
from run_cached_response_ablation import answer_scores
from pcrr_core import anchored_title_rrf,select_minimal_proof_set,validate_anchored_query
from run_pcrr_retrieval_probe import plan_premises
from run_pcrr_evidence_probe import budget_context,next_query
from matched_e2e_runtime import AsyncGeneration,BatchedRetriever,CorpusReader,FrozenRetriever,RequestCache,fingerprint

VARIANTS=["Original_DRAG","DRAG_ParserFix","Adaptive_DRAG","Notes_Fixed1","Notes_Fixed3",
          "Notes_Agreement","Notes_Controller_NoVerifier","Notes_Controller_Verifier","Notes_Gated",
          "Naive_Notes_Fixed1","PCRR_Legacy_Fixed1","PCRR_Anchored_Fixed1",
          "PCRR_SourceBound_Fixed1","PCRR_SourceBound_Protected","S2G_DRAG","Gap_DRAG_A","Original_DRAG_Dense20","Gap_DRAG_B_Dense20","Gap_DRAG_B"]+list(C_SETTINGS)+["Gap_DRAG_D900"]


RESPONSE_ARMS = {"ECAD_B4",*(f"ECAD_A{i}" for i in range(1,8))}


def write_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix(path.suffix+".tmp")
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    temporary.replace(path)


class Item:
    def __init__(self,row):
        self.id=row["id"];self.question=row["question"];self.output={}
    def update_output(self,key,value):self.output[key]=value


class Runtime:
    def __init__(self,args,contract):
        cfg={"framework":"hf","generator_max_input_len":4096,
             "generator_model_path":str(args.model),"generator_model":"llama3-8B-instruct"}
        self.template=PromptTemplate(cfg)
        self.cache=RequestCache(args.output_dir/"requests.sqlite")
        print(json.dumps({"stage":"loading_native_async_model"}),flush=True)
        self.generation=AsyncGeneration(args.model,self.cache,contract)
        self.reader = None
        if args.frozen_retrieval:
            self.retrieval = FrozenRetriever(self.cache,contract)
        else:
            print(json.dumps({"stage":"loading_full_index_and_encoder"}),flush=True)
            self.reader=CorpusReader(args.corpus,args.offsets)
            self.retrieval=BatchedRetriever(args.encoder,args.index,self.reader,self.cache,contract)

    def close(self):
        self.retrieval.close()
        if self.reader is not None:self.reader.close()
        self.generation.close()


def make_pipeline(cls,row,runtime,mode="fixed",rounds=3,disable_verifier=False):
    p=cls.__new__(cls)
    p.config={"framework":"hf","dataset_name":row["dataset"],"response_controller_mode":mode,
              "disable_response_verifier":disable_verifier,"llm_retry_limit":1,"cached_query_pool_path":None}
    p.prompt_template=runtime.template;p.generator=runtime
    p.max_query_debate_rounds=3;p.max_answer_debate_rounds=rounds
    p.agents_messages_query_stage={"Proponent Agent 0":[],"Opponent Agent 0":[]}
    p.agents_messages_answer_stage={"Proponent Agent 0":[],"Opponent Agent 0":[]}
    p.llm_call_count=0;p.llm_attempt_count=0;p.retriever_call_count=0
    p.events=[];p.search_events=[];p.phase="pipeline"
    def generate(self,messages):
        prompt=self._format_messages(messages)
        event,hit=runtime.generation.request(prompt)
        self.llm_call_count+=1;self.llm_attempt_count+=1
        self.events.append({k:v for k,v in event.items() if k!="prompt"}|
                           {"phase":self.phase,"reused_physical_request":hit})
        return prompt,event["output"]
    def search(self,query):
        topk=getattr(self,"retrieval_candidate_topk",3)
        hits,reused,key=(runtime.retrieval.search(str(query),topk=topk) if topk!=3
                         else runtime.retrieval.search(str(query)))
        candidates=hits
        hits=(rerank_e5_candidates(row["question"],str(query),candidates,3)
              if getattr(self,"rerank_retrieval_candidates",False) else
              candidates if getattr(runtime.retrieval,"fixed_packet",False) else candidates[:3])
        self.retriever_call_count+=1
        self.search_events.append({"query":str(query),"key":key,"reused_physical_request":reused,
            "candidate_topk":len(candidates) if getattr(runtime.retrieval,"fixed_packet",False) else topk,"candidate_indices":[int(h["corpus_index"]) for h in candidates],
            "selected_indices":[int(h["corpus_index"]) for h in hits],
            "local_reranking":getattr(self,"rerank_retrieval_candidates",False)})
        if getattr(runtime.retrieval,"fixed_packet",False):self.search_events[-1]["scope"]="fixed_controlled_packet"
        return hits
    def reset(self):
        self.llm_call_count=0;self.llm_attempt_count=0;self.retriever_call_count=0
        self.events=[];self.search_events=[]
    p._generate_messages=types.MethodType(generate,p);p._search=types.MethodType(search,p)
    p._reset_call_counts=types.MethodType(reset,p)
    p.evaluate=types.MethodType(lambda self,ds,do_eval=True:ds,p)
    return p


class Planner:
    def __init__(self,pipeline):self.pipeline=pipeline
    def generate(self,label,messages):
        prompt,output=self.pipeline._generate_messages(messages)
        event=self.pipeline.events[-1]
        return {"label":label,"output":output,"prompt_tokens":event["prompt_tokens"],
                "completion_tokens":event["completion_tokens"],"total_tokens":event["total_tokens"],
                "latency_seconds":event["latency_seconds"],"attempt":1}


def official_pool(p,item,original):
    p.phase="retrieval_debate"
    # Response-only variants share the actual original query-stage implementation.
    p.maintain_query_pool=types.MethodType(original.maintain_query_pool,p)
    pool=original.query_stage_debate(p,item)
    item.update_output("QueryStage_QueryPool",pool)
    return pool


def pcrr_pool(p,item,runtime,variant,initial=None):
    p.phase="pcrr_retrieval"
    q=initial if initial is not None else p._search(item.question)
    by_index={h["corpus_index"]:h for h in q}
    extras=[];trace=[]
    planner=Planner(p)
    if variant in {"PCRR_Legacy_Fixed1","PCRR_Anchored_Fixed1"}:
        generation,parsed,premises=plan_premises(planner,item.question,3)
        trace.append({"plan":parsed,"generation":generation})
        for premise in premises:
            hits=p._search(premise["query"]);extras.append(hits)
            by_index.update({h["corpus_index"]:h for h in hits})
        selected=(select_minimal_proof_set(q,extras,12) if variant=="PCRR_Legacy_Fixed1"
                  else anchored_title_rrf(q,extras,12,3))
    else:
        previous=[item.question]
        for round_index in range(2):
            selected=anchored_title_rrf(q,extras,9,3)
            supplied,context,tokens=budget_context(selected,by_index,runtime.template.tokenizer,2200)
            generation,plan=next_query(planner,item.question,context,previous)
            documents={f'D{h["corpus_index"]}':by_index[h["corpus_index"]] for h in supplied}
            validation=validate_anchored_query(plan,documents,previous)
            trace.append({"plan":plan,"validation":validation,"generation":generation,
                          "context_tokens":tokens,"context_corpus_indices":[h["corpus_index"] for h in supplied]})
            if not validation["valid"]:break
            previous.append(validation["query"])
            hits=p._search(validation["query"]);extras.append(hits)
            by_index.update({h["corpus_index"]:h for h in hits})
        selected=anchored_title_rrf(q,extras,9,3)
    item.update_output("PCRR_Trace",trace);item.update_output("PCRR_Evidence_Verified",False)
    pool={item.question:selected}
    item.update_output("QueryStage_QueryPool",pool)
    return pool


def candidate_round(item,dataset):
    out=item.output
    return {"moderator":out["AnswerStage_Moderator_Round0_Output"],"moderator_answer":out["pred"],
            "proponent_answer":extract_answer(out["AnswerStage_Proponent Agent 0_Round0_Output"],dataset),
            "opponent_answer":extract_answer(out["AnswerStage_Opponent Agent 0_Round0_Output"],dataset)}


def run_variant(variant,row,runtime,original):
    started=time.perf_counter()
    cls=original if variant in {"Original_DRAG","Original_DRAG_Dense20"} else DebateAugmentedRAG if variant=="DRAG_ParserFix" else AdaptiveDebateAugmentedRAG if variant=="Adaptive_DRAG" else S2GDRAG if variant=="S2G_DRAG" else MergedCoverageDRAG if variant=="Gap_DRAG_D900" else CoverageBudgetDRAG if variant in C_SETTINGS else GapControlledDRAG if variant in {"Gap_DRAG_A","Gap_DRAG_B_Dense20","Gap_DRAG_B"} else EvidenceControlledDRAG
    if variant=="ECAD_B2":cls=EvidenceProcessedDRAG
    if variant=="ECAD_B3" or variant in RESPONSE_ARMS:cls=LedgerDebateDRAG
    mode={"Notes_Agreement":"agreement","Notes_Controller_NoVerifier":"evidence",
          "Notes_Controller_Verifier":"evidence","Notes_Gated":"gated"}.get(variant,"fixed")
    rounds=1 if variant in {"Notes_Fixed1","Naive_Notes_Fixed1"} or variant.startswith("PCRR_") else 3
    p=make_pipeline(cls,row,runtime,mode,rounds,variant=="Notes_Controller_NoVerifier")
    p.ecad_variant=variant
    p.retrieval_candidate_topk=20 if variant in {"Original_DRAG_Dense20","Gap_DRAG_B_Dense20","Gap_DRAG_B","Gap_DRAG_D900"} or variant in C_SETTINGS else 3
    p.rerank_retrieval_candidates=variant in {"Gap_DRAG_B","Gap_DRAG_D900"} or variant in C_SETTINGS
    if variant in C_SETTINGS:p.evidence_token_budget,p.protect_coverage=C_SETTINGS[variant]
    item=Item(row);status="completed";error=None
    try:
        if variant=="Adaptive_DRAG":
            p.run([item],do_eval=False)
        elif variant in {"Original_DRAG","Original_DRAG_Dense20"}:
            pool=official_pool(p,item,original);p.phase="response";p.answer_stage_debate(item,pool)
        elif variant=="ECAD_B2":
            pool=p.evidence_query_pool(item,lambda:official_pool(p,item,original))
            p.phase="response";original.answer_stage_debate(p,item,pool)
        elif variant in RESPONSE_ARMS:
            p.debate_query_pool(item)
            adaptive_response(p,item,variant)
        elif variant=="ECAD_B3":
            pool=p.debate_query_pool(item)
            p.phase="response";original.answer_stage_debate(p,item,pool)
        elif variant=="DRAG_ParserFix":
            p.phase="retrieval_debate";pool=p.query_stage_debate(item)
            item.update_output("QueryStage_QueryPool",pool)
            p.phase="response";p.answer_stage_debate(item,pool)
        elif variant=="Naive_Notes_Fixed1":
            pool={item.question:p._search(item.question)}
            item.update_output("QueryStage_QueryPool",pool)
            p.phase="response";p.answer_stage_debate(item,pool)
        elif variant=="PCRR_SourceBound_Protected":
            initial_hits=p._search(item.question);initial_pool={item.question:initial_hits}
            p.phase="initial_response";first=Item(row);p.answer_stage_debate(first,initial_pool)
            initial=first.output["pred"]
            pool=pcrr_pool(p,item,runtime,variant,initial_hits)
            if p._format_documents_with_ids(pool)==p._format_documents_with_ids(initial_pool):
                item.output["pred"]=initial;item.output["Protected_Reason"]="identical_evidence"
            else:
                p.phase="candidate_response";candidate=Item(row);p.answer_stage_debate(candidate,pool)
                documents=p._format_documents_with_ids(pool)
                accepted,reason=p._accept_evidence_gated_update(initial,candidate_round(candidate,row["dataset"]),documents)
                item.output["Initial_Response"]=first.output;item.output["Candidate_Response"]=candidate.output
                item.output["Protected_Accepted"]=accepted;item.output["Protected_Reason"]=reason
                item.output["pred"]=candidate.output["pred"] if accepted else initial
        elif variant.startswith("PCRR_"):
            pool=pcrr_pool(p,item,runtime,variant)
            p.phase="response";p.answer_stage_debate(item,pool)
        elif variant in {"S2G_DRAG","Gap_DRAG_A","Gap_DRAG_B_Dense20","Gap_DRAG_B","Gap_DRAG_D900"} or variant in C_SETTINGS:
            pool=p.s2g_query_pool(item)
            item.update_output("QueryStage_QueryPool",pool)
            p.phase="response";p.answer_stage_debate(item,pool)
        else:
            pool=official_pool(p,item,original)
            p.phase="response";p.answer_stage_debate(item,pool)
        if "pred" not in item.output:raise ValueError("Missing final prediction")
        prediction=extract_answer(item.output["pred"],row["dataset"])
    except Exception as exc:
        status="error";error=traceback.format_exc();prediction="Unknown"
    task="strategyqa" if row["dataset"]=="StrategyQA" else "hotpotqa"
    scores=answer_scores(prediction,row["golden_answers"],task)
    result={"variant":variant,"dataset":row["dataset"],"id":row["id"],"question":row["question"],
            "status":status,"error":error,"prediction":prediction,"golden_answers":row["golden_answers"],**scores,
            "llm_calls":len(p.events),"retriever_calls":len(p.search_events),
            "prompt_tokens":sum(e["prompt_tokens"] for e in p.events),
            "completion_tokens":sum(e["completion_tokens"] for e in p.events),
            "total_tokens":sum(e["total_tokens"] for e in p.events),
            "generation_cap_calls":sum(e["finish_reason"]=="length" for e in p.events),
            "task_wall_seconds_in_shared_runtime":time.perf_counter()-started,
            "generation_events":p.events,"search_events":p.search_events,"output":item.output}
    return result


def select_rows(all_rows,per_dataset):
    datasets=list(dict.fromkeys(row["dataset"] for row in all_rows))
    rows=[]
    for dataset in datasets:
        selected=[row for row in all_rows if row["dataset"]==dataset][:per_dataset]
        if len(selected)!=per_dataset:raise ValueError(f"Not enough frozen samples for {dataset}")
        rows.extend(selected)
    return rows,datasets


def summarize(records,total,variants,runtime,started,datasets=None):
    groups={}
    for dataset in datasets or ["StrategyQA","HotpotQA"]:
        groups[dataset]={}
        for variant in variants:
            rows=[r for r in records if r["dataset"]==dataset and r["variant"]==variant]
            if rows:
                groups[dataset][variant]={"n":len(rows),"errors":sum(r["status"]!="completed" for r in rows),
                    "sum_total_tokens":sum(r["total_tokens"] for r in rows),
                    "sum_prompt_tokens":sum(r["prompt_tokens"] for r in rows),
                    "sum_completion_tokens":sum(r["completion_tokens"] for r in rows),
                    **{key:statistics.mean(r[key] for r in rows) for key in ["em","f1","llm_calls","retriever_calls","total_tokens","generation_cap_calls"]}}
    return {"completed_method_samples":len(records),"target_method_samples":total,"groups":groups,
            "physical_generation_calls":runtime.generation.physical_calls,
            "physical_generation_tokens":runtime.generation.physical_tokens,
            "physical_retrieval_queries":runtime.retrieval.physical_queries,
            "elapsed_seconds":time.perf_counter()-started,
            "reporting_limit":"Retrospective matched evaluation; batch/cache wall time is not per-method deployment latency."}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--samples",type=Path,default=ROOT/"research/20261016/matched_e2e/samples500.jsonl")
    parser.add_argument("--per-dataset",type=int,default=500)
    parser.add_argument("--variants",nargs="+",choices=VARIANTS+["ECAD_B2","ECAD_B3"]+sorted(RESPONSE_ARMS),default=VARIANTS)
    parser.add_argument("--seed-cache-from",type=Path)
    parser.add_argument("--frozen-retrieval",action="store_true")
    parser.add_argument("--workers",type=int,default=128)
    parser.add_argument("--output-dir",type=Path,required=True)
    parser.add_argument("--model",type=Path,default=ROOT/"models/Llama-3.1-8B-Instruct")
    parser.add_argument("--encoder",type=Path,default=ROOT/"models/e5-base-v2")
    parser.add_argument("--corpus",type=Path,default=ROOT/"wiki_corpus/wiki18_100w.jsonl")
    parser.add_argument("--index",type=Path,default=ROOT/"wiki_corpus/e5_flat_inner.index")
    parser.add_argument("--offsets",type=Path,default=ROOT/"tmp/matched_e2e/wiki18_offsets.npy")
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=True)
    if args.frozen_retrieval and not args.seed_cache_from:parser.error("frozen retrieval requires a matching seed cache")
    all_rows=[json.loads(line) for line in args.samples.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows,datasets=select_rows(all_rows,args.per_dataset)
    spec=importlib.util.spec_from_file_location("model._matched_original",ROOT/"research/20261016/matched_e2e/original_drag.py")
    module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module)
    original=module.DebateAugmentedRAG
    contract={"model":fingerprint(args.model/"config.json"),"generation_config":fingerprint(args.model/"generation_config.json"),
              "model_files":{p.name:fingerprint(p) for p in args.model.iterdir() if p.is_file()},
              "encoder_files":{p.name:fingerprint(p) for p in args.encoder.iterdir() if p.is_file()},
              "corpus":fingerprint(args.corpus),"index":fingerprint(args.index),"samples":fingerprint(args.samples),"topk":3,
              "max_input":4096,"max_new_tokens":256,"seed":2024,"temperature":0,"backend":"vllm0.6.6","gpu_memory_utilization":0.70,"max_num_seqs":16}
    digest=hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest()
    source_names=["model/drag.py","model/s2g_drag.py","model/gap_controlled_drag.py","model/retrieval_reranking.py","model/coverage_budget_drag.py","model/merged_coverage_drag.py",
                  "research/20261016/matched_e2e/original_drag.py",
                  "scripts/run_matched_end_to_end.py","scripts/matched_e2e_runtime.py"]
    if ({"ECAD_B2","ECAD_B3"}|RESPONSE_ARMS).intersection(args.variants):source_names.append("model/ecad_evidence.py")
    if RESPONSE_ARMS.intersection(args.variants):source_names.append("model/ecad_response.py")
    if ({"ECAD_B3"}|RESPONSE_ARMS).intersection(args.variants):source_names.extend(["model/ecad_ledger.py","model/ecad_retrieval.py"])
    comparison={"runtime":contract,"cache_contract_sha256":digest,
        "source_sha256":{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in source_names},
        "variants":args.variants,"ordered_ids":{d:[r["id"] for r in rows if r["dataset"]==d] for d in datasets}}
    if args.frozen_retrieval:comparison["frozen_retrieval"]=True
    if args.seed_cache_from:
        seed=args.seed_cache_from.resolve()
        seed_contract=json.loads((seed.parent/"comparison_contract.json").read_text())
        if seed_contract["cache_contract_sha256"]!=digest:
            raise ValueError("Seed cache runtime contract differs")
        comparison["seed_cache"]={"path":str(seed),"contract_sha256":digest}
    comparison["retrieval_settings"]={variant:{
        "candidate_topk":20 if variant in {"Original_DRAG_Dense20","Gap_DRAG_B_Dense20","Gap_DRAG_B","Gap_DRAG_D900"} or variant in C_SETTINGS else 3,
        "sources_per_query":3,"local_reranking":variant in {"Gap_DRAG_B","Gap_DRAG_D900"} or variant in C_SETTINGS} for variant in args.variants}
    comparison["evidence_settings"]={variant:{"token_budget":C_SETTINGS[variant][0],
        "protect_coverage":C_SETTINGS[variant][1],"global_max_sentences":8,"selector_input_cap":3800}
        for variant in args.variants if variant in C_SETTINGS}
    if "Gap_DRAG_D900" in args.variants:
        comparison["evidence_settings"]["Gap_DRAG_D900"]={"token_budget":900,"protect_coverage":True,
            "global_max_sentences":8,"selector_input_cap":3800,"controller":"merged_selection_sufficiency"}
    comparison["execution_environment"]={key:os.environ.get(key) for key in ["PYTHONHASHSEED","OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"]}
    contract_path=args.output_dir/"comparison_contract.json"
    if contract_path.exists() and json.loads(contract_path.read_text())!=comparison:
        raise ValueError("Existing run contract differs; use a new output directory")
    write_json(contract_path,comparison)
    if args.seed_cache_from and not (args.output_dir/"requests.sqlite").exists():
        with sqlite3.connect("file:"+str(seed)+"?mode=ro",uri=True) as source_cache:
            with sqlite3.connect(args.output_dir/"requests.sqlite") as destination_cache:
                source_cache.backup(destination_cache)
    started=time.perf_counter();runtime=Runtime(args,digest)
    records=[];total=len(rows)*len(args.variants);last_report=0
    try:
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures={}
            for row in rows:
                for variant in args.variants:
                    path=args.output_dir/"records"/variant/(row["dataset"]+"_"+row["id"]+".json")
                    if path.exists():
                        record=json.loads(path.read_text());records.append({k:v for k,v in record.items() if k not in {"output","generation_events","search_events"}})
                    else:futures[executor.submit(run_variant,variant,row,runtime,original)]=path
            for future in as_completed(futures):
                record=future.result();write_json(futures[future],record)
                records.append({k:v for k,v in record.items() if k not in {"output","generation_events","search_events"}})
                if time.monotonic()-last_report>5 or len(records)==total:
                    progress=summarize(records,total,args.variants,runtime,started,datasets)
                    write_json(args.output_dir/"progress.json",progress)
                    print(json.dumps({"completed":len(records),"total":total,
                        "physical_generation_calls":runtime.generation.physical_calls,
                        "elapsed_seconds":progress["elapsed_seconds"]}),flush=True)
                    last_report=time.monotonic()
        summary=summarize(records,total,args.variants,runtime,started,datasets)
        summary["status"]="completed" if all(r["status"]=="completed" for r in records) else "completed_with_errors"
        write_json(args.output_dir/"results.json",records);write_json(args.output_dir/"summary.json",summary)
        print(json.dumps(summary),flush=True)
        return 0 if summary["status"]=="completed" else 1
    finally:runtime.close()


if __name__=="__main__":
    raise SystemExit(main())
