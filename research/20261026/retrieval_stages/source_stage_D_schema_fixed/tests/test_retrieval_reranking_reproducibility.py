"""The same retrieved pool must rank identically across Python hash seeds."""
import json
import os
from pathlib import Path
import subprocess
import sys


def test_retrieval_rank_and_scores_are_identical_across_process_hash_seeds():
    root=Path(__file__).resolve().parents[1]
    code=r"""import ast,json,unicodedata
from pathlib import Path
path=Path('model/retrieval_reranking.py')
tree=ast.parse(path.read_text())
tree.body=[node for node in tree.body if not(isinstance(node,ast.ImportFrom) and node.module=='s2g_drag')]
namespace={'_norm':lambda value:' '.join(unicodedata.normalize('NFKC',str(value)).casefold().split())}
exec(compile(tree,str(path),'exec'),namespace)
case=json.loads(Path('tests/fixtures/retrieval_reranking_tie.json').read_text())
ranked=namespace['rerank_e5_candidates'](case['question'],case['query'],case['hits'],20)
print(json.dumps([(row['corpus_index'],row['lexical_rank'],row['fused_score']) for row in ranked]))
"""
    results=[]
    for seed in ['0','1','42','2024']:
        result=subprocess.check_output([sys.executable,'-c',code],cwd=root,
            env=dict(os.environ,PYTHONHASHSEED=seed),text=True,timeout=10)
        results.append(json.loads(result))
    assert all(result==results[0] for result in results)
    assert len(results[0])==20
