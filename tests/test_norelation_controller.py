"""CPU fake checks: clean representation removal, frozen answers and budget/grounding rules."""
from pathlib import Path
from types import SimpleNamespace
import copy,json,sys
import pytest
sys.path.insert(0,str(Path(__file__).parent))
from test_deepseek_relation_runtime import FakeClient,response,runtime
import model.norelation_controller as model
import scripts.deepseek_norelation_runtime as adapter
import scripts.deepseek_relation_runtime as api
import scripts.run_norelation_dev400 as driver


def answer(kwargs):
    system=kwargs['messages'][0]['content']
    if 'exactly three JSON keys' in system:text=json.dumps({'pick':[1],'enough':True,'gap':None})
    elif 'You are one retrieval controller' in system:text=json.dumps({'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None})
    else:text='Yes'
    return response(prompt=100,completion=10,content=text)


def test_same_top20_top3_and_nine_answer_parameters_as_frozen_nogate():
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    row={'dataset':'StrategyQA','id':'same','question':'Is Alice a scientist?','split':'dev400'}
    no_gate=api.run_question('Relation-D-NoGate',row,rt);plain=adapter.run_question('NoRelation',row,rt)
    assert plain['status']==no_gate['status']=='completed',plain['error']
    assert plain['retrieval_events'][0]['topk']==no_gate['retrieval_events'][0]['topk']==20
    assert plain['retrieval_events'][0]['selected']==no_gate['retrieval_events'][0]['selected']
    assert len(plain['retrieval_events'][0]['selected'])==3
    a=[c for c in plain['calls'] if c['phase']=='response'];b=[c for c in no_gate['calls'] if c['phase']=='response']
    assert len(a)==len(b)==9 and [c['request_parameters'] for c in a]==[c['request_parameters'] for c in b]
    assert plain['calls'][0]['key']!=no_gate['calls'][0]['key']
    assert plain['calls'][0]['request_parameters']['max_tokens']==512
    assert plain['calls'][0]['request_parameters']['response_format']=={'type':'json_object'}
    assert all(c['request_parameters']['max_tokens']==256 and 'response_format' not in c['request_parameters'] for c in a)
    assert plain['total_tokens']==sum(c['total_tokens'] for c in plain['calls'])


def test_relation_functions_are_never_called(monkeypatch):
    import model.relation_mapped_drag as relation
    for name in ['validate_plan','parse_bindings','relation_gate']:monkeypatch.setattr(relation,name,lambda *a,**k:pytest.fail('Removed relation processing invoked'))
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    r=adapter.run_question('NoRelation',{'dataset':'StrategyQA','id':'clean','question':'Is Alice a scientist?'},rt)
    assert r['status']=='completed',r['error']
    t=r['output']['NoRelation_Trace'][0]
    assert set(t['parsed_output'])=={'pick','enough','gap'}
    assert not {'frozen_plan','bindings','known_support_ids','gate_result'}&set(t)


def test_invalid_pointer_and_extra_relation_schema_cannot_support_sufficiency():
    for raw in [{'pick':[999],'enough':True,'gap':None},{'pick':[1],'enough':True,'gap':None,'need':[]},{'pick':[1],'enough':True,'gap':{'target':'Alice','slot':'age','where':'search'}}]:
        def callback(kwargs):return response(prompt=100,completion=10,content=json.dumps(raw) if 'exactly three JSON keys' in kwargs['messages'][0]['content'] else 'Yes')
        rt=runtime(FakeClient(callback=callback));rt.controller_json_mode=True
        r=adapter.run_question('NoRelation',{'dataset':'StrategyQA','id':'bad','question':'Is Alice a scientist?'},rt)
        assert r['status']=='completed',r['error']
        assert all(not t['enough_accepted'] and t['base_guard_reasons'] for t in r['output']['NoRelation_Trace'])
        assert sum(c['phase']=='response' for c in r['calls'])==9


def direct_pipeline(raw,count_tokens=lambda question,rows:len(rows)*50):
    p=model.NoRelationDRAG.__new__(model.NoRelationDRAG)
    p._search=lambda query:[{'corpus_index':1,'title':'Alice','contents':'Alice\nAlice is a scientist. Alice was born in York.','rank':1,'score':1.0}]
    p._raw_prompt_tokens=lambda messages:10;p._evidence_tokens=count_tokens
    p._generate_messages=lambda messages:('synthetic',json.dumps(raw))
    item=adapter.Item({'dataset':'StrategyQA','id':'direct','question':'Question?'})
    p.s2g_query_pool(item);return item.output


def test_budget_uses_sentence_units_and_retains_removal_guard():
    raw={'pick':[1,2],'enough':True,'gap':None}
    out=direct_pipeline(raw,lambda question,rows:sum(600 if r['global_id']==1 else 400 for r in rows))
    t=out['NoRelation_Trace'][0]
    assert t['selected_after_budget']==[1] and t['budget_removed_ids']==[2]
    assert 'selected_evidence_removed_by_budget' in t['base_guard_reasons'] and not t['enough_accepted']
    assert out['Coverage_Evidence_Tokens']==600
    candidates=[{'global_id':1},{'global_id':2}]
    protected,_=model.fit_evidence_budget(candidates,[1,2],[[1,2]],900,lambda rows:sum(600 if r['global_id']==1 else 400 for r in rows),True)
    assert protected==[],'The removed group protection has a real, documented boundary difference'


def test_nonrelation_progress_does_not_reset_on_gap_wording_changes():
    out=direct_pipeline({'pick':[1],'enough':False,'gap':{'target':'Alice','slot':'age','where':'pool'}})
    assert out['NoRelation_Control_Calls']==3 and out['NoRelation_Retrieval_Calls']==1
    assert out['NoRelation_Stop_Reason']=='NO_NEW_EVIDENCE'


def test_query_grounding_and_duplicate_normalization():
    gap={'target':'Invented Person','slot':'birthplace','where':'search'}
    query,trusted=model.next_gap_query('Where was Alice born?',gap,[],[])
    assert not trusted and 'Invented Person' not in query and query.startswith('Where was Alice born?')
    assert model.normalize('Alice: birthplace?')==model.normalize('Alice birthplace')
    query,trusted=model.next_gap_query('Where was Alice born?',{'target':'Alice','slot':'birth_place','where':'search'},[],[])
    assert trusted and query=='Alice birth place'
    assert model.strict_object('{"pick":[1],"pick":[2]}')=={}


def test_gold_and_other_methods_are_rejected():
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    with pytest.raises(AssertionError):adapter.run_question('Relation-D-NoGate',{'dataset':'StrategyQA','id':'x','question':'Q?'},rt)
    with pytest.raises(AssertionError):adapter.run_question('NoRelation',{'dataset':'StrategyQA','id':'x','question':'Q?','golden_answers':['yes']},rt)


def wiring(monkeypatch,tmp_path,errors=0):
    reference=tmp_path/'ref';reference.mkdir();(reference/'comparison_contract.json').write_text(json.dumps({'inference_contract':{'backend':'fake'}}))
    seen=[];closed=[];rt=SimpleNamespace(identity={'backend':'fake'},close=lambda:closed.append(True))
    monkeypatch.setattr(driver,'REFERENCE',reference);monkeypatch.setattr(driver,'OUT',tmp_path/'out');monkeypatch.setattr(driver,'RUN',tmp_path/'out/norelation_records')
    monkeypatch.setattr(driver,'verify_freeze',lambda:{'source_sha256':{}});monkeypatch.setattr(driver,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':100})
    monkeypatch.setattr(driver.api,'Runtime',lambda **kw:(seen.append(('runtime',kw)) or rt))
    def stage(runtime,split,methods,directory,only,workers):
        seen.append(('stage',split,methods,only));return [],{'completed':400,'target':400,'errors':errors}
    monkeypatch.setattr(driver.shared,'run_stage',stage);monkeypatch.setattr(driver,'check_records',lambda rows:None);monkeypatch.setattr(driver,'check_first_retrieval',lambda rows:None)
    return seen,closed


def test_only_new_norelation400_is_submitted(monkeypatch,tmp_path):
    seen,closed=wiring(monkeypatch,tmp_path)
    assert driver.main()==0 and seen[1]==('stage','dev400',['NoRelation'],False) and closed==[True]
    assert seen[0][1]['controller_json_mode'] and seen[0][1]['control_limit']==512


def test_resource_guard_prevents_any_runtime_initialization(monkeypatch,tmp_path):
    seen,_=wiring(monkeypatch,tmp_path);monkeypatch.setattr(driver,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':60})
    assert driver.main()==75 and seen==[]


def test_transport_failure_stops_no_retry(monkeypatch,tmp_path):
    seen,closed=wiring(monkeypatch,tmp_path,errors=1)
    assert driver.main()==4 and len(seen)==2 and closed==[True]
