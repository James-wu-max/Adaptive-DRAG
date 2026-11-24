"""Paired effects on the 468 reserved questions per dataset; no pre-screened prefix in the figure."""
import hashlib
import json
from pathlib import Path
import sys

P=Path(__file__).resolve().parent
OUT=P/"figures"

def export():
    points=[];baselines={};sources={}
    for ds in ("HotpotQA","2wiki","NQ","MuSiQue"):
        p=P/(ds+"_500_result.json");x=json.loads(p.read_text());part=x["new468"]
        assert all(m["n"]==468 for m in part["methods"].values())
        a=part["methods"]["B1"]["averages"];baselines[ds]={k:a[k] for k in ("em","f1","total_tokens")}
        sources[ds]=hashlib.sha256(p.read_bytes()).hexdigest()
        for arm,stat in part["paired_to_B1"].items():
            ci=stat["ci95_unadjusted_stratified_bootstrap"]
            def scaled(value,interval,zero=0):
                return [100*(value-zero),*[100*(z-zero) for z in interval]]
            points.append({"dataset":ds,"arm":arm,"em":scaled(stat["delta_macro_em"],ci["em_delta"]),
                           "f1":scaled(stat["delta_macro_f1"],ci["f1_delta"]),
                           "tokens":scaled(stat["total_token_ratio"],ci["token_ratio"],1)})
    OUT.mkdir(exist_ok=True)
    (OUT/"expansion468_data.json").write_text(json.dumps({"points":points,"baselines":baselines,"source_sha256":sources},indent=2)+"\n")

def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d=json.loads((OUT/"expansion468_data.json").read_text());rows=d["points"]
    if not rows:raise ValueError("No candidate comparisons")
    fig,axs=plt.subplots(1,3,figsize=(10.4,3.0+.22*len(rows)),sharey=True)
    for ax,k,title,unit in zip(axs,("em","f1","tokens"),("Exact match","Token F1","Logical token cost"),("Difference (pp)","Difference (pp)","Change (%)")):
        ax.axvline(0,color="#777",linestyle="--",linewidth=.8)
        for y,row in enumerate(rows):
            val,lo,hi=row[k];color="#176178" if k!="tokens" else "#ae6128"
            ax.hlines(y,lo,hi,color=color,linewidth=2)
            ax.plot(val,y,"o",color=color,markersize=5)
            ax.plot([lo,hi],[y,y],"|",color=color,markersize=6)
        ax.margins(x=.12);ax.grid(axis="x",alpha=.14);ax.set_axisbelow(True)
        ax.set_xlabel(unit);ax.set_title(title,loc="left",fontsize=11);ax.tick_params(axis="y",length=0)
        for side in ("top","right","left"):ax.spines[side].set_visible(False)
    axs[0].set_yticks(range(len(rows)),[r["dataset"]+"   "+r["arm"]+" vs B1" for r in rows]);axs[0].set_ylim(len(rows)-.5,-.5)
    fig.suptitle("Selected methods versus the DRAG paper baseline",x=.04,ha="left",fontsize=15,fontweight="bold")
    fig.text(.04,.045,"468 reserved questions per dataset. Bars: unadjusted paired 95% bootstrap intervals. Baseline-only datasets have no contrast.",fontsize=8)
    fig.subplots_adjust(left=.21,right=.98,top=.77,bottom=.25,wspace=.26)
    fig.savefig(OUT/"expansion468.png",dpi=175);fig.savefig(OUT/"expansion468.pdf");plt.close(fig)

if __name__=="__main__":
    if sys.argv[1:]==["export"]:export()
    elif sys.argv[1:]==["render"]:render()
    else:raise SystemExit("Usage: plot_expansion500.py export|render")
