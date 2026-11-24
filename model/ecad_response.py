"""Evidence-aware response debate for B4 and its fixed-round and access controls."""
import json
from .response_control import parse_json_object, normalize_for_agreement


SCHEMA = ('Return only JSON {"answer":"short answer","claims":[{"text":"one key factual claim",'
          '"refs":["exact sentence ID"]}],"open":[],"change":"brief change since last round"}. '
          'List unresolved disputes or missing facts in open. Use empty refs for unsupported claims. '
          'Never invent a citation. Keep at most three short claims.')


def structured(raw):
    x = parse_json_object(raw)
    claims, opened, answer = x.get("claims"), x.get("open"), x.get("answer")
    if not (isinstance(answer,str) and answer.strip() and isinstance(claims,list) and claims
            and isinstance(opened,list) and all(isinstance(v,str) for v in opened)
            and isinstance(x.get("change"),str)):
        return None
    if any(not isinstance(c,dict) or not isinstance(c.get("text"),str) or not c["text"].strip()
           or not isinstance(c.get("refs"),list) or not all(isinstance(v,str) for v in c["refs"]) for c in claims):
        return None
    return x


def response_state(actors, verdict, ledger, evidence, dataset, state_enabled=True):
    allowed = [set(c["for"]) & evidence.keys() for c in ledger["claims"].values() if c["status"]=="SUPPORTED"]
    def norm(text):
        return " ".join(text.casefold().split())
    claims = verdict["claims"] if verdict else []
    supported = []
    for c in claims:
        refs = set(c["refs"])
        supported.append(bool(refs) and refs <= evidence.keys() and (not state_enabled or any(refs <= group for group in allowed)))
    open_issues = set()
    for opinion in [*actors,verdict]:
        if opinion:
            open_issues.update(norm(v) for v in opinion["open"] if v.strip())
    answers = [normalize_for_agreement(a["answer"],dataset) if a else "" for a in [*actors,verdict]]
    signature = [answers[-1], sorted([norm(c["text"]),sorted(set(c["refs"]))] for c in claims), sorted(open_issues)]
    valid = bool(verdict and all(actors))
    agreed = valid and len(set(answers))==1 and answers[0].casefold() not in {"","unknown","insufficient evidence"}
    grounded = valid and agreed and not open_issues and ledger["valid"] and ledger["sufficient"] and all(supported)
    return {"signature":signature,"valid":valid,"agreed":agreed,"open":sorted(open_issues),
            "claim_count":len(claims),"linked_claims":sum(supported),"grounded":bool(grounded)}


def adaptive_response(p, item, variant):
    ledger = item.output["ECAD_Final_Ledger"]
    pool = item.output["ECAD_Response_Context"]
    active = {q.strip() for q in pool}
    evidence = {e["evidence_id"]:e["title"]+": "+e["sentence"]
                for t in item.output["ECAD_Evidence_Trace"] if t["query"].strip() in active for e in t["evidence"]}
    rows = []
    previous = None
    answer = "Unknown"
    reason = "max_rounds_unresolved"
    for turn in range(p.max_answer_debate_rounds):
        peers = []
        raw_actors = []
        def ask(role, system, payload):
            p.phase = "response_"+role
            prompt, raw = p._generate_messages([{"role":"system","content":system+" "+SCHEMA},
                {"role":"user","content":json.dumps(payload,ensure_ascii=False)}])
            item.update_output(f"AnswerStage_{role}_Round{turn}_InputPrompt",prompt)
            item.update_output(f"AnswerStage_{role}_Round{turn}_Output",raw)
            return raw
        # Both debaters read the other side's preceding turn only.
        for i,role in enumerate(("Proponent","Challenger")):
            payload = {"question":item.question}
            if i==0 or variant=="ECAD_A4":
                payload["evidence"] = evidence
            if rows:
                payload.update(previous_self=rows[-1]["actors_raw"][i],previous_peer=rows[-1]["actors_raw"][1-i])
            raw = ask(role, "Propose an answer from the supplied evidence." if i==0 else
                      "Independently challenge the proposed facts using the information available to you.",payload)
            raw_actors.append(raw); peers.append(structured(raw))
        payload = {"question":item.question,"debaters":raw_actors,"evidence":evidence}
        if variant!="ECAD_A5":
            payload["ledger"] = ledger
        raw_judge = ask("Moderator","Adjudicate the factual claims. Cite evidence IDs that directly support your answer.",payload)
        verdict = structured(raw_judge)
        state = response_state(peers,verdict,ledger,evidence,p.config["dataset_name"],state_enabled=variant!="ECAD_A1")
        prior = rows[-1]["state"] if rows else None
        stable = bool(prior and state["valid"] and prior["valid"] and state["signature"]==prior["signature"])
        # A stable unsupported answer can halt as unresolved, never as an evidence-backed pass.
        passed = stable and state["grounded"] and item.output["ECAD_Retrieval_Stop"]["status"]=="SUFFICIENT"
        refs = {v for c in (verdict or {}).get("claims",[]) for v in c["refs"] if v in evidence}
        old_refs = set(previous or ())
        fixed = variant=="ECAD_A3"
        if verdict:
            answer = verdict["answer"].strip()
        else:
            partial = parse_json_object(raw_judge).get("answer")
            if isinstance(partial,str) and partial.strip():
                answer = partial.strip()
        log = {"actors_raw":raw_actors,"judge_raw":raw_judge,"state":state,"stable":stable,
               "new_citations":sorted(refs-old_refs),"changed_claims":bool(prior and state["signature"][:2]!=prior["signature"][:2])}
        rows.append(log);previous=refs
        if not fixed and passed:
            reason="stable_supported";break
        if not fixed and stable and not refs-old_refs:
            reason="stalled_unresolved";break
        if turn+1==p.max_answer_debate_rounds and passed:
            reason="fixed_supported" if fixed else "stable_supported"
    item.update_output("ECAD_Response_Rounds",rows)
    item.update_output("ECAD_Response_Stop",reason)
    item.update_output("pred",answer)
