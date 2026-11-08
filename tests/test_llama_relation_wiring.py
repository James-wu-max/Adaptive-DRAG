"""Prelaunch wiring checks; fake runtime avoids any model/GPU/API initialization."""
from types import SimpleNamespace
import pytest
import scripts.relation_llama_runtime as adapter


def test_reuses_native_constructor_and_live_metadata(monkeypatch,tmp_path):
    monkeypatch.setattr(adapter,'require_resources',lambda:None)
    calls=[]
    frozen_original=object()
    runtime=SimpleNamespace(identity={'backend':'vllm0.6.6.post1','seed':2024},digest='native-digest',legacy='legacy-digest',original=frozen_original,generation=SimpleNamespace(physical_calls=3,physical_tokens=19),close=lambda:None)
    def factory(control_limit=256):
        calls.append(control_limit)
        return runtime
    monkeypatch.setattr(adapter,'NativeRuntime',factory)
    result=adapter.make_runtime(tmp_path,512)
    assert calls==[512] and result is runtime
    assert (result.digest,result.legacy)==('native-digest','legacy-digest')
    assert result.original is frozen_original
    runtime.generation.physical_calls=4
    assert result.generation.physical_calls==4
    assert result.report_root==str(tmp_path.resolve())


def test_rejects_wrong_native_identity_and_closes(monkeypatch,tmp_path):
    monkeypatch.setattr(adapter,'require_resources',lambda:None)
    closed=[]
    runtime=SimpleNamespace(identity={'backend':'deepseek','seed':None},close=lambda:closed.append(True))
    monkeypatch.setattr(adapter,'NativeRuntime',lambda control_limit:runtime)
    with pytest.raises(RuntimeError,match='identity differs'):adapter.make_runtime(tmp_path)
    assert closed==[True]


def test_invalid_control_cap_never_initializes_runtime(monkeypatch,tmp_path):
    def forbidden(**kw):raise AssertionError('Model initialization forbidden')
    monkeypatch.setattr(adapter,'NativeRuntime',forbidden)
    with pytest.raises(ValueError):adapter.make_runtime(tmp_path,1024)


def test_cli_defaults_to_llama_and_rejects_deepseek(monkeypatch,tmp_path):
    import scripts.run_relation_validation as runner
    captured=[];closed=[]
    fake=SimpleNamespace(identity={'backend':'vllm0.6.6.post1','seed':2024},close=lambda:closed.append(True))
    monkeypatch.setattr(adapter,'make_runtime',lambda output_dir,control_limit:(captured.append((output_dir,control_limit)) or fake))
    monkeypatch.setattr(runner,'Runtime',runner.Runtime)
    monkeypatch.setattr(runner,'run_stage',lambda rt,split,methods,out,only,workers:([],{'errors':0}))
    monkeypatch.setattr(runner.sys,'argv',['run_relation_validation.py','--phase','stage','--split','pilot80','--output-dir',str(tmp_path)])
    assert runner.main()==0 and captured==[(tmp_path/'llama_runtime',256)] and closed==[True]
    monkeypatch.setattr(runner.sys,'argv',['run_relation_validation.py','--backend','deepseek'])
    with pytest.raises(SystemExit) as exc:runner.main()
    assert exc.value.code==2 and len(captured)==1


def test_resource_gate_blocks_model_initialization(monkeypatch,tmp_path):
    calls=[]
    monkeypatch.setattr(adapter,'NativeRuntime',lambda **kw:calls.append(kw))
    def blocked():return adapter.require_resources(gpu_free_mb=1000,memory_available_gib=100)
    original=adapter.require_resources
    monkeypatch.setattr(adapter,'require_resources',lambda:original(1000,100))
    with pytest.raises(adapter.ResourcesUnavailable):adapter.make_runtime(tmp_path)
    assert calls==[]
    assert original(36000,90)=={'gpu_free_mb':36000,'memory_available_gib':90}
    with pytest.raises(adapter.ResourcesUnavailable):original(36000,89)


def test_cli_format_directory_uses_the_actual512_cap(monkeypatch,tmp_path):
    import scripts.run_relation_validation as runner
    observed=[]
    fake=SimpleNamespace(control_limit=512,close=lambda:None)
    monkeypatch.setattr(adapter,'make_runtime',lambda output_dir,control_limit:fake)
    monkeypatch.setattr(runner,'Runtime',runner.Runtime)
    def stage(rt,split,methods,directory,only,workers):
        observed.append((split,directory.name))
        return [],{'errors':0}
    monkeypatch.setattr(runner,'run_stage',stage)
    monkeypatch.setattr(runner,'hashes',lambda:{})
    monkeypatch.setattr(runner.sys,'argv',['run_relation_validation.py','--control-limit','512',
        '--fixed-control-limit','--tag','schema_v2','--output-dir',str(tmp_path)])
    assert runner.main()==0
    assert observed[0]==('format20','schema_v2_format512')
