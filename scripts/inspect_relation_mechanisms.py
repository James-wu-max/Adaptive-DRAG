"""Post-completion structural mechanism audit, including NoGate shadow checks."""
from pathlib import Path
from collections import Counter
import argparse,hashlib,json

def inspect(directory):
 directory=Path(directory);contract=json.loads((directory/'comparison_contract.json').read_text());summary=json.loads((directory/'summary.json').read_text());assert summary['completed']==summary['target']
 records={};totals={};candidates=[]
 for p in (directory/'records').glob('*/*.json'):
  r=json.loads(p.read_text());records[(r['method'],r['dataset'],r['id'])]=r
 for method in ('Relation-D','Relation-D-NoGate'):
  counts=Counter()
  for (m,d,i),r in records.items():
   if m!=method:continue
   traces=r['output'].get('Relation_Trace',[]);counts['questions']+=1;counts['plan_uncertain_questions']+=r['output'].get('Relation_Plan_Uncertain',False)
   for t in traces:
    counts['controls']+=1;counts['gate_trigger_controls']+=t.get('gate_veto',False);counts['deterministic_regroup_controls']+=t.get('deterministic_regroup_success',False)
    valid=t.get('frozen_plan') is not None and not t.get('plan_uncertain')
    counts['accepted_enough_but_structural_gate_open_controls']+=bool(t.get('enough_accepted') and valid and not t['gate_result']['pass'])
    counts['accepted_enough_under_plan_uncertain_fallback']+=bool(t.get('enough_accepted') and not valid)
    counts['full_gate_final_block_controls']+=bool(t.get('gate_active') and t.get('enough_reported') and not t.get('enough_accepted') and not t.get('base_guard_reasons'))
    for path in t.get('gate_result',{}).get('paths',[]):
     for rid,reasons in path.get('reasons',{}).items():
      for why in reasons:counts['reason|'+why.split(':')[0]]+=1
    if t.get('gate_veto'):
     candidates.append({'method':m,'dataset':d,'id':i,'question':r['question'],'event':t,'final_evidence':r['output'].get('Relation_Evidence',[]),'stop':r['output'].get('Relation_Stop_Reason'),'prediction':r['prediction'],'record_path':str(directory/'records'/m/(d+'_'+i+'.json'))})
   if traces:
    last=traces[-1];valid=last.get('frozen_plan') is not None and not last.get('plan_uncertain');counts['final_sufficient']+=r['output'].get('Relation_Final_Sufficient',False);counts['final_sufficient_but_structural_path_open']+=bool(r['output'].get('Relation_Final_Sufficient') and valid and not last['gate_result']['pass'])
  totals[method]=dict(counts)
 questions={(d,i) for m,d,i in records if m=='Relation-D'};same_first=0;paired=[]
 for d,i in sorted(questions):
  a,b=records.get(('Relation-D',d,i)),records.get(('Relation-D-NoGate',d,i))
  if a and b and a['calls'] and b['calls']:
   aa=next(e for e in a['calls'] if e['phase']=='relation_controller');bb=next(e for e in b['calls'] if e['phase']=='relation_controller');same_first+=aa['key']==bb['key'];paired.append({'dataset':d,'id':i,'first_request_identical':aa['key']==bb['key']})
 selected=[];seen=set()
 for x in sorted(candidates,key=lambda r:hashlib.sha256(('pilotmechanism20261030|'+r['dataset']+'|'+r['id']).encode()).hexdigest()):
  key=(x['dataset'],x['id'])
  if key not in seen:selected.append(x);seen.add(key)
  if len(selected)==10:break
 result={'counts':totals,'identical_first_controller_requests':same_first,'paired_questions':len(paired),'scope':'Structural gate consistency is not semantic proof. Root evaluatorv1 active-gate-only field must not be interpreted as NoGate shadow failures; this supplement computes both methods explicitly. Example selection uses question hash, not answer correctness.'}
 out=directory/'analysis';out.mkdir(exist_ok=True);(out/'mechanism_structure.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');(out/'pilot_mechanism_examples.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run-dir',type=Path,required=True);a=p.parse_args();print(json.dumps(inspect(a.run_dir),ensure_ascii=False))
