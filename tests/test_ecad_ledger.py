import json
from model.ecad_ledger import update_ledger


def test_source_polarities_survive_reassessment_and_invalid_pointers_never_pass():
    facts = {"1:S0":{},"2:S0":{}}
    def judge(pro, con, previous=None, fills=None):
        row = {"id":"C1","claim":"A wrote the work","why":"Authorship reference.",
               "for":pro,"against":con,"fills":fills or [],"ambiguous":False}
        return update_ledger(json.dumps({"complete":True,"claims":[row]}), previous or {}, facts, {"G1":{}})
    passed = judge(["1:S0"],[],fills=["G1"])
    assert passed["sufficient"] and not passed["open_gaps"]
    conflict = judge([],["2:S0"],passed["claims"])
    claim = conflict["claims"]["C1"]
    assert claim["status"] == "AMBIGUOUS" and claim["for"] == ["1:S0"] and claim["against"] == ["2:S0"]
    assert not conflict["sufficient"] and conflict["open_gaps"]==["G1"]
    assert judge([],["1:S0"])["claims"]["C1"]["status"]=="CONTRADICTED"
    assert judge([],[])["claims"]["C1"]["status"]=="UNKNOWN"
    assert not judge(["DOES-NOT-EXIST"],[],fills=["G1"])["valid"]
    assert not update_ledger('{"complete":true,"claims":[]}',passed["claims"],facts,{})["sufficient"]
