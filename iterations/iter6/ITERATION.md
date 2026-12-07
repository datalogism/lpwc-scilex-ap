# Iteration 6: grid declaration and annotations

- **Status:** built (2026-11-12); X-DigCheck report in `validation/`.
- **Type:** extension  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the grid declaration, the mapping, the
    shapes, the CQs and this note. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** ORSD §10.c, iter6. Up to iter5, what a grid dimension may contain lived in
  review-specific shapes with hard-coded IRIs (`ucd-binary-dimension`, `ucd-granularity-values`,
  `ucd-order-of-magnitude`, `ucd-task-implication`), and value types were guessed from dimension
  names (`NB*`). Codes were plain `dcterms:subject` links (AR3 deferred).
- **Built on:** iter5 step 1 (iter4 regressions fixed). iter5's survey record (SR1–SR21) is not
  built yet: it waits for SciLEx's bundle (SX-1), and iter6 does not depend on it.

## Changes

| Area | Change | Requirement |
|---|---|---|
| Collection profile | Per dimension, `values` (`binary`, `closed` + `list`, `magnitude`, `integer`, `open`; `other_to` for a binary dimension), `broader` (hierarchy) and `implies` (implication rules). Schema: `mappings/collection-profile.schema.json`. | UCR3, UCR4, UCR20 |
| UCD profile | `*_BIN` binary; `GRANULARITY`, `MANUALANNOTATION`, `BENCHMARKTYPE` closed; `NB*` magnitude; `TASK`: `EndToEndRE` broader `RelationExtraction`; `RelationClassif` and `RelationIdentification` imply `RelationExtraction`. | UCR4, UCR20 |
| Split | `LINEARIZEDGRAPH_BIN` held linearisation formats (`p(s,o)`, `JsonData`…) in place of 1. They move to a new dimension `LINEARIZATION`, and the paper is also coded `LINEARIZEDGRAPH_BIN:1`. | iter2 report |
| Mapping | New `sparql/03c-grid.ru`, filled by `ap_profile.py` (`{{GRID_VALUE_TYPES}}`, `{{GRID_ALLOWED}}`, `{{GRID_SPLIT}}`, `{{GRID_BROADER}}`, `{{GRID_IMPLIES}}`): `sxv:valueType` on schemes, typed `rdf:value` (`xsd:boolean`, `xsd:integer`, `xsd:double`), `sxv:OutOfGridValue`, `skos:broader`, `sxv:implies`. The FnO `value_key` reads orders of magnitude where the grid declares them (the `NB*` name rule remains as a fallback). | UCR4, D38 |
| Annotations | One `oa:Annotation` per (paper, code): `oa:hasTarget` the paper, `oa:hasBody` the concept, `oa:motivatedBy oa:classifying` (`oa:tagging` for free keywords). `dcterms:subject` is kept as the CQ shortcut. Annotator and date come with the survey bundle (SR8). | AR3 |
| Ontology 0.6.0 | `sxv:ValueType` and its five individuals, `sxv:valueType`, `sxv:OutOfGridValue` (⊑ `skos:Concept`), `sxv:implies` (⊑ `skos:semanticRelation`); Web Annotation terms reused. | NFR3 |
| Shapes | General: `annotation`, `out-of-grid-value` (warning). Removed: `ucd-binary-dimension`, `ucd-granularity-values`, `ucd-order-of-magnitude`, now covered by the UCD declaration and the general shape. `ucd-task-implication` is kept as the UCD-level check of the rule. | UCR4, AR3 |
| CQs | New `gcq37-annotated-papers`, `gcq51-grid-dimensions`, `gcq61-implication-violations`; `gcq52` also reports out-of-grid values. | GCQ37, GCQ51, GCQ52, GCQ61 |

## Decision D38

An implication rule is not a hierarchy. `EndToEndRE` *is a kind of* relation extraction
(`skos:broader`), but relation classification is a *step* that requires it (`sxv:implies`). A
paper coded with a premise satisfies the rule when it is coded with the required value or with
any narrower value of it (`skos:broader*`). This reproduces the UCD rule "RC / RI ⇒ RE or
EndToEndRE": GCQ61 returns the same 127 (paper, rule) pairs as `ucd-task-implication`.

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter6
.venv/Scripts/python iterations/iter6/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter6
.venv/Scripts/python scripts/orsd_todo.py iterations/iter6      # after each §10 change
bash scripts/xdc_publish.sh   # then sync in X-DigCheck, then:
.venv/Scripts/python scripts/xdc_report.py iterations/iter6
```
