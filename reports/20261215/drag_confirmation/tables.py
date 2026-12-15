"""Human-readable tables for the predeclared confirmation comparisons."""
from pathlib import Path
import json
d=Path(__file__).resolve().parent
def read(name):return json.loads((d/name).read_bytes())
stats=read('statistics.json')
s=stats['results']
names={'R3':'原版 DRAG','TG':'目标约束＋早停','AgreeT':'前两轮同答即停＋约束','G':'仅早停','T':'仅末轮目标约束','Budget':'同预算轮次混合＋约束（期望）','R1':'固定一轮','R2':'固定两轮','Vote':'三轮裁判投票','Agree':'前两轮同答即停','Type2':'非比较两轮、比较三轮约束','TLG':'另加跨轮追踪','PG':'追踪摘句打散','RevG':'TG 反向选项','RandomTail':'末轮比较题均匀二选一（期望）','gen':'Naive Gen','rag':'Naive RAG','MAD':'MAD','Iter-RetGen':'Iter-RetGen','IRCoT':'IRCoT','TL':'固定三轮＋追踪和约束','P':'固定三轮＋摘句打散','Rev':'三轮约束反序'}
def pair(a):return f'{a[0]*100:.2f} / {a[1]*100:.2f}'
def ci(v,j):
    diff=v['delta'][j] if j<2 else v['saving']
    lo,hi=v['ci'][j]
    return f'{diff*100:+.2f} [{lo*100:+.2f}, {hi*100:+.2f}]'
def pval(z):return ' / '.join(f'{v:.4g}' if v is not None else '—' for v in z)
out=['# DRAG 新题确认结果','','HotpotQA 与 2Wiki 各 500 题，百分制。两库等权。每题平均 token 含检索阶段的模型生成和实际选用的回答前缀。非 DRAG 方法的全部生成统一列入回答生成栏，检索列为向量检索次数。','','| 方案 | HotpotQA EM / F1 | 2Wiki EM / F1 | 宏 EM / F1 | 全流程 token | 回答输入 / 输出 | 回答调用 | 检索次数 | 相对 R3 节省 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for k,label in names.items():
    a=s['macro']['means'][k]
    out.append(f"| {k} {label} | "+' | '.join(pair(s[ds]['means'][k]) for ds in ['HotpotQA','2wiki','macro'])+f" | {a[2]:,.1f} | {a[4]:,.1f} / {a[5]:,.1f} | {a[6]:.3f} | {a[8]:.3f} | {(1-a[2]/s['macro']['means']['R3'][2])*100:+.2f}% |")
for ds,title in [('macro','两库等权'),('HotpotQA','HotpotQA'),('2wiki','2Wiki')]:
    t=s[ds]
    out+=['',f'## {title}，TG 减各项对照','','分层配对 bootstrap 10,000 次，95% 边际区间，未校正。节省为一减总量比。主表前五项 EM / F1 合成一个 Holm 10 家族，分库和其他对照只用于诊断。横线表示不适用。','','| 对照 | ΔEM [区间] | ΔF1 [区间] | 节省 % [区间] | EM 改对 / 改错 | 原始 p（EM / F1） | Holm p（EM / F1） |','|---|---:|---:|---:|---:|---:|---:|']
    for k in names:
        if k=='TG':continue
        v=t['tests'][k];gl=' / '.join(map(str,v['win_loss'])) if v['win_loss'] is not None else '—'
        out.append(f"| {k} | {ci(v,0)} | {ci(v,1)} | {ci(v,2)} | {gl} | {pval(v['p'])} | {pval(v['holm'])} |")
    out+=['','| 结束轮次 | 题数 | 相对原版改对 | 改错 | 净省 token |','|---|---:|---:|---:|---:|']
    for j,v in t['stages'].items():out.append(f"| 第 {j} 轮 | {v['n']} | {v['wins']} | {v['losses']} | {v['saved']:,} |")
    out+=['',f"识别出 {t['targets']} 道显式比较题，{t['tail']} 道进入第三轮。其中倒置新增的 A/B 列表后有 {t['flips']} 道改变实体选择。原题内的前后次序不变。进入末轮的这部分题命中数为 "+'，'.join(f'{m} {z:g}' for m,z in t['tail_hits'].items())+'。']
out+=['','## 事先指定的判断','','联合改善标准为相对 R3 宏 EM/F1 均正且 Holm 后 p 均小于 0.05，两库均不下降，全流程 token 节省区间下限大于 5%。超越简单组合的标准为相对 AgreeT 的两项宏质量均正且 Holm 后 p 均小于 0.05。','',f"联合改善{'通过' if stats['joint'] else '未通过'}。超越简单组合{'通过' if stats['beats_simple'] else '未通过'}。",'','同预算对照按数据集匹配总 token，随机轮次分配独立于正确性。权重根据实测成本确定，区间内保持不变。']
for name,(lo,hi,w) in stats['weights'].items():out.append(f'- {name} 采用 {lo} 的概率为 {1-w:.4f}，采用 {hi} 的概率为 {w:.4f}。')
with (d/'tables.md').open('x',encoding='utf8',newline='\n') as f:f.write('\n'.join(out)+'\n')
