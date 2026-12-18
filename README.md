# FCC Fraud Complaint Triage

A reproducible financial crime analytics project comparing arrival order and evidence-based ranking at a fixed review capacity. Both study weeks and all outcomes are synthetic. The included result shows 9 versus 34 leads worth follow-up in the first 50 reviews.

[Portfolio case study](https://diponegoroindadewi-tech.github.io/portfolio/fraud-complaint-triage.html)

## Run locally

Clone the repository and run the study from the project root. Python 3.10+ is required. The analysis and dashboard use the standard library at runtime.

```sh
git clone https://github.com/diponegoroindadewi-tech/FCC.git
cd FCC
python3 -m fcc
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the dashboard](http://127.0.0.1:8000/dashboard/) while the server is running. Adjust the review budget from 25 to 100 and inspect cases each ranking leaves outside the cutoff. Run `python3 -m fcc --output another-results.json` to export a separate copy. The dashboard reads `results.json` from the project root.

## Project layout

| Path | Responsibility |
| --- | --- |
| `fcc/models.py` | Immutable report and candidate records, plus the evidence scoring strategy |
| `fcc/synthetic.py` | Seeded intake and simulated follow-up outcomes |
| `fcc/repository.py`, `fcc/triage.sql` | SQLite source deduplication and aggregation |
| `fcc/study.py` | Development split, held-out evaluation, and case-level audit |
| `fcc/__main__.py` | CLI entry point and JSON export |
| `dashboard/` | Standalone browser dashboard |
| `notebooks/triage.ipynb` | Optional walkthrough for a Jupyter environment |
| `tests/` | Deduplication, ranking ties, and reproduction checks |

## Evaluation

An entity and allegation type define a candidate. The SQL keeps the earliest copy of each evidence item and counts distinct sources. Week 1 is used to compare scoring weights. Week 2 compares the frozen score and arrival order using the same candidate set and review budgets. Follow-up outcomes are held outside the scoring query. Verified entity IDs are supplied in this exercise. The synthetic generator encodes the relationship between some intake evidence and later review-worthiness, so the measured gain applies to this scenario.
