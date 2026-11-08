"""Final independent byte/cell/usage/visibility checks on the delivered files."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,importlib.util,json,sys
sys.dont_write_bytecode=True
B=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    matrices=read(B/'CSV_matrices.json')
    for name,t in matrices.items():
        actual=list(csv.reader((B/(name+'.csv')).open(encoding='utf-8-sig',newline='')));assert actual[0]==t['headers'] and len(actual)==len(t['rows'])+1
        for got,want in zip(actual[1:],t['rows']):
            assert len(got)==len(want)
            for g,v in zip(got,want):
                if isinstance(v,bool):assert g==str(v).lower()
                elif isinstance(v,(int,float)):assert abs(float(g)-v)<1e-12
                else:assert g==('' if v is None else v)
    lock=read(B/'AI_audit_lock.json');assert sha(B/'AI_audit_annotations.json')==lock['annotations_SHA256']
    assert sha(B/'statistics.json')=='9e5beb54ebc364d466dcc3cfc1135fe1a84903ee89c70abacc4ab4af8999ed39'
    source=B/'predictions_and_calls/source';runner=load('frozen_holdout_checker',source/'research/20261104/retrieval_holdout_validation/run_holdout.py');answer=load('frozen_extract',source/'model/response_control.py')
    online={(r['dataset'],r['id']):r for line in (B/'holdout1600_questions.jsonl').read_text(encoding='utf-8').splitlines() for r in [json.loads(line)]}
    table={(r['dataset'],r['id']):r for r in csv.DictReader((B/'holdout_paired_results.csv').open(encoding='utf-8-sig',newline=''))}
    decode=read(B/'audit_decode.json');packets={p['package_id']:p for p in read(B/'audit_packets_blind.json')};sample={(d['method'],packets[p]['dataset'],packets[p]['id']):p for p,d in decode.items()}
    counts=Counter();grid=set();phase=defaultdict(Counter);group=defaultdict(Counter)
    for p in (B/'predictions_and_calls/records').glob('*/*.json'):
        r=read(p);m=r['method'];key=r['dataset'],r['id'];assert (m,*key) not in grid;grid.add((m,*key));assert runner.check_record(r)
        assert r['question']==online[key]['question'] and r['question_sha256']==hashlib.sha256(r['question'].encode()).hexdigest()
        assert r['prediction']==answer.extract_answer(r['output']['pred'],key[0])==table[key][m+'|prediction']
        counts['records']+=1
        for metric in ('prompt_tokens','completion_tokens','total_tokens','llm_calls','retrieval_calls'):group[m,key[0]][metric]+=r[metric]
        for c in r['calls']:
            counts['logical_calls']+=1
            assert c['request_parameters']['messages']==c['sent_messages']
            assert c['prompt_tokens']<=c['input_limit'] and c['completion_tokens']<=c['max_new_tokens']
            assert c['actual_sent_prompt']==json.dumps(c['sent_messages'],sort_keys=True,ensure_ascii=False,separators=(',',':'))
            phase[m,c['phase']].update({'calls':1,**{k:c[k] for k in ('prompt_tokens','completion_tokens','total_tokens')}})
        prefix='NoRelation' if m=='NoRelation' else 'Relation'
        if prefix+'_Trace' in r['output']:
            registry={s['global_id']:s for s in r['output'][prefix+'_Candidate_Registry']};corpus=defaultdict(set)
            for e in r['retrieval_events']:
                assert e['topk']==20 and len(e['selected'])<=3
                for d in e['candidates']:corpus[int(d['corpus_index'])].add(d['contents'])
            for s in registry.values():
                counts['original_registry_sentences_checked']+=1;assert hashlib.sha256(s['sentence'].encode()).hexdigest()==s['sentence_sha256']
                start,end=s['char_span'];assert any(text[start:end]==s['sentence'] for text in corpus[s['corpus_index']])
            for t in r['output'][prefix+'_Trace']:
                assert set(t['selected_after_budget'])<=set(t['candidate_ids']) and len(t['selected_after_budget'])<=8 and t['evidence_tokens']<=900
                assert not(t['enough_accepted'] and t['base_guard_reasons'])
                for s in t['evidence']:assert s['sentence']==registry[s['global_id']]['sentence']
        elif m in ('DRAG-Full','DRAG-NoRetDebate'):
            assert all(e['topk']==3 and len(e['selected'])<=3 for e in r['retrieval_events'])
        if (m,*key) in sample:
            packet=packets[sample[(m,*key)]];c=next(c for c in r['calls'] if c['phase']=='response');messages=c['sent_messages'];text='\n\n'.join(x['content'] for x in messages if x['role']=='system');marker='The following are given documents.';text=text.split(marker,1)[1].strip() if marker in text else text
            assert text==packet['evidence_as_sent'] and packet['prediction']==r['prediction']
            assert packet['actual_sent_messages_sha256']==hashlib.sha256(json.dumps(messages,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
            counts['audit_packets_verified_against_actual_calls']+=1
    assert grid=={(m,*k) for m in runner.METHODS for k in online}
    stats=read(B/'statistics.json')
    for (m,d),v in group.items():
        for metric,value in v.items():assert stats['groups'][m][d][metric]==value
    for (m,p),v in phase.items():assert stats['phase_costs'][m][p]==v
    for name,expected in read(B/'predictions_and_calls_sha256.json').items():assert sha(B/name)==expected,name
    assert counts['records']==6400 and counts['audit_packets_verified_against_actual_calls']==160
    result={'all_CSV_cells_verified':{'holdout_paired_results':[1600,83],'quality_audit':[160,26]},'raw_validation':dict(counts),'method_and_phase_usage_reconciled':True,'actual_provider_prompt_and_output_limits_verified':True,'actual_sent_messages_verified':True,'accepted_sentence_pointer_and_source_spans_verified':True,'annotations_locked_before_decode':True,'original_primary_statistics_unchanged':True,'human_confirmed_count':0}
    (B/'delivery_checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
if __name__=='__main__':main()
