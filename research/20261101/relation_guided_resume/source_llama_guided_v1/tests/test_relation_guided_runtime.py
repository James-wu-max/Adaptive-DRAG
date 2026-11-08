"""Guidance contracts with no model loading or GPU access."""
import asyncio,hashlib,json,threading
from concurrent.futures import Future
from pathlib import Path
from types import SimpleNamespace
import pytest
from jsonschema import Draft202012Validator
from scripts.relation_validation_runtime import Generation,guided_decoding_contract,run_question,load_original

SCHEMA=json.loads(Path('research/20261101/relation_guided_resume/controller_schema.json').read_text())


@pytest.mark.parametrize('legacy_hit',[False,True])
def test_guided_cache_is_separate_and_plain_keys_stay_frozen(monkeypatch,legacy_hit):
    store={};g=Generation.__new__(Generation);g.tokenizer=SimpleNamespace(encode=lambda s:[1,2]);g.contract='native';g.legacy='legacy';g.pending={};g.lock=threading.Lock();g.loop=None
    g.cache=SimpleNamespace(get=lambda k:store.get(k),put=lambda k,v:store.__setitem__(k,v))
    oldkey=hashlib.sha256(('legacy'+json.dumps([1,2])).encode()).hexdigest()
    if legacy_hit:store[oldkey]={'key':oldkey,'output':'legacy'}
    generated=[]
    async def limited(key,prompt,ids,clipped,limit,schema=None):
        generated.append(schema);event={'key':key,'output':'new','guided_decoding':guided_decoding_contract(schema)};store[key]=event;return event
    g._limited=limited
    def schedule(coro,loop):
        f=Future();f.set_result(asyncio.run(coro));return f
    monkeypatch.setattr(asyncio,'run_coroutine_threadsafe',schedule)
    plain,hit=g.request('identical',256)
    expected=hashlib.sha256(('native'+json.dumps({'input_token_ids':[1,2],'max_new_tokens':256},sort_keys=True)).encode()).hexdigest()
    assert plain['key']==expected and hit is legacy_hit
    guided,hit=g.request('identical',256,guided_json=SCHEMA)
    assert not hit and guided['key']!=plain['key'] and guided['output']=='new'
    again,hit=g.request('identical',256,guided_json=SCHEMA)
    assert hit and again['key']==guided['key'] and generated[-1] is SCHEMA


@pytest.mark.parametrize('guided',[False,True])
def test_actual_sampling_params_and_usage_are_preserved(guided):
    captured=[];saved={};g=Generation.__new__(Generation)
    async def generate(inputs,params,key):
        captured.append(params)
        yield SimpleNamespace(outputs=[SimpleNamespace(text='{}',token_ids=[3],finish_reason='stop')])
    g.engine=SimpleNamespace(generate=generate);g.cache=SimpleNamespace(put=lambda k,v:saved.__setitem__(k,v));g.lock=threading.Lock();g.physical_calls=0;g.physical_tokens=0
    schema=SCHEMA if guided else None
    event=asyncio.run(g._limited('k','prompt',[1,2],False,512 if guided else 256,schema))
    params=captured[0]
    assert params.temperature==0 and params.top_p==1 and params.seed==2024
    assert params.max_tokens==(512 if guided else 256)
    assert (params.guided_decoding is not None) is guided
    if guided:assert params.guided_decoding.json==SCHEMA and params.guided_decoding.backend=='outlines'
    assert event['total_tokens']==3 and g.physical_calls==1 and g.physical_tokens==3


def test_schema_rejects_the_observed_binding_and_pointer_shapes():
    good={'pick':[1],'cover':{'r1':[1]},'bind':{'?x':['Alice',[1]]},'state':{'r1':'S'},'enough':True,'gap':None}
    validator=Draft202012Validator(SCHEMA);validator.validate(good)
    for changed in [dict(good,bind={'?x':'Alice'}),dict(good,pick=list(range(1,10))),dict(good,bind={'?x':['Alice','[1]']}),dict(good,state={'r1':'unsupported'})]:
        assert list(validator.iter_errors(changed))


@pytest.mark.parametrize('method',['Relation-D','Relation-D-NoGate'])
def test_guidance_applies_only_to_controller_and_all_nine_answers_remain_plain(method):
    class Tokenizer:
        def encode(self,text):return text.split()
        def decode(self,ids,skip_special_tokens=False):return ' '.join(ids)
    template=SimpleNamespace(tokenizer=Tokenizer(),is_chat=False,enable_chat=False,get_string=lambda **kw:json.dumps(kw['messages']))
    payload={'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None}
    options=[]
    def request(prompt,max_new_tokens=256,**kwargs):
        messages=json.loads(prompt);controller='You are one retrieval controller' in messages[0]['content'];options.append((controller,max_new_tokens,kwargs.get('guided_json')))
        output=json.dumps(payload) if controller else 'Yes';ids=template.tokenizer.encode(prompt);ct=len(template.tokenizer.encode(output))
        return {'key':str(len(options)),'prompt':prompt,'actual_prompt_token_ids':ids,'output':output,'prompt_tokens':len(ids),'completion_tokens':ct,'total_tokens':len(ids)+ct,'max_new_tokens':max_new_tokens,'finish_reason':'stop','input_truncated':False,'latency_seconds':0},False
    def search(query,topk=3):return [{'corpus_index':i,'rank':i+1,'score':1,'title':'Alice','contents':'Alice\nAlice is a scientist.'} for i in range(topk)],True,'retrieval'
    rt=SimpleNamespace(template=template,generation=SimpleNamespace(request=request),retrieval=SimpleNamespace(search=search),original=load_original(),control_limit=512,controller_schema=SCHEMA)
    row={'dataset':'StrategyQA','id':'guided','question':'Is Alice a scientist?','split':'format8'}
    result=run_question(method,row,rt)
    assert result['status']=='completed',result['error']
    assert len(options)==10 and options[0][0] and options[0][1:]==(512,SCHEMA)
    assert all(not control and cap==256 and schema is None for control,cap,schema in options[1:])
    assert sum(c['phase']=='response' for c in result['calls'])==9
