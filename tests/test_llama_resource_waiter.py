"""CPU-only waiter checks: fake every child and GPU query; do not initialize a model."""
from pathlib import Path
from types import SimpleNamespace
import json
import subprocess
import time
import pytest


@pytest.mark.parametrize('codes',[(75,0),(2,)])
def test_resource75_keeps_one_waiter_and_real_failure_stops(monkeypatch,tmp_path,codes):
    script=Path('research/20261030/relation_validation/launch_llama.py').read_text()
    original="/public/home/25wumingwei/ADRAG/Adaptive DRAG"
    assert script.count(original)==1
    script=script.replace(original,str(tmp_path))
    out=tmp_path/'experiments/relation_llama_validation_20261030'
    base=tmp_path/'research/20261030/relation_validation';base.mkdir(parents=True)
    (base/'experiment_state.json').write_text('{}')
    for name in ['scripts/run_relation_validation.py','scripts/relation_llama_runtime.py','model/relation_mapped_drag.py']:
        path=tmp_path/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('# fake')
    launched=[];sleeps=[]
    def factory(command,**kwargs):
        index=len(launched);code=codes[index];launched.append(command)
        def wait(timeout):
            if code==75:
                (out/'resource_preflight_blocked.json').write_text(json.dumps({'model_initialized':False}))
            elif code==0:
                (out/'workflow_state.json').write_text(json.dumps({'stage':'pilot_complete_await_analysis'}))
            return code
        return SimpleNamespace(pid=100+index,wait=wait)
    monkeypatch.setattr(subprocess,'Popen',factory)
    monkeypatch.setattr(subprocess,'check_output',lambda *args,**kwargs:'40000')
    monkeypatch.setattr(time,'sleep',lambda seconds:sleeps.append(seconds))
    exec(compile(script,'isolated_waiter','exec'),{})
    assert len(launched)==len(codes)
    assert (out/'queue_exit_code').read_text().strip()==str(codes[-1])
    assert sleeps==([5] if codes[0]==75 else [])
    if codes[0]==75:
        archives=list((out/'prelaunch_attempts').glob('resource_blocked_*'))
        assert len(archives)==1
        assert json.loads((archives[0]/'recovery.json').read_text())['model_initialized'] is False
        assert not (out/'resource_preflight_blocked.json').exists()
