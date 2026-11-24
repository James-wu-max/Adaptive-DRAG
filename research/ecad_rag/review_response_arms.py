"""Measure debater agreement independently of the moderator and separate source IDs from entailment."""
from collections import Counter
from pathlib import Path
import hashlib
import json
from finish_stage2 import HERE,record
from model.response_control import normalize_for_agreement,parse_json_object,extract_answer
from scripts.run_cached_response_ablation import answer_scores

def main():
    result={}
    for arm in ("B4","A3","A4","A5"):
        report=json.loads((HERE/(arm.lower()+"_dev32.json")).read_text())["result"]
        counts=Counter();samples=[]
        for row in report["rows"]:
            path=Path("experiments")/report["run"]/"records"/("ECAD_"+arm)/("HotpotQA_"+row["id"]+".json")
            assert hashlib.sha256(path.read_bytes()).hexdigest()==row["record_sha256"]
            r=json.loads(path.read_text());out=r["output"];turn=out["ECAD_Response_Rounds"][-1]
            predicted=[parse_json_object(v).get("answer") for v in turn["actors_raw"]]
            vals=[extract_answer(a,"HotpotQA") if isinstance(a,str) and a.strip() else "" for a in predicted]
            normalized=[normalize_for_agreement(a,"HotpotQA") if a else "" for a in vals]
            comparable=all(n and n.casefold() not in {"unknown","insufficient evidence"} for n in normalized)
            agree=comparable and normalized[0]==normalized[1]
            scores=[answer_scores(v,r["golden_answers"],"hotpotqa")["em"] if v else None for v in vals]
            both_miss=agree and scores==[0.,0.]
            counts["questions"]+=1;counts["comparable_pair"]+=int(comparable);counts["debaters_agree"]+=int(agree)
            counts["agreed_both_miss_em"]+=int(both_miss);counts["moderator_repairs_agreed_miss"]+=int(both_miss and r["em"]==1)
            counts["moderator_loses_agreed_hit"]+=int(agree and scores==[1.,1.] and r["em"]==0)
            active={q.strip() for q in out["ECAD_Response_Context"]}
            available={e["evidence_id"] for t in out["ECAD_Evidence_Trace"] if t["query"].strip() in active for e in t["evidence"]}
            claims=parse_json_object(turn["judge_raw"]).get("claims")
            c=Counter()
            if isinstance(claims,list):
                for claim in claims:
                    if not isinstance(claim,dict) or not isinstance(claim.get("text"),str):continue
                    refs=claim.get("refs")
                    cat=("empty_or_malformed_refs" if not isinstance(refs,list) or not refs else
                         "all_refs_exist" if all(isinstance(ref,str) and ref in available for ref in refs) else "contains_invalid_ref")
                    c[cat]+=1
            counts.update(c)
            samples.append({"id":r["id"],"debaters":vals,"comparable":comparable,"agree":agree,"actor_em":scores,
                  "judge_answer":r["prediction"],"judge_em":r["em"],"raw_judge_claim_pointers":dict(c),"sha256":row["record_sha256"]})
        result[arm]={"run":report["run"],"counts":dict(counts),"cases":samples}
    record("response_agreement32",{"scope":"32 matched HotpotQA dev records per arm. Compare final debater answer fields even when an unrelated field is malformed; exclude unknown/missing answers from agreement. Both miss means official EM=0 for both, not necessarily that both propositions are false. A valid pointer establishes existence only, not semantic entailment.","methods":result})
    print({k:v["counts"] for k,v in result.items()})

if __name__=="__main__":main()
