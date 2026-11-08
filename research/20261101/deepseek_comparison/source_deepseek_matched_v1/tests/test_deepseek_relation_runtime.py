"""CPU fake-client tests only; no credential files or authenticated/provider calls."""
import copy,json,threading,time
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest
import scripts.deepseek_relation_runtime as api


class MemoryCache:
    def __init__(self):self.values={};self.lock=threading.RLock();self.puts=0
    def get(self,key):
        with self.lock:return copy.deepcopy(self.values.get(key))
    def put(self,key,value):
        with self.lock:self.values[key]=copy.deepcopy(value);self.puts+=1


class CharacterTokenizer:
    def encode(self,text,**kw):return [ord(c) for c in text]
    def decode(self,ids,**kw):return ''.join(chr(c) for c in ids)
    def apply_chat_template(self,messages,tokenize=False,add_generation_prompt=True):
        text=''.join('<'+m['role']+'>'+m['content']+'</'+m['role']+'>' for m in messages)
        if add_generation_prompt:text+='<assistant>'
        return self.encode(text) if tokenize else text


def template():return api.DeepSeekTemplate(CharacterTokenizer(),{'tokenizer.json':'synthetic-tokenizer'})


def response(prompt=123,completion=7,content='Yes',**updates):
    value={'id':'synthetic-response','model':'deepseek-flash','created':123,
           'system_fingerprint':'synthetic-backend','usage':{'prompt_tokens':prompt,
           'completion_tokens':completion,'total_tokens':prompt+completion,
           'prompt_cache_hit_tokens':10,'prompt_cache_miss_tokens':prompt-10},
           'choices':[{'finish_reason':'stop','message':{'role':'assistant','content':content}}]}
    value.update(updates);return value


class FakeClient:
    def __init__(self,answer=None,callback=None):
        self.answer=response() if answer is None else answer;self.callback=callback;self.calls=[];self.lock=threading.Lock();self.closed=False
        self.chat=SimpleNamespace(completions=SimpleNamespace(create=self.create))
    def create(self,**kwargs):
        with self.lock:self.calls.append(copy.deepcopy(kwargs))
        return self.callback(kwargs) if self.callback else copy.deepcopy(self.answer)
    def close(self):self.closed=True


def generator(client=None,cache=None,**kw):
    return api.DeepSeekGeneration(client or FakeClient(),cache or MemoryCache(),{'formatter':{'version':'unit-test'}},**kw)


def messages(text='Hello'):return [{'role':'system','content':'You are helpful.'},{'role':'user','content':text}]


def test_api_parameters_are_official_non_thinking_and_have_no_seed():
    client=FakeClient();g=generator(client);event,hit=g.request(messages(),256)
    assert client.calls==[{'model':'deepseek-flash','messages':messages(),'temperature':0,
                         'max_tokens':256,'stream':False,'extra_body':{'thinking':{'type':'disabled'}}}]
    assert 'seed' not in client.calls[0]
    assert event['prompt_tokens']==123 and event['total_tokens']==130 and not hit
    assert event['provider_model']=='deepseek-flash' and event['system_fingerprint']=='synthetic-backend'
    assert event['prompt_cache_hit_tokens']==10 and event['prompt_cache_miss_tokens']==113
    assert g.physical_calls==1 and g.physical_tokens==130


def test_local_cache_preserves_authoritative_usage_and_is_charged_logically():
    client=FakeClient();g=generator(client)
    first,a=g.request(messages());second,b=g.request(messages())
    assert a is False and b is True and len(client.calls)==1
    assert first['total_tokens']+second['total_tokens']==260
    assert g.physical_tokens==130 and second['usage_status']=='known'


def test_cache_key_includes_caps_messages_roles_and_formatter_identity():
    g=generator();key=g.key(messages(),256,4096)
    assert key!=g.key(messages(),512,4096)
    assert key!=g.key(messages('different'),256,4096)
    assert key!=g.key([{'role':'user','content':'You are helpful.'},{'role':'user','content':'Hello'}],256,4096)
    assert key!=g.key(messages(),256,3800)
    other=api.DeepSeekGeneration(FakeClient(),MemoryCache(),{'formatter':{'version':'different'}})
    assert key!=other.key(messages(),256,4096)


def test_unknown_usage_is_none_fatal_and_never_validly_cached():
    cache=MemoryCache();client=FakeClient(response(usage=None));g=generator(client,cache)
    with pytest.raises(api.APIRequestFailure) as err:g.request(messages())
    event=err.value.event
    assert event['usage_status']=='unknown' and event['total_tokens'] is None
    assert g.physical_calls==g.physical_unknown_usage_calls==1 and g.physical_tokens==0
    assert not cache.values
    with pytest.raises(api.APIRequestFailure) as blocked:g.request(messages('another'))
    assert blocked.value.event['usage_status']=='not_sent' and blocked.value.event['total_tokens']==0
    assert len(client.calls)==1


def test_actual_input_cap_violation_keeps_known_cost_and_blocks_further_sends():
    client=FakeClient(response(prompt=4200));g=generator(client)
    with pytest.raises(api.APIRequestFailure) as err:g.request(messages(),input_limit=4096)
    assert err.value.event['error_type']=='api_input_cap_exceeded'
    assert err.value.event['usage_status']=='known' and err.value.event['total_tokens']==4207
    assert g.physical_tokens==4207 and g.physical_unknown_usage_calls==0
    with pytest.raises(api.APIRequestFailure):g.request(messages('blocked'))
    assert len(client.calls)==1


def test_provider_output_cap_and_unexpected_thinking_are_errors_with_actual_cost():
    for answer,code in [(response(completion=300),'api_output_cap_exceeded'),
                        (response(usage={'prompt_tokens':123,'completion_tokens':7,'total_tokens':130,
                                         'completion_tokens_details':{'reasoning_tokens':2}}),'unexpected_thinking_output')]:
        g=generator(FakeClient(answer))
        with pytest.raises(api.APIRequestFailure) as err:g.request(messages(),256)
        assert err.value.event['error_type']==code
        assert err.value.event['usage_status']=='known'
        assert g.physical_tokens==answer['usage']['total_tokens']


def test_provider_error_never_echoes_sdk_secret_text_or_retries():
    class Rejected(Exception):status_code=401
    secret='sk-DO-NOT-LOG-THIS-SYNTHETIC-KEY'
    def fail(kwargs):raise Rejected('Incorrect API key provided: '+secret)
    client=FakeClient(callback=fail);g=generator(client)
    with pytest.raises(api.APIRequestFailure) as err:g.request(messages())
    assert secret not in str(err.value) and secret not in json.dumps(err.value.event)
    assert err.value.event['http_status']==401 and len(client.calls)==1


def test_invalid_choice_keeps_received_usage_instead_of_zero_or_unknown():
    g=generator(FakeClient(response(choices=[])))
    with pytest.raises(api.APIRequestFailure) as err:g.request(messages())
    assert err.value.event['usage_status']=='known' and err.value.event['total_tokens']==130
    assert g.physical_tokens==130 and g.physical_unknown_usage_calls==0


def test_same_request_future_dedup_has_no_global_lock_deadlock():
    entered=threading.Event();release=threading.Event()
    def call(kwargs):
        entered.set();assert release.wait(3);return response()
    client=FakeClient(callback=call);g=generator(client)
    with ThreadPoolExecutor(max_workers=12) as pool:
        jobs=[pool.submit(g.request,messages()) for _ in range(12)]
        assert entered.wait(2);release.set();results=[f.result(timeout=4) for f in jobs]
    assert len(client.calls)==1 and g.physical_calls==1
    assert sum(not hit for _,hit in results)==1
    assert sum(x['total_tokens'] for x,_ in results)==12*130


def test_terminal_latch_blocks_distinct_queued_requests_before_spending_more():
    client=FakeClient(response(usage=None));g=generator(client,max_in_flight=1)
    def attempt(i):
        try:g.request(messages('question'+str(i)))
        except api.APIRequestFailure as error:return error.event
    with ThreadPoolExecutor(max_workers=10) as pool:events=list(pool.map(attempt,range(10)))
    assert len(client.calls)==1 and g.physical_calls==1
    assert sum(e['usage_status']=='unknown' for e in events)==1
    assert sum(e['usage_status']=='not_sent' for e in events)==9


def test_shared_formatter_preserves_roles_order_and_content_head_tail():
    t=template();original=[{'role':'system','content':'Keep these instructions.'},
        {'role':'user','content':'START '+('middle '*900)+' END'},
        {'role':'assistant','content':'Earlier answer.'}]
    sent,info=t.prepare(original,4096,True)
    assert [m['role'] for m in sent]==[m['role'] for m in original]
    assert sent[0]==original[0] and sent[2]==original[2]
    assert sent[1]['content'].startswith('START ') and sent[1]['content'].endswith(' END')
    assert t.estimate(sent)<=4096 and info['content_truncated']
    assert original[1]['content'].count('middle')==900
    assert info['truncation_steps'][0]['removed_token_interval'][0]>0


def test_controller_never_silently_truncates_and_uses_margin_in_candidate_budget():
    t=template();raw=messages('x'*4000)
    with pytest.raises(api.PromptBudgetError):t.prepare(raw,3800,False)
    small=messages('tiny');sent,info=t.prepare(small,3800,False)
    assert sent==small and not info['content_truncated']
    assert info['margin_tokens']==64+8*len(small)
    assert info['estimate_sent_with_margin']==len(t.tokenizer.encode(t.render(small)))+info['margin_tokens']


def test_official_tokenizer_asset_smoke_check_is_offline_only():
    from transformers import AutoTokenizer
    path=api.BASE/'tokenizer_deepseek';tok=AutoTokenizer.from_pretrained(str(path),trust_remote_code=False,local_files_only=True)
    assert tok.encode('Hello!',add_special_tokens=False)==[19923,3]
    assert api.file_hash(path/'tokenizer.json')=='89085f12ef79460ac5f66d1119325ddfc694b4ab209d80bbd81d35f081dc9614'
    t=api.DeepSeekTemplate(tok,{'tokenizer.json':api.file_hash(path/'tokenizer.json')})
    assert t.estimate(messages())<4096


def test_legacy_lookup_can_only_return_retrieval_lists(tmp_path):
    import sqlite3
    path=tmp_path/'legacy.sqlite'
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE requests (key TEXT PRIMARY KEY,value TEXT)')
        db.executemany('INSERT INTO requests VALUES (?,?)',[('generation',json.dumps({'output':'old Llama answer'})),('retrieval',json.dumps([{'corpus_index':1}]))])
    lookup=api.LegacyRetrievalLookup(path)
    assert lookup.get('generation') is None
    assert lookup.get('retrieval')==[{'corpus_index':1}]
    with pytest.raises(sqlite3.OperationalError):lookup.db.execute("INSERT INTO requests VALUES ('x','[]')")
    lookup.close()


def test_configuration_replacement_prioritizes_dotenv_without_reading_real_secrets(monkeypatch):
    import dotenv
    called=[]
    monkeypatch.setattr(dotenv,'load_dotenv',lambda path,override:called.append((path,override)))
    monkeypatch.setattr(api.os,'environ',{})
    with pytest.raises(RuntimeError,match='missing'):api.api_configuration()
    api.os.environ.update({'DEEPSEEK_API_KEY':'synthetic','DEEPSEEK_BASE_URL':api.API_BASE,'DEEPSEEK_MODEL':api.API_MODEL})
    assert api.api_configuration()==('synthetic',api.API_BASE,api.API_MODEL)
    assert all(override is True for _,override in called)
    api.os.environ['DEEPSEEK_BASE_URL']='https://unapproved.invalid'
    with pytest.raises(RuntimeError,match='configuration'):api.api_configuration()


def runtime(client=None,control_limit=512):
    t=template();cache=MemoryCache();g=api.DeepSeekGeneration(client or FakeClient(),cache,{'formatter':t.identity})
    class R:
        physical_queries=0
        def search(self,query,topk=3):
            return [{'corpus_index':i,'rank':i+1,'score':1-i*.01,'title':'Alice',
                     'contents':'Alice\nAlice is a scientist with UNIQUE_EVIDENCE_TOKEN.'} for i in range(topk)],True,'synthetic-retrieval'
    return SimpleNamespace(template=t,generation=g,retrieval=R(),control_limit=control_limit,original=api.load_original())


def test_all_four_methods_preserve_frozen_nine_answers_and_information_asymmetry():
    def answer(kwargs):
        system=kwargs['messages'][0]['content']
        if 'You are one retrieval controller' in system:
            value={'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
                   'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None}
            text=json.dumps(value)
        elif "output only the agent's name" in system.lower():text='Proponent Agent 0'
        else:text='Yes'
        return response(prompt=100,completion=10,content=text)
    rt=runtime(FakeClient(callback=answer));row={'dataset':'StrategyQA','id':'four','question':'Is Alice a scientist?','split':'FORMAT20'}
    results=[api.run_question(m,row,rt) for m in api.METHODS]
    for result in results:
        assert result['status']=='completed',result['error']
        assert sum(c['phase']=='response' for c in result['calls'])==9
        assert result['total_tokens']==sum(c['total_tokens'] for c in result['calls'])
        assert all(c['request_parameters']['extra_body']=={'thinking':{'type':'disabled'}} for c in result['calls'])
        assert all(c['request_parameters']['max_tokens']==256 for c in result['calls'] if c['phase']=='response')
        assert all(c['estimate_sent_with_margin']<=c['input_limit'] for c in result['calls'])
        first=[c for c in result['calls'] if c['phase']=='response']
        assert 'UNIQUE_EVIDENCE_TOKEN' in '\n'.join(m['content'] for m in first[0]['sent_messages'])
        assert 'UNIQUE_EVIDENCE_TOKEN' not in '\n'.join(m['content'] for m in first[1]['sent_messages'])
        assert first[0]['role']=='proponent' and first[1]['role']=='opponent' and first[2]['role']=='judge'
    full,no_ret,relation,off=results
    assert full['llm_calls']==12 and no_ret['llm_calls']==9 and no_ret['retrieval_calls']==1
    assert relation['llm_calls']==off['llm_calls']==10
    assert relation['calls'][0]['sent_messages']==off['calls'][0]['sent_messages']
    assert relation['calls'][0]['request_parameters']['max_tokens']==off['calls'][0]['request_parameters']['max_tokens']==512
    assert off['calls'][0]['reused_physical_request'] is True
    with pytest.raises(AssertionError,match='labels'):api.run_question('Relation-D',row|{'golden_answers':['yes']},rt)


def test_unknown_usage_in_runner_is_explicit_none_not_zero():
    rt=runtime(FakeClient(response(usage=None)))
    row={'dataset':'StrategyQA','id':'failure','question':'Is Alice a scientist?'}
    result=api.run_question('DRAG-NoRetDebate',row,rt)
    assert result['status']=='error' and result['unknown_usage_calls']==1
    assert result['total_tokens'] is result['prompt_tokens'] is result['completion_tokens'] is None
    assert result['known_token_subtotals']['total_tokens']==0 and rt.generation.physical_unknown_usage_calls==1
    assert 'missing_or_inconsistent_usage' in result['error']


def test_known_budget_failure_in_runner_still_charges_received_tokens():
    rt=runtime(FakeClient(response(prompt=5000)))
    result=api.run_question('DRAG-NoRetDebate',{'dataset':'StrategyQA','id':'cap','question':'Is Alice a scientist?'},rt)
    assert result['status']=='error' and result['total_tokens']==5007
    assert result['unknown_usage_calls']==0 and rt.generation.physical_tokens==5007



def test_frozen_system_only_query_moderator_is_preserved_without_role_rewriting():
    t=template();raw=[{'role':'system','content':'Question and evidence. Output only the agent name.'}]
    sent,info=t.prepare(raw,4096,True)
    assert sent==raw and len(sent)==1 and sent[0]['role']=='system'
    assert info['original_messages']==raw and not info['content_truncated']
    client=FakeClient();g=generator(client)
    g.request(sent,256)
    assert client.calls[0]['messages']==raw


def test_json_mode_is_explicit_in_parameters_and_cache_identity():
    client=FakeClient();g=generator(client)
    ordinary,first=g.request(messages(),256)
    structured,second=g.request(messages(),256,json_mode=True)
    again,third=g.request(messages(),256,json_mode=True)
    assert not first and not second and third
    assert ordinary['key']!=structured['key']==again['key']
    assert 'response_format' not in client.calls[0]
    assert client.calls[1]['response_format']=={'type':'json_object'}
    assert len(client.calls)==2


def test_api_json_mode_only_for_relation_controls_not_original_or_answers():
    def answer(kwargs):
        system=kwargs['messages'][0]['content']
        if 'You are one retrieval controller' in system:
            text=json.dumps({'need':[['r1','Alice','occupation','scientist']],'paths':[['r1']],
                'pick':[1],'cover':{'r1':[1]},'bind':{},'state':{'r1':'S'},'enough':True,'gap':None})
        elif "output only the agent's name" in system.lower():text='Proponent Agent 0'
        else:text='Yes'
        return response(prompt=100,completion=10,content=text)
    rt=runtime(FakeClient(callback=answer));rt.controller_json_mode=True
    row={'dataset':'StrategyQA','id':'json-scoped','question':'Is Alice a scientist?','split':'format8'}
    for method in ('DRAG-Full','Relation-D'):
        r=api.run_question(method,row,rt);assert r['status']=='completed',r['error']
        assert sum(c['phase']=='response' for c in r['calls'])==9
        for c in r['calls']:
            assert bool(c['request_parameters'].get('response_format'))==(c['phase']=='relation_controller')
            assert c['request_parameters']['model']=='deepseek-flash'


def test_dedicated_driver_keeps_two_groups_and_three_stages(monkeypatch,tmp_path):
    import scripts.run_deepseek_relation_comparison as driver
    observed=[];closed=[]
    rt=SimpleNamespace(identity={'backend':'deepseek'},controller_decoding={'response_format':{'type':'json_object'}},close=lambda:closed.append(True))
    monkeypatch.setattr(driver,'resources',lambda:{'gpu_free_mb':5000,'memory_available_gib':100})
    captured=[]
    monkeypatch.setattr(api,'Runtime',lambda **kw:(captured.append(kw) or rt))
    monkeypatch.setattr(driver.shared,'hashes',lambda:{})
    def stage(runtime,split,methods,directory,only,workers):
        observed.append((split,tuple(methods),only))
        records=[{'status':'completed','calls':[],'output':{}} for _ in range(20)] if only else []
        return records,{'errors':0}
    monkeypatch.setattr(driver.shared,'run_stage',stage)
    monkeypatch.setattr(driver.sys,'argv',['run_deepseek_relation_comparison.py','--output-dir',str(tmp_path)])
    assert driver.main()==0 and closed==[True]
    assert observed==[('format20',('Relation-D',),True),('format8',('DRAG-Full','Relation-D'),False),('pilot80',('DRAG-Full','Relation-D'),False)]
    assert captured[0]['controller_json_mode'] and captured[0]['control_limit']==512
    assert '20261101/deepseek_comparison/requests.sqlite' in str(captured[0]['cache_path'])
