from state_contract_audit import routing_projection


def trace():
    return {'parsed_output':{'pick':[1],'enough':True,'gap':None},'gate_result':{'pass':False,'missing':['r1']},'gate_veto':True,'known_support_ids':{'r1':{'ids':[1]}},'enough_accepted':False,'control_call':1,'deterministic_regroup_success':False}


def test_force_only_after_early_stops():
    t=trace();p=routing_projection(t,0);assert p['force_assignment_executed'] and p['route_changed_by_known_force']
    t['control_call']=4;p=routing_projection(t,0);assert p['known_force_condition'] and not p['force_assignment_executed']


def test_regroup_pool_is_not_known_force():
    t=trace();t.update(gate_veto=False,deterministic_regroup_success=True);t['parsed_output']['enough']=False
    p=routing_projection(t,0);assert p['pool_from_regroup'] and not p['known_force_condition']


def test_explicit_pool_without_gate_veto_is_not_force():
    t=trace();t['gate_veto']=False;t['parsed_output']['gap']=['r1','pool']
    p=routing_projection(t,0);assert p['pool_from_explicit_request'] and not p['force_assignment_executed']
