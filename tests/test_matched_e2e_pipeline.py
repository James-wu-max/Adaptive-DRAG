import json
from pathlib import Path
from types import SimpleNamespace

from scripts.run_matched_end_to_end import VARIANTS,run_variant,select_rows
from model.drag import DebateAugmentedRAG
from model.s2g_drag import build_s2g_query, parse_evidence_global_ids, parse_s2g_judge_output


class FakeGeneration:
    def request(self,prompt):
        messages=json.loads(prompt);system=messages[0]["content"].lower()
        if "qa/rag sufficiency judge" in system:
            output=json.dumps({"sufficient":True,"gap items":[]})
        elif "sentence-level evidence selector" in system:
            output=json.dumps({"evidence global ids":[1]})
        elif "classify the question" in system:
            output=json.dumps({"complexity":"uncertain","need_retrieval_debate":True})
        elif "judge whether the proposed answer" in system:
            output=json.dumps({"answer_supported":True,"evidence_conflict":False,"need_response_debate":False})
        elif "write minimal, answer-neutral retrieval proof plans" in system:
            output=json.dumps({"premises":[{"premise":"Alice is human","query":"Alice human"}]})
        elif "plan one follow-up search" in system:
            output=json.dumps({"anchor":"Alice","doc_id":"D100","sentence_id":0,"query":"Alice birthplace"})
        elif "output only the agent's name" in system:
            output="Proponent Agent 0"
        elif "control a response debate" in system:
            output=json.dumps({"action":"STOP","answer_supported":True,"unresolved_conflict":False,"stable":True})
        elif "evidence-grounded moderator" in system or "verify an answer" in system:
            output=json.dumps({"answer":"Yes","supported":True,"supporting_doc_ids":["Q1-D1"],"unresolved_conflict":False})
        elif "extract" in system:
            output=json.dumps({"supporting":[],"missing":[],"conflicts":[]})
        elif "critical thinker and debater" in system:
            output="Query Expansion: Alice human"
        elif "moderator in a debate competition" in system:
            output="Yes"
        else:output="The answer is: Yes."
        return {"key":"fake","output":output,"prompt_tokens":10,"completion_tokens":5,
                "total_tokens":15,"latency_seconds":0,"finish_reason":"stop","input_truncated":False},False


class FakeRetrieval:
    def search(self,query):
        return [{"corpus_index":100+i,"rank":i+1,"score":1-i*0.1,"title":f"Title{i}",
                 "contents":f'"Title{i}"\nAlice is a human. Alice was born in York.'} for i in range(3)],False,"search"


def test_all_variants_execute_full_pipeline_and_charge_shared_prefix():
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw["messages"]),
                             tokenizer=SimpleNamespace(encode=lambda text,**kw:list(range(len(text.split())))))
    runtime=SimpleNamespace(template=template,generation=FakeGeneration(),retrieval=FakeRetrieval())
    row={"dataset":"StrategyQA","id":"one","question":"Is Alice human?","golden_answers":["yes"]}
    results={name:run_variant(name,row,runtime,DebateAugmentedRAG) for name in VARIANTS}
    assert all(r["status"]=="completed" for r in results.values()),{k:v["error"] for k,v in results.items() if v["status"]!="completed"}
    assert all(r["em"]==1 for r in results.values())
    assert results["Original_DRAG"]["llm_calls"]==12
    assert results["Notes_Fixed1"]["llm_calls"]==7
    assert results["Notes_Fixed1"]["retriever_calls"]==1
    assert results["Notes_Fixed3"]["llm_calls"]==13
    assert results["Naive_Notes_Fixed1"]["llm_calls"]==4
    assert results["S2G_DRAG"]["llm_calls"]==12
    assert results["S2G_DRAG"]["retriever_calls"]==1
    assert results["S2G_DRAG"]["output"]["S2G_Final_Decision"]["sufficient"] is True


def test_s2g_judge_fails_closed_on_conflicting_sufficiency_and_gaps():
    decision = parse_s2g_judge_output(
        '{"sufficient":true,"gap items":[{"category":"relation","target":"A","slot":"B","description":"missing link"}]}'
    )
    assert decision["sufficient"] is False
    assert decision["gap_items"][0]["target"] == "A"


def test_s2g_query_uses_structured_target_and_slot_and_skips_duplicates():
    question = "Who was the scientist's spouse?"
    gaps = [
        {"category":"relation","target":"Scientist","slot":"spouse name","description":"Find the spouse name."},
        {"category":"attribute","target":"Spouse","slot":"nationality","description":"Find nationality."},
    ]
    first = build_s2g_query(question, gaps)
    assert first == question + " Scientist spouse name"
    assert build_s2g_query(question, gaps, [first]) == question + " Spouse nationality"


def test_s2g_evidence_pointer_parser_validates_ids():
    assert parse_evidence_global_ids(
        '{"evidence global ids":[3,1,3,99,"2"]}', 3, max_selected=2
    ) == [3, 1]
    assert parse_evidence_global_ids("not JSON", 3) is None


def test_select_rows_supports_new_matched_benchmarks():
    source = [
        {"dataset":"TriviaQA","id":"t0"},
        {"dataset":"2wiki","id":"w0"},
        {"dataset":"TriviaQA","id":"t1"},
        {"dataset":"2wiki","id":"w1"},
    ]
    rows,datasets=select_rows(source,2)
    assert datasets == ["TriviaQA","2wiki"]
    assert [(r["dataset"],r["id"]) for r in rows] == [
        ("TriviaQA","t0"),("TriviaQA","t1"),("2wiki","w0"),("2wiki","w1")
    ]
