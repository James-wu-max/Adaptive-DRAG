"""Frozen offline scoring/statistics and fixed audit packets; no model requests."""
from pathlib import Path
from collections import Counter,defaultdict
from zoneinfo import ZoneInfo
import ast,datetime,hashlib,json,sys,zipfile
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
BASE=ROOT/'research/20261104/retrieval_holdout_validation';OUT=ROOT/'experiments/retrieval_holdout_validation_20261104';RUN=OUT/'predictions_and_calls'
DS=('StrategyQA','HotpotQA','TriviaQA','2wiki');METHODS=('Relation-D-NoGate','NoRelation','DRAG-NoRetDebate','DRAG-Full')
PAIRS=(('NoRelation','Relation-D-NoGate'),('DRAG-NoRetDebate','Relation-D-NoGate'),('DRAG-NoRetDebate','NoRelation'),('DRAG-Full','Relation-D-NoGate'),('DRAG-Full','NoRelation'))
from scripts.analyze_relation_validation import paired_test,holm
from scripts.run_cached_response_ablation import answer_scores
from model.response_control import extract_answer
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def dump(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')
def paired_two_sided(a,b):
    forward=paired_test(a,b,seed=20261030,iterations=10000);reverse=paired_test(b,a,seed=20261030,iterations=10000)
    forward['p_two_sided_unadjusted']={k:min(1,2*min(forward['p_one_sided_unadjusted'][k],reverse['p_one_sided_unadjusted'][k])) for k in ('em','f1','tokens')}
    for k in ('p_one_sided_unadjusted','p_holm_family3','point_target_em_f1_up_token_ratio_at_most_point80','all_three_direction_tests_holm_below_point05'):forward.pop(k,None)
    forward['scope']='Two-sided paired tests; authoritative Holm family15 across all five comparisons. Stratified paired bootstrap95% intervals unadjusted. No equivalence/noninferiority test.'
    return forward
def main():
    assert (OUT/'queue_exit_code').read_text().strip()=='0'
    summary=read(RUN/'summary.json');assert summary['completed']==summary['target']==6400 and summary['errors']==0
    freeze=read(BASE/'launch_freeze.json')
    for group in ('source_sha256','data_and_contract_sha256'):
        for name,expected in freeze[group].items():assert sha(ROOT/name)==expected,name
    manifest=read(BASE/'data/sample_manifest.json');assert sha(BASE/'data/offline_labels/holdout1600_labels.jsonl')==manifest['offline_labels_sha256']
    # Labels are first parsed only now, after the formal process has exited successfully.
    labels={(r['dataset'],r['id']):r for line in (BASE/'data/offline_labels/holdout1600_labels.jsonl').read_text().splitlines() for r in [json.loads(line)]}
    questions=[json.loads(line) for line in (BASE/'data/holdout1600_questions.jsonl').read_text().splitlines()]
    raw={};scored={m:{} for m in METHODS};phase={m:defaultdict(Counter) for m in METHODS};groups={};all_rows=[]
    for path in RUN.glob('records/*/*.json'):
        r=read(path);key=r['dataset'],r['id'];m=r['method'];assert (m,*key) not in raw;raw[(m,*key)]=(r,path)
        assert r['status']=='completed' and not r['unknown_usage_calls']
        assert r['prediction']==extract_answer(r['output']['pred'],key[0])
        score=answer_scores(r['prediction'] or 'Unknown',labels[key]['golden_answers'],'strategyqa' if key[0]=='StrategyQA' else 'hotpotqa')
        s={k:r[k] for k in ('method','dataset','id','prediction','prompt_tokens','completion_tokens','total_tokens','llm_calls','retrieval_calls','status')};s.update(score);scored[m][key]=s;all_rows.append(s)
        for c in r['calls']:
            assert c['total_tokens']==c['prompt_tokens']+c['completion_tokens']
            phase[m][c['phase']].update({'calls':1,'prompt_tokens':c['prompt_tokens'],'completion_tokens':c['completion_tokens'],'total_tokens':c['total_tokens']})
        assert r['total_tokens']==sum(c['total_tokens'] for c in r['calls'])
    expected={(m,q['dataset'],q['id']) for q in questions for m in METHODS};assert set(raw)==expected
    ordered_keys=[(q['dataset'],q['id']) for d in DS for q in questions if q['dataset']==d]
    for m in METHODS:
        scored[m]={k:scored[m][k] for k in ordered_keys}
        groups[m]={}
        for d in DS:
            block=[s for k,s in scored[m].items() if k[0]==d];assert len(block)==400
            groups[m][d]={'n':400,**{k:sum(s[k] for s in block)/400 for k in ('em','f1')},**{k:sum(s[k] for s in block) for k in ('prompt_tokens','completion_tokens','total_tokens','llm_calls','retrieval_calls')}}
    results={};pvalues={}
    for reference,candidate in PAIRS:
        name=candidate+'__minus__'+reference;r=paired_two_sided(scored[reference],scored[candidate]);results[name]=r
        pvalues.update({name+'|'+k:v for k,v in r['p_two_sided_unadjusted'].items()})
    assert len(pvalues)==15;adjusted=holm(pvalues)
    for name,r in results.items():r['p_holm_family15']={k:adjusted[name+'|'+k] for k in ('em','f1','tokens')}
    helper=ROOT/'research/20261103/dev400_ablations/resume2/complete_resume.py';fn=next(n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='physical_ledger');ns={'Counter':Counter,'defaultdict':defaultdict,'datetime':datetime,'ZoneInfo':ZoneInfo};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(helper),'exec'),ns)
    ledger=ns['physical_ledger']([r for r,p in raw.values()])
    report=ROOT/'reports'/datetime.datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y%m%d')/'retrieval_holdout_validation';report.mkdir(parents=True,exist_ok=True)
    headers=['dataset','id','question','question_sha256'];table=[]
    for m in METHODS:headers += [m+'|'+k for k in ('prediction','em','f1','prompt_tokens','completion_tokens','total_tokens','llm_calls','retrieval_calls','control_calls','control_input','control_output','answer_calls','answer_input','answer_output','log_path','log_sha256')]
    for reference,candidate in PAIRS:headers += [candidate+'__minus__'+reference+'|'+k for k in ('em_delta','f1_delta','token_delta')]
    for q in questions:
        key=q['dataset'],q['id'];row=[*key,q['question'],hashlib.sha256(q['question'].encode()).hexdigest()]
        for m in METHODS:
            r,path=raw[(m,*key)];s=scored[m][key];control=[c for c in r['calls'] if c['phase']!='response'];answers=[c for c in r['calls'] if c['phase']=='response']
            assert len(answers)==9
            row += [s[k] for k in ('prediction','em','f1','prompt_tokens','completion_tokens','total_tokens','llm_calls','retrieval_calls')]+[len(control),sum(c['prompt_tokens'] for c in control),sum(c['completion_tokens'] for c in control),9,sum(c['prompt_tokens'] for c in answers),sum(c['completion_tokens'] for c in answers),str(path),sha(path)]
        for a,b in PAIRS:row += [scored[b][key]['em']-scored[a][key]['em'],scored[b][key]['f1']-scored[a][key]['f1'],scored[b][key]['total_tokens']-scored[a][key]['total_tokens']]
        assert len(row)==len(headers);table.append(row)
    dump(report/'holdout_paired_matrix.json',{'holdout_paired_results':{'headers':headers,'rows':table}})
    dump(report/'scored_records.json',all_rows)
    dump(report/'statistics.json',{'scope':'Independent project HOLDOUT1600; primary two-sided Holm15, not old families','groups':groups,'paired':results,'p_holm_family15':adjusted,'phase_costs':phase,'new_physical_ledger':ledger,'runtime_summary':summary,'failures':0,'n_per_method':1600,'source_freeze_sha256':sha(BASE/'launch_freeze.json'),'sample_manifest_sha256':sha(BASE/'data/sample_manifest.json'),'human_confirmed_count':0})
    # Fixed audit selection, then blind method labels; no outcomes used for selection.
    audit_ids=read(BASE/'data/audit_ids.json')['ids'];packets=[];decode={}
    for q in audit_ids:
        key=q['dataset'],q['id']
        for m in METHODS:
            r,path=raw[(m,*key)];call=next(c for c in r['calls'] if c['phase']=='response');messages=call['sent_messages'];content='\n\n'.join(x['content'] for x in messages if x['role']=='system');marker='The following are given documents.';evidence=content.split(marker,1)[1].strip() if marker in content else content
            package='pkg_'+hashlib.sha256(('20261106|'+m+'|'+str(key)).encode()).hexdigest()[:14]
            packets.append({'package_id':package,'dataset':key[0],'id':key[1],'question':r['question'],'prediction':r['prediction'],'golden_answers':labels[key]['golden_answers'],'evidence_as_sent':evidence,'actual_sent_messages_sha256':hashlib.sha256(json.dumps(messages,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),'first_answer_input_truncated':call['content_truncated']})
            decode[package]={'method':m,'log_path':str(path),'log_sha256':sha(path)}
    packets.sort(key=lambda x:x['package_id']);assert len(packets)==160
    dump(report/'audit_packets_blind.json',packets);dump(report/'audit_decode.json',decode)
    for src,dst in [(BASE/'protocol_source.md',report/'validation_protocol.md'),(BASE/'data/sample_manifest.json',report/'sample_manifest.json'),(BASE/'data/holdout1600_questions.jsonl',report/'holdout1600_questions.jsonl'),(BASE/'data/audit_ids.json',report/'audit_ids.json'),(BASE/'launch_freeze.json',report/'launch_freeze.json')]:dst.write_bytes(src.read_bytes())
    archive=report/'predictions_and_calls.zip';hashes={}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(RUN.rglob('*')):
            if p.is_file():name=str(Path('predictions_and_calls')/p.relative_to(RUN));z.write(p,name);hashes[name]=sha(p)
        z.writestr('predictions_and_calls/SHA256.json',json.dumps(hashes,indent=2)+'\n')
    dump(report/'predictions_and_calls_sha256.json',hashes)
    dump(BASE/'experiment_state.json',{'stage':'numerical_complete_wait_fixed_AI_audit','report_directory':str(report),'records':6400,'n_questions':1600,'all_model_calls_finished':True,'queue_exit_code':0,'human_review':'not_performed_AI_audit_only','audit_packets':160,'no_new_model_calls_for_offline_analysis':True})
    print(json.dumps({'stage':'numerical_complete_wait_fixed_AI_audit','report_directory':str(report),'records':6400,'audit_packets':160}))
if __name__=='__main__':main()
