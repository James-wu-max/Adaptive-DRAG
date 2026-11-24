from research.ecad_rag import run_stress


def test_conflict_counts_do_not_reuse_clean_and_missing_pass_counts():
    rows=[{"method":"ECAD_B4","condition":c,"retrieval_pass":True,"cited_conflict":False}
          for c in ("NONE","EVIDENCE_INSUFFICIENCY","INTER_EVIDENCE_CONTRADICTION","TEMPORAL_CONFLICT")]
    assert run_stress.conflict_scores(rows)=={"tp":0,"fp":0,"fn":2,"tn":2,"f1":0.}
    rows[2]["cited_conflict"]=True
    assert run_stress.conflict_scores(rows)["f1"]==2/3
