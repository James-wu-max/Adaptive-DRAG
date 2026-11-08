import json
from pathlib import Path
from types import SimpleNamespace

from scripts.run_matched_end_to_end import VARIANTS,run_variant,select_rows
from model.drag import DebateAugmentedRAG
from model.s2g_drag import build_s2g_query, parse_evidence_global_ids, parse_s2g_judge_output


class FakeGeneration:
    def request(self,prompt):
        messages=json.loads(prompt);system=messages[0]["content"].lower()
        if "merged retrieval controller" in system:
            output=json.dumps({"evidence global ids":[1],"coverage groups":[[1]],"sufficient":True,"gap items":[]})
        elif "qa/rag sufficiency judge" in system:
            output=json.dumps({"sufficient":True,"gap items":[]})
        elif "sentence-level evidence selector" in system:
            output=json.dumps({"evidence global ids":[1]})
        elif "classify the question" in system:
            output=json.dumps({"complexity":"uncertain","need_retrieval_debate":True})
        elif "judge whether the proposed answer" in system:
            output=json.dumps({"answer_supported":True,"evidence_conflict":False,"need_response_debate":False})
        elif "write minimal, answer-neutral retrieval proof plans" in system:
            output=json.dumps({"premises":[{"premise":"Alice is human","query":"Alice human"}]})
        elif "plan one follow-up search" in system:
            output=json.dumps({"anchor":"Alice","doc_id":"D100","sentence_id":0,"query":"Alice birthplace"})
        elif "output only the agent's name" in system:
            output="Proponent Agent 0"
        elif "control a response debate" in system:
            output=json.dumps({"action":"STOP","answer_supported":True,"unresolved_conflict":False,"stable":True})
        elif "evidence-grounded moderator" in system or "verify an answer" in system:
            output=json.dumps({"answer":"Yes","supported":True,"supporting_doc_ids":["Q1-D1"],"unresolved_conflict":False})
        elif "extract" in system:
            output=json.dumps({"supporting":[],"missing":[],"conflicts":[]})
        elif "critical thinker and debater" in system:
            output="Query Expansion: Alice human"
        elif "moderator in a debate competition" in system:
            output="Yes"
        else:output="The answer is: Yes."
        return {"key":"fake","output":output,"prompt_tokens":10,"completion_tokens":5,
                "total_tokens":15,"latency_seconds":0,"finish_reason":"stop","input_truncated":False},False


class FakeRetrieval:
    def search(self,query,topk=3):
        return [{"corpus_index":100+i,"rank":i+1,"score":1-i*0.1,"title":f"Title{i}",
                 "contents":f'"Title{i}"\nAlice is a human. Alice was born in York.'} for i in range(topk)],False,"search"


def test_all_variants_execute_full_pipeline_and_charge_shared_prefix():
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw["messages"]),
                             tokenizer=SimpleNamespace(encode=lambda text,**kw:list(range(len(text.split())))))
    runtime=SimpleNamespace(template=template,generation=FakeGeneration(),retrieval=FakeRetrieval())
    row={"dataset":"StrategyQA","id":"one","question":"Is Alice human?","golden_answers":["yes"]}
    results={name:run_variant(name,row,runtime,DebateAugmentedRAG) for name in VARIANTS}
    assert all(r["status"]=="completed" for r in results.values()),{k:v["error"] for k,v in results.items() if v["status"]!="completed"}
    assert all(r["em"]==1 for r in results.values())
    assert results["Original_DRAG"]["llm_calls"]==12
    assert results["Notes_Fixed1"]["llm_calls"]==7
    assert results["Notes_Fixed1"]["retriever_calls"]==1
    assert results["Notes_Fixed3"]["llm_calls"]==13
    assert results["Naive_Notes_Fixed1"]["llm_calls"]==4
    assert results["S2G_DRAG"]["llm_calls"]==12
    assert results["S2G_DRAG"]["retriever_calls"]==1
    assert results["S2G_DRAG"]["output"]["S2G_Final_Decision"]["sufficient"] is True


def test_s2g_judge_fails_closed_on_conflicting_sufficiency_and_gaps():
    decision = parse_s2g_judge_output(
        '{"sufficient":true,"gap items":[{"category":"relation","target":"A","slot":"B","description":"missing link"}]}'
    )
    assert decision["sufficient"] is False
    assert decision["gap_items"][0]["target"] == "A"


def test_s2g_query_uses_structured_target_and_slot_and_skips_duplicates():
    question = "Who was the scientist's spouse?"
    gaps = [
        {"category":"relation","target":"Scientist","slot":"spouse name","description":"Find the spouse name."},
        {"category":"attribute","target":"Spouse","slot":"nationality","description":"Find nationality."},
    ]
    first = build_s2g_query(question, gaps)
    assert first == question + " Scientist spouse name"
    assert build_s2g_query(question, gaps, [first]) == question + " Spouse nationality"


def test_s2g_evidence_pointer_parser_validates_ids():
    assert parse_evidence_global_ids(
        '{"evidence global ids":[3,1,3,99,"2"]}', 3, max_selected=2
    ) == [3, 1]
    assert parse_evidence_global_ids("not JSON", 3) is None


def test_select_rows_supports_new_matched_benchmarks():
    source = [
        {"dataset":"TriviaQA","id":"t0"},
        {"dataset":"2wiki","id":"w0"},
        {"dataset":"TriviaQA","id":"t1"},
        {"dataset":"2wiki","id":"w1"},
    ]
    rows,datasets=select_rows(source,2)
    assert datasets == ["TriviaQA","2wiki"]
    assert [(r["dataset"],r["id"]) for r in rows] == [
        ("TriviaQA","t0"),("TriviaQA","t1"),("2wiki","w0"),("2wiki","w1")
    ]


def test_gap_queries_are_grounded_and_try_description_after_duplicate():
    from model.gap_controlled_drag import build_gap_query
    gap = {'target':'Alice', 'slot':'birthplace', 'description':'Alice born in which city'}
    assert build_gap_query("Where was Alice's birthplace?", [gap]) == 'Alice birthplace'
    assert build_gap_query('Who is Alice?', [gap], ['Alice birthplace']) == gap['description']
    assert build_gap_query('Who is Alice?', [gap], ['Alice birthplace', gap['description']]) is None
    gap['target'] = 'Unverified Bob'
    assert build_gap_query('Who is Alice?', [gap]) == 'Who is Alice? birthplace'


def test_gap_controller_preserves_original_answer_debate_and_counts_all_calls():
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']))
    runtime=SimpleNamespace(template=template,generation=FakeGeneration(),retrieval=FakeRetrieval())
    row={'dataset':'StrategyQA','id':'gap','question':'Is Alice human?','golden_answers':['yes']}
    result=run_variant('Gap_DRAG_A',row,runtime,DebateAugmentedRAG)
    assert result['status']=='completed', result['error']
    assert result['llm_calls']==11  # No empty-context judge; 2 retrieval + 9 debate calls.
    assert result['total_tokens']==sum(e['total_tokens'] for e in result['generation_events'])
    assert sum(e['phase']=='response' for e in result['generation_events'])==9
    assert result['output']['Gap_Retrieval_Status']=='sufficient'
    assert 'S2G_Judge_Turn0_Output' not in result['output']
    assert result['search_events'][0]['query']==row['question']


def test_gap_controller_keeps_new_passages_with_same_title():
    from model.gap_controlled_drag import GapControlledDRAG
    from scripts.run_matched_end_to_end import Item
    controller=GapControlledDRAG.__new__(GapControlledDRAG)
    controller.max_s2g_retrieval_turns=2
    passages=iter([
        [{'corpus_index':1,'title':'Alice','contents':'Alice\nAlice is a scientist.'}],
        [{'corpus_index':2,'title':'Alice','contents':'Alice\nAlice was born in York.'}],
    ])
    controller._search=lambda query:next(passages)
    controller._select_gap_evidence=lambda item,candidates,gaps,turn:candidates[:1]
    def judge(item,evidence,turn):
        return {'sufficient':len(evidence)==2,'gap_items':[] if len(evidence)==2 else [
            {'target':'Alice','slot':'birthplace','description':'Alice born in which city'}]},False
    controller._s2g_judge=judge
    item=Item({'id':'a','question':'Where was Alice born?'})
    pool=controller.s2g_query_pool(item)
    assert len(pool)==2
    assert [row['corpus_index'] for row in item.output['S2G_Evidence_Context']]==[1,2]
    assert item.output['Gap_Retrieval_Status']=='sufficient'


def test_gap_controller_revisits_unselected_sentences_and_marks_budget_exhaustion():
    from model.gap_controlled_drag import GapControlledDRAG
    from scripts.run_matched_end_to_end import Item
    controller=GapControlledDRAG.__new__(GapControlledDRAG)
    controller.max_s2g_retrieval_turns=2
    controller._search=lambda query:[{
        'corpus_index':1,'title':'Alice','contents':'Alice\nAlice is human. Alice was born in York.'}]
    controller._select_gap_evidence=lambda item,candidates,gaps,turn:candidates[:1]
    controller._s2g_judge=lambda item,evidence,turn:({'sufficient':False,'gap_items':[
        {'target':'Alice','slot':'birthplace','description':'Alice born city'}]},False)
    item=Item({'id':'a','question':'Where was Alice born?'})
    controller.s2g_query_pool(item)
    assert [row['sentence_id'] for row in item.output['S2G_Evidence_Context']]==[0,1]
    assert item.output['Gap_Retrieval_Status']=='budget_exhausted'
    assert item.output['S2G_Final_Decision']['sufficient'] is False


def test_gap_controller_stall_is_never_treated_as_sufficient():
    from model.gap_controlled_drag import GapControlledDRAG
    from scripts.run_matched_end_to_end import Item
    controller=GapControlledDRAG.__new__(GapControlledDRAG)
    controller._search=lambda query:[]
    controller._s2g_judge=lambda item,evidence,turn:({'sufficient':False,'gap_items':[]},False)
    item=Item({'id':'a','question':'Where was Alice born?'})
    assert controller.s2g_query_pool(item)=={}
    assert item.output['Gap_Retrieval_Status']=='stalled'
    assert item.output['S2G_Final_Decision']['sufficient'] is False


def test_stage_b_controls_keep_three_final_sources_and_charge_the_same_debate():
    template=SimpleNamespace(get_string=lambda **kw:json.dumps(kw['messages']))
    runtime=SimpleNamespace(template=template,generation=FakeGeneration(),retrieval=FakeRetrieval())
    row={'dataset':'StrategyQA','id':'b','question':'Is Alice human?','golden_answers':['yes']}
    for variant in ['Original_DRAG_Dense20','Gap_DRAG_B_Dense20','Gap_DRAG_B']:
        result=run_variant(variant,row,runtime,DebateAugmentedRAG)
        assert result['status']=='completed',result['error']
        assert all(event['candidate_topk']==20 for event in result['search_events'])
        assert all(len(event['candidate_indices'])==20 for event in result['search_events'])
        assert all(len(event['selected_indices'])==3 for event in result['search_events'])
        assert sum(event['phase']=='response' for event in result['generation_events'])==9


def test_stage_b_local_reranking_can_promote_an_explicit_entity_and_attribute():
    from model.retrieval_reranking import rerank_e5_candidates
    hits=[{'corpus_index':i,'rank':i,'score':1/i,'title':'Unrelated page',
           'contents':'Generic facts about a different person.'} for i in range(1,21)]
    hits[3]={'corpus_index':4,'rank':4,'score':.25,'title':'Alice',
             'contents':'Alice\nAlice was born in York.'}
    chosen=rerank_e5_candidates('Where was Alice born?','Alice birthplace',hits)
    assert chosen[0]['corpus_index']==4
    assert len(chosen)==3
    assert hits[3]['rank']==4
    assert 'fused_score' not in hits[3]


def test_stage_b_empty_lexical_signal_keeps_dense_order():
    from model.retrieval_reranking import rerank_e5_candidates
    hits=[{'corpus_index':i,'rank':i,'title':'Other','contents':'Elsewhere'} for i in range(1,6)]
    assert rerank_e5_candidates('Alice','Alice birthplace',hits)==hits[:3]
