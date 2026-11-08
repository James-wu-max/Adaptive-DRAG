"""Synthetic causal-prefix checks; no model/HTTP initialization."""
import copy,importlib.util
from pathlib import Path
spec=importlib.util.spec_from_file_location('gate_analysis',Path(__file__).with_name('prepare_gate_analysis.py'))
analysis=importlib.util.module_from_spec(spec);spec.loader.exec_module(analysis)


def pair(steps=1):
    sentence={'global_id':1,'corpus_index':10,'sentence_id':0,'sentence_sha256':'a','sentence':'Alice is a scientist.','title':'Alice'}
    traces=[{'evidence':[sentence],'enough_accepted':False,'gate_active':False,'gate_veto':False,'deterministic_regroup_success':False,'query':{'query':'same'}} for _ in range(steps)]
    calls=[{'phase':'relation_controller','key':str(i),'output':'raw'+str(i),'input_limit':3800,'request_parameters':{'messages':'same'+str(i)},'sent_messages':[{'content':'STATE:\n{"feedback":[]}\nCANDIDATES:'}]} for i in range(steps)]
    value={'calls':calls,'output':{'Relation_Trace':traces,'Relation_Stop_Reason':'MAX_CONTROL_CALLS'}}
    return copy.deepcopy(value),copy.deepcopy(value)


def test_configuration_flag_alone_is_not_behavioral_divergence():
    d,n=pair();d['output']['Relation_Trace'][0]['gate_active']=True
    assert analysis.find_divergence(d,n)['kind']=='no_behavior_difference'


def test_same_response_gate_veto_localizes_acceptance_divergence():
    d,n=pair();d['output']['Relation_Trace'][0].update(gate_active=True,gate_veto=True)
    n['output']['Relation_Trace'][0]['enough_accepted']=True;n['output']['Relation_Stop_Reason']='SUFFICIENT'
    r=analysis.find_divergence(d,n);assert r['gate_causal_confirmed'] and r['control']==1


def test_later_same_input_model_variation_is_not_gate_causation():
    d,n=pair(2);n['calls'][1]['output']='a different sampled response'
    r=analysis.find_divergence(d,n);assert r['kind']=='same_input_different_model_output' and not r['gate_causal_confirmed']


def test_regroup_evidence_addition_can_cause_branch_without_stop_difference():
    d,n=pair();t=d['output']['Relation_Trace'][0];t.update(gate_active=True,deterministic_regroup_success=True)
    extra=copy.deepcopy(t['evidence'][0]);extra.update(global_id=2,sentence_id=1,sentence_sha256='b');t['evidence'].append(extra)
    assert analysis.find_divergence(d,n)['gate_causal_confirmed']


def test_unexplained_input_difference_is_not_forced_into_gate_category():
    d,n=pair(2);n['calls'][1]['request_parameters']={'messages':'different input'}
    r=analysis.find_divergence(d,n);assert r['kind']=='input_difference_before_localized_gate' and not r['gate_causal_confirmed']
