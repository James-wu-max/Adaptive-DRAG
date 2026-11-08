"""CPU fakes only: no credentials, HTTP, E5 or Llama initialization."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
import pytest
import scripts.run_deepseek_dev400_ablations as driver
sys.path.insert(0,str(Path(__file__).parent))
from test_deepseek_relation_runtime import FakeClient,response,runtime


def wiring(monkeypatch,tmp_path,errors=0):
    reference=tmp_path/'reference';reference.mkdir()
    (reference/'comparison_contract.json').write_text(json.dumps({'inference_contract':{'model':'deepseek-flash'}}))
    seen=[];closed=[]
    rt=SimpleNamespace(identity={'model':'deepseek-flash'},close=lambda:closed.append(True))
    monkeypatch.setattr(driver,'REFERENCE',reference);monkeypatch.setattr(driver,'OUT',tmp_path/'out')
    monkeypatch.setattr(driver,'verify_freeze',lambda:{'source_sha256':{}})
    monkeypatch.setattr(driver,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':100})
    monkeypatch.setattr(driver.api,'Runtime',lambda **kw:(seen.append(('runtime',kw)) or rt))
    def stage(runtime,split,methods,directory,only,workers):
        seen.append(('stage',split,tuple(methods),only))
        return [],{'completed':800,'target':800,'errors':errors}
    monkeypatch.setattr(driver.shared,'run_stage',stage)
    monkeypatch.setattr(driver,'check_records',lambda records:None)
    monkeypatch.setattr(driver,'check_reference_prefixes',lambda records:None)
    return seen,closed


def test_only_two_new_dev_groups_with_identical_cache_identity(monkeypatch,tmp_path):
    seen,closed=wiring(monkeypatch,tmp_path)
    assert driver.main()==0
    assert seen[1]==('stage','dev400',('DRAG-NoRetDebate','Relation-D-NoGate'),False)
    assert len(seen)==2 and closed==[True]
    assert seen[0][1]['run_namespace']=='deepseek_full_v1_20261102'
    assert seen[0][1]['control_limit']==512 and seen[0][1]['controller_json_mode']


def test_low_resources_cannot_initialize_runtime(monkeypatch,tmp_path):
    seen,_=wiring(monkeypatch,tmp_path)
    monkeypatch.setattr(driver,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':60})
    assert driver.main()==75 and not seen
    assert json.loads((driver.OUT/'resource_preflight_blocked.json').read_text())['runtime_initialized'] is False


def test_engineering_error_stops_without_retry(monkeypatch,tmp_path):
    seen,closed=wiring(monkeypatch,tmp_path,errors=1)
    assert driver.main()==4 and len(seen)==2 and closed==[True]
    assert json.loads((driver.OUT/'workflow_state.json').read_text())['no_automatic_retry']


def test_no_gate_keeps_prompt_schema_and_only_removes_gate_rejection():
    def answer(kwargs):
        if 'You are one retrieval controller' in kwargs['messages'][0]['content']:
            text=json.dumps({'need':[['r1','Alice','occupation','?o']],'paths':[['r1']],
                             'pick':[1],'cover':{'r1':[1]},'bind':{'?o':['pilot',[1]]},
                             'state':{'r1':'S'},'enough':True,'gap':None})
        else:text='Yes'
        return response(prompt=100,completion=10,content=text)
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    row={'dataset':'StrategyQA','id':'gate-switch','question':'Is Alice a scientist?','split':'dev400'}
    full=driver.api.run_question('Relation-D',row,rt)
    off=driver.api.run_question('Relation-D-NoGate',row,rt)
    assert full['status']==off['status']=='completed'
    assert full['calls'][0]['sent_messages']==off['calls'][0]['sent_messages']
    assert full['calls'][0]['request_parameters']==off['calls'][0]['request_parameters']
    assert any(t['gate_veto'] for t in full['output']['Relation_Trace'])
    first=off['output']['Relation_Trace'][0]
    assert not first['gate_active'] and not first['gate_result']['pass'] and first['enough_accepted']
    assert not first['base_guard_reasons'] and off['output']['Relation_Stop_Reason']=='SUFFICIENT'
    assert sum(c['phase']=='response' for c in off['calls'])==9


def test_no_gate_still_rejects_invalid_pointers():
    def answer(kwargs):
        if 'You are one retrieval controller' in kwargs['messages'][0]['content']:
            text=json.dumps({'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
                             'pick':[999],'cover':{'r1':[999]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None})
        else:text='Yes'
        return response(prompt=100,completion=10,content=text)
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    row={'dataset':'StrategyQA','id':'base-guard','question':'Is Alice a scientist?','split':'dev400'}
    off=driver.api.run_question('Relation-D-NoGate',row,rt)
    assert off['status']=='completed'
    assert all('invalid_selected_pointers' in t['base_guard_reasons'] and not t['enough_accepted'] for t in off['output']['Relation_Trace'])
    assert sum(c['phase']=='response' for c in off['calls'])==9


def test_record_validator_requires_complete_nine_answer_grid(tmp_path):
    def answer(kwargs):
        text=json.dumps({'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
                         'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None}) if 'You are one retrieval controller' in kwargs['messages'][0]['content'] else 'Yes'
        return response(prompt=100,completion=10,content=text)
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    row={'dataset':'StrategyQA','id':'grid','question':'Is Alice a scientist?','split':'dev400'}
    path=tmp_path/'questions.jsonl';path.write_text(json.dumps(row)+'\n')
    records=[driver.api.run_question(method,row,rt) for method in driver.METHODS]
    driver.check_records(records,path)
    records[0]['calls'].pop()
    with pytest.raises(AssertionError):driver.check_records(records,path)
