"""Assemble tables from the immutable scoring outputs."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
def read(n):return json.loads((D/n).read_bytes())
def out(n,lines):
    with (D/n).open('w',encoding='utf8',newline='\n') as f:f.write('\n'.join(lines)+'\n')
names={'gen':'Naive Gen','rag':'Naive RAG','R1':'DRAG 一轮','R2':'DRAG 两轮','Vote':'三轮裁判投票','Agree':'连续两轮同答就停','R3':'原版 DRAG','G':'仅早停','TG':'约束＋早停 TG','TLG':'含追踪 TLG','TG_flip':'TG 列表反排','TLG_flip':'TLG 列表反排'}
def q(v):return ' / '.join(f'{100*x:.2f}' for x in v)
def fq(t):return q(t['mean'])
def token(z):return f"{z['total']/z['n']:,.1f}" if z['total']!=None else '未记录'
def ci(z,j):
    if j>=len(z['delta']):return '—'
    return f"{100*z['delta'][j]:+.2f} [{100*z['ci'][j][0]:+.2f}, {100*z['ci'][j][1]:+.2f}]"
def money(z):
    if z['saving'] is None:return '—'
    lo,hi=z['saving_ci'];return f"{100*z['saving']:+.2f}% [{100*lo:+.2f}, {100*hi:+.2f}]"
def corrected(tests):
    ans={};prev=0
    for i,(k,p) in enumerate(sorted(tests.items(),key=lambda x:x[1])):
        prev=max(prev,min(1,p*(len(tests)-i)));ans[k]=prev
    return ans
s=read('transfer_statistics.json');p=read('panel_statistics.json')
s['PopQA']=p['PopQA']
ds=['HotpotQA','2wiki','NQ','TriviaQA','StrategyQA','PopQA','MuSiQue']
adj=corrected({k:s[k]['paired']['TG-R3']['p_EM'] for k in ds})
lines=['# 本地同题结果与原论文报告值','','主候选 TG 使用目标约束和早停，TLG 在此基础上加入跨轮追踪。所有结果保留固定分母。百分制 EM / F1，StrategyQA 仅 EM。每题成本含检索阶段模型调用。','',
       '| 数据集 | 道数 | Naive Gen | Naive RAG | 原版 DRAG | TG | TLG | 原版→TG 每题 token |',
       '|---|---:|---:|---:|---:|---:|---:|---:|']
for k in ds:
    t=s[k];a=t['arms']
    lines.append(f"| {k} | {t['n']} | "+' | '.join(fq(a[m]) for m in ['gen','rag','R3','TG','TLG'])+' | '+' → '.join(token(dict(a[m],n=t['n'])) for m in ['R3','TG'])+' |')
lines+=['','## TG 减本地原版 DRAG','','按库配对 bootstrap 10,000 次，95% 边际区间未校正。双侧精确 McNemar 的 p 值另按七个数据集事后做一次 Holm 校正，供探索性核对。节省由 token 总量比计算。','',
        '| 数据集 | ΔEM [95% CI] | ΔF1 [95% CI] | 改对 / 改错 | 节省 [95% CI] | EM p / Holm |',
        '|---|---:|---:|---:|---:|---:|']
for k in ds:
    r=s[k]['paired']['TG-R3']
    lines.append(f"| {k} | {ci(r,0)} | {ci(r,1)} | {r['win_loss'][0]} / {r['win_loss'][1]} | {money(r)} | {r['p_EM']:.4g} / {adj[k]:.4g} |")
lines+=['','## 七个可运行的论文基线与本地方法同题筛查','','首批多跳档案内按 SHA256 固定选出每集 32 题，共 64 题。两套基础基线提取相同题号，其他五条基线在这些题上运行。样本量不足以认定全面领先。合并 EM/F1 为两库等权。','',
        '| 方法 | HotpotQA 32 | 2Wiki 32 | 合并 64 | 每题 token | 平均模型调用 | 平均检索 | TG 相对该组 ΔEM | TG 相对该组 ΔF1 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
full={x['key']:x['pred']['R3'][5] for x in json.loads((D.parent/'drag_joint_validation/paired.json').read_bytes()) if x['batch']=='full1000'}
ctrl=sum(full[x['key']] for x in read('panel_inputs.json') if x['ds']!='PopQA')/64
for m in ['gen','MAD','rag','IRCoT','Iter-RetGen','FLARE','SuRe','R3','TG','TLG']:
    t=p['balanced64'];a=t['arms'][m]
    z=t['paired'].get('TG-'+m)
    lines.append('| '+names.get(m,m)+' | '+' | '.join(fq(p[k]['arms'][m]) for k in ['HotpotQA','2wiki','balanced64'])+f" | {token(dict(a,n=64))} | {a['calls']+(ctrl if m in ('R3','TG','TLG') else 0):.2f} | {a['search']:.2f} | "+(f"{ci(z,0)} | {ci(z,1)} |" if z else '— | — |'))
lines+=['','## 原论文 Table 1 文献值','','[Hu 等，ACL 2025，Table 1](https://arxiv.org/html/2505.18581v1#S4.T1)。不同题单的数值只能作为外部参照。Self-RAG 未在本机重跑。','','| 论文方法 | NQ | TriviaQA | PopQA | 2Wiki | HotpotQA | StrategyQA EM |','|---|---:|---:|---:|---:|---:|---:|']
for name,vals in read('paper_table.json')['scores'].items():
    lines.append('| '+name+' | '+' | '.join(' / '.join(f'{x:.2f}' for x in vals[i:i+2]) for i in range(0,11,2))+' |')
for k in ds:
    t=s[k]
    lines+=['',f"## {k} 逐项检查",'',f"参与比较 {t['n']} 题，选项解析命中 {t['targets']} 题。按第 1 / 2 / 3 轮结束的题数分别为 "+' / '.join(str(t['stops'].get(str(i),0)) for i in [1,2,3])+'。','',
            '| 方案 | 分数 | 平均总 token | 平均回答调用 | TG 相对该组 ΔEM | TG 相对该组 ΔF1 |','|---|---:|---:|---:|---:|---:|']
    for m in names:
        if m not in t['arms']:continue
        a=t['arms'][m];z=t['paired'].get('TG-'+m)
        lines.append(f"| {names[m]} | {fq(a)} | {token(dict(a,n=t['n']))} | {a['calls']:.2f} | "+(f"{ci(z,0)} | {ci(z,1)} |" if z else '— | — |'))
out('tables.md',lines)
