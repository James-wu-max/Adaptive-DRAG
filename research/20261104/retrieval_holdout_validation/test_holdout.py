"""CPU-only checks for the new orchestration boundary; no API/resource initialization."""
import importlib.util,json,sys,tempfile
from pathlib import Path
import pytest
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('holdout_runner',HERE/'run_holdout.py');run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)

def test_dispatch_does_not_change_method_or_row():
    calls=[]
    def f(m,r,t,c):calls.append(('old',m,r,t,c));return m
    def g(m,r,t,c):calls.append(('ordinary',m,r,t,c));return m
    row={'dataset':'StrategyQA','id':'x','question':'q','split':'HOLDOUT1600'}
    for m in run.METHODS:assert run.dispatch(m,row,'runtime',f,g)==m
    assert [x[0] for x in calls]==['old','ordinary','old','old']
    assert all(x[2] is row and x[3]=='runtime' and x[4] is False for x in calls)

def test_online_labels_are_rejected(tmp_path):
    rows=[{'dataset':d,'id':str(i),'question':'q','split':'HOLDOUT1600'} for d in ('StrategyQA','HotpotQA','TriviaQA','2wiki') for i in range(400)]
    p=tmp_path/'q.jsonl';p.write_text(''.join(json.dumps(r)+'\n' for r in rows));assert len(run.load_online(p))==1600
    rows[0]['golden_answers']=['secret'];p.write_text(''.join(json.dumps(r)+'\n' for r in rows))
    with pytest.raises(AssertionError):run.load_online(p)

def test_missing_grid_is_rejected(tmp_path):
    p=tmp_path/'q.jsonl';p.write_text('{}\n')
    with pytest.raises(AssertionError):run.load_online(p)

def test_failure_is_retained_without_assuming_zero_usage():
    row={'method':'NoRelation','status':'error','total_tokens':None,'unknown_usage_calls':1}
    assert run.check_record(row) is False and row['total_tokens'] is None

def test_unknown_method_is_rejected_before_dispatch():
    with pytest.raises(AssertionError):run.dispatch('NewUnfrozenMethod',{},None,lambda *x:None,lambda *x:None)

def test_two_sided_and_global_Holm_conventions():
    sys.path.insert(0,str(run.ROOT));from scripts.analyze_relation_validation import paired_test,holm
    a={('A',str(i)):{'em':0,'f1':0,'total_tokens':10} for i in range(5)};b={k:{'em':1,'f1':1,'total_tokens':5} for k in a}
    forward=paired_test(a,b,iterations=10000);reverse=paired_test(b,a,iterations=10000)
    assert min(1,2*min(forward['p_one_sided_unadjusted']['em'],reverse['p_one_sided_unadjusted']['em']))==.0625
    values={str(i):.01 for i in range(15)};assert len(holm(values))==15 and all(abs(v-.15)<1e-12 for v in holm(values).values())
