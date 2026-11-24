import json
from types import SimpleNamespace
from scripts.run_matched_end_to_end import run_variant
from model.drag import DebateAugmentedRAG


def test_b2_preserves_retrieval_but_passes_only_selected_original_sentences_to_answer():
    class Retrieval:
        def search(self, query):
            doc = {"corpus_index":42,"title":"The Work","contents":"The Work\nIrrelevant. Original clue."}
            return [doc],False,"key"

    class Generation:
        def request(self, prompt):
            system = json.loads(prompt)[0]["content"]
            if "sentence-level evidence selector" in system: value = '{"evidence global ids":[2]}'
            elif "sufficiency judge" in system: value = '{"sufficient":false,"gap items":[{"category":"attribute","target":"author","slot":"birthplace","description":"Where was the author born?"}]}'
            elif "agent\u0027s name" in system: value = "Proponent Agent 0"
            else: value = "The answer is: York."
            return {"output":value,"prompt_tokens":3,"completion_tokens":2,"total_tokens":5,
                    "finish_reason":"stop","latency_seconds":0},False

    runtime = SimpleNamespace(retrieval=Retrieval(), generation=Generation(),
                              template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw["messages"])))
    row = {"id":"a","dataset":"HotpotQA","question":"Where was the writer born?","golden_answers":["York"]}
    b1,b2 = [run_variant(v,row,runtime,DebateAugmentedRAG) for v in ("Original_DRAG","ECAD_B2")]
    assert b1["status"] == b2["status"] == "completed", b2["error"]
    assert b1["search_events"] == b2["search_events"]
    assert b1["output"]["QueryStage_QueryPool"] == b2["output"]["QueryStage_QueryPool"]
    assert b2["llm_calls"] == b1["llm_calls"] + 2
    trace, = b2["output"]["ECAD_Evidence_Trace"]
    assert trace["evidence"] == [{"evidence_id":"42:S1","doc_id":42,"sentence_id":1,
                                  "title":"The Work","sentence":"Original clue."}]
    assert trace["gaps"][0]["subgoal"] == "Where was the author born?"
    pro = b2["output"]["AnswerStage_Proponent Agent 0_Round0_InputPrompt"]
    opp = b2["output"]["AnswerStage_Opponent Agent 0_Round0_InputPrompt"]
    assert "Original clue." in pro and "Irrelevant." not in pro and "Original clue." not in opp
