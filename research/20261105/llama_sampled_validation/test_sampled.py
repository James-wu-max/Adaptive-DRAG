"""CPU-only baseline equivalence, failure accounting and real-tokenizer guidance checks."""
from pathlib import Path
from types import SimpleNamespace
import ast,json,sys,threading
import pytest
from jsonschema import Draft202012Validator
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import llama_runtime as rt
SCHEMA=json.loads((HERE/'controller_schema.json').read_text())
class Tokenizer:
    def encode(self,text):return list(text.encode())
    def decode(self,ids,skip_special_tokens=False):return bytes(ids).decode(errors='replace')
def fake_runtime(fail=False,contradiction=False):
    tok=Tokenizer();template=SimpleNamespace(tokenizer=tok,is_chat=False,enable_chat=False,get_string=lambda **kw:json.dumps(kw['messages']))
    class Generation:
        contract='CPU';tokenizer=tok
        def request(self,prompt,max_new_tokens=256,guided_json=None):
            if fail:raise RuntimeError('fake_engine_failure')
            key,ids,clip=rt.request_description(self,prompt,max_new_tokens,guided_json)
            payload={'pick':[1],'enough':True,'gap':{'target':'Alice','slot':'occupation','where':'search'} if contradiction else None}
            output=json.dumps(payload) if guided_json else 'The answer is: Yes.'
            e={'key':key,'prompt':prompt,'actual_prompt_token_ids':ids,'output':output,'prompt_tokens':len(ids),'completion_tokens':len(tok.encode(output)),'total_tokens':len(ids)+len(tok.encode(output)),'max_new_tokens':max_new_tokens,'attempt':1,'finish_reason':'stop','input_truncated':clip,'latency_seconds':0}
            if guided_json:e['guided_decoding']=rt.native.guided_decoding_contract(guided_json)
            return e,False
    def search(query,topk=3):return [{'corpus_index':i,'rank':i+1,'score':1.0,'title':'Alice','contents':'Alice\nAlice is a scientist.'} for i in range(topk)],False,'search'
    return SimpleNamespace(template=template,generation=Generation(),retrieval=SimpleNamespace(search=search),original=rt.native.load_original(),schema=SCHEMA,control_limit=512,guard_lock=threading.Lock(),fatal=False,unknown_keys=set(),cache=SimpleNamespace(get=lambda k:None))

@pytest.mark.parametrize('method',['DRAG-Full','DRAG-NoRetDebate'])
def test_baselines_keep_exact_native_prompts_and_all_nine_answers(method):
    row={'dataset':'HotpotQA','id':'synthetic','question':'Is Alice a scientist?','split':'CPU'}
    before=rt.native.run_question(method,row,fake_runtime());after=rt.run_question(method,row,fake_runtime())
    assert before['status']==after['status']=='completed',(before['error'],after['error'])
    assert before['prediction']==after['prediction'] and before['retrieval_calls']==after['retrieval_calls']
    fields=('prompt','actual_prompt_token_ids','output','max_new_tokens','role','round','phase')
    assert [[c[k] for k in fields] for c in before['calls']]==[[c[k] for k in fields] for c in after['calls']]
    assert sum(c['phase']=='response' for c in after['calls'])==9

def test_NoRelation_only_control_is_guided_with_fixed_512_and_nine_plain_answers():
    r=rt.run_question('NoRelation',{'dataset':'HotpotQA','id':'synthetic','question':'Is Alice a scientist?','split':'CPU'},fake_runtime())
    assert r['status']=='completed',r['error'];controls=[c for c in r['calls'] if c['phase']=='norelation_controller'];answers=[c for c in r['calls'] if c['phase']=='response']
    assert controls and all(c.get('guided_decoding') and c['max_new_tokens']==512 for c in controls)
    assert len(answers)==9 and all(not c.get('guided_decoding') and c['max_new_tokens']==256 for c in answers)
    assert r['total_tokens']==sum(c['total_tokens'] for c in r['calls']) and r['external_API_calls']==0

def test_contradictory_sufficiency_is_still_rejected_by_existing_guard():
    r=rt.run_question('NoRelation',{'dataset':'HotpotQA','id':'synthetic','question':'Is Alice a scientist?','split':'CPU'},fake_runtime(contradiction=True))
    assert r['status']=='completed',r['error']
    assert all(not t['enough_accepted'] and 'sufficient_gap_contradiction' in t['base_guard_reasons'] for t in r['output']['NoRelation_Trace'])

def test_engine_failure_preserves_unknown_usage_and_blocks_new_sends():
    runtime=fake_runtime(fail=True);row={'dataset':'HotpotQA','id':'synthetic','question':'Is Alice a scientist?','split':'CPU'}
    first=rt.run_question('DRAG-NoRetDebate',row,runtime);assert first['status']=='error' and first['total_tokens'] is None and first['unknown_usage_calls']==1
    assert first['calls'][0]['known_submitted_input_tokens']>0 and len(runtime.unknown_keys)==1
    second=rt.run_question('DRAG-NoRetDebate',row,runtime);assert second['status']=='error' and second['calls'][0]['usage_status']=='not_sent' and second['calls'][0]['attempt']==0

def test_online_gold_is_rejected():
    row={'dataset':'HotpotQA','id':'synthetic','question':'q','split':'CPU','golden_answers':['answer']}
    with pytest.raises(AssertionError):rt.run_question('NoRelation',row,fake_runtime())

def test_schema_limits_only_shape_not_semantic_sufficiency():
    validator=Draft202012Validator(SCHEMA);validator.validate({'pick':[1],'enough':True,'gap':{'target':'Alice','slot':'fact','where':'search'}})
    assert list(validator.iter_errors({'pick':list(range(1,10)),'enough':True,'gap':None}))
    assert list(validator.iter_errors({'pick':['1'],'enough':True,'gap':None}))

def test_new_execution_sources_compile_under_actual_interpreter():
    for p in HERE.glob('*.py'):compile(p.read_text(),str(p),'exec')

def test_real_Llama_tokenizer_accepts_complete_ordinary_JSON_on_CPU():
    import torch
    from transformers import AutoTokenizer
    from vllm.sampling_params import GuidedDecodingParams
    from vllm.model_executor.guided_decoding import get_local_guided_decoding_logits_processor
    tok=AutoTokenizer.from_pretrained(str(rt.ROOT/'models/Llama-3.1-8B-Instruct'),local_files_only=True)
    params=GuidedDecodingParams(json=SCHEMA,backend='outlines',whitespace_pattern='[ ]?')
    processor=get_local_guided_decoding_logits_processor(params,tok,None)
    ids=tok.encode('{"pick":[1],"enough":true,"gap":null}',add_special_tokens=False);prefix=[]
    for token in ids:
        scores=processor(prefix,torch.zeros(len(tok),dtype=torch.float32));assert torch.isfinite(scores[token]);prefix.append(token)
    scores=processor(prefix,torch.zeros(len(tok),dtype=torch.float32));assert torch.isfinite(scores[tok.eos_token_id])
