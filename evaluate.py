import json, csv, math
from collections import defaultdict
from common import *
runs = json.load(open(os.path.join(HERE, "runs.json")))
new = {}
for fn in ["judgments_new.csv", "judgments_new2.csv"]:
    p = os.path.join(HERE, fn)
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            if r["Score"].strip() != "": new[(r["Query"], r["Course"])] = int(r["Score"])

def grades(q):
    g = dict(q["judged"])
    for (qid, c), s in new.items():
        if qid == q["id"]: g[c] = s
    return g

def ndcg(ranked, g, k=10):
    dcg = sum((2**g.get(c, 0)-1)/math.log2(i+2) for i, c in enumerate(ranked[:k]))
    ideal = sorted(g.values(), reverse=True)[:k]
    idcg = sum((2**x-1)/math.log2(i+2) for i, x in enumerate(ideal))
    return dcg/idcg if idcg else None

def recall(ranked, g, k=10):
    rel = {c for c, s in g.items() if s >= 1}
    return len(rel & set(ranked[:k]))/len(rel) if rel else None

names = list(runs)
per = {n: {} for n in names} 
for n in names:
    for q in QUERIES:
        if q["id"] not in runs[n]: continue
        g, r = grades(q), runs[n][q["id"]]
        per[n][q["id"]] = (ndcg(r, g), recall(r, g), sum(c not in g for c in r[:10]))

def avg(n, ids, j):
    v = [per[n][i][j] for i in ids if i in per[n] and per[n][i][j] is not None]
    return sum(v)/len(v) if v else float("nan")

allids = [q["id"] for q in QUERIES]
print("Unjudged courses count as not relevant.\n")
print(f"{'system':14s} {'nDCG@10':>8s} {'Recall@10':>10s} {'unjudged':>9s}")

for n in names:
    print(f"{n:14s} {avg(n,allids,0):8.3f} {avg(n,allids,1):10.3f} {avg(n,allids,2):9.1f}")

for label, key in [("query type", "type"), ("interest area", "area")]:
    groups = defaultdict(list)
    for q in QUERIES: groups[q[key]].append(q["id"])
    print(f"\nnDCG@10 by {label}  (number of queries in brackets)")
    print(f"{key:12s} " + " ".join(f"{n:>13s}" for n in names))
    for gname, ids in sorted(groups.items()):
        print(f"{gname+' ['+str(len(ids))+']':12s} " + " ".join(f"{avg(n,ids,0):13.2f}" for n in names))

print("\nPer query nDCG@10:")
print("query  " + " ".join(f"{n:>13s}" for n in names))

for q in QUERIES:
    print(f"{q['id']:6s} " + " ".join(f"{(per[n].get(q['id'],(0,))[0] or 0):13.2f}" for n in names))