"""Offline incident record for the explicitly authorized resume; no model requests."""
from pathlib import Path
from collections import Counter
from zoneinfo import ZoneInfo
import datetime,hashlib,json,sys,zipfile
ROOT=Path.cwd();BASE=ROOT/'research/20261103/dev400_ablations/resume1'
sys.path.insert(0,str(BASE));sys.path.insert(0,str(ROOT))
from run_resume import verify_inputs,OUT,RUN,MANIFEST,original
from complete_resume import physical_ledger


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')


def main():
    assert (OUT/'queue_exit_code').read_text().strip()=='4'
    manifest,_=verify_inputs()
    first_dir=original.OUT/'deepseek_dev400_ablations_v1'
    first=[json.loads(p.read_text()) for p in first_dir.glob('records/*/*.json')]
    rows=[json.loads(p.read_text()) for p in RUN.glob('records/*/*.json')]
    assert len(rows)==274 and all(r['status']=='error' for r in rows)
    assert {(r['method'],r['dataset'],r['id']) for r in rows}=={(r['method'],r['dataset'],r['id']) for r in manifest['unfinished_pairs']}
    current=physical_ledger(rows);cumulative=physical_ledger(first+rows)
    summary=json.loads((RUN/'summary.json').read_text())
    assert current['counts']['sent_calls']==summary['physical_new_generation_calls']==8
    assert current['counts']['known_tokens']==summary['physical_new_generation_tokens']==603
    assert current['counts']['unknown_usage_calls']==summary['physical_unknown_usage_calls']==7
    assert cumulative['counts']['sent_calls']==399 and cumulative['counts']['known_tokens']==284938 and cumulative['counts']['unknown_usage_calls']==9
    error_counts=Counter();error_events=[];pending=[]
    previous={(r['method'],r['dataset'],r['id']):r for r in manifest['unfinished_pairs']}
    for r in rows:
        key=r['method'],r['dataset'],r['id'];path=RUN/'records'/r['method']/(r['dataset']+'_'+r['id']+'.json')
        pending.append({'method':r['method'],'dataset':r['dataset'],'id':r['id'],'question_sha256':r['question_sha256'],'initial_failed_record':previous[key],'resume1_failed_record_path':str(path.relative_to(ROOT)),'resume1_failed_record_sha256':sha(path)})
        for c in r['calls']:
            if c.get('status')!='completed':
                error_counts[(c.get('error_type'),str(c.get('http_status')),c.get('usage_status'),bool(c.get('http_request_sent')))]+=1
                if c.get('http_request_sent'):error_events.append({k:c.get(k) for k in ['call_id','error_type','http_status','usage_status','http_request_sent','total_tokens']})
    observation=json.loads((BASE/'api_incident_observation.json').read_text())
    now=datetime.datetime.now(ZoneInfo('Asia/Shanghai'));folder=ROOT/'reports'/now.strftime('%Y%m%d');folder.mkdir(parents=True,exist_ok=True)
    result={'checked_at_beijing':now.isoformat(),'stage':'resume1_failed_no_automatic_resume2','authorized_resume_target':274,'newly_complete_method_records':0,'retained_original_complete_method_records':526,'remaining_unfinished_pairs':274,'queue_exit_code':4,'per_method_status':dict(Counter(r['method']+'|'+r['status'] for r in rows)),'error_counts':[{'error_type':k[0],'http_status':k[1],'usage_status':k[2],'http_request_sent':k[3],'count':v} for k,v in error_counts.items()],'sent_error_events':error_events,'physical_resume1':current,'physical_cumulative':cumulative,'original_800_attempt_records_unchanged':True,'original_frozen_sources_and_reference_unchanged':True,'resume_source_files_unchanged':True,'offline_quality_evaluation_run':False,'official_public_status_observation':observation['public_status'],'public_status_scope':'Unauthenticated status-page GET only; no additional model health probe','AttributeError_scope':'Only sanitized exception class was saved; cannot establish its SDK/serialization root cause from available records','automatic_retry_performed':False,'unknown_usage_scope':'First attempt 2 plus resume1 7 = 9 sent requests remain unknown; 603 new known tokens is a subtotal, not complete cost.'}
    data=folder/'DEV400_ABLATION_RESUME1_FAILURE.json';save(data,result)
    unfinished=folder/'DEV400_ABLATION_RESUME1_UNFINISHED.json';save(unfinished,{'scope':'All original 274 pairs remain unfinished; no new resume authorization is implied','retain_complete_records':manifest['complete_records_to_retain_by_reference'],'unfinished_pairs':pending})
    lines=['# DEV400消融：274条授权续跑的故障记录','','## Material Passport','',f'- 诊断时间：{now.isoformat()}。','- 本次只提交NoRet 259条、NoGate 15条，严格限定用户授权的274个方法/题目对。','- 原526条完整记录及原800条首次尝试记录的哈希均未变，方法源码与参考数据未变。','- 仅离线诊断，未增加健康探测模型调用、未更换模型或改提示、未自动开始resume2。','','## 本次结果','','274条记录均未完成，新增完整题数0；仍为NoRet完整141/400、NoGate完整385/400，总计526完整、274待续。已知原成功请求继续走缓存，没有重跑526条完整记录。','','本次8次实际发送中，1次返回已知usage（603 token），5次HTTP 503/InternalServerError，2次AttributeError且usage未知。故障锁拦截267次未发送调用；这些不是267次额外的服务器失败。1次成功模型调用只是失败题中的部分进度，并未完成一整题。','','## 供应商状态证据','','检查公开官方状态页https://status.deepseek.com/（不带鉴权，不是模型调用）时，页面显示：','','> '+observation['public_status'].get('visible_excerpt','Public status unavailable'),'', '该页面公开报告网页/API部分中断、修复后仍在Monitoring；与本次实际收到503相符。公开状态页不能解释每个AttributeError的内部原因，未据此声称已定位或修复SDK错误。','','## 成本保留','',f"本次已知费用小计{current['known_fee_total_CNY']:.8f}元，另7次请求usage未知。两次尝试累计399次实际发送、已知284938 token，已知费用小计{cumulative['known_fee_total_CNY']:.8f}元，另9次请求usage/费用未知；不能把未知计为零，也不以重试值反填旧请求。费用以账户账单为准，本地检索计算未定价。",'', '两次失败及全部成功缓存均保留。未做不完整子集的EM/F1或Holm比较，不把服务异常当作方法质量结论。','','## 后续边界','','当前调用均已结束、续跑进程和队列退出码为4。未自动发起下一轮请求。接口恢复后才能考虑再次执行同一未完成范围；本次授权续跑的失败版本单列保留。待续范围与526条只读引用见DEV400_ABLATION_RESUME1_UNFINISHED.json。']
    md=folder/'DEV400_ABLATION_RESUME1_FAILURE_ZH.md';md.write_text('\n'.join(lines)+'\n')
    archive=folder/'DEV400_ABLATION_RESUME1_FAILED_BUNDLE.zip'
    freeze=json.loads((BASE/'resume_freeze.json').read_text())
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(RUN.glob('records/*/*.json')):z.write(p,'resume1_records/'+str(p.relative_to(RUN/'records')))
        for name in freeze['source_sha256']:z.write(ROOT/name,'source/'+name)
        for p in [BASE/'resume_freeze.json',BASE/'launch.json',BASE/'api_incident_observation.json',RUN/'summary.json',OUT/'queue_exit_code',OUT/'workflow_state.json',MANIFEST,data,unfinished,md,Path(__file__).resolve()]:z.write(p,'receipts/'+p.name)
        z.writestr('original_failure_bundle_reference.json',json.dumps({'name':'DEEPSEEK_DEV400_ABLATIONS_FAILED_RESULT_BUNDLE.zip','sha256':sha(ROOT/'reports/20261103/DEEPSEEK_DEV400_ABLATIONS_FAILED_RESULT_BUNDLE.zip'),'scope':'First attempt complete archive retained separately on server and locally'},indent=2))
    hashes={p.name:sha(p) for p in [md,data,unfinished,archive,Path(__file__).resolve()]};save(folder/'DEV400_ABLATION_RESUME1_FAILURE_SHA256.json',hashes)
    state=json.loads((BASE/'experiment_state.json').read_text());state.update(stage='resume1_failed_diagnosed_service_incident',failure_report_directory=str(folder),retained_complete_records=526,remaining_unfinished_pairs=274,no_automatic_resume2=True);save(BASE/'experiment_state.json',state)
    print(json.dumps({'report_directory':str(folder),'newly_completed_pairs':0,'remaining':274,'resume_physical':current,'cumulative_physical':cumulative,'archive_bytes':archive.stat().st_size,'artifacts_sha256':hashes},ensure_ascii=False))


if __name__=='__main__':main()
