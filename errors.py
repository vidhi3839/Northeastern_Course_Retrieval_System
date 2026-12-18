import json, csv, math, sys
from common import *
import evaluate as E 

thr = float(sys.argv[sys.argv.index("--threshold")+1]) if "--threshold" in sys.argv else 0.6
rows = {r["Course"]: r for r in load_courses()}
out = []

for n, run in E.runs.items():
    for q in QUERIES:
        g, r = E.grades(q), run[q["id"]]
        s = E.ndcg(r, g)
        if s is None or s >= thr: continue
        best = max(g.values()); best_courses = [c for c, v in g.items() if v == best]
        first = next((i+1 for i, c in enumerate(r) if g.get(c, 0) == best), None)
        above = [f"{c} {rows[c]['Title']} (score {g.get(c, 'none')})" for c in r[:(first-1 if first else 10)] if g.get(c, 0) < best]
        missed = [f"{c} {rows[c]['Title']}" for c, v in g.items() if v >= 1 and c not in r[:10]]
        out.append([n, q["id"], q["text"], q["type"], f"{s:.2f}", first or "not in top 10", " | ".join(above[:4]), " | ".join(missed), ""])

out.sort(key=lambda x: float(x[4]))

with open(os.path.join(HERE, "error_cases.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["System","Query","QueryText","Type","nDCG@10","Rank of best course","Ranked above it (not the best)","Relevant courses missed from top 10","WHY (write 1-2 sentences)"]); w.writerows(out)

print(f"\n{len(out)} failure cases (nDCG@10 < {thr}) -> error_cases.csv")