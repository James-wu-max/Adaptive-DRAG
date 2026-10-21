"""Load the installed native vLLM engine and verify local generation."""
import argparse,json,time
from pathlib import Path
from vllm import LLM,SamplingParams
from transformers import AutoTokenizer
p=argparse.ArgumentParser()
p.add_argument("--model",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True)
a=p.parse_args()
started=time.perf_counter()
engine=LLM(model=str(a.model),dtype="half",tensor_parallel_size=1,seed=2024,
    gpu_memory_utilization=0.85,max_model_len=4352,max_num_seqs=32,max_num_batched_tokens=8192,
    enforce_eager=True,enable_prefix_caching=True,disable_custom_all_reduce=True)
tok=AutoTokenizer.from_pretrained(a.model)
messages=[[{"role":"user","content":"Return only the number: 2 + 2 = ?"}],
          [{"role":"user","content":"Return only the number: 3 + 4 = ?"}]]
prompts=[tok.apply_chat_template(m,tokenize=False,add_generation_prompt=True) for m in messages]
result=engine.generate(prompts,SamplingParams(temperature=0,max_tokens=16,seed=2024),use_tqdm=False)
data={"outputs":[x.outputs[0].text for x in result],"elapsed_seconds":time.perf_counter()-started,
      "backend":"vllm","model":str(a.model)}
a.output_dir.mkdir(parents=True,exist_ok=True)
(a.output_dir/"summary.json").write_text(json.dumps(data,indent=2)+"\n")
print(json.dumps(data),flush=True)
