import sys, csv, random, math
from collections import Counter
from common import *

def all_pairs():
    d = {}
    for q in QUERIES:
        for c, s in q["judged"].items(): d[(q["id"], c)] = s
    for fn in ["judgments_new.csv", "judgments_new2.csv"]:
        p = os.path.join(HERE, fn)
        if os.path.exists(p):
            for r in csv.DictReader(open(p)):
                if r["Score"].strip() != "": d[(r["Query"], r["Course"])] = int(r["Score"])
    return d
if sys.argv[1] == "sample":
    d = all_pairs(); rows = {r["Course"]: r for r in load_courses()}; qt = {q["id"]: q for q in QUERIES}
    random.seed(6200); keys = sorted(d); pick = random.sample(keys, max(1, round(0.2*len(keys))))
    pick.sort(key=lambda k: (int(k[0][1:]), k[1]))
    with open(os.path.join(HERE, "overlap_sheet.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Query","QueryText","Course","Title","Description","Score"])
        for qid, c in pick: w.writerow([qid, qt[qid]["text"], c, rows[c]["Title"], rows[c]["Description"], ""])
    print(f"{len(pick)} of {len(keys)} pairs -> overlap_sheet.csv")
else:
    def load(p): return {(r["Query"], r["Course"]): int(r["Score"]) for r in csv.DictReader(open(p)) if r["Score"].strip() != ""}
    a, b = load(sys.argv[2]), load(sys.argv[3]); keys = sorted(set(a) & set(b))
    n = len(keys); agree = sum(a[k] == b[k] for k in keys)/n
    pa, pb = Counter(a[k] for k in keys), Counter(b[k] for k in keys)
    pe = sum((pa[c]/n)*(pb[c]/n) for c in (0, 1, 2))
    kappa = (agree-pe)/(1-pe) if pe < 1 else float("nan")
    do = sum(abs(a[k]-b[k]) for k in keys)/n/2
    de = sum((pa[i]/n)*(pb[j]/n)*abs(i-j) for i in (0,1,2) for j in (0,1,2))/2
    wk = 1-do/de if de else float("nan")
    print(f"pairs compared: {n}\npercent agreement: {agree:.3f}\nCohen's kappa: {kappa:.3f}\nweighted kappa (linear): {wk:.3f}")
    print("\nDisagreements:")
    for k in keys:
        if a[k] != b[k]: print(f"  {k[0]} {k[1]}: {a[k]} vs {b[k]}")