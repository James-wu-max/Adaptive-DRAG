"""Select main methods using development results only. No expansion results are read."""
import argparse
import hashlib
import json
from pathlib import Path
from finish_stage2 import HERE,record

METHODS={"B1":"Original_DRAG","B2":"ECAD_B2","B3":"ECAD_B3","B4":"ECAD_B4"}

def select(values):
    reference=values["B1"]
    selected=["B1"];why={"B1":"mandatory paper baseline"}
    def dominates(a,b):
        return a["em"]>=b["em"] and a["f1"]>=b["f1"] and (a["em"]>b["em"] or a["f1"]>b["f1"])
    for arm,v in values.items():
        if arm=="B1":continue
        peers=[k for k,w in values.items() if w["em"]==v["em"] and w["f1"]==v["f1"]]
        best=min(peers,key=lambda k:(values[k]["total_tokens"],k))
        efficient=(v["em"]==reference["em"] and v["f1"]==reference["f1"] and v["total_tokens"]<reference["total_tokens"])
        frontier=not any(dominates(w,v) for w in values.values())
        improved=(v["em"]>reference["em"] or v["f1"]>reference["f1"])
        if best==arm and (efficient or (frontier and improved)):
            selected.append(arm);why[arm]="matched B1 QA with fewer tokens" if efficient else "quality frontier, improves at least one QA metric over B1"
        else:
            why[arm]="identical QA, cheaper or simpler tied method available" if best!=arm else "no qualifying QA improvement or equal-quality token saving"
            better=[k for k,w in values.items() if dominates(w,v)]
            if better:why[arm]+="; quality dominated by "+", ".join(better)
    return selected,why

def gate(ds):
    inputs={}
    if ds=="HotpotQA":
        paths=[HERE/f"{a.lower()}_dev32.json" for a in METHODS]
        reports={a:json.loads(p.read_text())["result"] for a,p in zip(METHODS,paths,strict=True)}
    else:
        paths=[HERE/f"{ds}_comparison32.json"]
        all_methods=json.loads(paths[0].read_text())["methods"]
        reports={a:all_methods[m] for a,m in METHODS.items()}
    ids=[x["id"] for x in reports["B1"]["rows"]]
    assert len(ids)==len(set(ids))==32
    values={}
    for a,r in reports.items():
        assert r["n"]==32 and [x["id"] for x in r["rows"]]==ids
        values[a]={k:r["averages"][k] for k in ("em","f1","total_tokens","llm_calls")}
    eligible={"B1":True}
    for a in ("B2","B3","B4"):
        keys=["parsed_selectors","parsed_judges","selected_unique_sentences"]
        if a in ("B3","B4"):keys+=["valid_ledgers","valid_verdicts"]
        if a=="B4":keys+=["parsed_response_rounds"]
        eligible[a]=all(any(row.get(k,0)>0 for row in reports[a]["rows"]) for k in keys)
    selected,why=select({a:v for a,v in values.items() if eligible[a]})
    for a,ok in eligible.items():
        if not ok:why[a]="development mechanism did not produce any valid results for a required component"
    inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    record(ds+"_gate500",{"dataset":ds,"n":32,"population":"main methods B1-B4; ablations remain development experiments",
           "rule":"Keep B1. A quality candidate must improve EM or F1 over B1 and be non-dominated on the pair of QA metrics. For identical QA prefer lower logical tokens, with simpler stage as a tie breaker. Also permit B1-equivalent QA with fewer tokens. Selection on point estimates is screening, not proof of superiority or non-inferiority.",
           "timing":"Rule fixed after HotpotQA development results and before examining any expansion results or other datasets' 32-question outcomes.",
           "development_inputs":inputs,"mechanism_checks":eligible,"scores":values,"selected":selected,"reason":why})
    print(ds,selected,flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("dataset",choices=["HotpotQA","2wiki","NQ","MuSiQue"]);gate(ap.parse_args().dataset)
