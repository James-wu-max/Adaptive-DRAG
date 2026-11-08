import json
from types import SimpleNamespace

from model.coverage_budget_drag import CoverageBudgetDRAG, fit_evidence_budget, make_evidence_pool
from scripts.run_matched_end_to_end import Item, run_variant
from model.drag import DebateAugmentedRAG


def rows():
    return [{'global_id':i,'corpus_index':1,'sentence_id':i-1,'title':'Alice',
             'sentence':text} for i,text in enumerate([
                 'Alice is a researcher.','Alice was born in York.','York is in England.'
             ],1)]


def test_coverage_groups_are_not_split_to_fill_a_small_budget():
    candidates=rows()
    chosen,dropped=fit_evidence_budget(candidates,[1,2,3],[[1],[2,3]],20,
                                       lambda evidence:10*len(evidence),True)
    assert [row['global_id'] for row in chosen]==[1]
    assert dropped==[[2,3]]
    ordinary,_=fit_evidence_budget(candidates,[1,2,3],[],20,
                                   lambda evidence:10*len(evidence),False)
    assert [row['global_id'] for row in ordinary]==[1,2]


def test_missing_coverage_metadata_falls_back_to_an_indivisible_selection():
    chosen,dropped=fit_evidence_budget(rows(),[1,2,3],[],20,
                                       lambda evidence:10*len(evidence),True)
    assert chosen==[] and dropped==[[1,2,3]]


def test_evidence_pool_keeps_verbatim_sentence_order_and_one_source_header():
    candidates=rows()
    pool=make_evidence_pool('Where was Alice born?',list(reversed(candidates)))
    documents=pool['Where was Alice born?']
    assert len(documents)==1 and documents[0]['corpus_index']==1
    assert documents[0]['contents']=='Alice\n'+'\n'.join(row['sentence'] for row in candidates)
    assert make_evidence_pool('Question',[])=={}


def test_judge_reads_only_retained_evidence_and_dropped_groups_block_sufficiency():
    controller=CoverageBudgetDRAG.__new__(CoverageBudgetDRAG)
    controller.max_s2g_retrieval_turns=1
    controller.evidence_token_budget=100
    controller.prompt_template=SimpleNamespace(tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    controller._search=lambda query:[{'corpus_index':1,'title':'Alice',
        'contents':'Alice\nAlice is a researcher. Alice was born in York.'}]
    controller._select_budgeted_evidence=lambda item,candidates,gaps,turn:(candidates[:1],[[2]],{})
    observed=[]
    def judge(item,evidence,turn):
        observed.append([row['sentence'] for row in evidence])
        return {'sufficient':True,'gap_items':[]},False
    controller._s2g_judge=judge
    item=Item({'id':'c','question':'Where was Alice born?'})
    pool=controller.s2g_query_pool(item)
    assert observed==[['Alice is a researcher.']]
    assert item.output['S2G_Final_Decision']['sufficient'] is False
    assert item.output['Coverage_Evidence_Tokens']<=100
    assert 'Alice was born in York.' not in str(pool)


def test_selector_trims_whole_candidates_before_prompt_truncation():
    controller=CoverageBudgetDRAG.__new__(CoverageBudgetDRAG)
    controller.max_selector_input_tokens=1000
    controller.evidence_token_budget=2000
    controller.prompt_template=SimpleNamespace(tokenizer=SimpleNamespace(encode=lambda text:text.split()),
        get_string=lambda **kwargs:json.dumps(kwargs['messages']))
    controller._generate_messages=lambda messages:(json.dumps(messages),
        '{"evidence global ids":[1],"coverage groups":[[1]]}')
    candidates=[dict(row, sentence='word '*500+'.') for row in rows()]
    item=Item({'id':'c','question':'What is Alice?'})
    selected,_,report=controller._select_budgeted_evidence(item,candidates,[],1)
    assert report['candidates_trimmed']>0
    assert report['raw_input_tokens']<=1000
    assert selected[0]['sentence']==candidates[0]['sentence']
    assert len(candidates)==3


def test_each_c_variant_keeps_all_nine_answer_debate_calls_and_the_hard_budget():
    from test_matched_e2e_pipeline import FakeGeneration,FakeRetrieval
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']),
                             tokenizer=SimpleNamespace(encode=lambda text:text.split()))
    runtime=SimpleNamespace(template=template,generation=FakeGeneration(),retrieval=FakeRetrieval())
    row={'dataset':'StrategyQA','id':'c','question':'Is Alice human?','golden_answers':['yes']}
    for variant,budget in [('Gap_DRAG_C_Plain900',900),('Gap_DRAG_C600',600),('Gap_DRAG_C900',900)]:
        result=run_variant(variant,row,runtime,DebateAugmentedRAG)
        assert result['status']=='completed',result['error']
        assert result['output']['Coverage_Evidence_Tokens']<=budget
        assert sum(event['phase']=='response' for event in result['generation_events'])==9
        assert result['total_tokens']==sum(event['total_tokens'] for event in result['generation_events'])
        assert all(event['candidate_topk']==20 for event in result['search_events'])
