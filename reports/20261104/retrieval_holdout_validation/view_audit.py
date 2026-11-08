from pathlib import Path
import json,sys
B=Path(__file__).resolve().parent
packets=json.loads((B/'audit_packets_blind.json').read_text(encoding='utf-8'))
ds=('StrategyQA','HotpotQA','TriviaQA','2wiki')
keys=sorted({(x['dataset'],x['id']) for x in packets},key=lambda k:(ds.index(k[0]),k[1]))
start=int(sys.argv[1]);count=int(sys.argv[2])
for idx,key in enumerate(keys[start:start+count],start):
    block=[x for x in packets if (x['dataset'],x['id'])==key];lines=[];lookup={};views=[]
    for x in block:
        ids=[]
        for line in x['evidence_as_sent'].splitlines():
            if not line.strip():continue
            if line not in lookup:lookup[line]=len(lines)+1;lines.append(line)
            ids.append(lookup[line])
        views.append((x['package_id'],x['prediction'],x['first_answer_input_truncated'],ids))
    print('\nCASE',idx,*key,'QUESTION:',block[0]['question'])
    print('REFERENCE:',json.dumps(block[0]['golden_answers'],ensure_ascii=False))
    for package,pred,truncated,ids in views:print(package,'PRED:',pred,'TRUNCATED:',truncated,'LINES:',ids)
    for i,line in enumerate(lines,1):print('L'+str(i)+':',line)
