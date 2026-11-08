"""Native shared runtime for the frozen Relation-D validation protocol."""
from __future__ import annotations
import asyncio,hashlib,importlib.util,json,os,sqlite3,sys,threading,time,types
from concurrent.futures import Future
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'scripts'))
from scripts.matched_e2e_runtime import AsyncGeneration,BatchedRetriever,CorpusReader,RequestCache
from scripts.run_matched_end_to_end import make_pipeline,Item
from model.relation_mapped_drag import RelationMappedDRAG
from model.retrieval_reranking import rerank_e5_candidates
from model.response_control import extract_answer
from flashrag.prompt import PromptTemplate
BASE=ROOT/'research/20261030/relation_validation'
LEGACY=ROOT/'experiments/retrieval_stage_D_schema_fixed_100x4_20261027'
METHODS=('DRAG-Full','DRAG-NoRetDebate','Relation-D','Relation-D-NoGate')


def load_original():
    path=ROOT/'research/20261026/retrieval_stages/source_stage_D_schema_fixed/research/20261016/matched_e2e/original_drag.py'
    spec=importlib.util.spec_from_file_location('model._relation_original',path);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module);return module.DebateAugmentedRAG


def cache_identity():
    assets=json.loads((BASE/'assets_sha256.json').read_text());assert assets['status']=='complete'
    old=json.loads((LEGACY/'comparison_contract.json').read_text())
    for mapname in ('model_files','encoder_files'):
        for f in old['runtime'][mapname].values():
            st=Path(f['path']).stat();assert st.st_size==f['bytes'] and st.st_mtime_ns==f['mtime_ns'],f['path']
    for key in ('model','generation_config','corpus','index','samples'):
        f=old['runtime'][key];st=Path(f['path']).stat();assert st.st_size==f['bytes'] and st.st_mtime_ns==f['mtime_ns'],key
    identity={'assets':{k:v['sha256'] for k,v in assets['files'].items()},'backend':'vllm0.6.6.post1','dtype':'half','temperature':0,'top_p':1,'seed':2024,'max_input':4096,'max_model_len':4352,'encoder_max_sequence':128,'threads':8}
    digest=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    return identity,digest,old['cache_contract_sha256']


def guided_decoding_contract(schema):
    if schema is None:return None
    return {'backend':'outlines','schema_sha256':hashlib.sha256(json.dumps(schema,sort_keys=True).encode()).hexdigest(),'whitespace_pattern':'[ ]?'}


class Generation(AsyncGeneration):
    def __init__(self,path,cache,digest,legacy):
        self.legacy=legacy;super().__init__(path,cache,digest)

    async def _limited(self,key,prompt,ids,clipped,limit,guided_json=None):
        from vllm import SamplingParams
        options={}
        if guided_json is not None:
            from vllm.sampling_params import GuidedDecodingParams
            options['guided_decoding']=GuidedDecodingParams(json=guided_json,backend='outlines',whitespace_pattern='[ ]?')
        params=SamplingParams(temperature=0,top_p=1,max_tokens=limit,seed=2024,**options);started=time.monotonic();last=None
        async for result in self.engine.generate({'prompt_token_ids':ids},params,key):last=result
        output=last.outputs[0]
        event={'key':key,'prompt':prompt,'actual_prompt_token_ids':ids,'output':output.text,'prompt_tokens':len(ids),'completion_tokens':len(output.token_ids),'total_tokens':len(ids)+len(output.token_ids),'max_new_tokens':limit,'latency_seconds':time.monotonic()-started,'finish_reason':output.finish_reason,'input_truncated':clipped,'attempt':1}
        if guided_json is not None:event['guided_decoding']=guided_decoding_contract(guided_json)
        await asyncio.to_thread(self.cache.put,key,event)
        with self.lock:self.physical_calls+=1;self.physical_tokens+=event['total_tokens']
        return event

    def request(self,prompt,max_new_tokens=256,guided_json=None):
        ids=self.tokenizer.encode(prompt);clipped=len(ids)>4096
        if clipped:ids=ids[:2048]+ids[-2048:]
        assert len(ids)+max_new_tokens<=4352
        request_contract={'input_token_ids':ids,'max_new_tokens':max_new_tokens}
        if guided_json is not None:request_contract['guided_decoding']=guided_decoding_contract(guided_json)
        key=hashlib.sha256((self.contract+json.dumps(request_contract,sort_keys=True)).encode()).hexdigest()
        with self.lock:
            if key in self.pending:future=self.pending[key];hit=True
            else:
                saved=self.cache.get(key)
                if saved is None and max_new_tokens==256 and guided_json is None:
                    legacy_key=hashlib.sha256((self.legacy+json.dumps(ids)).encode()).hexdigest();saved=self.cache.get(legacy_key)
                    if saved is not None:
                        saved=dict(saved,key=key,source_legacy_key=legacy_key,max_new_tokens=256);self.cache.put(key,saved)
                hit=saved is not None
                if saved is not None:future=Future();future.set_result(saved)
                else:future=asyncio.run_coroutine_threadsafe(self._limited(key,prompt,ids,clipped,max_new_tokens,guided_json),self.loop)
                self.pending[key]=future
        event=dict(future.result());event['prompt']=prompt;event['actual_prompt_token_ids']=ids
        return event,hit


class Retrieval(BatchedRetriever):
    def __init__(self,model,index,reader,cache,digest,legacy):
        self.legacy=legacy;super().__init__(model,index,reader,cache,digest)

    def search(self,query,topk=3):
        key=hashlib.sha256((self.contract+f'retrieval_top{topk}:'+query).encode()).hexdigest()
        if self.cache.get(key) is None:
            old=hashlib.sha256((self.legacy+f'retrieval_top{topk}:'+query).encode()).hexdigest();saved=self.cache.get(old)
            if saved is not None:self.cache.put(key,saved)
        return super().search(query,topk)


class Runtime:
    def __init__(self,control_limit=256):
        self.identity,self.digest,self.legacy=cache_identity();self.control_limit=control_limit
        cachepath=BASE/'requests.sqlite'
        if not cachepath.exists():
            with sqlite3.connect('file:'+str(LEGACY/'requests.sqlite')+'?mode=ro',uri=True) as src,sqlite3.connect(cachepath) as dst:src.backup(dst)
        self.cache=RequestCache(cachepath);self.template=PromptTemplate({'framework':'hf','generator_max_input_len':4096,'generator_model_path':str(ROOT/'models/Llama-3.1-8B-Instruct'),'generator_model':'llama3-8B-instruct'})
        print(json.dumps({'stage':'loading_native_model'}),flush=True);self.generation=Generation(ROOT/'models/Llama-3.1-8B-Instruct',self.cache,self.digest,self.legacy)
        print(json.dumps({'stage':'loading_exact_index_and_encoder'}),flush=True);self.reader=CorpusReader(ROOT/'wiki_corpus/wiki18_100w.jsonl',ROOT/'tmp/matched_e2e/wiki18_offsets.npy');self.retrieval=Retrieval(ROOT/'models/e5-base-v2',ROOT/'wiki_corpus/e5_flat_inner.index',self.reader,self.cache,self.digest,self.legacy)
        self.original=load_original()

    def close(self):self.retrieval.close();self.reader.close();self.generation.close()


def run_question(method,row,runtime,controller_only=False):
    assert set(row)<= {'dataset','id','question','split'},'Online row contains labels/metadata'
    cls=runtime.original if method in ('DRAG-Full','DRAG-NoRetDebate') else RelationMappedDRAG
    p=make_pipeline(cls,row,runtime);p.gate_enabled=method!='Relation-D-NoGate';p.max_query_debate_rounds=0 if method=='DRAG-NoRetDebate' else 3
    p.retrieval_candidate_topk=20 if method.startswith('Relation-') else 3
    p.rerank_retrieval_candidates=method.startswith('Relation-');p.call_events=[];p.retrieval_events=[]
    # Bind precisely the frozen original answer helpers in all four groups.
    for name in ('answer_stage_debate','_answer_stage_system_message','_answer_stage_debate_message','_answer_stage_moderator_message','_format_messages','format_query_pool','_format_reference'):
        setattr(p,name,types.MethodType(getattr(runtime.original,name),p))
    def generate(self,messages):
        tok=runtime.template.tokenizer
        raw=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True) if runtime.template.is_chat and runtime.template.enable_chat else '\n\n'.join(m['content'] for m in messages)
        prompt=self._format_messages(messages);limit=runtime.control_limit if self.phase=='relation_controller' else 256
        if self.phase=='relation_controller':assert len(tok.encode(raw))<=3800
        options={'max_new_tokens':limit}
        if self.phase=='relation_controller' and getattr(runtime,'controller_schema',None) is not None:options['guided_json']=runtime.controller_schema
        started=time.monotonic();event,hit=runtime.generation.request(prompt,**options)
        self.llm_call_count+=1;self.llm_attempt_count+=1
        actual=tok.decode(event['actual_prompt_token_ids'],skip_special_tokens=False)
        phase_index=sum(e['phase']==self.phase for e in self.call_events)
        role=('proponent','opponent','judge')[phase_index%3] if self.phase in ('response','retrieval_debate') else 'controller'
        evidence=item.output.get('Relation_Evidence',[])
        visible=[e['global_id'] for e in evidence if e['sentence'] in actual]
        self.call_events.append(dict(event,call_id=f"{method}/{row['dataset']}/{row['id']}/{len(self.call_events)+1}",role=role,round=phase_index//3 if self.phase in ('response','retrieval_debate') else None,actual_sent_prompt=actual,visible_sentence_ids=visible,phase=self.phase,reused_physical_request=hit,request_elapsed_seconds=time.monotonic()-started,raw_rendered_prompt=raw,raw_rendered_tokens=len(tok.encode(raw)),formatted_tokens=len(tok.encode(prompt)),template_truncated=raw!=prompt and len(tok.encode(raw))>len(tok.encode(prompt)),truncation_rule='shared PromptTemplate then head2048+tail2048 if still over4096'))
        return prompt,event['output']
    def search(self,query):
        started=time.monotonic();topk=self.retrieval_candidate_topk;hits,hit,key=runtime.retrieval.search(str(query),topk=topk)
        selected=rerank_e5_candidates(row['question'],str(query),hits,3) if self.rerank_retrieval_candidates else hits[:3]
        self.retriever_call_count+=1;self.retrieval_events.append({'query':str(query),'key':key,'topk':topk,'reused_physical_request':hit,'elapsed_seconds':time.monotonic()-started,'candidates':hits,'selected':selected})
        return selected
    p._generate_messages=types.MethodType(generate,p);p._search=types.MethodType(search,p)
    item=Item(row);started=time.monotonic();error=None
    try:
        p.phase='retrieval_debate'
        pool=(runtime.original.query_stage_debate(p,item) if method in ('DRAG-Full','DRAG-NoRetDebate') else p.s2g_query_pool(item))
        item.update_output('QueryStage_QueryPool',pool)
        if not controller_only:p.phase='response';p.answer_stage_debate(item,pool)
        answers=[e for e in p.call_events if e['phase']=='response'];assert len(answers)==(0 if controller_only else 9)
        if method=='DRAG-NoRetDebate':assert len(p.retrieval_events)==1 and len(p.call_events)==(0 if controller_only else 9)
        if method.startswith('Relation-'):assert len(p.retrieval_events)<=4 and sum(e['phase']=='relation_controller' for e in p.call_events)<=4 and item.output['Coverage_Evidence_Tokens']<=900
    except Exception:
        import traceback
        error=traceback.format_exc()
    return {'method':method,'dataset':row['dataset'],'id':row['id'],'split':row.get('split'),'question':row['question'],'question_sha256':hashlib.sha256(row['question'].encode()).hexdigest(),'status':'completed' if error is None else 'error','error':error,'prediction':None if controller_only else extract_answer(item.output.get('pred','Unknown'),row['dataset']),'llm_calls':len(p.call_events),'retrieval_calls':len(p.retrieval_events),'prompt_tokens':sum(e['prompt_tokens'] for e in p.call_events),'completion_tokens':sum(e['completion_tokens'] for e in p.call_events),'total_tokens':sum(e['total_tokens'] for e in p.call_events),'controller_only':controller_only,'shared_runtime_task_seconds':time.monotonic()-started,'calls':p.call_events,'retrieval_events':p.retrieval_events,'output':item.output}
