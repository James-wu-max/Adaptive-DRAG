"""Read-only replay of when known_support can actually override routing."""
from pathlib import Path
from collections import Counter
import json


def routing_projection(trace,no_progress):
    raw=trace['parsed_output'];gap=raw.get('gap')
    gap_id=gap[0] if isinstance(gap,list) and gap and isinstance(gap[0],str) else gap if isinstance(gap,str) else None
    report=trace['gate_result'];missing=report['missing']
    chosen=missing[0] if trace['gate_veto'] and not report['pass'] and missing else gap_id
    raw_where=gap[1] if isinstance(gap,list) and len(gap)>1 else 'search'
    condition=bool(trace['gate_veto'] and chosen and trace['known_support_ids'].get(chosen))
    stop='SUFFICIENT' if trace['enough_accepted'] else 'PARSE_FAILURE' if not raw else 'MAX_CONTROL_CALLS' if trace['control_call']>=4 else 'NO_NEW_EVIDENCE' if no_progress>=2 else None
    live=stop is None
    return {'chosen_gap':chosen,'raw_where':raw_where,'known_force_condition':condition,'route_reached':live,'earlier_stop':stop,'force_assignment_executed':live and condition,'route_changed_by_known_force':live and condition and raw_where!='pool','pool_from_explicit_request':live and raw_where=='pool','pool_from_regroup':live and trace['deterministic_regroup_success'],'pool_expected':live and (condition or raw_where=='pool' or trace['deterministic_regroup_success'])}


def inspect(root):
    root=Path(root);directories={'Relation-D':root/'experiments/relation_deepseek_full_validation_20261102/deepseek_full_v1_dev400','Relation-D-NoGate':root/'experiments/relation_deepseek_dev400_ablations_20261103/resume2/combined_dev400'}
    totals={};rows=[];examples={}
    for method,directory in directories.items():
        counts=Counter()
        for path in sorted((directory/'records'/method).glob('*.json')):
            record=json.loads(path.read_text());traces=record['output']['Relation_Trace'];no_progress=0;before=set()
            for i,t in enumerate(traces):
                expected_active=t['relation_gate_enabled'] and t['frozen_plan'] is not None and not t['plan_uncertain'];assert t['gate_active']==expected_active
                assert t['enough_accepted']==(t['enough_reported'] and not t['base_guard_reasons'] and (not t['gate_active'] or t['gate_result']['pass']))
                after=set(t['selected_after_budget']);no_progress=0 if after-before or t['relation_or_binding_progress'] else no_progress+1;before=after
                projected=routing_projection(t,no_progress)
                next_trace=traces[i+1] if i+1<len(traces) else None
                if projected['pool_expected'] and next_trace is not None:assert next_trace['query'] is None
                if projected['pool_expected'] and next_trace is None:assert record['output']['Relation_Stop_Reason']=='BUDGET_EXHAUSTED'
                counts['controls']+=1
                for name in ['known_force_condition','route_reached','force_assignment_executed','route_changed_by_known_force','pool_from_explicit_request','pool_from_regroup','pool_expected']:counts[name]+=projected[name]
                counts['known_condition_but_earlier_stop']+=projected['known_force_condition'] and not projected['route_reached']
                counts['pool_observed_with_no_known_force']+=next_trace is not None and next_trace['query'] is None and not projected['force_assignment_executed']
                rows.append({'method':method,'dataset':record['dataset'],'id':record['id'],'control':t['control_call'],'gate_active':t['gate_active'],'enough_reported':t['enough_reported'],'gate_veto':t['gate_veto'],'post_regroup_gate_pass':t['gate_result']['pass'],'regroup':t['deterministic_regroup_success'],'no_progress_count':no_progress,'actual_next_control':next_trace is not None,'actual_next_query':next_trace['query']['query'] if next_trace is not None and next_trace['query'] else None,'log_path':str(path),**projected})
                label='effective_known_force' if projected['route_changed_by_known_force'] else 'condition_but_stopped_before_route' if projected['known_force_condition'] and not projected['route_reached'] else 'NoGate_explicit_pool_not_forced' if method=='Relation-D-NoGate' and projected['pool_from_explicit_request'] else 'regroup_pool_without_veto' if projected['pool_from_regroup'] and not t['gate_veto'] else None
                if label and label not in examples:examples[label]=rows[-1]
        if method=='Relation-D-NoGate':assert counts['known_force_condition']==counts['force_assignment_executed']==0
        totals[method]=dict(counts)
    return {'scope':'Full census of existing 400 D and 400 NoGate logs; no method modification or model request','literal_force_condition':'gate_veto and chosen_gap and known.get(chosen_gap), only after accepted/parse/control-count/no-progress early stops','NoGate_can_be_forced_by_known_support':False,'NoGate_note':'NoGate disables gate_active, hence gate_veto is false. Its explicit gap.where=pool remains possible.','regroup_note':'restored may send to pool even when enough is false and gate_veto is false; do not classify every absent query as known forcing','semantic_note':'known stores claimed supporting pointers, not a proven semantic fact. These condition counts do not alone establish a semantic bug or optimal repair.','totals':totals,'examples':examples,'rows':rows}
