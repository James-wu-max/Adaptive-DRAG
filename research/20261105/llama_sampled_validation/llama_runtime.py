"""Local Llama adapter: frozen methods/answers, fresh cache, ordinary-control JSON only."""
from pathlib import Path
import hashlib,json,threading,time,types,sys
ROOT=Path('/public/home/25wumingwei/ADRAG/Adaptive DRAG');sys.path.insert(0,str(ROOT))
import scripts.relation_validation_runtime as native
from scripts.relation_llama_runtime import require_resources
from scripts.matched_e2e_runtime import CorpusReader,RequestCache
from scripts.run_matched_end_to_end import make_pipeline,Item
from flashrag.prompt import PromptTemplate
from model.norelation_controller import NoRelationDRAG
from model.retrieval_reranking import rerank_e5_candidates
from model.response_control import extract_answer
BASE=ROOT/'research/20261105/llama_sampled_validation'
METHODS=('NoRelation','DRAG-Full','DRAG-NoRetDebate')

def request_description(g,prompt,limit,schema=None):
    ids=g.tokenizer.encode(prompt);clipped=len(ids)>4096
    if clipped:ids=ids[:2048]+ids[-2048:]
    assert len(ids)+limit<=4352
    c={'input_token_ids':ids,'max_new_tokens':limit}
    if schema is not None:c['guided_decoding']=native.guided_decoding_contract(schema)
    return hashlib.sha256((g.contract+json.dumps(c,sort_keys=True)).encode()).hexdigest(),ids,clipped

class Runtime:
    def __init__(self):
        require_resources();identity,_,legacy=native.cache_identity()
        self.schema=json.loads((BASE/'controller_schema.json').read_text())
        self.identity=dict(identity,run_namespace='llama_norelation_500x2_v1_20261105',controller_guidance_scope='NoRelation norelation_controller only',controller_guidance=native.guided_decoding_contract(self.schema))
        self.digest=hashlib.sha256(json.dumps(self.identity,sort_keys=True).encode()).hexdigest();self.legacy=legacy
        self.cache=RequestCache(BASE/'requests.sqlite')
        self.template=PromptTemplate({'framework':'hf','generator_max_input_len':4096,'generator_model_path':str(ROOT/'models/Llama-3.1-8B-Instruct'),'generator_model':'llama3-8B-instruct'})
        print(json.dumps({'stage':'loading_local_Llama','backend':'local vLLM','API_calls':0}),flush=True)
        self.generation=native.Generation(ROOT/'models/Llama-3.1-8B-Instruct',self.cache,self.digest,legacy)
        print(json.dumps({'stage':'loading_local_E5_FAISS'}),flush=True)
        self.reader=CorpusReader(ROOT/'wiki_corpus/wiki18_100w.jsonl',ROOT/'tmp/matched_e2e/wiki18_offsets.npy')
        self.retrieval=native.Retrieval(ROOT/'models/e5-base-v2',ROOT/'wiki_corpus/e5_flat_inner.index',self.reader,self.cache,self.digest,legacy)
        self.original=native.load_original();self.control_limit=512;self.guard_lock=threading.Lock();self.fatal=False;self.unknown_keys=set()
    def close(self):
        self.retrieval.close();self.reader.close();self.generation.close();self.cache.connection.close()

def run_question(method,row,rt,controller_only=False):
    assert not controller_only,'This experiment always preserves all nine answers'
    assert method in METHODS and set(row)=={'dataset','id','question','split'}
    ordinary=method=='NoRelation';p=make_pipeline(NoRelationDRAG if ordinary else rt.original,row,rt)
    p.max_query_debate_rounds=0 if method=='DRAG-NoRetDebate' else 3;p.retrieval_candidate_topk=20 if ordinary else 3;p.call_events=[];p.retrieval_events=[]
    for name in ('answer_stage_debate','_answer_stage_system_message','_answer_stage_debate_message','_answer_stage_moderator_message','_format_messages','format_query_pool','_format_reference'):setattr(p,name,types.MethodType(getattr(rt.original,name),p))
    item=Item(row)
    def generate(self,messages):
        tok=rt.template.tokenizer;phase=self.phase;control=phase=='norelation_controller';limit=512 if control else 256;schema=rt.schema if control else None
        raw=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True) if rt.template.is_chat and rt.template.enable_chat else '\n\n'.join(m['content'] for m in messages)
        prompt=self._format_messages(messages)
        if control:assert len(tok.encode(raw))<=3800 and len(tok.encode(prompt))<=3800
        g=rt.generation;key,ids,clipped=request_description(g,prompt,limit,schema);started=time.monotonic();failure=None
        phase_index=sum(c['phase']==phase for c in self.call_events);role=('proponent','opponent','judge')[phase_index%3] if phase in ('response','retrieval_debate') else 'controller'
        with rt.guard_lock:blocked=rt.fatal and rt.cache.get(key) is None
        if blocked:
            event={'key':key,'prompt':prompt,'actual_prompt_token_ids':ids,'output':'','status':'error','usage_status':'not_sent','prompt_tokens':0,'completion_tokens':0,'total_tokens':0,'max_new_tokens':limit,'attempt':0,'finish_reason':'error','input_truncated':clipped,'error_type':'blocked_after_local_engine_failure'};hit=False;failure=RuntimeError('Local engine terminal-error latch')
        else:
            try:
                options={'max_new_tokens':limit}
                if control:options['guided_json']=schema
                event,hit=g.request(prompt,**options);assert event['key']==key;event=dict(event,status='completed',usage_status='known')
            except Exception as error:
                with rt.guard_lock:rt.fatal=True;rt.unknown_keys.add(key)
                event={'key':key,'prompt':prompt,'actual_prompt_token_ids':ids,'output':'','status':'error','usage_status':'unknown','prompt_tokens':None,'completion_tokens':None,'total_tokens':None,'known_submitted_input_tokens':len(ids),'max_new_tokens':limit,'attempt':1,'finish_reason':'error','input_truncated':clipped,'error_type':type(error).__name__};hit=False;failure=error
        self.llm_call_count+=1;self.llm_attempt_count+=1
        actual=tok.decode(ids,skip_special_tokens=False);evidence=item.output.get('NoRelation_Evidence',[])
        self.call_events.append(dict(event,call_id=f"{method}/{row['dataset']}/{row['id']}/{len(self.call_events)+1}",phase=phase,role=role,round=phase_index//3 if phase in ('response','retrieval_debate') else None,reused_physical_request=hit,local_cache_hit=hit,request_elapsed_seconds=time.monotonic()-started,actual_sent_prompt=actual,raw_rendered_tokens=len(tok.encode(raw)),formatted_tokens=len(tok.encode(prompt)),raw_rendered_prompt=raw,visible_sentence_ids=[s['global_id'] for s in evidence if s['sentence'] in actual],input_limit=3800 if control else 4096,template_truncated=raw!=prompt and len(tok.encode(raw))>len(tok.encode(prompt)),backend='local-vllm0.6.6.post1',model='Llama-3.1-8B-Instruct',API_request_sent=False))
        if failure is not None:raise RuntimeError('Local generation failed; original error type recorded') from None
        return prompt,event['output']
    def search(self,query):
        started=time.monotonic();topk=20 if ordinary else 3;hits,hit,key=rt.retrieval.search(str(query),topk=topk);selected=rerank_e5_candidates(row['question'],str(query),hits,3) if ordinary else hits[:3]
        self.retriever_call_count+=1;self.retrieval_events.append({'query':str(query),'key':key,'topk':topk,'reused_physical_request':hit,'elapsed_seconds':time.monotonic()-started,'candidates':hits,'selected':selected});return selected
    p._generate_messages=types.MethodType(generate,p);p._search=types.MethodType(search,p);started=time.monotonic();error=None
    try:
        p.phase='retrieval_debate';pool=p.s2g_query_pool(item) if ordinary else rt.original.query_stage_debate(p,item);item.update_output('QueryStage_QueryPool',pool)
        p.phase='response';p.answer_stage_debate(item,pool)
        assert sum(c['phase']=='response' for c in p.call_events)==9
        if ordinary:assert len(p.retrieval_events)<=4 and sum(c['phase']=='norelation_controller' for c in p.call_events)<=4 and item.output['Coverage_Evidence_Tokens']<=900
        if method=='DRAG-NoRetDebate':assert len(p.retrieval_events)==1 and len(p.call_events)==9
    except Exception:
        import traceback
        error=traceback.format_exc()
        with rt.guard_lock:rt.fatal=True
    unknown=sum(c.get('usage_status')=='unknown' for c in p.call_events);known={k:sum(c[k] for c in p.call_events if type(c.get(k)) is int) for k in ('prompt_tokens','completion_tokens','total_tokens')}
    return {'method':method,'dataset':row['dataset'],'id':row['id'],'question':row['question'],'question_sha256':hashlib.sha256(row['question'].encode()).hexdigest(),'split':row['split'],'status':'completed' if error is None else 'error','error':error,'prediction':extract_answer(item.output.get('pred','Unknown'),row['dataset']),'llm_calls':len(p.call_events),'retrieval_calls':len(p.retrieval_events),**{k:None if unknown else known[k] for k in known},'known_token_subtotals':known,'unknown_usage_calls':unknown,'shared_runtime_task_seconds':time.monotonic()-started,'calls':p.call_events,'retrieval_events':p.retrieval_events,'output':item.output,'backend':'local-Llama','external_API_calls':0}
