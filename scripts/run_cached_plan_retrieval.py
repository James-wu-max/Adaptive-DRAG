"""Replay frozen question/premise queries on full E5, without a planner call.

This controls planner variation and allows CPU execution. Labels are used only
after all candidate selection. Input samples remain development samples.
"""
import argparse
import json
import time
from pathlib import Path

import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from threadpoolctl import threadpool_limits

from pcrr_core import anchored_title_rrf, rrf_fuse, select_minimal_proof_set
from run_decision_bridge_retrieval import materialize_titles, normalized


def metrics(rows, key):
    recall, any_hit, complete = [], [], []
    for row in rows:
        gold = {normalized(t) for t in row['gold_support_titles']}
        found = {normalized(h['title']) for h in row[key]}
        overlap = len(gold & found)
        recall.append(overlap / len(gold))
        any_hit.append(int(overlap > 0))
        complete.append(int(overlap == len(gold)))
    return dict(mean_title_recall=sum(recall)/len(rows),
                any_support_title_recall=sum(any_hit)/len(rows),
                complete_bridge_title_recall=sum(complete)/len(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plans', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--threads', type=int, default=8)
    args = parser.parse_args()
    started = time.monotonic()
    torch.set_num_threads(args.threads)
    faiss.omp_set_num_threads(args.threads)
    # FAISS can call BLAS, whose thread pool is independent of its OMP limit.
    threadpool_limits(limits=args.threads)
    records = json.loads(args.plans.read_text())
    requests, grouped = [], []
    for row in records:
        queries = [row['question'], *[p['query'] for p in row['pcrr_plan']['premises']]]
        grouped.append(queries)
        requests.extend(queries)
    encoder = SentenceTransformer(str(Path('models/e5-base-v2').resolve()),
                                  device='cpu', local_files_only=True)
    encoder.max_seq_length = 128
    vectors = encoder.encode(['query: '+q for q in requests], normalize_embeddings=True,
                             convert_to_numpy=True, batch_size=16).astype(np.float32)
    print('Encoded frozen queries; loading full index', flush=True)
    index = faiss.read_index('wiki_corpus/e5_flat_inner.index')
    scores, indices = index.search(vectors, 50)
    print('Search completed; resolving corpus titles', flush=True)
    titles = materialize_titles(Path('wiki_corpus/wiki18_100w.jsonl'), indices)
    rows, cursor = [], 0
    keys = ['question_only', 'question_unique_titles', 'multihop_rrf',
            'legacy_query_coverage', 'title_rrf', 'anchored_title_rrf', 'candidate_pool']
    for source, queries in zip(records, grouped):
        lists = []
        for _ in queries:
            lists.append([dict(rank=r, corpus_index=int(i), title=titles[int(i)], score=float(s))
                          for r, (i, s) in enumerate(zip(indices[cursor], scores[cursor]), 1) if i >= 0])
            cursor += 1
        q, premises = lists[0], lists[1:]
        row = dict(id=source['id'], question=source['question'],
                   request_hits=[dict(query=query, hits=hits) for query, hits in zip(queries, lists)],
                   question_only=q[:10],
                   question_unique_titles=anchored_title_rrf(q, [], 10, 10),
                   multihop_rrf=rrf_fuse(lists, 10),
                   legacy_query_coverage=select_minimal_proof_set(q, premises, 10),
                   title_rrf=anchored_title_rrf(q, premises, 10, 0),
                   anchored_title_rrf=anchored_title_rrf(q, premises, 10, 3),
                   candidate_pool=[h for hits in lists for h in hits])
        # Attach evaluation metadata only after ranking has finished.
        row['gold_support_titles'] = source['gold_support_titles']
        rows.append(row)
    summary = dict(samples=len(rows), index_vectors=int(index.ntotal), topk=10, candidate_k=50,
                   anchor_count=3, device='cpu', elapsed_seconds=time.monotonic()-started,
                   reporting_limit='Frozen historical plans on draft development samples; retrieval-only, no answer EM/F1. Candidate pool is an upper bound, not a Top-10 method.',
                   metrics={key: metrics(rows, key) for key in keys})
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, value in [('results', rows), ('summary', summary)]:
        (args.output_dir / (name+'.json')).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
