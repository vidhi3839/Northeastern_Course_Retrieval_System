import sys
from common import *
from systems import SYSTEMS
import evaluate as E

rows = load_courses()
names = sys.argv[1:] or list(SYSTEMS)
have = [q for q in QUERIES if q["taken"]]

print(f"\n\nAveraged over the {len(have)} queries with taken courses")
print(f"{'system':14s} {'filter':>7s} {'nDCG@10':>8s} {'Recall@10':>10s} {'taken in top 10':>16s}")

for n in names:
    for label, on in [("off", False), ("on", True)]:
        qs = have if on else [dict(q, taken=[]) for q in have]
        scores = SYSTEMS[n](rows, have) if on else None
        if not on:
            import systems; systems._cache.clear(); scores = SYSTEMS[n](rows, qs); systems._cache.clear()
        nd, rc, bad = [], [], 0
        for q, orig, s in zip(qs, have, scores):
            r = [rows[i]["Course"] for i in top_k(s, rows, q["taken"], 10)]
            g = E.grades(orig)
            nd.append(E.ndcg(r, g)); rc.append(E.recall(r, g)); bad += len(set(r) & set(orig["taken"]))
        print(f"{n:14s} {label:>7s} {sum(nd)/len(nd):8.3f} {sum(rc)/len(rc):10.3f} {bad:16d}")