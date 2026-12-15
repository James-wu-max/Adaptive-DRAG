from pathlib import Path
import json
d=Path(__file__).resolve().parent
def read(name):return json.loads((d/name).read_bytes())
s=read('stats.json')['batches'];post=read('posthoc.json');rows=read('paired.json')
names=dict(R3='原版 DRAG',DenseSolo='DenseTop3 单人代理',FullSolo='完整检索单人代理',DenseR1='DenseTop3 一轮',DenseR3='DenseTop3 三轮',NoRelation='NoRelation 三轮',R1='固定一轮',R2='固定两轮',Vote='三轮裁判多数票',T='只约束',L='只追踪，自由输出',G='只按前缀早停',TL='约束＋追踪',LG='追踪＋早停',TG='约束＋早停',TLG='三个模块',PG='打散追踪＋约束＋早停',QG='只看题干选项＋早停',TRG='TG 反向列表',TLRG='TLG 反向列表',Legacy='上一版越界后复裁',R2simple='非比较两轮，比较三轮 T',R2ledger='非比较两轮，比较三轮 TL',RandomTail='同末轮子集随机期望',RandomOff='原判越界后随机期望',Budget='同预算普通混合期望',BudgetTL='同预算保留 TL 混合期望',Q='只看题干选项',P='三轮打散摘句',TR='三轮 T 反向',TLR='三轮 TL 反向')
def q(a):return f'{a[0]*100:.2f} / {a[1]*100:.2f}'
def pair(z,i):
    a=z['delta'][i] if i<2 else z['saving']
    l,h=z['ci'][i]
    return f'{100*a:+.2f} [{100*l:+.2f}, {100*h:+.2f}]'
out=['# DRAG 配对回放统计表','','分数均为百分制。输入和输出仅列回答阶段，每题总量另外计入检索阶段的模型生成。T 为目标约束，L 为跨轮追踪，G 为提前停止并在需要时保留末轮。全流程 token 不含向量计算和程序本身的 CPU 时间。']
for b,title in [('full1000','主档案 500＋500'),('ecad936','复核档案 468＋468')]:
    z=s[b];a=z['summaries'];macro=a['macro'];orig=macro['R3']['mean']
    out+=['',f'## {title}','','| 组别 | HotpotQA EM / F1 | 2Wiki EM / F1 | 宏 EM / F1 | 改对 / 改错 | 回答输入 / 输出 | 回答调用 | 全流程平均 | 相对原版节省 |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for k,label in names.items():
        if k not in macro:continue
        v=macro[k];m=v['mean']
        gains=' / '.join(map(str,v['win_loss'])) if v['win_loss'] is not None else '—'
        out.append(f"| {k} {label} | {q(a['HotpotQA'][k]['mean'])} | {q(a['2wiki'][k]['mean'])} | {q(m)} | {gains} | {m[4]:.1f} / {m[5]:.1f} | {m[6]:.3f} | {m[2]:,.1f} | {(1-m[2]/orig[2])*100:+.2f}% |")
    out+=['','### 完整方案减去各对照','','双侧检验，仅主档案预定的 16 项检验做 Holm 校正。节省为 1 减去总量比，正值表示完整方案花费更少。随机和混合对照用得分期望，成本按约定策略计。区间均为按库分层的配对 bootstrap 边际 95% 区间。','','| 对照 | ΔEM [区间] | ΔF1 [区间] | token 节省 % [区间] | 原始 p（EM / F1） | Holm 后 p |','|---|---:|---:|---:|---:|---:|']
    for k,t in z['comparisons'].items():
        def pv(key):return ' / '.join('—' if y is None else f'{y:.4g}' for y in t[key])
        out.append(f"| {k} | {pair(t,0)} | {pair(t,1)} | {pair(t,2)} | {pv('p')} | {pv('holm')} |")
    out+=['','### 事后补充对照','','两轮裁判规范答案相同即停，否则执行第三轮。下表记录每组得分与总量，差值为 TLG 减对照。没有再次选择主模型。','','| 对照 | EM / F1 | 每题总量 | ΔEM | ΔF1 |','|---|---:|---:|---:|---:|']
    for k,lab in [('agree','两轮同答早停'),('agree_T','两轮同答早停＋约束'),('agree_TL','两轮同答早停＋约束及追踪')]:
        m=post[b][k];t=post[b]['comparisons']['TLG-'+k]
        out.append(f'| {lab} | {q(m)} | {m[2]:.1f} | {pair(t,0)} | {pair(t,1)} |')
    out+=['','### 提前停止和末轮选择','','| 结束轮次 | 题数 | 其中比较题 | 答对 | 相对原版改对 / 改错 | 净省 token |','|---|---:|---:|---:|---:|---:|']
    for stage,v in z['stages'].items():
        out.append(f"| 第 {stage} 轮 | {v['n']} | {v['options']} | {v['em_hits']} | {v['win_loss'][0]} / {v['win_loss'][1]} | {v['saved']:,} |")
    tail=z['tail']
    out+=['',f"真正进入末轮的比较题共 {tail['n_tail']} 道，TLG 将列表反排后有 {tail['reversal_flips']} 道改变选择，原顺序与反顺序均答对 {int(tail['stable_hits'])} 道。各组命中数为 "+'，'.join(f"{m} {v:g}" for m,v in tail['tail_hits'].items())+'。']
with (d/'tables.md').open('x',encoding='utf8',newline='\n') as f:f.write('\n'.join(out)+'\n')
changes=[]
for x in rows:
    if x['results']['TLG'][0]!=x['results']['R3'][0] or x['results']['TG'][0]!=x['results']['TLG'][0]:
        changes.append({**{k:x[k] for k in ['batch','key','question','refs','end','stage1','stage2','archive','sha']},
          'decisions':{k:dict(answer=x['pred'][k][0],em=x['results'][k][0],f1=x['results'][k][1]) for k in ('R1','R2','R3','TG','TL','TLG','TLRG')}})
with (d/'cases.json').open('x',encoding='utf8') as f:json.dump(changes,f,ensure_ascii=False,indent=2)
print('Indexed EM changes',len(changes))
