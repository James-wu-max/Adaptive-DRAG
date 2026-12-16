"""Independent reconstruction of the three adapters and deterministic reporting."""
import json,math,random,re,sys
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
D=Path(__file__).resolve().parent
def read(n):return json.loads((D/n).read_bytes())
def write(n,t):
    with (D/n).open('x',encoding='utf8',newline='\n') as fh:fh.write(t+'\n')
def fmt(v):return f'{100*v[0]:.2f} / {100*v[1]:.2f}'
def ci(t,i):
    v=t['delta'][i] if i<2 else t['saving']
    l,h=t['ci'][i]
    return f'{v*100:+.2f} [{l*100:+.2f}, {h*100:+.2f}]'
def ps(t):return ' / '.join('—' if x is None else f'{x:.4g}' for x in t)
def differences(x,m,k):return sum(y['methods'][m]['scores'][0]>y['methods'][k]['scores'][0] for y in x)
def q(x):return ' '.join(x.split()).replace('|','／')
s=read('statistics.json');rows=read('paired.json')
assert len(rows)==len(set(x['key'] for x in rows))==1000
raw=Path(sys.argv[1]) if len(sys.argv)>1 else D.parents[2]/'experiments/drag_competitive_20261216'
logs={(x['key'],x['method']):x for x in map(json.loads,(raw/'original.jsonl').read_bytes().splitlines())}
assert len(logs)==3000
names={'R3':'原版 DRAG','AgreeT':'同答早停＋约束','TG':'旧 TG','Hcal':'预设主方法','Hsym':'双序平均消融','FreeMAD':'Free-MAD-N 适配','DRIFT':'DRIFTPolicy 适配','LASE':'LASE 适配','InitialVote':'Free-MAD 初始票','FinalVote':'Free-MAD 末轮票','Solo':'LASE 主答者独答','R1':'固定一轮','R2':'固定两轮','Vote':'三轮裁判多数票','T':'仅约束','G':'旧早停','H':'新停止＋单序'}
out=['# 多智能体回答阶段竞争实验明细','','HotpotQA、2Wiki 各 500 题。所有方案共享原检索阶段。每题成本为逻辑输入和输出 token，含复用的历史调用。Free-MAD-N、DRIFTPolicy、LASE 是接入 DRAG 上下文的适配方法。','',
    '| 方法 | HotpotQA EM / F1 | 2Wiki EM / F1 | 宏 EM / F1 | 全流程 token | 回答 token | 回答输入 / 输出 | 回答调用 |',
    '|---|---:|---:|---:|---:|---:|---:|---:|']
for m,name in names.items():
    v=s['macro']['means'][m]
    out.append(f"| {name} | "+' | '.join(fmt(s[b]['means'][m]) for b in ['HotpotQA','2wiki','macro'])+f" | {v[2]:,.1f} | {v[3]:,.1f} | {v[4]:,.1f} / {v[5]:,.1f} | {v[6]:.3f} |")
for label in ['macro','HotpotQA','2wiki']:
    t=s[label];group=[x for x in rows if label=='macro' or x['ds']==label]
    out+=['',f'## {label}，Hcal 减各对照','','正值代表 Hcal 分数更高或模型 token 更少。主分析为 Hcal 对三项新增方法的宏 EM、F1，合计六项做 Holm 校正。95% 分层配对区间未校正。其他行及分库结果为探索。','','| 对照 | ΔEM | ΔF1 | 节省 % | Hcal 改对 / 改错 | 原始 p | Holm p |','|---|---:|---:|---:|---:|---:|---:|']
    for m in ['FreeMAD','DRIFT','LASE','R3','AgreeT','TG','Hsym','Solo','FinalVote','InitialVote']:
        z=t['tests'][m];gain,loss=z['win_loss']
        assert gain==differences(group,'Hcal',m) and loss==differences(group,m,'Hcal')
        out.append(f"| {names[m]} | {ci(z,0)} | {ci(z,1)} | {ci(z,2)} | {gain} / {loss} | {ps(z['p'])} | {ps(z['holm'])} |")
out+=['','## 方法内部诊断','','| 比较 | ΔEM | ΔF1 | 节省 % | 改对 / 改错 |','|---|---:|---:|---:|---:|']
for k,z in s['macro']['within'].items():
    out.append(f"| {k} | {ci(z,0)} | {ci(z,1)} | {ci(z,2)} | {z['win_loss'][0]} / {z['win_loss'][1]} |")
report={};changed=[]
for m in ['FreeMAD','DRIFT','LASE']:
    issue=Counter();details=defaultdict(list)
    for x in rows:
        k=x['key'];ev=logs[k,m];v=x['methods'][m];events=ev['events']
        assert v['answer']==ev['answer'] and ev['context_sha']==x['context_sha']
        assert v['total']==sum(v['io'])+x['ctrl']
        n=len(events)+len(ev['archive_calls'])
        assert v['calls']==n
        issue['new_outputs_at_cap']+=sum(z['finish_reason']=='length' for z in events)
        issue['new_calls']+=len(events)
        cap=any(z['finish_reason']=='length' for z in events)
        blank=not v['answer'].strip()
        issue['questions_at_cap']+=cap;issue['empty']+=blank
        if m=='LASE':
            assert all(z['unusable'] or z['uncertain']==(z['p_min']<.8 or z['h_max']>.50) for z in ev['signals'])
            assert n==1+ev['level']*2
            issue['uncertain_final']+=ev['signals'][-1]['uncertain']
            issue['missing_first']+=ev['signals'][0]['unusable']
            issue['missing_final']+=ev['signals'][-1]['unusable']
            details['level_'+str(ev['level'])].append(x)
        if m=='DRIFT':
            assert n==(11 if ev['trigger'] else 10)
            if not ev['trigger']:assert v['answer']==x['methods']['R3']['answer']
            issue['changed_rounds']+=x['methods']['R1']['answer']!=x['methods']['R2']['answer']
            details['trigger' if ev['trigger'] else 'unchanged'].append(x)
            issue['verdict_'+ev['verdict']]+=1
        if m=='FreeMAD':
            assert n==8
            details['tied' if ev['ties']>1 else 'not_tied'].append(x)
            issue['no_explicit_answer_line']+=sum(not re.search(r'(?i)(?:the\s+)?answer\s+is\s*:',z['output']) for z in events)
            issue['at_least_one_valid_first']=issue['at_least_one_valid_first']+int(any(ev['ballots'][0]))
        if not cap and not blank:details['not_capped_nonempty'].append(x)
        if not blank:details['nonempty'].append(x)
        if x['methods']['Hcal']['scores'][0]!=v['scores'][0]:
            changed.append(dict(key=k,ds=x['ds'],question=x['question'],refs=x['refs'],comparison=m,
              Hcal=x['methods']['Hcal'],competitor=v,answer_trace=[z['key'] for z in events],
              context_sha=x['context_sha'],at_cap=cap,blank=blank))
    report[m]=dict(counts=issue,subsets={})
    for lab,sub in details.items():
        group={z:[mean(x['methods'][z]['scores'][i] for x in sub) for i in [0,1]] for z in ['R3',m,'Hcal','Solo']}
        report[m]['subsets'][lab]=dict(n=len(sub),means=group)
    print(m,dict(issue))
out+=['','不删除空答或达到长度上限的题。下表截断数为新增生成中至少一次触及上限的问题数，DRIFTPolicy 复用的旧轨迹不计入此列。非空子集是事后诊断，有选择偏差。','','| 适配方法 | 空答题 | 有截断的题 | 新增调用达上限 / 总数 | 非空同题 Hcal EM / F1 | 非空同题对照 EM / F1 |','|---|---:|---:|---:|---:|---:|']
for m,y in report.items():
    n=y['counts'];g=y['subsets']['nonempty']['means']
    out.append(f"| {names[m]} | {n['empty']} | {n['questions_at_cap']} | {n['new_outputs_at_cap']} / {n['new_calls']} | {fmt(g['Hcal'])} | {fmt(g[m])} |")
write('tables.md','\n'.join(out))
write('diagnostics.json',json.dumps(report,ensure_ascii=False,indent=2))
write('changes.json',json.dumps(changed,ensure_ascii=False,indent=1))
