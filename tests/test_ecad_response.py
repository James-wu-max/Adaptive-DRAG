import json
from types import SimpleNamespace
from model.ecad_response import adaptive_response


def simulate(variant, sufficient=True, refs=None, malformed=False):
    prompts=[]
    def generate(messages):
        role=messages[0]["content"].split()[0]
        payload=json.loads(messages[1]["content"])
        prompts.append((role,payload))
        response={"answer":"York","claims":[{"text":"Born in York","refs":["D:S0"] if refs is None else refs}],
                  "open":[],"change":"unchanged"}
        if malformed and role=="Adjudicate":response["claims"]=None
        return "",json.dumps(response)
    o={"ECAD_Final_Ledger":{"valid":True,"sufficient":sufficient,"claims":{"C1":{"status":"SUPPORTED","for":["D:S0"]}}},
       "ECAD_Response_Context":{"where":[]}, "ECAD_Retrieval_Stop":{"status":"SUFFICIENT" if sufficient else "UNRESOLVED"},
       "ECAD_Evidence_Trace":[{"query":"where","evidence":[{"evidence_id":"D:S0","title":"A","sentence":"Born in York."}]}]}
    item=SimpleNamespace(question="Where?",output=o,update_output=o.__setitem__)
    p=SimpleNamespace(max_answer_debate_rounds=3,config={"dataset_name":"HotpotQA"},_generate_messages=generate)
    adaptive_response(p,item,variant)
    return o,prompts


def test_access_stop_and_invalid_citations():
    o,prompts=simulate("ECAD_B4")
    assert o["ECAD_Response_Stop"]=="stable_supported" and len(o["ECAD_Response_Rounds"])==2
    assert list(prompts[1][1])==["question"] and "previous_peer" in prompts[4][1] and "evidence" not in prompts[4][1]
    assert simulate("ECAD_B4",False)[0]["ECAD_Response_Stop"]=="stalled_unresolved"
    assert simulate("ECAD_B4",refs=["fake"])[0]["ECAD_Response_Stop"]=="stalled_unresolved"
    assert simulate("ECAD_B4",malformed=True)[0]["ECAD_Response_Stop"]=="max_rounds_unresolved"
    assert len(simulate("ECAD_A3")[0]["ECAD_Response_Rounds"])==3
    assert "evidence" in simulate("ECAD_A4")[1][1][1]
    assert "ledger" not in simulate("ECAD_A5")[1][2][1]
