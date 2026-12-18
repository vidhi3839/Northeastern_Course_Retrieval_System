import sys
from rank_bm25 import BM25Okapi
from common import *
drop = "--keep-stopwords" not in sys.argv
rows = load_courses()
bm25 = BM25Okapi([tok(course_text(r), drop) for r in rows])
for q in QUERIES:
    show("BM25" + ("" if drop else " (stopwords kept)"), q, rows, bm25.get_scores(tok(q["text"], drop)))
