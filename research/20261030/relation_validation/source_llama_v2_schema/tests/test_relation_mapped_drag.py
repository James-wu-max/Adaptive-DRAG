"""Relation protocol regression checks. Synthetic stubs test contracts, not QA quality."""
import copy
import json
from types import SimpleNamespace

import pytest

from model.relation_mapped_drag import (
    RelationMappedDRAG,parse_bindings,relation_gate,strict_object,validate_plan,
)
from scripts.run_matched_end_to_end import Item

QUESTION='In what year was the director of Movie X born?'
NEED=[['r1','Movie X','director','?d'],['r2','?d','birth_year','?y']]


def fact(sid,title,sentence,corpus=None,sentence_id=0):
    return {'global_id':sid,'title':title,'sentence':sentence,
            'corpus_index':sid if corpus is None else corpus,'sentence_id':sentence_id}


def mapped_payload(**updates):
    value={'need':copy.deepcopy(NEED),'paths':[['r1','r2']],'pick':[1,2],
           'cover':{'r1':[1],'r2':[2]},'bind':{'?d':['Alice',[1]],'?y':['1970',[2]]},
           'state':{'r1':'S','r2':'S'},'enough':True,'gap':None}
    value.update(updates)
    return value


def gate_fixture():
    rows=[fact(1,'Movie X','Movie X was directed by Alice.'),
          fact(2,'Alice','Alice was born in 1970.'),
          fact(3,'Bob','Bob was born in 1970.'),
          fact(4,'Movie X','Movie X was directed by Alice and released in 1970.')]
    registry={r['global_id']:r for r in rows};raw=mapped_payload()
    plan,error=validate_plan(raw,QUESTION);assert not error
    bindings,errors=parse_bindings(raw['bind'],registry,QUESTION);assert not errors
    return rows,registry,raw,plan,bindings


def control(outputs,question=QUESTION,body='Movie X was directed by Alice. Alice was born in 1970.',gate=True,search_factory=None):
    """The model's _search interface receives already selected raw passages."""
    p=RelationMappedDRAG.__new__(RelationMappedDRAG);p.gate_enabled=gate
    p.prompt_template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']),
        tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    p.generated=[];p.searched=[]
    def generate(messages):
        index=len(p.generated);value=outputs[min(index,len(outputs)-1)]
        text=value if isinstance(value,str) else json.dumps(value)
        p.generated.append({'messages':copy.deepcopy(messages),'output':text})
        return json.dumps(messages),text
    def search(query):
        p.searched.append(query)
        return search_factory(query,len(p.searched)) if search_factory else [
            {'corpus_index':100,'rank':1,'title':'Movie X','contents':'Movie X\n'+body}]
    p._generate_messages=generate;p._search=search
    item=Item({'id':'protocol','question':question});pool=p.s2g_query_pool(item)
    return p,item,pool


def test_missing_bridge_is_not_sufficient_even_when_reported_true():
    rows,registry,raw,plan,bindings=gate_fixture()
    result=relation_gate(plan,raw,bindings,[rows[1]],QUESTION)
    assert result['pass'] is False
    assert 'r1' in result['missing']
    assert 'support_not_retained' in result['paths'][0]['reasons']['r1']


def test_historical_registry_support_cannot_count_as_retained_evidence():
    rows,registry,raw,plan,bindings=gate_fixture()
    result=relation_gate(plan,raw,bindings,[rows[0]],QUESTION)
    assert result['pass'] is False and 'r2' in result['missing']
    assert 'support_not_retained' in result['paths'][0]['reasons']['r2']
    assert 'binding_source_not_retained:?y' in result['paths'][0]['reasons']['r2']


def test_wrong_person_birth_fact_cannot_fill_the_directors_birth_slot():
    rows,registry,raw,plan,bindings=gate_fixture();raw['cover']['r2']=[3]
    result=relation_gate(plan,raw,bindings,[rows[0],rows[1],rows[2]],QUESTION)
    assert result['pass'] is False
    assert 'subject_not_in_mapped_source' in result['paths'][0]['reasons']['r2']


def test_movie_release_year_cannot_fill_director_birth_year():
    rows,registry,raw,plan,bindings=gate_fixture();raw['cover']['r2']=[4]
    result=relation_gate(plan,raw,bindings,[rows[0],rows[1],rows[3]],QUESTION)
    assert result['pass'] is False
    assert 'birth_attribute_not_in_scoped_source' in result['paths'][0]['reasons']['r2']


def test_explicit_time_condition_cannot_be_satisfied_by_another_year():
    question='Who presented TVShow in 1989?'
    row=fact(1,'TVShow','Peter presented TVShow in 1994.')
    raw={'need':[['r1','TVShow','presenter','?person','1989']],
         'paths':[['r1']],'cover':{'r1':[1]},'state':{'r1':'S'}}
    plan,error=validate_plan(raw,question);assert not error
    bindings,errors=parse_bindings({'?person':['Peter',[1]]},{1:row},question);assert not errors
    result=relation_gate(plan,raw,bindings,[row],question)
    assert result['pass'] is False


def test_one_complete_alternative_path_is_enough_without_completing_every_branch():
    row=fact(3,'Movie X','Movie X was directed by Alice, who was born in 1970.')
    raw={'need':copy.deepcopy(NEED)+[['r3','Movie X','director_birth_year','?y']],
         'paths':[['r1','r2'],['r3']],'cover':{'r3':[3]},
         'state':{'r1':'M','r2':'M','r3':'S'}}
    plan,error=validate_plan(raw,QUESTION);assert not error
    bindings,errors=parse_bindings({'?y':['1970',[3]]},{3:row},QUESTION);assert not errors
    result=relation_gate(plan,raw,bindings,[row],QUESTION)
    assert result['pass'] is True
    assert result['paths'][0]['pass'] is False and result['paths'][1]['pass'] is True


def test_conflicting_or_uncertain_relation_state_never_completes_path():
    rows,registry,raw,plan,bindings=gate_fixture()
    for state in ('M','U','C','conflict'):
        raw['state']['r2']=state
        assert relation_gate(plan,raw,bindings,rows[:2],QUESTION)['pass'] is False


def test_conflicting_json_duplicate_key_fails_parse_without_repair_generation():
    assert strict_object('{"enough":false,"enough":true}')=={}
    assert strict_object('not JSON')=={}


def test_malformed_unhashable_paths_are_plan_uncertain_not_an_exception():
    raw=mapped_payload(paths=[[['r1']]])
    plan,error=validate_plan(raw,QUESTION)
    assert plan is None and error


def test_requirement_overflow_does_not_silently_drop_seventh_requirement():
    raw=mapped_payload(need=[['r'+str(i),'Movie X','director','?x'+str(i)] for i in range(7)])
    plan,error=validate_plan(raw,QUESTION)
    assert plan is None and error
    p,item,pool=control([raw])
    assert item.output['Relation_Plan_Uncertain'] is True
    assert item.output['Relation_Trace'][0]['gate_active'] is False
    assert len(p.generated)==1  # Base-D fallback, not a second complete D run.


def test_a_later_changed_plan_is_flagged_and_cannot_replace_the_frozen_plan():
    first=mapped_payload(pick=[1],cover={'r1':[1]},bind={'?d':['Alice',[1]]},
                         state={'r1':'S','r2':'M'},enough=False,gap=['r2','pool'])
    second=mapped_payload(need=[['new','Movie X','director','?d']],paths=[['new']])
    p,item,pool=control([first,second])
    assert item.output['Relation_Plan']['need']==NEED
    assert item.output['Relation_Plan_Uncertain'] is True
    assert item.output['Relation_Trace'][1]['planning_error']


def test_current_cover_can_be_regrouped_without_another_control_or_retrieval():
    p,item,pool=control([mapped_payload(pick=[1])])
    assert item.output['Relation_Final_Sufficient'] is True
    assert item.output['Relation_Trace'][0]['deterministic_regroup_success'] is True
    assert {x['global_id'] for x in item.output['Relation_Evidence']}=={1,2}
    assert len(p.generated)==len(p.searched)==1


def test_cached_prior_support_is_restored_before_spending_another_control():
    question="What are Alice's occupation and birth year?"
    need=[['r1','Alice','occupation','?job'],['r2','Alice','birth_year','?year']]
    first={'need':need,'paths':[['r1','r2']],'pick':[1],
           'cover':{'r1':[1]},'bind':{'?job':['scientist',[1]]},
           'state':{'r1':'S','r2':'M'},'enough':False,'gap':['r2','pool']}
    second={'pick':[3],'cover':{'r2':[3]},'bind':{'?year':['1970',[3]]},
            'state':{'r1':'M','r2':'S'},'enough':True,'gap':None}
    p,item,pool=control([first,second],question,
        'Alice is a scientist. Alice lives in York. Alice was born in 1970.')
    assert item.output['Relation_Final_Sufficient'] is True
    assert item.output['Relation_Trace'][1]['deterministic_regroup_success'] is True
    assert {r['global_id'] for r in item.output['Relation_Evidence']}=={1,3}
    assert len(p.generated)==2 and len(p.searched)==1


def test_nogate_shares_first_prompt_and_base_processing_but_bypasses_relation_veto():
    raw=mapped_payload(pick=[1]);full,fi,fp=control([raw],gate=True);off,oi,op=control([raw],gate=False)
    assert full.generated[0]['messages']==off.generated[0]['messages']
    assert full.generated[0]['output']==off.generated[0]['output']
    assert fi.output['Relation_Trace'][0]['base_guard_reasons']==oi.output['Relation_Trace'][0]['base_guard_reasons']==[]
    assert fi.output['Relation_Trace'][0]['gate_veto'] is True
    assert oi.output['Relation_Trace'][0]['gate_active'] is False
    assert fi.output['Relation_Final_Sufficient'] is oi.output['Relation_Final_Sufficient'] is True
    assert len(fi.output['Relation_Evidence'])==2 and len(oi.output['Relation_Evidence'])==1


@pytest.mark.parametrize('enabled',[True,False])
def test_invalid_pointer_guard_stays_enabled_in_both_methods(enabled):
    p,item,pool=control([mapped_payload(pick=[999])],gate=enabled)
    assert item.output['Relation_Final_Sufficient'] is False
    assert 'invalid_selected_pointers' in item.output['Relation_Trace'][0]['base_guard_reasons']


@pytest.mark.parametrize('enabled',[True,False])
def test_enough_and_nonempty_gap_remain_contradictory_with_gate_on_or_off(enabled):
    p,item,pool=control([mapped_payload(gap=['r1','pool'])],gate=enabled)
    assert item.output['Relation_Final_Sufficient'] is False
    assert all('sufficient_gap_contradiction' in t['base_guard_reasons'] for t in item.output['Relation_Trace'])


@pytest.mark.parametrize('enabled',[True,False])
def test_budget_removing_a_selected_fact_never_accepts_sufficiency(enabled):
    body='Movie X was directed by Alice '+('word '*470)+'. Alice was born in 1970 '+('word '*470)+'.'
    p,item,pool=control([mapped_payload()],body=body,gate=enabled)
    assert item.output['Coverage_Evidence_Tokens']<=900
    assert item.output['Relation_Final_Sufficient'] is False
    assert any('selected_evidence_removed_by_budget' in t['base_guard_reasons'] for t in item.output['Relation_Trace'])


def test_malformed_json_preserves_prior_legal_evidence_and_stops():
    first=mapped_payload(pick=[1],cover={'r1':[1]},bind={'?d':['Alice',[1]]},
                         state={'r1':'S','r2':'M'},enough=False,gap=['r2','pool'])
    p,item,pool=control([first,'{"pick":[2],"enough":'])
    assert item.output['Relation_Stop_Reason']=='PARSE_FAILURE'
    assert [x['global_id'] for x in item.output['Relation_Evidence']]==[1]
    assert len(p.generated)==2 and len(p.searched)==1


def test_nondict_state_is_handled_conservatively_without_an_exception():
    p,item,pool=control([mapped_payload(state=[])])
    assert item.output['Relation_Final_Sufficient'] is False
    assert item.output['Relation_Trace'][0]['gate_result']['pass'] is False


def test_pool_reselection_consumes_control_budget_but_not_retrieval_budget():
    need=[['r1','Alice','occupation','?x']]
    outputs=[{'need':need,'paths':[['r1']],'pick':[i],
              'cover':{},'bind':{},'state':{'r1':'M'},'enough':False,'gap':['r1','pool']} for i in range(1,5)]
    p,item,pool=control(outputs,'What is the occupation of Alice?',
        'Alice is a scientist. Alice is a researcher. Alice is an author. Alice is a lecturer.')
    assert item.output['Relation_Control_Calls']==4 and item.output['Relation_Retrieval_Calls']==1
    assert item.output['Relation_Stop_Reason']=='MAX_CONTROL_CALLS'


def test_total_controls_and_retrievals_never_exceed_four_including_first():
    question="What are Alice's occupation, birthplace, country and birth year?"
    need=[['r'+str(i),'Alice',prop,'?x'+str(i)] for i,prop in enumerate(('occupation','birthplace','country','birth_year'),1)]
    outputs=[{'need':need,'paths':[[r[0] for r in need]],'pick':[i],
              'cover':{},'bind':{},'state':{r[0]:'M' for r in need},'enough':False,'gap':['r'+str(i),'search']} for i in range(1,5)]
    def hit(query,index):return [{'corpus_index':index,'title':'Alice','contents':'Alice\nAlice is a scientist.'}]
    p,item,pool=control(outputs,question,search_factory=hit)
    assert item.output['Relation_Control_Calls']==item.output['Relation_Retrieval_Calls']==4
    assert len(p.generated)==len(p.searched)==4
    assert item.output['Relation_Final_Sufficient'] is False


def test_question_local_plan_registry_and_bindings_reset_on_reused_instance():
    payloads=[{'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
               'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None},
              {'need':[['r1','Bob','occupation','scientist']],'paths':[['r1']],
               'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None}]
    def hit(query,index):
        name='Alice' if 'Alice' in query else 'Bob'
        return [{'corpus_index':index,'title':name,'contents':name+'\n'+name+' is a scientist.'}]
    p,first,pool=control(payloads,'Is Alice a scientist?',search_factory=hit)
    second=Item({'id':'next','question':'Is Bob a scientist?'});p.s2g_query_pool(second)
    state=json.loads(p.generated[1]['messages'][1]['content'].split('STATE:\n')[1].split('\nCANDIDATES:')[0])
    assert state['frozen_plan'] is None and state['prior_bindings']=={} and state['retained_ids']==[]
    assert second.output['Relation_Plan']['need'][0][1]=='Bob'
    assert [x['global_id'] for x in second.output['Relation_Candidate_Registry']]==[1]
    assert 'Alice' not in second.output['Relation_Evidence'][0]['sentence']


def test_native_runner_keeps_nine_answers_information_asymmetry_and_logical_costs():
    from scripts.relation_validation_runtime import load_original,run_question
    class Tokenizer:
        def encode(self,text):return text.split()
        def decode(self,ids,skip_special_tokens=False):return " ".join(ids)
    class Template:
        tokenizer=Tokenizer();is_chat=False;enable_chat=False
        def get_string(self,**kw):return json.dumps(kw['messages'])
    template=Template()
    payload={'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
             'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None}
    class Generation:
        def __init__(self):self.prompts=[]
        def request(self,prompt,max_new_tokens=256):
            messages=json.loads(prompt);control_request='You are one retrieval controller' in messages[0]['content']
            output=json.dumps(payload) if control_request else 'Yes'
            pt=len(template.tokenizer.encode(prompt));ct=len(template.tokenizer.encode(output))
            self.prompts.append((messages,max_new_tokens))
            return {'key':'synthetic-'+str(len(self.prompts)),'prompt':prompt,'actual_prompt_token_ids':template.tokenizer.encode(prompt),'max_new_tokens':max_new_tokens,'output':output,'prompt_tokens':pt,'completion_tokens':ct,
                    'total_tokens':pt+ct,'finish_reason':'stop','latency_seconds':0,'input_truncated':False},True
    class Retrieval:
        def search(self,query,topk=3):
            return [{'corpus_index':i,'rank':i+1,'score':1-i*.01,'title':'Alice',
                     'contents':'Alice\nAlice is a scientist with UNIQUE_EVIDENCE_TOKEN.'} for i in range(topk)],True,'synthetic-retrieval'
    runtime=SimpleNamespace(template=template,generation=Generation(),retrieval=Retrieval(),original=load_original(),control_limit=512)
    row={'dataset':'StrategyQA','id':'integration','question':'Is Alice a scientist?','split':'FORMAT20'}
    result=run_question('Relation-D',row,runtime)
    assert result['status']=='completed',result['error']
    assert len(result['calls'])==10 and sum(c['phase']=='response' for c in result['calls'])==9
    assert not any(c['phase']=='coverage_judge' for c in result['calls'])
    assert result['total_tokens']==result['prompt_tokens']+result['completion_tokens']==sum(c['total_tokens'] for c in result['calls'])
    assert all(c['reused_physical_request'] for c in result['calls'])  # Hits still charged logically.
    assert runtime.generation.prompts[0][1]==512
    assert all(limit==256 for _,limit in runtime.generation.prompts[1:])
    assert 'UNIQUE_EVIDENCE_TOKEN' in result['output']['AnswerStage_Proponent Agent 0_Round0_InputPrompt']
    assert 'UNIQUE_EVIDENCE_TOKEN' not in result['output']['AnswerStage_Opponent Agent 0_Round0_InputPrompt']
    no_ret=run_question('DRAG-NoRetDebate',row,runtime)
    assert no_ret['status']=='completed',no_ret['error']
    assert no_ret['llm_calls']==9 and no_ret['retrieval_calls']==1
    assert all(c['phase']=='response' for c in no_ret['calls'])
    with pytest.raises(AssertionError,match='labels'):
        run_question('Relation-D',row|{'golden_answers':['yes']},runtime)


@pytest.mark.parametrize('enabled',[True,False])
def test_empty_actual_package_cannot_be_sufficient(enabled):
    p,item,pool=control([mapped_payload(pick=[])],gate=enabled)
    assert item.output['Relation_Final_Sufficient'] is False
    assert pool=={}
    assert 'empty_retained_evidence' in item.output['Relation_Trace'][0]['base_guard_reasons']


@pytest.mark.parametrize('enabled',[True,False])
def test_ninth_selected_sentence_keeps_common_base_guard_active(enabled):
    question="What is Alice's occupation?"
    body='Alice is a scientist. '+' '.join('Alice has fact '+str(i)+'.' for i in range(2,10))
    raw={'need':[['r1','Alice','occupation','?job']],'paths':[['r1']],
         'pick':list(range(1,10)),'cover':{'r1':[1]},'bind':{'?job':['scientist',[1]]},
         'state':{'r1':'S'},'enough':True,'gap':None}
    p,item,pool=control([raw],question,body,gate=enabled)
    assert item.output['Relation_Final_Sufficient'] is False
    assert len(item.output['Relation_Evidence'])<=8
    assert 'sentence_cap_removed_pointers' in item.output['Relation_Trace'][0]['base_guard_reasons']


def test_retrieved_name_cannot_be_frozen_as_a_question_entity():
    raw=mapped_payload(need=[['r1','Alice','birth_year','?year']],paths=[['r1']])
    plan,error=validate_plan(raw,QUESTION)
    assert plan is None and error=='requirement_entity_not_question_grounded'


def test_registry_preserves_real_original_spans_hashes_and_same_title_chunks():
    import hashlib
    hits=[{'corpus_index':i,'rank':i,'title':'Alice',
           'contents':'Alice\nAlice is a scientist. Alice was born in 1970.'} for i in (1,2,3)]
    payload={'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
             'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None}
    p,item,pool=control([payload],'Is Alice a scientist?',search_factory=lambda query,index:hits)
    registry=item.output['Relation_Candidate_Registry'];assert {r['corpus_index'] for r in registry}=={1,2,3}
    assert len({r['global_id'] for r in registry})==len(registry)==6
    by_source={r['corpus_index']:r['contents'] for r in hits}
    for row in registry:
        start,end=row['char_span']
        assert by_source[row['corpus_index']][start:end]==row['sentence']
        assert row['sentence_sha256']==hashlib.sha256(row['sentence'].encode()).hexdigest()


def test_prompt_synthetic_example_obeys_unchanged_schema_and_gate():
    model=RelationMappedDRAG.__new__(RelationMappedDRAG)
    question='Where was the director of Film A born?'
    messages=model._messages(SimpleNamespace(question=question),[],None,{},[],[])
    example=messages[0]['content'].split('Example output:\n',1)[1].split('\nEnd example.',1)[0]
    raw=strict_object(example)
    plan,error=validate_plan(raw,question)
    assert not error
    rows=[fact(1,'Film A','Film A was directed by Person B.'),
          fact(2,'Person B','Person B was born in City C.')]
    bindings,errors=parse_bindings(raw['bind'],{r['global_id']:r for r in rows},question)
    assert not errors
    assert relation_gate(plan,raw,bindings,rows,question)['pass']
    assert not relation_gate(plan,raw,bindings,rows[:1],question)['pass']
