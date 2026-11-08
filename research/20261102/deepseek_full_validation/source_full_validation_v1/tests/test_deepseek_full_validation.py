"""CPU wiring checks, no credentials, model loading or HTTP."""
import json,copy
from types import SimpleNamespace
import pytest
import scripts.run_deepseek_full_validation as full


def wiring(monkeypatch,tmp_path,dev_error=False):
    calls=[];closed=[];captured=[]
    rt=SimpleNamespace(identity={'model':'deepseek-flash'},controller_decoding={'type':'json_object'},close=lambda:closed.append(True))
    monkeypatch.setattr(full,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':100})
    monkeypatch.setattr(full.api,'Runtime',lambda **kw:(captured.append(kw) or rt))
    monkeypatch.setattr(full.shared,'hashes',lambda:{})
    def stage(runtime,split,methods,directory,only,workers):
        calls.append((split,tuple(methods),only))
        n=800 if split=='dev400' else 1600
        return [],{'completed':n,'target':n,'errors':int(dev_error and split=='dev400'),'joint_goal_point_estimate':False}
    monkeypatch.setattr(full.shared,'run_stage',stage);monkeypatch.setattr(full,'check_records',lambda records,split:None)
    monkeypatch.setattr(full.sys,'argv',['run_deepseek_full_validation.py','--output-dir',str(tmp_path)])
    return calls,closed,captured


def test_both_full_stages_run_without_a_quality_selection_gate(monkeypatch,tmp_path):
    calls,closed,captured=wiring(monkeypatch,tmp_path)
    assert full.main()==0
    assert calls==[('dev400',('DRAG-Full','Relation-D'),False),('test800',('DRAG-Full','Relation-D'),False)]
    assert captured[0]['run_namespace']=='deepseek_full_v1_20261102' and captured[0]['controller_json_mode']
    assert closed==[True]


def test_engineering_failure_in_dev_stops_test(monkeypatch,tmp_path):
    calls,closed,_=wiring(monkeypatch,tmp_path,True)
    assert full.main()==4 and len(calls)==1 and closed==[True]


def test_resource_block_never_initializes_api_runtime(monkeypatch,tmp_path):
    calls=[];monkeypatch.setattr(full,'resources',lambda:{'gpu_free_mb':100,'memory_available_gib':100})
    monkeypatch.setattr(full.api,'Runtime',lambda **kw:calls.append(kw))
    monkeypatch.setattr(full.sys,'argv',['run_deepseek_full_validation.py','--output-dir',str(tmp_path)])
    assert full.main()==75 and not calls


def test_missing_one_answer_is_rejected(monkeypatch,tmp_path):
    data=tmp_path/'data';data.mkdir();q={'dataset':'StrategyQA','id':'q','question':'Q?','split':'dev400'};(data/'dev400_questions.jsonl').write_text(json.dumps(q)+'\n')
    monkeypatch.setattr(full.shared,'BASE',tmp_path)
    c={'phase':'response','prompt_tokens':1,'completion_tokens':1,'total_tokens':2,'input_limit':4096,'usage_status':'known','request_parameters':{'model':'deepseek-flash','extra_body':{'thinking':{'type':'disabled'}},'max_tokens':256}}
    records=[{'method':m,'dataset':'StrategyQA','id':'q','question':'Q?','status':'completed','error':None,'unknown_usage_calls':0,'prompt_tokens':9,'completion_tokens':9,'total_tokens':18,'calls':[copy.deepcopy(c) for _ in range(9)]} for m in full.METHODS]
    full.check_records(records,'dev400');records[1]['calls'].pop()
    with pytest.raises(AssertionError):full.check_records(records,'dev400')
