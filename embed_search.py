
import sys, numpy as np
from sentence_transformers import SentenceTransformer
from common import *

name = sys.argv[1] if len(sys.argv) > 1 else "sentence-transformers/all-MiniLM-L6-v2"
rows = load_courses()
model = SentenceTransformer(name)
D = model.encode([course_text(r) for r in rows], normalize_embeddings=True)

for q in QUERIES:
    qv = model.encode([q["text"]], normalize_embeddings=True)[0]
    show("EMB " + name.split("/")[-1], q, rows, D @ qv)
