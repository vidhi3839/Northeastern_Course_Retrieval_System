# Northeastern Course Retrieval System

Recommends Northeastern CS and DS courses (Spring 2027 catalog) for a short, plain-language query.

## Results

30 queries, 92 courses, 697 judged query-course pairs.

| System | nDCG@10 | Recall@10 |
|---|---|---|
| BM25 | 0.561 | 0.547 |
| MiniLM (all-MiniLM-L6-v2) | 0.857 | 0.823 |
| MPNet (all-mpnet-base-v2) | 0.854 | 0.792 |
| Hybrid BM25 + MiniLM | 0.717 | 0.680 |
| Hybrid BM25 + MPNet | 0.727 | 0.684 |

Agreement on 139 pairs (20%): 82.0%, Cohen's kappa 0.703, weighted kappa 0.771.

## Setup

Python 3.10+.

    python -m venv venv
    source venv/bin/activate        # Windows: venv\Scripts\activate
    pip install -r requirements.txt

The first run of an embedding model downloads it, so it needs internet.

## Reproduce

| Command | What it does |
|---|---|
| `python evaluate.py` | Metrics from the saved `runs.json` |
| `python pool.py` | Runs all five systems and rewrites `runs.json` and `judge_sheet.csv` |
| `python taken_compare.py` | With and without the already-taken filter |
| `python errors.py` | Failure cases (rewrites `error_cases.csv`) |
| `python kappa.py compare my_scores.csv overlap_sheet.csv` | Annotator agreement |
| `python bm25_search.py` | Prints BM25 results for each query |
| `python embed_search.py [model]` | Prints embedding results for each query |

## Files

- `courses.csv`: course number, title, description, level, prerequisites
- `queries.py`: 30 queries, taken courses and first-round judgments
- `judgments_new2.csv`: later judgments
- `overlap_sheet.csv`, `my_scores.csv`: the two annotators' scores for the agreement sample
- `runs.json`: top 10 per query for each system
- `error_cases_filled.csv`: failure cases with explanations for ten of them
- `final_report.pdf`: report with profiles, narratives and judgments

## Judging scale

2 = the course is mainly about what the student wants; 1 = the description covers part of it or is closely related; 0 = not helpful (general background or a passing mention). Graduate and undergraduate
versions of a course receive the same score. Courses already taken are removed from the rankings.

Course descriptions come from the Northeastern University catalog.
