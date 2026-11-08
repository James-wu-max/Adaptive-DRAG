"""Offline serialization adapter; reuses frozen statistics without changing calculations."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from scripts.analyze_relation_validation import load_records,paired_test
p=argparse.ArgumentParser();p.add_argument('--run-dir',type=Path,required=True);args=p.parse_args()
data=load_records(args.run_dir)
result={reference:paired_test(data[reference],data['Relation-D']) for reference in ('DRAG-Full','DRAG-NoRetDebate','Relation-D-NoGate')}
(args.run_dir/'analysis/paired_statistics.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=lambda scalar:scalar.item())+'\n')
