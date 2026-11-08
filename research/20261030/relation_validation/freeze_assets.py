from pathlib import Path
import json,hashlib,datetime,time
root=Path('.').resolve();out=root/'research/20261030/relation_validation'
files=[root/'wiki_corpus/e5_flat_inner.index',root/'wiki_corpus/wiki18_100w.jsonl',root/'tmp/matched_e2e/wiki18_offsets.npy']
for directory in ('models/Llama-3.1-8B-Instruct','models/e5-base-v2'):
 files += sorted(p for p in (root/directory).rglob('*') if p.is_file())
results={}
for p in files:
 before=p.stat();h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
 after=p.stat();assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
 results[str(p.relative_to(root))]={'path':str(p),'bytes':after.st_size,'mtime_ns':after.st_mtime_ns,'sha256':h.hexdigest()}
 temp=out/'assets_sha256.json.tmp';temp.write_text(json.dumps({'status':'running','completed':len(results),'total':len(files),'files':results},indent=2)+'\n');temp.replace(out/'assets_sha256.json')
 print(json.dumps({'hashed':str(p.relative_to(root)),'completed':len(results),'total':len(files)}),flush=True)
(out/'assets_sha256.json').write_text(json.dumps({'status':'complete','checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':results},indent=2)+'\n')
