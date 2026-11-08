"""Stage B: fuse E5 candidate rank with local lexical evidence rank."""
from __future__ import annotations

from collections import Counter
import math
import re

from .s2g_drag import _norm


_STOP_WORDS = set('a an the is are was were be been being of in on at to for from by with and or that this which who what where when how does do did would could should than'.split())


def _terms(text):
    return set(re.findall(r'\w+', _norm(text))) - _STOP_WORDS


def rerank_e5_candidates(question, query, hits, topk=3):
    """RRF over dense rank and local IDF-weighted title/body overlap; no labels."""
    if not hits:
        return []
    hits = sorted(hits, key=lambda hit: (int(hit['rank']), int(hit['corpus_index'])))
    terms = sorted(_terms(question) | _terms(query))
    titles = [_terms(hit.get('title', '')) for hit in hits]
    bodies = [_terms(hit.get('contents', '')) for hit in hits]
    frequency = Counter(term for title, body in zip(titles, bodies) for term in title | body)
    # This is a local lexical score over the recalled pool, not corpus BM25.
    lexical = [math.fsum(math.log(1 + (len(hits) + .5) / (frequency[term] + .5))
                   * (2 * (term in title) + (term in body)) for term in terms)
               for title, body in zip(titles, bodies)]
    if not any(lexical):
        return hits[:topk]
    lexical_order = sorted((i for i in range(len(hits)) if lexical[i] > 0),
                           key=lambda i: (-lexical[i], int(hits[i]['rank'])))
    lexical_ranks = {index: rank for rank, index in enumerate(lexical_order, 1)}
    fused = {i: 1 / (60 + int(hits[i]['rank']))
             + (1 / (60 + lexical_ranks[i]) if i in lexical_ranks else 0)
             for i in range(len(hits))}
    ranked = sorted(range(len(hits)), key=lambda i: (
        -fused[i], int(hits[i]['rank']), int(hits[i]['corpus_index']),
    ))
    return [dict(hits[i], local_lexical_score=lexical[i], lexical_rank=lexical_ranks.get(i),
                 fused_score=fused[i]) for i in ranked[:topk]]
