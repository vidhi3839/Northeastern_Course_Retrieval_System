import csv, evaluate as E
from queries import QUERIES
g = {q["id"]: E.grades(q) for q in QUERIES}
rows = list(csv.DictReader(open("overlap_sheet.csv", encoding="utf-8")))
with open("my_scores.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["Query", "Course", "Score"])
    w.writerows([r["Query"], r["Course"], g[r["Query"]][r["Course"]]] for r in rows)
print(len(rows), "scores -> my_scores.csv")