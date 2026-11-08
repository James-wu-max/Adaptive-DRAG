"""Save explicit assistant judgments; matching checks citation presence, not entailment."""
from pathlib import Path
import datetime,hashlib,json
B=Path(__file__).resolve().parent
PACKETS={r['package_id']:r for r in json.loads((B/'audit_packets_blind.json').read_text(encoding='utf-8'))}
def save(rows):
    path=B/'AI_audit_annotations.json'
    data=json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'reviewer_type':'AI助手；单助手；尝试隐藏方法名与总体质量，包结构仍可能暴露方法；非人类/非独立双人审阅','human_confirmed':False,'rubric':'仅按实际发送文档判断整个预测的必要实质性断言；Query是检索假设不是事实。充分支持需必要前提在包内，可作直接逻辑/算术推导；外部常识事实不补作原句。对假设/时间/同名等不确定性单列，参考答案不自动是真值。','method_decode_not_opened_during_review':True,'aggregate_quality_not_opened_during_review':True,'cases':{}}
    for package,pred,ref,quote,reason,severe in rows:
        assert package in PACKETS and package not in data['cases'],package
        packet=PACKETS[package]
        quotes=[quote] if isinstance(quote,str) else quote
        assert quotes and all(q and q in packet['evidence_as_sent'] for q in quotes),package+' citation not in packet'
        assert pred in ('full','partial','unsupported','contradicted','abstention','empty','label_ambiguous')
        assert ref in ('full','partial','unsupported','contradicted','empty','label_ambiguous')
        data['cases'][package]={'package_id':package,'dataset':packet['dataset'],'id':packet['id'],'prediction_support':pred,'reference_support':ref,'original_sentence_basis':quotes,'AI_reason':reason,'severe_entity_or_contradiction':bool(severe),'reviewed_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'human_confirmed':False}
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Saved AI semantic reviews:',len(data['cases']),'of160; human confirmations0; method decode unopened.')
