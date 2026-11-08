"""Thin NoRelation wiring; reuse frozen API client/cache/template/retriever and original answers."""
from pathlib import Path
import hashlib,json,re,time,types
import scripts.deepseek_relation_runtime as api
from scripts.run_matched_end_to_end import make_pipeline,Item
from model.norelation_controller import NoRelationDRAG
from model.coverage_budget_drag import make_evidence_pool
from model.retrieval_reranking import rerank_e5_candidates
from model.response_control import extract_answer
METHOD='NoRelation'


def run_question(method,row,runtime,controller_only=False):
    assert method==METHOD
    assert set(row)<= {'dataset','id','question','split'},'Online row contains labels/metadata'
    p=make_pipeline(NoRelationDRAG,row,runtime);p.call_events=[];p.retrieval_events=[]
    for name in ('answer_stage_debate','_answer_stage_system_message','_answer_stage_debate_message','_answer_stage_moderator_message','_format_messages','format_query_pool','_format_reference'):setattr(p,name,types.MethodType(getattr(runtime.original,name),p))
    p._raw_prompt_tokens=types.MethodType(lambda self,messages:runtime.template.estimate(messages),p)
    def evidence_tokens(self,question,rows):
        pool=make_evidence_pool(question,rows)
        return len(runtime.template.tokenizer.encode(self.format_query_pool(pool),add_special_tokens=False)) if pool else 0
    p._evidence_tokens=types.MethodType(evidence_tokens,p);item=Item(row)
    def generate(self,messages):
        phase=self.phase;control=phase=='norelation_controller';cap=runtime.control_limit if control else 256;limit=3800 if control else 4096
        serialized=self._format_messages(messages);assert json.loads(serialized)==messages
        sent,formatting=runtime.template.prepare(messages,limit,allow_truncate=not control)
        started=time.monotonic();failure=None;options={'max_new_tokens':cap,'input_limit':limit}
        if control and runtime.controller_json_mode:options['json_mode']=True
        try:event,hit=runtime.generation.request(sent,**options)
        except api.APIRequestFailure as error:event=dict(error.event);hit=False;failure=error
        self.llm_call_count+=1;self.llm_attempt_count+=1;index=sum(c['phase']==phase for c in self.call_events)
        role=('proponent','opponent','judge')[index%3] if phase=='response' else 'controller';actual='\n\n'.join(m['content'] for m in sent)
        evidence=item.output.get('NoRelation_Evidence',[])
        self.call_events.append(dict(event,**formatting,input_truncated=formatting['content_truncated'],template_truncated=formatting['content_truncated'],call_id=f"{method}/{row['dataset']}/{row['id']}/{len(self.call_events)+1}",phase=phase,role=role,round=index//3 if phase=='response' else None,reused_physical_request=hit,request_elapsed_seconds=time.monotonic()-started,actual_sent_prompt=api.canonical(sent),visible_sentence_ids=[r['global_id'] for r in evidence if r['sentence'] in actual],visible_candidate_ids=[int(v) for m in sent for v in re.findall(r'(?m)^\[(\d+)\]',m['content'])] if control else [],visibility_kind='exact sentence substring in actual sent content; not semantic entailment'))
        if failure:raise api.APIRequestFailure(self.call_events[-1]) from None
        return api.canonical(sent),event['output']
    def search(self,query):
        started=time.monotonic();self.retriever_call_count+=1
        try:
            hits,hit,key=runtime.retrieval.search(str(query),topk=20);selected=rerank_e5_candidates(row['question'],str(query),hits,3)
        except Exception as error:
            self.retrieval_events.append({'query':str(query),'topk':20,'status':'error','error_type':type(error).__name__,'elapsed_seconds':time.monotonic()-started});raise
        self.retrieval_events.append({'query':str(query),'key':key,'topk':20,'status':'completed','reused_physical_request':hit,'elapsed_seconds':time.monotonic()-started,'candidates':hits,'selected':selected});return selected
    p._generate_messages=types.MethodType(generate,p);p._search=types.MethodType(search,p);started=time.monotonic();error=None
    try:
        pool=p.s2g_query_pool(item);item.update_output('QueryStage_QueryPool',pool)
        if not controller_only:p.phase='response';p.answer_stage_debate(item,pool)
        assert sum(c['phase']=='response' for c in p.call_events)==(0 if controller_only else 9)
        assert len(p.retrieval_events)<=4 and sum(c['phase']=='norelation_controller' for c in p.call_events)<=4 and item.output['Coverage_Evidence_Tokens']<=900
    except Exception:
        import traceback
        error=traceback.format_exc()
    unknown=any(c.get('usage_status')=='unknown' for c in p.call_events)
    known={k:sum(c[k] for c in p.call_events if type(c.get(k)) is int) for k in ('prompt_tokens','completion_tokens','total_tokens')}
    return {'method':method,'dataset':row['dataset'],'id':row['id'],'split':row.get('split'),'question':row['question'],'question_sha256':hashlib.sha256(row['question'].encode()).hexdigest(),'status':'completed' if error is None else 'error','error':error,'prediction':None if controller_only else extract_answer(item.output.get('pred','Unknown'),row['dataset']),'llm_calls':len(p.call_events),'retrieval_calls':len(p.retrieval_events),'prompt_tokens':None if unknown else known['prompt_tokens'],'completion_tokens':None if unknown else known['completion_tokens'],'total_tokens':None if unknown else known['total_tokens'],'known_token_subtotals':known,'unknown_usage_calls':sum(c.get('usage_status')=='unknown' for c in p.call_events),'controller_only':controller_only,'shared_runtime_task_seconds':time.monotonic()-started,'calls':p.call_events,'retrieval_events':p.retrieval_events,'output':item.output,'controller_representation':'ordinary pick/enough/gap; no explicit relation state'}
