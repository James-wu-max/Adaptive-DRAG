from pathlib import Path
import json
d=Path(__file__).resolve().parent
def read(n):return json.loads((d/n).read_bytes())
s=read('statistics.json')['groups'];audit=read('audit.json')
ds=['HotpotQA','2wiki','macro','TriviaQA','PopQA','NQ','StrategyQA','MuSiQue']
def q(a):return ' / '.join(f'{x*100:.2f}' for x in a[:2] if x is not None)
def f(t):return '未记录' if t is None else f'{t:,.1f}'
def delta(t,i):
    if i>=len(t['delta']):return '—'
    lo,hi=t['ci'][i]
    return f"{100*t['delta'][i]:+.2f} [{lo*100:+.2f}, {hi*100:+.2f}]"
def save(t):
    if t['saving'] is None:return '—'
    a,b=t['ci'][2]
    return f"{t['saving']*100:+.2f} [{a*100:+.2f}, {b*100:+.2f}]"
def pv(t):return ' / '.join('—' if x is None else f'{x:.4g}' for x in t)
names={'R3':'原版 DRAG','TG':'旧目标约束＋早停','AgreeT':'前两轮同答即停＋约束','Hcal':'新停止＋双序＋分歧校准','H':'新停止＋单序','Hflip':'新停止＋反序','Hsym':'新停止＋双序平均','Hrand':'同触发随机期望','Hdoc':'新停止＋只看文档双序','Hblind':'新停止＋只看题目双序','Latecal':'同停止但延至第三轮校准','TGcal':'旧 TG 停止＋第三轮校准','AgreeTcal':'简易停止＋第三轮校准','G':'旧早停','T':'固定三轮约束','R1':'固定一轮','R2':'固定两轮','Agree':'同答即停','Vote':'裁判多数票','Budget':'同预算固定轮次混合','gen':'Naive Gen','rag':'Naive RAG'}
out=['# 配对实验结果明细','','主分析仅含新 HotpotQA 和 2Wiki 各 500 题，macro 为两库等权。另两库新题和三库档案独立列出。表内为百分制 EM / F1，StrategyQA 只列 EM。模型 token 含检索辩论，不计嵌入检索计算。','','| 数据集 | 题数 | 原版 | 旧 TG | 简单 AgreeT | 新 Hcal | 原版 → Hcal 每题 token | 平均回答调用 |','|---|---:|---:|---:|---:|---:|---:|---:|']
for k in ds:
    v=s[k];a=v['means']
    out.append(f"| {k} | {v['n']} | "+' | '.join(q(a[m]) for m in ['R3','TG','AgreeT','Hcal'])+f" | {f(a['R3'][2])} → {f(a['Hcal'][2])} | {a['Hcal'][6]:.3f} |")
out+=['','## 主样本的质量与成本','','| 方案 | HotpotQA | 2Wiki | 等权 | 全流程 token | 回答 token | 回答调用 | 检索次数 |','|---|---:|---:|---:|---:|---:|---:|---:|']
for m,name in names.items():
    if m not in s['macro']['means']:continue
    a=s['macro']['means'][m]
    out.append(f'| {m} {name} | '+' | '.join(q(s[k]['means'][m]) for k in ds[:3])+f' | {f(a[2])} | {f(a[3])} | {a[6]:.3f} | {a[8]:.3f} |')
out+=['','## 早停、比较与顺序','','Hcal 在首轮一致、第二轮稳定、第二轮比较复核或第三轮开放作答四处结束。翻转指同一题把额外列表反排后单序选择的实体发生变化。表中命中数仅在第二轮进入复核的比较题上统计。','','| 数据集 | 首轮 | 二轮稳定 | 二轮复核 | 三轮 | 选项翻转 | 单序 / 反序 / 双序 / 校准 / 随机期望命中 |','|---|---:|---:|---:|---:|---:|---:|']
for k in ds:
    v=s[k];n=v['stages']
    out.append(f"| {k} | "+' | '.join(str(n[x]) for x in ('1','2','0','3'))+f" | {v['flip']} | "+' / '.join(f"{v['tail'][m][0]:g}" for m in ('H','Hflip','Hsym','Hcal','Hrand'))+' |')
out+=['','## 新方法相对各对照的配对差','','正值表示新方法分数更高或节省更多。主分析前六项对照的 EM、F1 共做 Holm 12 校正，其他为描述性比较。按数据集分层、10,000 次配对 bootstrap，边际 95% 区间未校正。']
for k in ['macro','HotpotQA','2wiki','TriviaQA','PopQA','NQ','StrategyQA','MuSiQue']:
    out+=['',f'### {k}','','| 对照 | ΔEM | ΔF1 | 节省 % | EM 改对 / 改错 | 原始 p | Holm 后 p |','|---|---:|---:|---:|---:|---:|---:|']
    for m,t in s[k]['tests'].items():
        if k!='macro' and m not in ('R3','AgreeT','TG','G','H','Hsym','rag','gen'):continue
        wins=' / '.join(map(str,t['win_loss'])) if t['win_loss'] is not None and m!='Hrand' else '—'
        out.append(f"| {m} | {delta(t,0)} | {delta(t,1)} | {save(t)} | {wins} | {pv(t['p'])} | {pv(t['holm'])} |")
with (d/'tables.md').open('x',encoding='utf8',newline='\n') as h:h.write('\n'.join(out)+'\n')
