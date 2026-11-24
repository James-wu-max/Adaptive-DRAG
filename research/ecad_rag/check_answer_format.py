"""Post-hoc QA error analysis using question/prediction only for the optional normalization."""
import json
import re
from pathlib import Path
from finish_stage2 import HERE,record
from scripts.run_cached_response_ablation import answer_scores


def surface(question, prediction):
    q = question.strip().casefold()
    text = prediction.strip()
    if re.search(r"\b(?:what|which) year\b",q):
        years = set(re.findall(r"(?<!\d)(?:1\d{3}|20\d{2})(?!\d)",text))
        if len(years)==1:return "unique_four_digit_year",next(iter(years))
    if re.match(r"^(?:are|is|was|were|do|does|did|has|have|had|can|could|would|will)\b",q):
        start = re.match(r"^(yes|no)\b",text,re.I)
        polarities = set(re.findall(r"\b(?:yes|no)\b",text.casefold()))
        if start and len(polarities)==1:return "explicit_initial_polarity",start.group(1).lower()
    return "unchanged",prediction


def main():
    labels={r["id"]:r for r in map(json.loads,(HERE/"hotpot_dev32.jsonl").open())}
    out={}
    for arm in ("b1","b2","b3","b4"):
        d=json.loads((HERE/(arm+"_dev32.json")).read_text())["result"]
        samples=[]
        for row in d["rows"]:
            target=labels[row["id"]];rule,text=surface(target["question"],row["prediction"])
            old=answer_scores(row["prediction"],target["golden_answers"],"hotpotqa")
            assert old["em"]==row["em"] and abs(old["f1"]-row["f1"])<1e-10
            new=answer_scores(text,target["golden_answers"],"hotpotqa")
            samples.append({"id":row["id"],"rule":rule,"original":row["prediction"],"normalized":text,
                            "em_delta":new["em"]-old["em"],"f1_delta":new["f1"]-old["f1"]})
        out[arm]={"n":len(samples),"em_delta":sum(r["em_delta"] for r in samples)/len(samples),
                  "f1_delta":sum(r["f1_delta"] for r in samples)/len(samples),
                  "gains":sum(r["em_delta"]>0 for r in samples),"losses":sum(r["em_delta"]<0 for r in samples),
                  "surface_changes":[r for r in samples if r["original"]!=r["normalized"]]}
    record("answer_surface32",{"scope":"Exploratory formatting sensitivity prompted by the B4 four-question pilot; rules frozen before the full B4 file was scored. Primary QA scores are unchanged. Extract only a single distinct four-digit year for year questions or one explicit initial polarity for polar questions; no gold used to normalize.","methods":out})

if __name__=="__main__":main()
