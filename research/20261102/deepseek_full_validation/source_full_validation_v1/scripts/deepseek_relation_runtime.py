"""Official DeepSeek backend for four matched relation-validation groups.
No client is created, secret read, or model loaded at import. Runtime loads only E5/FAISS locally.
"""
from __future__ import annotations
from concurrent.futures import Future
from pathlib import Path
import copy,hashlib,importlib.metadata,importlib.util,json,os,sqlite3,sys,threading,time,types
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from scripts.matched_e2e_runtime import BatchedRetriever,CorpusReader,RequestCache
from scripts.run_matched_end_to_end import make_pipeline,Item
from model.relation_mapped_drag import RelationMappedDRAG
from model.coverage_budget_drag import make_evidence_pool
from model.retrieval_reranking import rerank_e5_candidates
from model.response_control import extract_answer
BASE=ROOT/'research/20261030/relation_validation';LEGACY=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027'
METHODS=('DRAG-Full','DRAG-NoRetDebate','Relation-D','Relation-D-NoGate')
API_BASE='https://api.deepseek.com';API_MODEL='deepseek-flash'
FORMAT_VERSION='deepseek-messages-head-tail-v1';OVERHEAD_FIXED=64;OVERHEAD_PER_MESSAGE=8


def canonical(value):return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()
def file_hash(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_original():
    path=ROOT/'research/20261026/retrieval_stages/source_stage_D_schema_fixed/research/20261016/matched_e2e/original_drag.py'
    spec=importlib.util.spec_from_file_location('model._deepseek_relation_original',path);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module);return module.DebateAugmentedRAG


def api_configuration():
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env',override=True)
    key=os.environ.get('DEEPSEEK_API_KEY','').strip();base=os.environ.get('DEEPSEEK_BASE_URL',API_BASE).rstrip('/');model=os.environ.get('DEEPSEEK_MODEL',API_MODEL)
    if not key:raise RuntimeError('DEEPSEEK_API_KEY is missing; configure it through the secure form')
    if base!=API_BASE or model!=API_MODEL:raise RuntimeError('DeepSeek endpoint/model differs from the user-approved official configuration')
    return key,base,model


class PromptBudgetError(ValueError):pass


class DeepSeekTemplate:
    """Role-preserving estimator. Server usage, not this estimate, is authoritative."""
    is_chat=True;enable_chat=True
    def __init__(self,tokenizer,tokenizer_hashes):
        self.tokenizer=tokenizer;self.identity={'version':FORMAT_VERSION,'official_tokenizer_hashes':tokenizer_hashes,'extra_token_margin':{'fixed':OVERHEAD_FIXED,'per_message':OVERHEAD_PER_MESSAGE},'provider_chat_framing':'official offline estimator; not guaranteed identical to serving framing','truncation':'largest message content head/tail; roles and message order preserved; no controller truncation'}
    def get_string(self,**kw):return canonical(kw['messages'])
    def render(self,messages):return self.tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
    def estimate(self,messages):return len(self.tokenizer.encode(self.render(messages),add_special_tokens=False))+OVERHEAD_FIXED+OVERHEAD_PER_MESSAGE*len(messages)
    def prepare(self,messages,limit,allow_truncate):
        original=copy.deepcopy(messages);sent=copy.deepcopy(messages)
        if not sent or any(not isinstance(m,dict) or m.get('role') not in ('system','user','assistant') or not isinstance(m.get('content'),str) or not set(m)<= {'role','content','name'} for m in sent):raise ValueError('Only original text system/user/assistant messages are permitted')
        before=self.estimate(sent);changes=[]
        if before>limit and not allow_truncate:raise PromptBudgetError('Controller estimate exceeds its fixed input cap; candidate trimming must occur before generation')
        for _ in range(128):
            current=self.estimate(sent)
            if current<=limit:break
            tokenized=[self.tokenizer.encode(m['content'],add_special_tokens=False) for m in sent];index=max(range(len(sent)),key=lambda i:len(tokenized[i]));ids=tokenized[index]
            if len(ids)<=1:raise PromptBudgetError('Message framing alone exceeds the input cap')
            keep=max(1,len(ids)-max(16,current-limit+16));head=(keep+1)//2;tail=keep-head
            new_ids=ids[:head]+(ids[-tail:] if tail else [])
            sent[index]['content']=self.tokenizer.decode(new_ids,skip_special_tokens=False)
            changes.append({'message_index':index,'original_content_tokens':len(ids),'kept_head_tokens':head,'kept_tail_tokens':tail,'removed_token_interval':[head,len(ids)-tail]})
        else:raise PromptBudgetError('Shared content truncation did not converge')
        estimated=self.estimate(sent)
        if estimated>limit:raise PromptBudgetError('Prepared messages still exceed the input cap')
        return sent,{'original_messages':original,'sent_messages':copy.deepcopy(sent),'input_limit':limit,'estimate_original_with_margin':before,'estimate_sent_with_margin':estimated,'offline_chat_tokens_sent':estimated-OVERHEAD_FIXED-OVERHEAD_PER_MESSAGE*len(sent),'margin_tokens':OVERHEAD_FIXED+OVERHEAD_PER_MESSAGE*len(sent),'content_truncated':bool(changes),'truncation_steps':changes,'offline_chat_rendering':self.render(sent),'formatter_version':FORMAT_VERSION,'formatter_identity':copy.deepcopy(self.identity)}


class APIRequestFailure(RuntimeError):
    def __init__(self,event):
        self.event=event
        super().__init__('DeepSeek request failed: '+event.get('error_type','unknown')+'; usage_status='+event.get('usage_status','unknown'))


class DeepSeekGeneration:
    """Synchronous HTTP, shared in-flight futures, one attempt and a terminal-error latch."""
    def __init__(self,client,cache,identity,base_url=API_BASE,model=API_MODEL,max_in_flight=8):
        self.client=client;self.cache=cache;self.identity=identity;self.base_url=base_url;self.model=model;self.lock=threading.RLock();self.pending={};self.slots=threading.BoundedSemaphore(max_in_flight);self.fatal=None
        self.physical_calls=0;self.physical_tokens=0;self.physical_unknown_usage_calls=0;self.blocked_before_send_calls=0
    def parameters(self,messages,max_new_tokens,json_mode=False):
        parameters={'model':self.model,'messages':copy.deepcopy(messages),'temperature':0,'max_tokens':max_new_tokens,'stream':False,'extra_body':{'thinking':{'type':'disabled'}}}
        if json_mode:parameters['response_format']={'type':'json_object'}
        return parameters
    def key(self,messages,max_new_tokens,input_limit,json_mode=False):
        return digest({'kind':'deepseek-generation','identity':self.identity,'base_url':self.base_url,'parameters':self.parameters(messages,max_new_tokens,json_mode),'client_input_limit':input_limit})
    def _blocked(self,key,parameters):
        with self.lock:self.blocked_before_send_calls+=1;reason=self.fatal.get('error_type','terminal_error') if self.fatal else 'terminal_error'
        return {'key':key,'status':'error','error_type':'blocked_after_'+reason,'usage_status':'not_sent','http_request_sent':False,'prompt_tokens':0,'completion_tokens':0,'total_tokens':0,'finish_reason':'error','output':'','request_parameters':parameters,'base_url':self.base_url,'model_seed':None,'attempt':0}
    def _fatal(self,event):
        with self.lock:
            if self.fatal is None:self.fatal=copy.deepcopy(event)
        raise APIRequestFailure(event) from None
    def _call(self,key,parameters,input_limit):
        with self.slots:
            with self.lock:stopped=self.fatal is not None
            if stopped:raise APIRequestFailure(self._blocked(key,parameters))
            started=time.monotonic()
            with self.lock:self.physical_calls+=1
            base={'key':key,'base_url':self.base_url,'request_parameters':parameters,'http_request_sent':True,'model_seed':None,'max_new_tokens':parameters['max_tokens'],'attempt':1}
            try:
                response=self.client.chat.completions.create(**parameters)
                body=response if isinstance(response,dict) else response.model_dump(mode='json')
            except Exception as error:
                # Do not copy SDK exception text/headers: authentication errors may echo a key.
                with self.lock:self.physical_unknown_usage_calls+=1
                return self._fatal(dict(base,status='error',error_type=type(error).__name__,http_status=getattr(error,'status_code',None),usage_status='unknown',prompt_tokens=None,completion_tokens=None,total_tokens=None,finish_reason='error',output='',latency_seconds=time.monotonic()-started))
            usage=body.get('usage') if isinstance(body,dict) else None
            valid=isinstance(usage,dict) and all(type(usage.get(k)) is int and usage[k]>=0 for k in ('prompt_tokens','completion_tokens','total_tokens'))
            if not valid or usage['total_tokens']!=usage['prompt_tokens']+usage['completion_tokens']:
                with self.lock:self.physical_unknown_usage_calls+=1
                return self._fatal(dict(base,status='error',error_type='missing_or_inconsistent_usage',usage_status='unknown',prompt_tokens=None,completion_tokens=None,total_tokens=None,provider_usage=usage,finish_reason='error',output='',latency_seconds=time.monotonic()-started))
            with self.lock:self.physical_tokens+=usage['total_tokens']
            choices=body.get('choices') or []
            valid_choice=isinstance(choices,list) and bool(choices) and isinstance(choices[0],dict) and isinstance(choices[0].get('message'),dict)
            choice=choices[0] if valid_choice else {};message=choice.get('message') or {};details=usage.get('prompt_tokens_details') or {}
            if not isinstance(details,dict):details={}
            event=dict(base,status='completed',usage_status='known',provider_usage=usage,prompt_tokens=usage['prompt_tokens'],completion_tokens=usage['completion_tokens'],total_tokens=usage['total_tokens'],provider_model=body.get('model'),system_fingerprint=body.get('system_fingerprint'),provider_request_id=body.get('id'),provider_created=body.get('created'),prompt_cache_hit_tokens=usage.get('prompt_cache_hit_tokens',details.get('cached_tokens')),prompt_cache_miss_tokens=usage.get('prompt_cache_miss_tokens'),output=message.get('content') or '',finish_reason=choice.get('finish_reason'),latency_seconds=time.monotonic()-started)
            reasoning=usage.get('completion_tokens_details') or {}
            if not isinstance(reasoning,dict):reasoning={}
            violation=('api_input_cap_exceeded' if usage['prompt_tokens']>input_limit else 'api_output_cap_exceeded' if usage['completion_tokens']>parameters['max_tokens'] else 'unexpected_thinking_output' if reasoning.get('reasoning_tokens',0) or message.get('reasoning_content') else 'missing_or_invalid_choice' if not valid_choice else 'invalid_text_content' if message.get('content') is not None and not isinstance(message.get('content'),str) else None)
            if violation:return self._fatal(dict(event,status='error',error_type=violation))
            try:self.cache.put(key,event)
            except Exception:return self._fatal(dict(event,status='error',error_type='local_cache_write_failed_after_paid_response'))
            return event
    def request(self,messages,max_new_tokens=256,input_limit=4096,json_mode=False):
        if max_new_tokens not in (256,512):raise ValueError('Unfrozen output limit')
        parameters=self.parameters(messages,max_new_tokens,json_mode);key=self.key(messages,max_new_tokens,input_limit,json_mode)
        with self.lock:
            if key in self.pending:future=self.pending[key];hit=True;owner=False
            else:
                saved=self.cache.get(key);future=Future();self.pending[key]=future;hit=saved is not None;owner=saved is None
                if saved is not None:
                    if saved.get('status')!='completed' or saved.get('usage_status')!='known':future.set_exception(APIRequestFailure(dict(saved,status='error',error_type='invalid_local_cache_event',usage_status='unknown',prompt_tokens=None,completion_tokens=None,total_tokens=None)))
                    else:future.set_result(saved)
        if owner:
            try:future.set_result(self._call(key,parameters,input_limit))
            except APIRequestFailure as error:future.set_exception(error)
            except Exception:
                # A programming/local failure must not leave waiters blocked forever.
                event={'key':key,'status':'error','error_type':'local_generation_failure','usage_status':'unknown','prompt_tokens':None,'completion_tokens':None,'total_tokens':None,'finish_reason':'error','output':''}
                with self.lock:
                    if self.fatal is None:self.fatal=event
                future.set_exception(APIRequestFailure(event))
        try:event=copy.deepcopy(future.result())
        except APIRequestFailure as error:
            event=copy.deepcopy(error.event);event['local_cache_hit']=False;event['request_dedup_hit']=hit
            raise APIRequestFailure(event) from None
        event['local_cache_hit']=hit
        return event,hit
    def close(self):
        if callable(getattr(self.client,'close',None)):self.client.close()


class LegacyRetrievalLookup:
    def __init__(self,path):
        self.db=sqlite3.connect('file:'+str(path)+'?mode=ro',uri=True,check_same_thread=False);self.db.execute('PRAGMA query_only=ON');self.lock=threading.RLock()
    def get(self,key):
        with self.lock:row=self.db.execute('SELECT value FROM requests WHERE key=?',(key,)).fetchone()
        value=json.loads(row[0]) if row else None
        return value if isinstance(value,list) else None
    def close(self):self.db.close()


class Retrieval(BatchedRetriever):
    def __init__(self,model,index,reader,cache,contract,legacy_digest,legacy_lookup):
        self.legacy_digest=legacy_digest;self.legacy_lookup=legacy_lookup
        super().__init__(model,index,reader,cache,contract)
    def search(self,query,topk=3):
        key=hashlib.sha256((self.contract+f'retrieval_top{topk}:'+query).encode()).hexdigest()
        if self.cache.get(key) is None:
            oldkey=hashlib.sha256((self.legacy_digest+f'retrieval_top{topk}:'+query).encode()).hexdigest();old=self.legacy_lookup.get(oldkey)
            if old is not None:self.cache.put(key,old)
        return super().search(query,topk)
    def close(self):super().close();self.legacy_lookup.close()


def resource_identity(tokenizer_hashes,formatter_identity):
    assets=json.loads((BASE/'assets_sha256.json').read_text());assert assets['status']=='complete'
    selected={k:v for k,v in assets['files'].items() if k.startswith('wiki_corpus/') or (k.startswith('models/e5-base-v2/') and '/.cache/' not in k)}
    assert 'wiki_corpus/e5_flat_inner.index' in selected and 'wiki_corpus/wiki18_100w.jsonl' in selected
    for name,value in selected.items():
        st=Path(value['path']).stat();assert st.st_size==value['bytes'] and st.st_mtime_ns==value['mtime_ns'],'Retrieval asset changed: '+name
    old=json.loads((LEGACY/'comparison_contract.json').read_text())
    for group in ('encoder_files',):
        for value in old['runtime'][group].values():
            st=Path(value['path']).stat();assert st.st_size==value['bytes'] and st.st_mtime_ns==value['mtime_ns'],'Legacy encoder identity changed'
    for k in ('corpus','index'):
        value=old['runtime'][k];st=Path(value['path']).stat();assert st.st_size==value['bytes'] and st.st_mtime_ns==value['mtime_ns'],'Legacy retrieval source changed'
    retrieval={'kind':'exact-e5-wiki18','assets':{k:v['sha256'] for k,v in selected.items()},'encoder_max_sequence':128,'normalize_embeddings':True,'query_prefix':'query: ','faiss_threads':8}
    identity={'backend':'deepseek-official-chat-completions','base_url':API_BASE,'model':API_MODEL,'model_revision':'hosted alias; record response.model/system_fingerprint','temperature':0,'thinking':{'type':'disabled'},'model_seed':None,'answer_output_limit':256,'controller_output_limits':[256,512],'common_input_limit':4096,'controller_input_limit':3800,'formatter':formatter_identity,'tokenizer_hashes':tokenizer_hashes,'retrieval':retrieval,'local_generation_cache':'DeepSeek only; no Llama generation reuse','legacy_retrieval_cache_only':True,'sdk_max_retries':0,'max_concurrent_http_requests':8,'openai_sdk_version':importlib.metadata.version('openai'),'attempt_policy':'one HTTP attempt; terminal-error latch blocks queued sends; no semantic retry','unknown_cost':'explicit error/None, known usage subtotal counted separately'}
    return identity,digest(identity),old['cache_contract_sha256'],digest(retrieval)


class Runtime:
    def __init__(self,control_limit=256,cache_path=None,controller_json_mode=False,run_namespace=None):
        if control_limit not in (256,512):raise ValueError('Control limit must be frozen256or512')
        key,base,model=api_configuration()
        from transformers import AutoTokenizer
        from openai import OpenAI
        path=BASE/'tokenizer_deepseek';tokenizer_hashes={n:file_hash(path/n) for n in ('tokenizer.json','tokenizer_config.json')};tok=AutoTokenizer.from_pretrained(str(path),trust_remote_code=False,local_files_only=True)
        self.template=DeepSeekTemplate(tok,tokenizer_hashes);self.control_limit=control_limit;self.identity,self.digest,self.legacy,retrieval_digest=resource_identity(tokenizer_hashes,self.template.identity)
        self.controller_json_mode=controller_json_mode
        if run_namespace is not None:self.identity=dict(self.identity,run_namespace=run_namespace);self.digest=digest(self.identity)
        if controller_json_mode:self.controller_decoding={'backend':'deepseek-official-json-output','response_format':{'type':'json_object'},'schema_enforcement':'prompt and existing parser; provider JSON-schema enforcement unavailable'}
        self.cache=RequestCache(Path(cache_path) if cache_path is not None else BASE/'deepseek_requests.sqlite');client=OpenAI(api_key=key,base_url=base,max_retries=0,timeout=120)
        self.generation=DeepSeekGeneration(client,self.cache,self.identity,base,model)
        self.reader=CorpusReader(ROOT/'wiki_corpus/wiki18_100w.jsonl',ROOT/'tmp/matched_e2e/wiki18_offsets.npy')
        self.retrieval=Retrieval(ROOT/'models/e5-base-v2',ROOT/'wiki_corpus/e5_flat_inner.index',self.reader,self.cache,retrieval_digest,self.legacy,LegacyRetrievalLookup(LEGACY/'requests.sqlite'))
        self.original=load_original()
    def close(self):
        self.retrieval.close();self.reader.close();self.generation.close();self.cache.connection.close()


def run_question(method,row,runtime,controller_only=False):
    assert method in METHODS,'Unknown method'
    assert set(row)<= {'dataset','id','question','split'},'Online row contains labels/metadata'
    cls=runtime.original if method in ('DRAG-Full','DRAG-NoRetDebate') else RelationMappedDRAG
    p=make_pipeline(cls,row,runtime);p.gate_enabled=method!='Relation-D-NoGate';p.max_query_debate_rounds=0 if method=='DRAG-NoRetDebate' else 3;p.retrieval_candidate_topk=20 if method.startswith('Relation-') else 3;p.rerank_retrieval_candidates=method.startswith('Relation-');p.call_events=[];p.retrieval_events=[]
    for name in ('answer_stage_debate','_answer_stage_system_message','_answer_stage_debate_message','_answer_stage_moderator_message','_format_messages','format_query_pool','_format_reference'):setattr(p,name,types.MethodType(getattr(runtime.original,name),p))
    p._raw_prompt_tokens=types.MethodType(lambda self,messages:runtime.template.estimate(messages),p)
    def evidence_tokens(self,question,rows):
        pool=make_evidence_pool(question,rows)
        return len(runtime.template.tokenizer.encode(self.format_query_pool(pool),add_special_tokens=False)) if pool else 0
    p._evidence_tokens=types.MethodType(evidence_tokens,p)
    item=Item(row)
    def generate(self,messages):
        phase=self.phase;cap=runtime.control_limit if phase=='relation_controller' else 256;input_limit=3800 if phase=='relation_controller' else 4096
        # _format_messages remains the frozen helper; get_string stores structured roles.
        original_serialized=self._format_messages(messages);assert json.loads(original_serialized)==messages
        sent,formatting=runtime.template.prepare(messages,input_limit,allow_truncate=phase!='relation_controller')
        started=time.monotonic();failure=None
        options={'max_new_tokens':cap,'input_limit':input_limit}
        if phase=='relation_controller' and getattr(runtime,'controller_json_mode',False):options['json_mode']=True
        try:event,hit=runtime.generation.request(sent,**options)
        except APIRequestFailure as error:event=copy.deepcopy(error.event);hit=False;failure=error
        self.llm_call_count+=1;self.llm_attempt_count+=1;phase_index=sum(e['phase']==phase for e in self.call_events);role=('proponent','opponent','judge')[phase_index%3] if phase in ('response','retrieval_debate') else 'controller';actual='\n\n'.join(m['content'] for m in sent)
        evidence=item.output.get('Relation_Evidence',[]);visible=[r['global_id'] for r in evidence if r['sentence'] in actual];candidate_ids=[int(x) for m in sent for x in __import__('re').findall(r'(?m)^\[(\d+)\]',m['content'])] if phase=='relation_controller' else []
        self.call_events.append(dict(event,**formatting,input_truncated=formatting['content_truncated'],template_truncated=formatting['content_truncated'],call_id=f"{method}/{row['dataset']}/{row['id']}/{len(self.call_events)+1}",phase=phase,role=role,round=phase_index//3 if phase in ('response','retrieval_debate') else None,reused_physical_request=hit,request_elapsed_seconds=time.monotonic()-started,actual_sent_prompt=canonical(sent),visible_sentence_ids=visible,visible_candidate_ids=candidate_ids,visibility_kind='exact sentence substring in actual sent role content; not semantic entailment'))
        if failure:raise APIRequestFailure(self.call_events[-1]) from None
        return canonical(sent),event['output']
    def search(self,query):
        started=time.monotonic();self.retriever_call_count+=1
        try:
            hits,hit,key=runtime.retrieval.search(str(query),topk=self.retrieval_candidate_topk);selected=rerank_e5_candidates(row['question'],str(query),hits,3) if self.rerank_retrieval_candidates else hits[:3]
        except Exception as error:
            self.retrieval_events.append({'query':str(query),'topk':self.retrieval_candidate_topk,'status':'error','error_type':type(error).__name__,'elapsed_seconds':time.monotonic()-started});raise
        self.retrieval_events.append({'query':str(query),'key':key,'topk':self.retrieval_candidate_topk,'status':'completed','reused_physical_request':hit,'elapsed_seconds':time.monotonic()-started,'candidates':hits,'selected':selected});return selected
    p._generate_messages=types.MethodType(generate,p);p._search=types.MethodType(search,p);started=time.monotonic();error=None
    try:
        p.phase='retrieval_debate';pool=(runtime.original.query_stage_debate(p,item) if method in ('DRAG-Full','DRAG-NoRetDebate') else p.s2g_query_pool(item));item.update_output('QueryStage_QueryPool',pool)
        if not controller_only:p.phase='response';p.answer_stage_debate(item,pool)
        assert sum(c['phase']=='response' for c in p.call_events)==(0 if controller_only else 9)
        if method=='DRAG-NoRetDebate':assert len(p.retrieval_events)==1 and len(p.call_events)==(0 if controller_only else 9)
        if method.startswith('Relation-'):assert len(p.retrieval_events)<=4 and sum(c['phase']=='relation_controller' for c in p.call_events)<=4 and item.output['Coverage_Evidence_Tokens']<=900
    except Exception:
        import traceback
        error=traceback.format_exc()
    unknown=any(c.get('usage_status')=='unknown' for c in p.call_events)
    known={k:sum(c[k] for c in p.call_events if type(c.get(k)) is int) for k in ('prompt_tokens','completion_tokens','total_tokens')}
    return {'method':method,'dataset':row['dataset'],'id':row['id'],'split':row.get('split'),'question':row['question'],'question_sha256':hashlib.sha256(row['question'].encode()).hexdigest(),'status':'completed' if error is None else 'error','error':error,'prediction':None if controller_only else extract_answer(item.output.get('pred','Unknown'),row['dataset']),'llm_calls':len(p.call_events),'retrieval_calls':len(p.retrieval_events),'prompt_tokens':None if unknown else known['prompt_tokens'],'completion_tokens':None if unknown else known['completion_tokens'],'total_tokens':None if unknown else known['total_tokens'],'known_token_subtotals':known,'unknown_usage_calls':sum(c.get('usage_status')=='unknown' for c in p.call_events),'controller_only':controller_only,'shared_runtime_task_seconds':time.monotonic()-started,'calls':p.call_events,'retrieval_events':p.retrieval_events,'output':item.output}
