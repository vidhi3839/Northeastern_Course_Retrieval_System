import csv, re, os
from queries import QUERIES
HERE = os.path.dirname(os.path.abspath(__file__))
STOP = set("a an the and or of to in on at for with by from as is are was were be been it its this that "
           "how do does did what which who i my me we you your can could would should will about into "
           "once some something".split())

def load_courses():
    return list(csv.DictReader(open(os.path.join(HERE, "courses.csv"), encoding="utf-8")))

def tok(s, drop_stop=True):
    t = re.findall(r"[a-z0-9]+", s.lower())
    return [w for w in t if w not in STOP] if drop_stop else t

def course_text(r):
    return r["Title"] + ". " + r["Description"]

def top_k(scores, rows, taken, k):
    """Rank by score, dropping already-taken courses (same rule for every system)."""
    order = sorted(range(len(rows)), key=lambda i: -scores[i])
    return [i for i in order if rows[i]["Course"] not in taken and scores[i] != 0][:k]

def show(name, q, rows, scores, k=10):
    print(f"\n [{name}] {q['id']}: \"{q['text']}\"  (taken, removed: {q['taken'] or 'none'})")
    for rank, i in enumerate(top_k(scores, rows, q["taken"], k), 1):
        r = rows[i]
        print(f"{rank:2d}. {scores[i]:6.3f}  {r['Course']:8s} {r['Title'][:46]:46s} judged={q['judged'].get(r['Course'], '-')}")
