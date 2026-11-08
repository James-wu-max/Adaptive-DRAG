"""Serialize the same frozen paired statistics for the two-method comparison."""
from pathlib import Path
import sys,argparse,json
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from scripts.analyze_relation_validation import load_records,paired_test
p=argparse.ArgumentParser();p.add_argument('--run-dir',type=Path,required=True);args=p.parse_args();d=load_records(args.run_dir)
r={'DRAG-Full':paired_test(d['DRAG-Full'],d['Relation-D'])}
(args.run_dir/'analysis/paired_statistics.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n')
