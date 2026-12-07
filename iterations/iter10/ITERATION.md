# Iteration 10: reported results (benchmarks)

- **Status:** built (2026-12-02); **not yet validated with X-DigCheck** (`validation/` empty). It waits
  for a SciLEx release whose survey bundle has kept results.
- **Type:** mapping  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the model, the mapping, the shapes, the CQs,
    the ORSD update and this note. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** the profile could not hold the results the papers report. The bundle part `results`
  (system, dataset, version, split, setting, metric, value, table, reader model, keeper) was dropped,
  so the RE review's RQ4 (SCQ4.1–4.6: metrics, dataset versions, saturated benchmarks, best score
  per year, few-shot settings) and SCQ3.16–3.19 had no data. Five gaps:
  1. no evaluation / result terms (the profile reused only part of LPWC);
  2. one unqualified `lpwcp:usesDataset` (no "evaluated on");
  3. LPWC types scores as `xsd:string` (B2);
  4. no dataset versions (UCR22);
  5. no source, own vs. third-party system, or setting (UCR23).
- **Built on:** iter9.

## Changes

| Area | Change | Requirement |
|---|---|---|
| Mapping | `rml/survey-results.rml.ttl` stages the `results` rows (`urn:scilex:staging#res*`); the dataset, version, system and metric IRIs come from FnO functions. Run only when the profile names a survey bundle. | UCR23 |
| Functions | `resultDataset`, `resultDatasetNotation`, `resultDatasetVersion`, `resultDatasetVersionNotation`, `resultTask`, `resultTaskNotation`, `resultSystem` (`functions/scilex_udfs.py`). A result's dataset (task) is the concept of the collection's LPWC `dataset` (`task`) dimension, so results and grid codes meet on one IRI. A version the grid's lineage declares is that coded dataset. Systems are keyed like grid values. | UCR22, D40, D41 |
| Grid lineage | New `lineage` on a dimension of the collection profile (schema, `ap_profile.py` placeholder `GRID_LINEAGE`, checks), applied by `sparql/03f-dataset-lineage.ru`: `revisionOf` → `prov:wasRevisionOf`, `derivedFrom` → `prov:wasDerivedFrom`, `sameAs` → `skos:exactMatch`. UCD declares:<br>- TACREV and Re-TACRED revise TACRED;<br>- Re-DocRED revises DocRED;<br>- FewRel 2.0 derives from FewRel;<br>- Fewrel2 = Fewrel2.0. | UCR22, GCQ63 |
| Mapping | `sparql/03e-results.ru`, after 03d (agents) and before 04 (labels). For the papers of the graph only: `lpwcp:hasEvaluation` → `evaluation/<id>` (`lpwc:evaluation`, `prov:Entity`) → `lpwcp:hasEvaluationResult` → `evaluation/<id>/result` (`lpwc:evaluationresult`). See the pattern below. `sparql/99` deletes the staging. | UCR23, D39 |
| Systems | `model/<key>` (`lpwc:model`, concept of `<base>model`), keyed like grid values (R-BERT = RBERT). A system `skos:exactMatch` the PTM / MODEL / ARCHI value of the same key (BERT → `coding/PTM/bert`). A generic name ("Ours", "Proposed model", "Baseline") is minted under its paper. The paper's own system is `lpwcp:introducedBy` the paper. | D41, CR5 |
| Optional fields | Mapped when the bundle gives them (D42, SciLEx request **SX-25**):<br>- `task` → `lpwcp:hasTask`;<br>- `kind` → `sxv:tableKind` (main / ablation / analysis);<br>- `caption`, `row_label`, `column_label`, `cell` → `sxv:sourceCaption`, `sxv:sourceRowLabel`, `sxv:sourceColumnLabel`, `sxv:sourceCell`. | UCR23 |
| Versions | `coding/DATASET/<d>/version/<v>`: an `lpwc:dataset` of its own, `dcterms:isVersionOf` the dataset, which gets `lpwcp:hasVariant "<v>"`. | UCR22, D40 |
| Review | `evaluation/<id>/review`: `oa:Annotation`, target the evaluation, body `sxv:Accepted` (kept) or `sxv:Corrected`, `oa:assessing`, creator and date. Same pattern as the decisions on proposals (iter9). | AR13, D39 |
| Ontology 0.10.0 | On `lpwc:evaluation`: `sxv:proposedSystem`, `sxv:datasetSplit`, `sxv:evaluationSetting`, `sxv:sourceTable`, `sxv:tableKind`, `sxv:sourceCaption`, `sxv:sourceRowLabel`, `sxv:sourceColumnLabel`, `sxv:sourceCell`. On `lpwc:evaluationresult`: `sxv:metric`. Scope note on `lpwcp:metricValue`: an `xsd:decimal` in this profile. | B2, UCR23 |
| Shapes (general) | New `evaluation` (with task, table kind and table context) and `evaluation-result`. `annotation`: the target may be an `lpwc:evaluation`. `lpwc-entity`: `dcterms:isVersionOf` (one `lpwc:dataset`), `lpwcp:hasVariant`, `prov:wasRevisionOf` / `prov:wasDerivedFrom` an `lpwc:dataset`. | UCR22, UCR23 |
| CQ (general) | `gcq19` now separates "reported results" from "coded as used". New: `gcq63-dataset-versions` (declared lineage and versions named in results), `gcq64-dataset-uses`, `gcq76-reported-results`, `gcq77-best-results` (main tables only), `gcq78-score-scale` (a fraction among percentages). | GCQ19, 63, 64, 76–78 |
| CQ (specific, UCD) | New: `ucd-scq4.1-metrics`, `ucd-scq4.2-mixed-versions`, `ucd-scq4.3-result-sources`, `ucd-scq4.4-saturated` (threshold 90), `ucd-scq4.5-best-per-year`, `ucd-scq4.6-few-shot`. | SCQ4.1–4.6 |
| Graffoo | Axioms view regenerated. `scilex-lpwc-ap-profile-results-preview.*` is drawn from the local test graph, because the profile view (drawn from `rdf_data/`) has no results yet. | — |
| ORSD | §6.c B2 resolved; GCQ76–78; §7.b terms; §10: decisions D39–D42, statuses, plan (iter9 and iter10 recorded, venue alignment moved to iter11). `todo.md` regenerated. | — |

Pattern (one score):

```turtle
br:tan_revisiting_2022 lpwcp:hasEvaluation <evaluation/r1> .
<evaluation/r1> a lpwc:evaluation , prov:Entity ;
    lpwcp:hasModel <br/tan_revisiting_2022/model/ours> ;          # "Ours": minted under the paper
    lpwcp:hasDataset <coding/DATASET/docred/version/re-docred> ;   # dcterms:isVersionOf coding/DATASET/docred
    sxv:proposedSystem true ; sxv:datasetSplit "test" ; sxv:evaluationSetting "supervised" ;
    sxv:sourceTable 2 ;
    prov:wasDerivedFrom br:tan_revisiting_2022 ;                   # source: the paper itself
    prov:wasAttributedTo <agent/model/...> ;                      # the model that read the table
    lpwcp:hasEvaluationResult <evaluation/r1/result> .
<evaluation/r1/result> a lpwc:evaluationresult ;
    lpwcp:metricName "F1" ; sxv:metric <metric/f1> ; lpwcp:metricValue 80.5 .
<evaluation/r1/review> a oa:Annotation ; oa:hasTarget <evaluation/r1> ;
    oa:hasBody sxv:Accepted ; oa:motivatedBy oa:assessing ; dcterms:creator <agent/...> .
```

## Result on the data (before X-DigCheck)

The four use-case graphs (`rdf_data/`) are unchanged since iter9, apart from the profile version
IRI (4 triples each). The exception is `re-slr.ttl`, which gains the 5 lineage triples of its grid
declaration:
- `retacred` and `tacrev` `prov:wasRevisionOf` `tacred`;
- `redocred` `prov:wasRevisionOf` `docred`;
- `fewrel2.0` `prov:wasDerivedFrom` `fewrel`;
- `fewrel2` `skos:exactMatch` `fewrel2.0`.

None of the bundles has a `results` part.

A local test (scratchpad copy, not stored, **synthetic values**) checked the mapping. It used an
8-row `results` bundle on RE-review papers:
- one row on a paper absent from the graph;
- a generic system name, R-BERT / RBERT, and BERT (a PTM code);
- a version the lineage declares (TACRED / Re-TACRED) and one it does not (TACRED-v2);
- a corrected row, an ablation row, a few-shot row;
- two spellings of F1, a fraction among percentages;
- one row with task, caption, labels and cell.

The output:
- 7 evaluations, and the absent paper was left out;
- Re-TACRED is the coded `coding/DATASET/retacred` (a revision of TACRED); TACRED-v2 is a version node;
- R-BERT and RBERT are one system, and BERT `skos:exactMatch` `coding/PTM/bert`;
- the task is `coding/TASK/relationextraction`, and the table context is kept;
- the results' DocRED is the grid's DocRED concept (introduced by `yao_docred_2019`);
- the Re-DocRED version is kept apart;
- F1 and f1 are one metric;
- no staging triples were left.

On that graph:
- the new general shapes (and `annotation`, `lpwc-entity`, `coding-concept`) conform (pyshacl, debugging only);
- every new CQ runs and returns rows except SCQ4.4: no test score of 90 or more is on a main table;
- GCQ77 leaves out the ablation row, and GCQ78 flags the 0.71 among percentages on TACRED;
- SCQ4.2 finds R-BERT on TACRED and TACRED-v2, and SCQ4.6 finds the few-shot row.

## Still open

- **Evaluation:** add a SciLEx release (bundle with kept results) to `raw_data/` and name it in the
  collection profile (`survey`). Then rebuild and run X-DigCheck (`xdc_publish.sh` → sync →
  `xdc_report.py iterations/iter10`). The lineage part can already be evaluated on `re-slr.ttl`.
- **Training use of a dataset** (GCQ64, SCQ3.4) has no source. SciLEx extracts evaluation scores
  only, and the UCD `DatasetSplit` dimension says how a dataset was split, not what a paper trained
  on. It needs a grid dimension (e.g. `TRAINED_ON` with a new LPWC role) or an extraction in
  SciLEx Annotator. Part of SX-25.
- **SX-25** (SciLEx side; not filed, because `scilex/kg/bundle.py` has uncommitted changes): export
  `kind`, `caption`, `row_label`, `column_label` and `cell` in the `results` part (they are already
  in `records.jsonl`), and a `task` once SciLEx Annotator extracts one. The profile maps them as soon
  as they appear.
- The NYT family (NYT, NYT10, NYT11) has no lineage: "NYT" is ambiguous in the UCD codes, so the
  review team should decide.
- System spellings that differ by more than case and punctuation (BERT-base vs BERT) are not merged.

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter10
.venv/Scripts/python iterations/iter10/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter10
.venv/Scripts/python scripts/orsd_todo.py iterations/iter10
```

SciLEx side: `python -m scilex.kg.sync_profile --local ../scilex-lpwc-ap`, then a release from
Consolidate → Release → "Download RDF". Results must be kept or corrected in the Results view first
(`annotations/results/decisions.jsonl`).
