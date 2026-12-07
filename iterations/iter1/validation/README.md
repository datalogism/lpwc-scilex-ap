# Iteration 1: X-DigCheck report

X-DigCheck project `scilex-lpwc-ap-local-mirror-262504`, iteration `iter1`
(id `c598e3af96364e579ecd47798826c589`), computed 2026-11-10T12:48Z.
It was published from a git snapshot of the working tree (`scripts/xdc_publish.sh`).

| | Result | Details |
|---|---|---|
| Competency questions | **8 / 8 general CQs answered (100 %)**. The 8 UCD-specific CQs also answer on X-DigCheck's endpoint. | [`cq_results/`](cq_results/README.md) |
| SHACL | **10 / 24 (shape, target class) pairs pass (41.7 %)**. Most failures are artefacts of how the shapes are written relative to X-DigCheck's per-class evaluation. There are 4 real data defects plus 1 source-grid finding. | [`shacl_validation_results/`](shacl_validation_results/README.md) |
| Ontology coverage | 26 classes / 48 properties declared. The KG uses 24 / 42 of them. There are **0 undeclared** KG classes or properties. | [`ontology_gap_analysis/`](ontology_gap_analysis/README.md) |

`xdigcheck_dashboard.json` is the dashboard as X-DigCheck serves it
(`GET /api/repositories/scilex-lpwc-ap-local-mirror-262504/dashboard`). Iteration 2 (correction)
is driven by this report.
