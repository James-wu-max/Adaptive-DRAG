import json
from types import SimpleNamespace

from model.drag import DebateAugmentedRAG
from model.merged_coverage_drag import MergedCoverageDRAG
from scripts.run_matched_end_to_end import Item,run_variant


def controller(report):
    instance=MergedCoverageDRAG.__new__(MergedCoverageDRAG)
    instance._merged_report=report
    def forbidden(messages):raise AssertionError('A separate judge generation is forbidden')
    instance._generate_messages=forbidden
    return instance


def report(**updates):
    value={'output':json.dumps({'sufficient':True,'gap items':[]}),
           'pointer_fallback':False,'proposed_ids':[1],'retained_ids':[1]}
    value.update(updates)
    return value


def test_merged_controller_keeps_nine_answer_calls_with_only_one_control_generation():
    from test_matched_e2e_pipeline import FakeGeneration,FakeRetrieval
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']),
                             tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    runtime=SimpleNamespace(template=template,generation=FakeGeneration(),retrieval=FakeRetrieval())
    row={'dataset':'StrategyQA','id':'d','question':'Is Alice human?','golden_answers':['yes']}
    result=run_variant('Gap_DRAG_D900',row,runtime,DebateAugmentedRAG)
    assert result['status']=='completed',result['error']
    assert result['llm_calls']==10
    assert sum(event['phase']=='response' for event in result['generation_events'])==9
    assert sum(event['phase']=='coverage_selector' for event in result['generation_events'])==1
    assert not any(event['phase']=='coverage_judge' for event in result['generation_events'])
    assert result['output']['Merged_Controller_Turn1']['accepted_decision']['sufficient'] is True
    assert result['output']['Coverage_Evidence_Tokens']<=900
    assert result['total_tokens']==sum(event['total_tokens'] for event in result['generation_events'])


def test_valid_selected_evidence_can_be_sufficient_without_another_generation():
    instance=controller(report());item=Item({'id':'d','question':'Question'})
    decision,forced=instance._s2g_judge(item,[{'sentence':'A fact.'}],1)
    assert decision['sufficient'] is True and not forced
    assert item.output['Merged_Controller_Turn1']['standalone_judge_generation_calls']==0


def test_dropped_selected_sentence_invalidates_merged_sufficiency():
    instance=controller(report(proposed_ids=[1,2],retained_ids=[1]));item=Item({'id':'d','question':'Question'})
    decision,_=instance._s2g_judge(item,[{'sentence':'Only the first fact remains.'}],1)
    assert decision['sufficient'] is False and decision['gap_items']
    assert 'selected_evidence_removed_by_budget' in item.output['Merged_Controller_Turn1']['guard_reasons']


def test_pointer_parse_fallback_cannot_claim_sufficiency():
    instance=controller(report(pointer_fallback=True));item=Item({'id':'d','question':'Question'})
    decision,_=instance._s2g_judge(item,[{'sentence':'A fallback sentence.'}],1)
    assert decision['sufficient'] is False
    assert 'untrusted_selected_pointers' in item.output['Merged_Controller_Turn1']['guard_reasons']


def test_empty_retained_evidence_fails_closed():
    instance=controller(report(proposed_ids=[],retained_ids=[]));item=Item({'id':'d','question':'Question'})
    decision,forced=instance._s2g_judge(item,[],1)
    assert decision['sufficient'] is False and forced


def test_contradictory_merged_gap_output_remains_insufficient():
    output=json.dumps({'sufficient':True,'gap items':[{'category':'relation','target':'Alice','slot':'birthplace','description':'missing birthplace'}]})
    instance=controller(report(output=output));item=Item({'id':'d','question':'Question'})
    decision,_=instance._s2g_judge(item,[{'sentence':'Alice exists.'}],1)
    assert decision['sufficient'] is False and decision['gap_items'][0]['target']=='Alice'


def test_reused_controller_clears_a_previous_questions_gap_decision():
    old_output=json.dumps({'sufficient':False,'gap items':[{
        'category':'relation','target':'Alice','slot':'parent','description':'previous question gap'}]})
    instance=controller(report(output=old_output))
    instance._search=lambda query:[]
    instance.prompt_template=SimpleNamespace(tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    item=Item({'id':'next','question':'Where was Bob born?'})
    assert instance.s2g_query_pool(item)=={}
    assert instance._merged_report=={}
    assert item.output['S2G_Final_Decision']['gap_items'][0]['target']==''


def test_real_snake_case_controller_schema_preserves_pointers_and_follows_gaps():
    from test_matched_e2e_pipeline import FakeGeneration,FakeRetrieval
    class SnakeGeneration(FakeGeneration):
        turns=0
        def request(self,prompt):
            event,hit=super().request(prompt)
            if 'merged retrieval controller' in prompt:
                self.turns+=1
                selected=1 if self.turns==1 else 2
                event['output']=json.dumps({'evidence_global_ids':[selected], 'coverage_groups':[[selected]],
                    'sufficient':self.turns>1,'gap_items':[] if self.turns>1 else [{
                        'category':'attribute','target':'Alice','slot':'birthplace',
                        'description':'Alice birthplace city'}]})
            return event,hit
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']),
                             tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    runtime=SimpleNamespace(template=template,generation=SnakeGeneration(),retrieval=FakeRetrieval())
    row={'dataset':'StrategyQA','id':'snake','question':'Is Alice human?','golden_answers':['yes']}
    result=run_variant('Gap_DRAG_D900',row,runtime,DebateAugmentedRAG)
    assert result['status']=='completed',result['error']
    assert result['retriever_calls']==2 and result['llm_calls']==11
    assert result['search_events'][1]['query']=='Alice birthplace'
    assert result['output']['S2G_Final_Decision']['sufficient'] is True
    for turn in (1,2):
        selected=result['output'][f'Coverage_Selector_Turn{turn}']
        assert selected['pointer_fallback'] is False
        assert selected['coverage_group_fallback'] is False
        assert 'evidence_global_ids' in json.loads(selected['raw_output'])
        assert selected['retained_ids']==[turn]
    assert sum(event['phase']=='response' for event in result['generation_events'])==9
    assert not any(event['phase']=='coverage_judge' for event in result['generation_events'])
    assert result['total_tokens']==sum(event['total_tokens'] for event in result['generation_events'])


def test_controller_key_normalization_rejects_conflicting_aliases():
    instance=MergedCoverageDRAG.__new__(MergedCoverageDRAG)
    output=json.dumps({'evidence global ids':[1],'evidence_global_ids':[2],
                       'sufficient':True,'gap_items':[]})
    assert json.loads(instance._selector_output(output))=={}
    assert instance._raw_controller_output==output


def test_controller_snake_case_contradictory_gaps_cannot_claim_sufficiency():
    instance=MergedCoverageDRAG.__new__(MergedCoverageDRAG)
    output=json.dumps({'evidence_global_ids':[1],'coverage_groups':[[1]],'sufficient':True,
                      'gap_items':[{'target':'Alice','slot':'parent'}]})
    instance._merged_report=report(output=instance._selector_output(output))
    decision,_=instance._s2g_judge(Item({'id':'conflict','question':'Question'}),[{'sentence':'Alice exists.'}],1)
    assert decision['sufficient'] is False and decision['gap_items'][0]['target']=='Alice'


def test_raw_pointers_removed_by_sentence_cap_cannot_support_sufficiency():
    from test_matched_e2e_pipeline import FakeGeneration,FakeRetrieval
    class TooManyPointers(FakeGeneration):
        def request(self,prompt):
            event,hit=super().request(prompt)
            if 'merged retrieval controller' in prompt:
                event['output']=json.dumps({'evidence_global_ids':list(range(1,10)),
                    'coverage_groups':[list(range(1,10))],'sufficient':True,'gap_items':[]})
            return event,hit
    class NineCandidates(FakeRetrieval):
        def search(self,query,topk=3):
            hits,reused,key=super().search(query,topk)
            for hit in hits:hit['contents']+=' Alice is an adult.'
            return hits,reused,key
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']),
                             tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    runtime=SimpleNamespace(template=template,generation=TooManyPointers(),retrieval=NineCandidates())
    row={'dataset':'StrategyQA','id':'cap','question':'Is Alice human?','golden_answers':['yes']}
    result=run_variant('Gap_DRAG_D900',row,runtime,DebateAugmentedRAG)
    assert result['status']=='completed',result['error']
    report=result['output']['Coverage_Selector_Turn1']
    assert len(report['retained_ids'])==8 and report['raw_pointer_mismatch'] is True
    decision=result['output']['Merged_Controller_Turn1']
    assert decision['accepted_decision']['sufficient'] is False
    assert 'raw_selected_pointers_invalid_or_removed_by_sentence_limit' in decision['guard_reasons']
