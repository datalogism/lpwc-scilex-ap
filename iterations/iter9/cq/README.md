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
