"""Resume scope and preservation checks, with no actual models or HTTP."""
import hashlib,importlib.util,json,sys
from pathlib import Path
from types import SimpleNamespace
import pytest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('dev400_resume2',ROOT/'research/20261103/dev400_ablations/resume2/run_resume.py')
resume=importlib.util.module_from_spec(spec);spec.loader.exec_module(resume)


def row(qid):return {'dataset':'StrategyQA','id':qid,'question':'Question '+qid+'?','split':'dev400'}


def entry(method,q):
    return {'method':method,'dataset':q['dataset'],'id':q['id'],'question_sha256':hashlib.sha256(q['question'].encode()).hexdigest(),'record_path':'old/'+q['id']+'.json','record_sha256':'frozen-'+q['id']}


def test_scope_excludes_completed_and_preserves_method_specific_pairs():
    a,b,c=row('a'),row('b'),row('c')
    manifest={'complete_records_to_retain_by_reference':[entry('DRAG-NoRetDebate',a)],'unfinished_pairs':[entry('DRAG-NoRetDebate',b),entry('Relation-D-NoGate',c)]}
    jobs=resume.selected_pairs(manifest,[a,b,c])
    assert [(m,r['id']) for m,r,_ in jobs]==[('DRAG-NoRetDebate','b'),('Relation-D-NoGate','c')]
    assert all(r['id']!='a' for _,r,_ in jobs)


def test_completed_overlap_duplicate_and_changed_question_are_rejected():
    q=row('a');item=entry('DRAG-NoRetDebate',q)
    for manifest in [
        {'complete_records_to_retain_by_reference':[item],'unfinished_pairs':[item]},
        {'complete_records_to_retain_by_reference':[],'unfinished_pairs':[item,item]},
    ]:
        with pytest.raises(AssertionError):resume.selected_pairs(manifest,[q])
    with pytest.raises(AssertionError):resume.selected_pairs({'complete_records_to_retain_by_reference':[],'unfinished_pairs':[item]},[q|{'question':'Changed?'}])


def test_full_method_or_gold_online_row_cannot_be_submitted():
    q=row('a')
    with pytest.raises(AssertionError):resume.selected_pairs({'complete_records_to_retain_by_reference':[],'unfinished_pairs':[entry('DRAG-Full',q)]},[q])
    with pytest.raises(AssertionError):resume.selected_pairs({'complete_records_to_retain_by_reference':[],'unfinished_pairs':[entry('DRAG-NoRetDebate',q)]},[q|{'golden_answers':['yes']}])


def test_run_pairs_only_calls_exact_targets_and_retains_previous_failure_reference(monkeypatch,tmp_path):
    q=row('a');prior=entry('DRAG-NoRetDebate',q);seen=[]
    def fake(method,question,runtime):
        seen.append((method,question['id']))
        return {'method':method,'dataset':question['dataset'],'id':question['id'],'status':'completed'}
    monkeypatch.setattr(resume.api,'run_question',fake)
    rt=SimpleNamespace(generation=SimpleNamespace(physical_calls=0,physical_tokens=0,physical_unknown_usage_calls=0),retrieval=SimpleNamespace(physical_queries=0))
    records,summary=resume.run_pairs(rt,[('DRAG-NoRetDebate',q,prior)],tmp_path)
    assert seen==[('DRAG-NoRetDebate','a')] and summary['target']==summary['completed']==1
    assert records[0]['resume_attempt']=='resume2'
    assert records[0]['previous_failed_record_path']==prior['record_path']
    assert records[0]['previous_failed_record_sha256']==prior['record_sha256']
    assert not (tmp_path/'records/Relation-D-NoGate').exists()


def test_resource_block_happens_before_runtime_initialization(monkeypatch,tmp_path):
    monkeypatch.setattr(resume,'verify_inputs',lambda:({},[]));monkeypatch.setattr(resume,'OUT',tmp_path)
    monkeypatch.setattr(resume,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':60})
    monkeypatch.setattr(resume.api,'Runtime',lambda **kw:pytest.fail('Must not initialize a runtime'))
    assert resume.main()==75
    assert json.loads((tmp_path/'resource_preflight_blocked.json').read_text())['runtime_initialized'] is False


def test_cumulative_cost_keeps_unknown_attempt_and_skips_cached_prefix():
    import datetime,copy
    sys.path.insert(0,str(ROOT/'research/20261103/dev400_ablations/resume2'))
    from complete_resume import physical_ledger
    call={'local_cache_hit':False,'http_request_sent':True,'total_tokens':110,'prompt_tokens':100,'completion_tokens':10,'prompt_cache_hit_tokens':20,'prompt_cache_miss_tokens':80,'provider_created':int(datetime.datetime(2026,11,3,9,tzinfo=datetime.timezone.utc).timestamp()),'provider_model':'deepseek-flash','system_fingerprint':'fake'}
    hit=copy.deepcopy(call);hit['local_cache_hit']=True
    unknown={'local_cache_hit':False,'http_request_sent':True,'total_tokens':None}
    blocked={'local_cache_hit':False,'http_request_sent':False,'total_tokens':0}
    result=physical_ledger([{'method':'DRAG-NoRetDebate','calls':[call,unknown]},{'method':'DRAG-NoRetDebate','calls':[hit,blocked]}])
    assert result['counts']['sent_calls']==2 and result['counts']['known_tokens']==110
    assert result['counts']['unknown_usage_calls']==1
    assert result['known_fee_total_CNY']==pytest.approx((20*.02+80+10*4)*2/1_000_000)


def test_third_attempt_ledger_does_not_lose_previous_nine_unknown_requests():
    sys.path.insert(0,str(ROOT/'research/20261103/dev400_ablations/resume2'))
    from complete_resume import physical_ledger
    unknown={'local_cache_hit':False,'http_request_sent':True,'total_tokens':None}
    cached={'local_cache_hit':True,'http_request_sent':True,'total_tokens':603}
    result=physical_ledger([{'method':'DRAG-NoRetDebate','calls':[dict(unknown) for _ in range(2)]},
                            {'method':'DRAG-NoRetDebate','calls':[dict(unknown) for _ in range(7)]},
                            {'method':'DRAG-NoRetDebate','calls':[cached]}])
    assert result['counts']['sent_calls']==result['counts']['unknown_usage_calls']==9
    assert result['counts'].get('known_tokens',0)==0
