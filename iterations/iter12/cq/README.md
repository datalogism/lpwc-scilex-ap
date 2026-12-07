# Competency questions: iteration 3

CQs come at two levels, as in the ORSD (§6.d). The level is given by the **file-name prefix**, because
X-DigCheck reads only top-level `cq/*.rq`.

| Prefix | Level | Collection |
|---|---|---|
| `gcq<NN>-*.rq` | **general**: valid for any SciLEx collection, answered over all four | ORSD GCQ1–65 |
| `uca-*.rq` | specific | UCA, INFINITY T8.4 tools (raw SciLEx output) |
| `ucb-*.rq` | specific | UCB, CHDO lifecycle (curated, multi-annotator) |
| `ucc-*.rq` | specific | UCC, GOBLIN WG1.1 KE survey (large grid) |
| `ucd-*.rq` | specific | UCD, relation-extraction review ([`specific/ucd_re_review_scq.md`](specific/ucd_re_review_scq.md)) |

New in iter3:
- GCQ1, 2 and 53 now answer **per collection**, through `void:inDataset` and the collection label.
- New general CQs:
  - GCQ4: abstract / link / open access;
  - GCQ50: non-paper items such as software or web pages;
  - GCQ54: workflow status.
- New specific CQs:
  - UCA: search matrix and SciLEx scores;
  - UCB: annotator assignment vs. scoring, and lifecycle steps;
  - UCC: described entities and typed links between entities.

New in iter9 (workflow provenance, needs a SciLEx survey bundle):
- GCQ23 (partial): journal activities by type and agent;
- GCQ28: exclusions, by whom or which criterion, and why;
- GCQ36: annotation campaigns and their participants (people, models);
- GCQ37 now names the annotators (person or software agent);
- GCQ40: automatic annotations by agent, confidence and decision;
- GCQ41: validated papers by validator, and the papers not validated;
- GCQ42: decisions on automatic annotations, by whom, and the value in force.

New in iter10 (reported results, needs a SciLEx survey bundle with a `results` part):
- GCQ19 now says how a dataset is known: "reported results" or "coded as used";
- GCQ63: dataset versions and the results on each;
- GCQ64 (partial): evaluated on / introduced / coded as used (no training use);
- GCQ76: the results a paper reports, with source table, reader model and keeper;
- GCQ77: best score per dataset (or version) and metric;
- UCD: SCQ4.1 (metrics), 4.2 (systems on mixed versions), 4.3 (own vs. third-party results),
  4.4 (saturated benchmarks, threshold 90), 4.5 (best score per year), 4.6 (few-shot settings).
- GCQ63 also lists the lineage the grid declares (revision, derived); GCQ77 leaves out ablation
  and analysis tables; GCQ78 (new) lists scores on another scale than the others of the same
  dataset and metric.

New in iter11 (Survey2026: the first SciLEx release with kept results, and a grid that separates
evaluation from training datasets):
- GCQ64 now gives "coded as evaluated on" (`sxv:evaluatesOn`) and "coded as trained on"
  (`sxv:trainsOn`) when the grid separates them;
- GCQ40, second file `gcq40-pending-proposals`: automatic proposals no person decided on yet
  (SciLEx `<DIM>-AUTO:` tags, schemes of origin `sxv:ProposalTags`), per collection and dimension;
- UCE, the Survey2026 grid (prefix `uce-`, collection `survey2026`):
  - `uce-train-vs-eval-datasets`: papers training on, evaluating on and reporting scores on each dataset;
  - `uce-coded-vs-reported`: papers coded on a dataset without a score on it, and the reverse;
  - `uce-eval-settings`: papers per evaluation setting and training regime;
  - `uce-llm-role-per-year`: role of LLMs in the papers, per year;
  - `uce-paper-types`: papers per sub-corpus and paper type, with those that have reported results.

| Prefix | Level | Collection |
|---|---|---|
| `uce-*.rq` | specific | UCE, Survey2026 relation-extraction review (SciLEx release, 90-dimension grid) |
