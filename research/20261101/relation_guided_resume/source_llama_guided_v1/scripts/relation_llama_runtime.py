"""Llama-only adapter: reuse the tested native runtime and its exact request-cache contract."""
from pathlib import Path
import json
import subprocess
from scripts.relation_validation_runtime import Runtime as NativeRuntime, guided_decoding_contract


class ResourcesUnavailable(RuntimeError):
    pass


def require_resources(gpu_free_mb=None, memory_available_gib=None):
    if gpu_free_mb is None:
        gpu_free_mb=int(subprocess.check_output(['nvidia-smi','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip())
    if memory_available_gib is None:
        mem={key:int(value.strip().split()[0]) for key,value in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())}
        memory_available_gib=mem['MemAvailable']/1024**2
    if gpu_free_mb<36000 or memory_available_gib<90:
        raise ResourcesUnavailable('Native Llama resource preflight not satisfied; no model initialization attempted')
    return {'gpu_free_mb':gpu_free_mb,'memory_available_gib':memory_available_gib}


def make_runtime(output_dir, control_limit=256, guided_controller=False):
    if control_limit not in (256, 512):
        raise ValueError('Control output cap must be frozen256or512')
    require_resources()
    runtime = NativeRuntime(control_limit=control_limit)
    if runtime.identity.get('backend') != 'vllm0.6.6.post1' or runtime.identity.get('seed') != 2024:
        runtime.close()
        raise RuntimeError('Frozen native Llama runtime identity differs')
    if guided_controller:
        runtime.controller_schema=json.loads((Path(__file__).resolve().parents[1]/'research/20261101/relation_guided_resume/controller_schema.json').read_text())
        runtime.controller_decoding=guided_decoding_contract(runtime.controller_schema)
    runtime.backend = 'llama'
    runtime.report_root = str(Path(output_dir).resolve())
    return runtime
