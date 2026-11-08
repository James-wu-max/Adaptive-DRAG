from pathlib import Path
import json,re,statistics,collections,unicodedata
base=Path('research/20261028/attribution_audit');features=json.loads((base/'all400_features.json').read_text());run=Path('experiments/retrieval_stage_D_schema_fixed_100x4_20261027');extra={};same_initial=0;same_selected=0;opposed=[];D_one_C_more=[]
def norm(s):return ' '.join(re.sub(r'[^\w\s]','',unicodedata.normalize('NFKC',s).casefold()).split())
for name,v in [('C900','Gap_DRAG_C900'),('D','Gap_DRAG_D900')]:
 counts=collections.Counter()
 for row in features:
  d,i=row['dataset'],row['id'];r=json.loads((run/'records'/v/(d+'_'+i+'.json')).read_text());ev=r['output']['S2G_Evidence_Context'];keys=[(norm(x['title']),norm(x['sentence'])) for x in ev];dups=len(keys)-len(set(keys));counts['questions']+=1;counts['sentences']+=len(keys);counts['duplicate_slots']+=dups;counts['questions_with_duplicate_slots']+=dups>0;counts['eight_sentence_questions']+=len(keys)==8;counts['eight_sentence_and_duplicate']+=(len(keys)==8 and dups>0)
  is_reg=row['methods']['Original']['em']==1 and row['methods']['D']['em']==0
  if is_reg:counts['regression_questions_with_duplicates']+=dups>0
  if name=='D':
   c=json.loads((run/'records'/'Gap_DRAG_C900'/(d+'_'+i+'.json')).read_text());dc=r['output']['S2G_Trace'][0];cc=c['output']['S2G_Trace'][0]
   same_initial+=r['search_events'][0]['selected_indices']==c['search_events'][0]['selected_indices']
   key=lambda t:{(int(e['corpus_index']),int(e['sentence_id'])) for e in t['selected_evidence']}
   identical=key(dc)==key(cc);same_selected+=identical
   if identical and dc['decision']['sufficient'] and not cc['decision']['sufficient']:opposed.append({'dataset':d,'id':i,'Original_em':row['methods']['Original']['em'],'C900_em':row['methods']['C900']['em'],'D_em':row['methods']['D']['em']})
   if r['retriever_calls']==1 and c['retriever_calls']>1:D_one_C_more.append({'dataset':d,'id':i,'C900_em':row['methods']['C900']['em'],'D_em':row['methods']['D']['em']})
 extra[name+'_sentence_duplicates']=dict(counts)
extra['C_D_same_initial_selected_top3']=same_initial;extra['C_D_same_first_retained_sentence_set']=same_selected;extra['same_evidence_opposed_sufficiency']=opposed
extra['D_one_retrieval_C_more']={'n':len(D_one_C_more),'C_correct_D_wrong':sum(x['C900_em']==1 and x['D_em']==0 for x in D_one_C_more),'D_correct_C_wrong':sum(x['D_em']==1 and x['C900_em']==0 for x in D_one_C_more)}
extra['round_diagnostics']={name:{str(k):{'em':statistics.mean(x['methods'][name]['rounds'][k]['em'] for x in features),'f1':statistics.mean(x['methods'][name]['rounds'][k]['f1'] for x in features)} for k in range(3)} for name in ('Original','A','B','C900','D')}
extra['type_breakdown']={}
for row in features:
 typ=row['methods']['D']['type'];key=row['dataset']+'/'+typ;g=extra['type_breakdown'].setdefault(key,{'n':0,'Original_correct':0,'C900_correct':0,'D_correct':0,'D_sufficient':0});g['n']+=1
 for name in ('Original','C900','D'):g[name+'_correct']+=row['methods'][name]['em']
 g['D_sufficient']+=row['methods']['D']['sufficient'] is True
(base/'quantitative_extra.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(extra,ensure_ascii=False))
for d,i in [('StrategyQA','train_1413'),('StrategyQA','train_1200')]:
 r=json.loads((run/'records'/'Gap_DRAG_D900'/(d+'_'+i+'.json')).read_text());o=r['output'];print('REASONING',d,i)
 for agent in ('Proponent Agent 0','Opponent Agent 0','Moderator'):
  print(agent,o[f'AnswerStage_{agent}_Round2_Output'])
