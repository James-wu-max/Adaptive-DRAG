"""Offline diagnosis of a terminal API failure; never retry or score partial outputs."""
from pathlib import Path
from collections import Counter,defaultdict
from zoneinfo import ZoneInfo
import datetime,hashlib,json,sqlite3,zipfile
ROOT=Path.cwd()
BASE=ROOT/'research/20261103/dev400_ablations'
OUT=ROOT/'experiments/relation_deepseek_dev400_ablations_20261103'
RUN=OUT/'deepseek_dev400_ablations_v1'
REFERENCE=ROOT/'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400'


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def main():
    assert (OUT/'queue_exit_code').read_text().strip()=='4'
    freeze=json.loads((BASE/'launch_freeze.json').read_text())
    for name,value in {**freeze['source_sha256'],**freeze['reference_and_data_sha256']}.items():assert sha(ROOT/name)==value,name
    counts=defaultdict(Counter);datasets=defaultdict(Counter);event_counts=Counter();unknown=[]
    successful=[];unfinished=[];physical=Counter();fees=defaultdict(float);fee_unknown=Counter()
    fresh_fingerprints=Counter();records=[];record_hashes={};answers=Counter();logical_known=Counter()
    for path in sorted(RUN.glob('records/*/*.json')):
        r=json.loads(path.read_text());records.append(r);m=r['method'];counts[m][r['status']]+=1;datasets[r['dataset']][m+'|'+r['status']]+=1
        record_hashes[str(path.relative_to(ROOT))]=sha(path)
        a=[c for c in r['calls'] if c['phase']=='response'];answers[m+'|'+str(len(a))]+=1
        item={k:r[k] for k in ['method','dataset','id','question_sha256','status']}
        item.update(record_path=str(path.relative_to(ROOT)),record_sha256=sha(path),recorded_response_calls=len(a))
        if r['status']=='completed':
            assert len(a)==9 and all(c['status']=='completed' and c['usage_status']=='known' for c in r['calls'])
            successful.append(item)
        else:
            item['failure_events']=[{k:c.get(k) for k in ['call_id','key','phase','role','round','error_type','http_status','usage_status','http_request_sent','attempt']} for c in r['calls'] if c.get('status')!='completed']
            unfinished.append(item)
        for c in r['calls']:
            if type(c.get('total_tokens')) is int:logical_known[m]+=c['total_tokens']
            if c.get('status')!='completed':
                event_counts[(m,c.get('error_type'),str(c.get('http_status')),c.get('usage_status'),bool(c.get('http_request_sent')))]+=1
                if c.get('usage_status')=='unknown':unknown.append({k:c.get(k) for k in ['call_id','error_type','http_status','usage_status','http_request_sent','attempt','prompt_tokens','completion_tokens','total_tokens']})
            if c.get('local_cache_hit') or not c.get('http_request_sent'):continue
            physical['sent_calls']+=1
            if type(c.get('total_tokens')) is not int:
                physical['unknown_usage_calls']+=1;continue
            physical['known_usage_calls']+=1;physical['known_tokens']+=c['total_tokens'];fresh_fingerprints[str(c.get('system_fingerprint'))]+=1
            hit=c.get('prompt_cache_hit_tokens');miss=c.get('prompt_cache_miss_tokens');created=c.get('provider_created')
            if type(hit) is not int or type(created) is not int:fee_unknown[m]+=1;continue
            if type(miss) is not int:miss=c['prompt_tokens']-hit
            assert hit+miss==c['prompt_tokens']
            dt=datetime.datetime.fromtimestamp(created,ZoneInfo('Asia/Shanghai'));peak=dt.weekday()<5 and (9<=dt.hour<12 or 14<=dt.hour<18)
            fees[m]+=(hit*.02+miss+c['completion_tokens']*4)*(2 if peak else 1)/1_000_000
    assert len(records)==800 and len(successful)==526 and len(unfinished)==274
    prefix_ok=0
    for r in records:
        m='DRAG-Full' if r['method']=='DRAG-NoRetDebate' else 'Relation-D'
        old=json.loads((REFERENCE/'records'/m/(r['dataset']+'_'+r['id']+'.json')).read_text())
        a,b=r['retrieval_events'][0],old['retrieval_events'][0]
        assert a['query']==b['query']==r['question'] and a['key']==b['key'] and a['candidates']==b['candidates'] and a['selected']==b['selected']
        if m=='Relation-D':
            x=next(c for c in r['calls'] if c['phase']=='relation_controller');y=next(c for c in old['calls'] if c['phase']=='relation_controller')
            assert x['key']==y['key'] and x['output']==y['output'] and x['sent_messages']==y['sent_messages'] and x['local_cache_hit']
        prefix_ok+=1
    summary=json.loads((RUN/'summary.json').read_text())
    assert physical['sent_calls']==summary['physical_new_generation_calls']==391
    assert physical['known_tokens']==summary['physical_new_generation_tokens']==284335
    assert physical['unknown_usage_calls']==summary['physical_unknown_usage_calls']==2
    db=sqlite3.connect('file:'+str(BASE/'requests.sqlite')+'?mode=ro',uri=True);cache_check=db.execute('PRAGMA quick_check').fetchone()[0];db.close();assert cache_check=='ok'
    now=datetime.datetime.now(ZoneInfo('Asia/Shanghai'));report=ROOT/'reports'/now.strftime('%Y%m%d');report.mkdir(parents=True,exist_ok=True)
    failure_manifest={'scope':'Unfinished method/question pairs only; this is a proposed resume manifest, not permission or a started retry','requires_user_retry_authorization':True,'complete_records_to_retain_by_reference':successful,'unfinished_pairs':unfinished,'all_original_records_retained':True}
    manifest_path=report/'DEEPSEEK_DEV400_ABLATIONS_UNFINISHED_MANIFEST.json';dump(manifest_path,failure_manifest)
    result={'checked_at_beijing':now.isoformat(),'stage':'formal_API_failure_no_automatic_retry','queue_exit_code':4,'written_status_records':800,'completed_method_records':526,'unfinished_method_records':274,'per_method_status':{m:dict(c) for m,c in counts.items()},'per_dataset_status':{d:dict(c) for d,c in datasets.items()},'failed_event_counts':[{'method':k[0],'error_type':k[1],'http_status':k[2],'usage_status':k[3],'http_request_sent':k[4],'count':v} for k,v in event_counts.items()],'unknown_usage_events':unknown,'physical_new':dict(physical),'known_new_API_fee_subtotal_CNY':dict(fees),'known_new_API_fee_total_CNY':sum(fees.values()),'unpriced_known_usage_requests':dict(fee_unknown),'unknown_usage_request_fees':'Unknown for 2 sent requests; do not report zero or a complete bill','known_logical_token_subtotals_including_old_cache':dict(logical_known),'fresh_successful_response_fingerprints':dict(fresh_fingerprints),'answer_call_distribution':dict(answers),'source_files_and_reference_files_unchanged':True,'frozen_source_count':len(freeze['source_sha256']),'frozen_reference_data_count':len(freeze['reference_and_data_sha256']),'initial_retrieval_and_control_prefix_checks_passed':prefix_ok,'request_cache_quick_check':cache_check,'offline_quality_scoring_run':False,'quality_Holm_results':'Not computed: required 400-pair successful grids are incomplete. Failed rows remain in original denominators.','retry_policy':'No new API request, health probe or automatic retry performed. 526 completed records and all 274 failed records retained. User authorization required before any continuation.','AttributeError_scope':'Only sanitized exception class was retained by the frozen client. Available logs do not establish whether it arose in SDK handling or response serialization; do not claim a diagnosed local code fix.'}
    result_path=report/'DEEPSEEK_DEV400_ABLATIONS_FAILURE_DIAGNOSIS.json';dump(result_path,result)
    lines=['# DEV400补充消融：API故障诊断与未完成清单','','## Material Passport','',f'- 诊断时间：{now.isoformat()}。','- 仅离线查看已保存记录，不发新请求、不重试、不修改完整方法或评分。','- 源码32份及旧参考/数据806份哈希均不变；800条首次检索及NoGate首控制前缀核对通过。','','## 已发生的异常','','冻结客户端首先记录一次DeepSeek HTTP 503（InternalServerError），随后触发全局故障锁。另有一个已发送请求以AttributeError结束；该冻结客户端只保留安全的异常类别，未保存SDK原始异常文本，因此无法据现有记录进一步确认其内部原因。两次请求的usage均未知，不能记零费用。其余272个错误事件是故障锁主动拦截、未发送的调用，不是272次独立服务器失败。','','## 完成情况','','| 方法 | 已完整完成 | 未完成 | 原计划分母 |','|---|---:|---:|---:|']
    for m,c in counts.items():lines.append(f"| {m} | {c['completed']} | {c['error']} | 400 |")
    lines+=['','800/800指状态记录已经写齐，不代表800次方法运行成功。完整完成的526条均有原9次回答；失败记录含被阻断或中断轨迹，全部保留。没有删除失败题，也没有把已完成子集当作完整DEV做质量比较。','','## 费用与完整性','',f"新增实际发送391次，其中389次usage已知，已知token小计284,335；另2次usage未知。已知请求费用小计约{sum(fees.values()):.6f}元，另2次请求费用未知；该小计不是完整账单，账户账单为准。本地E5/FAISS开销未定价。旧缓存逻辑token没有重复计费。",'', '缓存quick_check=ok。记录的成功新增响应指纹为'+json.dumps(dict(fresh_fingerprints),ensure_ascii=False)+'。没有根据错误答案重试，也未对其他账号进程发信号。原等待器和运行子进程已退出，退出码4。','','## 当前可以与不可以作出的结论','','本次是API/客户端请求异常导致工程未完成，不是对NoRet或NoGate方法质量的失败判定。未运行新的离线EM/F1或Holm分析，不能交付完整400题配对结论。已存在的Full/D DEV和TEST结果不变。','','## 可供确认的续跑范围','','未完成清单DEEPSEEK_DEV400_ABLATIONS_UNFINISHED_MANIFEST.json逐项列出NoRet的259题和NoGate的15题，以及原记录路径、哈希、失败事件和已完成526条的只读引用。它只是续跑目标清单，尚未启动续跑。','','若用户授权继续，应保留本次失败版本与全部缓存，已有526条完整结果不重跑，方法/提示/评分不变，单独记录新尝试及额外用量；未知usage的2次旧请求仍保留未知。服务恢复后的再次发送属于需要确认的正式请求，不通过循环重试掩盖失败。','','停止依据是本轮冻结契约contract.md：**“模型/传输错误留档停止，不循环重试、不因答案不正确重试。”** 当前未进行任何新健康探测或模型调用。','','## 逐数据集状态','','| 数据集 | 方法/状态 | 数量 |','|---|---|---:|']
    for d,c in datasets.items():
        for name,n in c.items():lines.append(f'| {d} | {name} | {n} |')
    md=report/'DEEPSEEK_DEV400_ABLATIONS_FAILURE_ZH.md';md.write_text('\n'.join(lines)+'\n')
    archive=report/'DEEPSEEK_DEV400_ABLATIONS_FAILED_RESULT_BUNDLE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(RUN.glob('records/*/*.json')):z.write(path,'records/'+str(path.relative_to(RUN/'records')))
        for name in freeze['source_sha256']:z.write(ROOT/name,'source/'+name)
        for path in [BASE/'launch_freeze.json',BASE/'cache_seed_receipt.json',BASE/'launch.json',BASE/'experiment_state.json',RUN/'comparison_contract.json',RUN/'summary.json',OUT/'workflow_state.json',OUT/'queue_exit_code',ROOT/'research/20261030/relation_validation/data/dev400_questions.jsonl',md,result_path,manifest_path]:z.write(path,'receipts/'+path.name)
        z.writestr('original_record_sha256.json',json.dumps(record_hashes,indent=2))
    artifacts=[md,result_path,manifest_path,archive,Path(__file__).resolve()]
    hashes={p.name:sha(p) for p in artifacts};dump(report/'DEEPSEEK_DEV400_ABLATIONS_FAILURE_SHA256.json',hashes)
    state=json.loads((BASE/'experiment_state.json').read_text());state.update(stage='failed_diagnosed_await_user_retry_authorization',failure_report_directory=str(report),requires_user_retry_authorization=True,no_automatic_retry=True);dump(BASE/'experiment_state.json',state)
    print(json.dumps({'method_status':result['per_method_status'],'physical_new':dict(physical),'known_API_fee_subtotal_CNY':sum(fees.values()),'report_directory':str(report),'archive_bytes':archive.stat().st_size,'artifacts_sha256':hashes},ensure_ascii=False))


if __name__=='__main__':main()
