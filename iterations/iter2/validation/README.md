# Iteration 2: X-DigCheck report

X-DigCheck project `scilex-lpwc-ap-local-mirror-262504`, iteration `iter2`. It was published with
`scripts/xdc_publish.sh` and exported with `python scripts/xdc_report.py iterations/iter2`.

| | iter1 | iter2 run 1 | **iter2 run 2 (final)** |
|---|---:|---:|---:|
| CQs answered | 8 / 8 | 20 / 21 | **21 / 21 (100 %)** |
| SHACL pairs passing | 10 / 24 (41.7 %) | 19 / 24 (79.2 %) | **21 / 24 (87.5 %)** |
| Undeclared KG classes / properties | 0 / 0 | 0 / 0 | **0 / 0** |
| KG triples | 67,583 | 67,637 | 67,651 |

**Run 1** (archived in [`run1/`](run1/)) surfaced three problems, which were fixed inside this
correction iteration:

- `ucd:DonePaperCodedShape` and `ucd:TaskImplicationShape` used `VALUES`, which **SHACL forbids in
  SPARQL constraints**. pyshacl refused to run them.
- 14 DATASET concepts, created only from `DATASET_CREATED` tags, had no `skos:notation`. They now
  inherit it in `04-coding.ru`.
- `gcq52` correctly returned *no* uninterpretable tag. X-DigCheck counts an empty answer as a
  failure, so GCQ52 now returns one row per interpretation status, with counts.

**Run 2**: the three pairs that still fail are **genuine findings in the source data**. They are
not modelling defects. See [`shacl_validation_results/README.md`](shacl_validation_results/README.md).

- [`cq_results/`](cq_results/README.md) has every CQ with its row count and first rows.
- [`shacl_validation_results/`](shacl_validation_results/) has `summary.md`, generated per pair,
  and `xdigcheck_shacl_detail.json`, the full pyshacl results.
- [`ontology_gap_analysis/`](ontology_gap_analysis/README.md) has the coverage metrics and the
  instances per class.
