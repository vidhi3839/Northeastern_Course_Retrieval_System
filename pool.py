import sys, json, csv
from common import *
from systems import SYSTEMS
args = sys.argv[1:]
names = (args[args.index("--systems")+1] if "--systems" in args else "bm25,minilm,mpnet,hybrid_minilm,hybrid_mpnet").split(",")
K = int(args[args.index("--k")+1]) if "--k" in args else 10
rows = load_courses()
byc = {r["Course"]: r for r in rows}
runs = {}
for n in names:
    all_scores = SYSTEMS[n](rows, QUERIES)
    runs[n] = {q["id"]: [rows[i]["Course"] for i in top_k(s, rows, q["taken"], K)]
               for q, s in zip(QUERIES, all_scores)}
    print("ran", n)
json.dump(runs, open(os.path.join(HERE, "runs.json"), "w"), indent=1)

done = set()
p = os.path.join(HERE, "judgments_new.csv")
if os.path.exists(p):
    done = {(r["Query"], r["Course"]) for r in csv.DictReader(open(p))}
todo = []
for q in QUERIES:
    pooled = []
    for n in names:
        for c in runs[n][q["id"]]:
            if c not in pooled: pooled.append(c)
    for c in sorted(pooled):
        if c not in q["judged"] and (q["id"], c) not in done:
            todo.append([q["id"], q["text"], c, byc[c]["Title"], byc[c]["Description"], ""])
with open(os.path.join(HERE, "judge_sheet.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["Query","QueryText","Course","Title","Description","Score(0/1/2)"]); w.writerows(todo)
print(f"{len(todo)} (query, course) pairs need a score -> judge_sheet.csv")