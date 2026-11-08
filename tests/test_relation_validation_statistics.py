from scripts.analyze_relation_validation import paired_test,holm


def test_identical_pairs_have_zero_differences_and_unit_ratio():
    rows={(d,str(i)):{'em':i%2,'f1':i%2,'total_tokens':100+i} for d in ('a','b','c','d') for i in range(5)}
    result=paired_test(rows,rows,iterations=1000)
    assert result['delta_macro_em']==result['delta_macro_f1']==0
    assert result['total_token_ratio']==1
    assert result['p_holm_family3']=={'em':1,'f1':1,'tokens':1}
    assert result['ci95_unadjusted_stratified_bootstrap']['token_ratio']==[1,1]


def test_uniform_improvement_uses_paired_direction_and_total_token_ratio():
    a={(d,str(i)):{'em':0,'f1':0,'total_tokens':100+i*10} for d in ('a','b','c','d') for i in range(5)}
    b={k:{'em':1,'f1':1,'total_tokens':v['total_tokens']/2} for k,v in a.items()}
    result=paired_test(a,b,iterations=1000)
    assert result['delta_macro_em']==result['delta_macro_f1']==1
    assert result['total_token_ratio']==.5
    assert result['point_target_em_f1_up_token_ratio_at_most_point80']
    assert result['all_three_direction_tests_holm_below_point05']
    reverse=paired_test(b,a,iterations=1000)
    assert reverse['delta_macro_em']==-1 and reverse['p_one_sided_unadjusted']['em']==1


def test_holm_running_adjustment_preserves_family_monotonicity():
    assert holm({'a':.01,'b':.03,'c':.04})=={'a':.03,'b':.06,'c':.06}
