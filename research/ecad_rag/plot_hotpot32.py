"""Plot the audited 32-question quality and logical cost, with source record hashes."""
import hashlib
import json
from pathlib import Path
import sys

P=Path(__file__).parent
ORDER=("B1","B2","B3","B4","A1","A2","A3","A4","A5","A6","A7")

def export():
    out=P/"figures";out.mkdir(exist_ok=True)
    data=[];sources={}
    for arm in ORDER:
        p=P/(arm.lower()+"_dev32.json")
        x=json.loads(p.read_text())["result"]; assert x["n"]==32
        a=x["averages"]; data.append((arm,100*a["em"],100*a["f1"],a["total_tokens"]/1000))
        sources[arm]={"run":x["run"],"result_sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
    (out/"hotpot_dev32_data.json").write_text(json.dumps({"points":data,"sources":sources},indent=2)+"\n")

def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out=P/"figures"
    data=json.loads((out/"hotpot_dev32_data.json").read_text())["points"]
    fig,(ax,ct)=plt.subplots(1,2,figsize=(8.7,5.2),sharey=True,gridspec_kw={"width_ratios":[1.24,1]})
    for y,(arm,em,f1,tok) in enumerate(data):
        ax.plot([em,f1],[y,y],color="#9aa5aa",lw=1.2,zorder=1)
        ax.scatter(em,y,color="#186071",marker="o",s=38,label="Exact match" if y==0 else None,zorder=2)
        ax.scatter(f1,y,color="#bf6b27",marker="D",s=29,label="Token F1" if y==0 else None,zorder=2)
        ct.barh(y,tok,height=.47,color="#307585" if arm.startswith("B") else "#a4bbc0")
        ct.text(tok+.12,y,f"{tok:.1f}k",va="center",fontsize=8)
    ax.set_yticks(range(len(data)),[r[0] for r in data]);ax.invert_yaxis()
    ax.set_xlim(0,max(max(r[1],r[2]) for r in data)+6);ct.set_xlim(0,max(r[3] for r in data)*1.17)
    ax.set_xlabel("Score (%)");ct.set_xlabel("Mean logical tokens per question (thousands)")
    ax.set_title("Answer quality",loc="left",fontsize=11);ct.set_title("Full-pipeline cost",loc="left",fontsize=11)
    ax.legend(loc="upper center",bbox_to_anchor=(.48,-.15),ncol=2,frameon=False,fontsize=8)
    for a in (ax,ct):
        a.grid(axis="x",alpha=.18);a.set_axisbelow(True);a.axhline(3.5,color="#b9c5c8",lw=.8)
        for side in ("top","right","left"):a.spines[side].set_visible(False)
        a.tick_params(axis="y",length=0)
    fig.suptitle("HotpotQA development | 32 matched questions",x=.08,ha="left",fontsize=14,fontweight="bold")
    fig.subplots_adjust(left=.085,right=.97,bottom=.18,top=.86,wspace=.22)
    fig.savefig(out/"hotpot_dev32.png",dpi=175);fig.savefig(out/"hotpot_dev32.pdf");plt.close(fig)

if __name__=="__main__":
    if sys.argv[1:]==["export"]:export()
    elif sys.argv[1:]==["render"]:render()
    else:raise SystemExit("Usage: plot_hotpot32.py export|render")
