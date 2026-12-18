import numpy as np
from common import *

_cache = {}
def _cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def bm25_scores(rows, queries):
    def go():
        from rank_bm25 import BM25Okapi
        b = BM25Okapi([tok(course_text(r)) for r in rows])
        return [np.array(b.get_scores(tok(q["text"]))) for q in queries]
    return _cached("bm25", go)

def emb_scores(model_name):
    def f(rows, queries):
        def go():
            from sentence_transformers import SentenceTransformer
            m = SentenceTransformer(model_name)
            D = m.encode([course_text(r) for r in rows], normalize_embeddings=True)
            Q = m.encode([q["text"] for q in queries], normalize_embeddings=True)
            return [D @ qv for qv in Q]
        return _cached(model_name, go)
    return f

def rrf(score_lists, taken_mask, k=60):
    """Reciprocal rank fusion. Already-taken courses are left out of every ranking first.
    A system contributes only for courses it scored above 0 (BM25 gives 0 to courses with no word match)."""
    n = len(score_lists[0]); fused = np.zeros(n)
    idx = [i for i in range(n) if not taken_mask[i]]
    for s in score_lists:
        order = sorted(idx, key=lambda i: -s[i])
        for rank, i in enumerate(order, 1):
            if s[i] > 0: fused[i] += 1.0 / (k + rank)
    for i in range(n):
        if taken_mask[i]: fused[i] = -1.0
    return fused

def hybrid(embed_name):
    def f(rows, queries):
        a = bm25_scores(rows, queries); b = emb_scores(embed_name)(rows, queries)
        out = []
        for q, sa, sb in zip(queries, a, b):
            mask = [r["Course"] in q["taken"] for r in rows]
            out.append(rrf([sa, sb], mask))
        return out
    return f

MINI = "sentence-transformers/all-MiniLM-L6-v2"
MPNET = "sentence-transformers/all-mpnet-base-v2"
SYSTEMS = {
    "bm25": bm25_scores,
    "minilm": emb_scores(MINI),
    "mpnet": emb_scores(MPNET),
    "hybrid_minilm": hybrid(MINI),
    "hybrid_mpnet": hybrid(MPNET),
}