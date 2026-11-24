import json
from types import SimpleNamespace
from model.ecad_retrieval import validate_action
from model.drag import DebateAugmentedRAG
from scripts.run_matched_end_to_end import run_variant


def test_action_requires_open_target_and_preserves_unique_sources():
    pool = {"Q1":{"query":"Alice novel","evidence":[{"evidence_id":"1:S0","sentence":"Alice wrote it.","title":"Alice"}]},
            "Q2":{"query":"Alice author","evidence":[]}}
    ledger = {"valid":True,"open_gaps":["G1"],"claims":{"C1":{"status":"SUPPORTED","for":["1:S0"],"against":[]}}}
    action = {"op":"REWRITE","old":"Q1","query":"Alice birthplace","why":"resolve where she was born","target":"G1"}
    def check(change):
        return validate_action(dict(action,**change),pool,{"alice novel"},ledger,{"G1":{"slot":"birthplace"}},"Where was Alice born?")
    assert check({})=="would_remove_unique_citation"
    assert check({"old":"Q2"}) is None
    assert check({"op":"DELETE","old":"Q2"}) is None
    assert check({"op":"ADD","query":"Alice novel"})=="duplicate_query"
    assert check({"op":"ADD","target":"G99"})=="unresolved_target_required"
    assert check({"op":"ADD","query":"unrelated turtles"})=="unanchored_query"


def test_double_stop_rejects_early_keep_exposes_a_gap_then_requires_support_and_convergence(monkeypatch):
    class Search:
        def search(self, query):
            i = 2 if query=="Alice birthplace" else 1
            body = "Alice was born in York." if i==2 else "Alice wrote a book."
            return [{"corpus_index":i,"title":"Alice","contents":"Alice\n"+body}],False,"k"
    class Generator:
        broken = False
        sole_winner = True
        def request(self, prompt):
            messages=json.loads(prompt); system=messages[0]["content"]
            if "sentence-level evidence selector" in system: value='{"evidence global ids":[1]}'
            elif "sufficiency judge" in system:
                has_york="York." in messages[-1]["content"]
                value=json.dumps({"sufficient":has_york,"gap items":[] if has_york else [
                    {"category":"attribute","target":"Alice","slot":"birthplace","description":"locate birthplace"}]})
            elif system.startswith("Assess the required claims"):
                done="2:S0" in json.loads(messages[1]["content"])["evidence"] and not self.broken
                value=json.dumps({"complete":done,"claims":[{"id":"C1","claim":"Alice's birthplace is identified",
                    "for":["2:S0"] if done else [],"against":[],"fills":["G1"] if done else [],
                    "ambiguous":False,"why":"location of birth"}]})
            elif system.startswith("As challenger"):
                value=json.dumps({"op":"ADD","query":"Alice birthplace","why":"look for the missing place","target":"G1"})
            elif system.startswith("Choose one action"):
                value='{"winner":"P"}' if self.sole_winner else '{"winner":"P and C"}'
            else: value="The answer is: York."
            return {"output":value,"prompt_tokens":2,"completion_tokens":1,"total_tokens":3,
                    "finish_reason":"stop","latency_seconds":0},False
    g=Generator()
    rt=SimpleNamespace(retrieval=Search(),generation=g,template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw["messages"])))
    row={"id":"one","dataset":"HotpotQA","question":"Where was Alice born?","golden_answers":["York"]}
    def run():
        out=run_variant("ECAD_B3",row,rt,DebateAugmentedRAG)
        assert out["status"]=="completed", out["error"]
        return out["output"]
    out=run(); rounds=out["ECAD_Ledger_Rounds"]
    assert rounds[0]["insufficiency_override"] and len(rounds)==2
    assert out["ECAD_Retrieval_Stop"]=={"status":"SUFFICIENT","reason":"converged_and_supported"}
    assert "York." not in out["AnswerStage_Opponent Agent 0_Round0_InputPrompt"]
    assert "AnswerStage_Moderator_Round2_Output" in out
    g.broken=True
    out=run(); assert out["ECAD_Retrieval_Stop"]["status"]=="UNRESOLVED" and len(out["ECAD_Ledger_Rounds"])==3
    g.sole_winner=False
    out=run(); assert all(r["error"]=="invalid_verdict" for r in out["ECAD_Ledger_Rounds"])
    assert out["ECAD_Retrieval_Stop"]["status"]=="UNRESOLVED"
    # With one retrieval debate round the last new passages still receive a final ledger review.
    import scripts.run_matched_end_to_end as runner
    make_pipeline=runner.make_pipeline
    def one_round(*args):
        pipeline=make_pipeline(*args)
        pipeline.max_query_debate_rounds=1
        return pipeline
    monkeypatch.setattr(runner,"make_pipeline",one_round)
    g.sole_winner=True; g.broken=False
    out=run()
    assert out["ECAD_Final_Ledger"]["claims"]["C1"]["for"]==["2:S0"]
    assert out["ECAD_Retrieval_Stop"]=={"status":"UNRESOLVED","reason":"maximum_rounds"}


def test_retrieval_ablations_change_only_the_targeted_path():
    from scripts.run_matched_end_to_end import Item
    from model.ecad_retrieval import LedgerDebateDRAG
    doc={"corpus_index":7,"title":"A","contents":"A\nFirst. Second."}
    gap={"category":"attribute","target":"Alice","slot":"city","description":"birthplace"}
    for arm in ("ECAD_A1","ECAD_A2","ECAD_A6","ECAD_A7"):
        p=LedgerDebateDRAG.__new__(LedgerDebateDRAG);p.ecad_variant=arm;p.max_query_debate_rounds=2
        p._search=lambda q:[doc]
        messages=[]
        def generate(ms):
            system=ms[0]["content"];payload=ms[1]["content"]; messages.append((system,payload))
            if system.startswith("You are a sentence-level"): out={"evidence global ids":[1]}
            elif "sufficiency judge" in system: out={"sufficient":False,"gap items":[gap]}
            elif system.startswith("Assess the required"):out={"complete":False,"claims":[{"id":"C1","claim":"location","why":"missing","fills":[],"for":[],"against":[],"ambiguous":False}]}
            elif system.startswith("As challenger"): out={"op":"ADD","query":"Alice birthplace","target":"G1","why":"new location"}
            elif system.startswith(("Choose one","Judge the arguments")): out={"winner":"P"}
            else: out={"keep":"Q1"}
            return str(ms),json.dumps(out)
        p._generate_messages=generate
        item=Item({"id":"q","question":"Where was Alice born?"});p.debate_query_pool(item)
        if arm=="ECAD_A1":
            assert not any(a.startswith("Assess the required") for a,_ in messages) and not item.output["ECAD_Final_Ledger"]["claims"]
        if arm=="ECAD_A2":
            challenger=next(json.loads(b) for a,b in messages if a.startswith("As challenger"))
            assert "state" not in challenger and "gaps" not in challenger
            challenges=[(a,json.loads(b)) for a,b in messages if a.startswith("As challenger")]
            assert all('{"op":"ADD|REWRITE|DELETE|KEEP"' in a for a,_ in challenges)
            assert challenges[-1][1]["previous_decision_issue"] and "insufficient" not in challenges[-1][1]["previous_decision_issue"]
            assert any('{"winner":"P"}' in a for a,_ in messages if a.startswith("Choose one"))
        if arm=="ECAD_A6":
            assert not any(a.startswith("You are a sentence-level") for a,_ in messages)
            assert item.output["ECAD_Evidence_Trace"][0]["evidence"][0]["sentence"]=="First. Second."
        if arm=="ECAD_A7":
            assert item.output["ECAD_Retrieval_Stop"]=={"status":"UNRESOLVED","reason":"query_converged_without_gate"}
            assert len(item.output["ECAD_Ledger_Rounds"])==1
