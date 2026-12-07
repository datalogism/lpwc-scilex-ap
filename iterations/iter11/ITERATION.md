# Iteration 11: Survey2026, a complete SciLEx release

- **Status:** built and evaluated with X-DigCheck (2026-12-06). See [Result](#result-x-digcheck).
- **Type:** mapping  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Fable 5.2), AI assistant for the collection profile, the mapping, the
    shapes, the CQs, the ORSD update and this note. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** iter9 (workflow provenance) and iter10 (reported results) were built but never
  evaluated: no collection of the repository had a survey bundle with those parts. The question was
  whether a whole SciLEx review, here `SciLEx/Survey2026` (release of 2026-12-02), can be
  represented with the profile: its papers, their annotations and the results they report.
  The graph SciLEx had built for that release (profile 0.9.0) had **no evaluation at all**, although
  its bundle carries 35,442 kept results. Five more gaps showed on this review:
  1. its grid separates `DATASET_EVAL` from `DATASET_TRAIN`; the profile had one `dataset` role,
     which neither name matched (GCQ64 "training use has no source", iter10);
  2. automatic proposals waiting for a person (`<DIM>-AUTO:` tags, 71 dimensions) had no place:
     they were uninterpretable tags;
  3. the citation-metric tags (`CITATIONS:`, `PAGERANK:`...), `BK:`, `KEEP:` and `ADDED_BY:` were
     not declared;
  4. a paper of a review with sub-corpora is in two `dcat:Dataset`s (collection and sub-corpus),
     which the shapes `collection-item` and `kg-dataset` refused (366 + 10 results in SciLEx's report);
  5. the build did not scale: 38 minutes, 20 of them in rdflib's Turtle writer.
- **Built on:** iter10.

## Changes

| Area | Change | Requirement |
|---|---|---|
| Data | New collection `survey2026` (use case **UCE**): `raw_data/Survey2026.bib` (Zotero export of the release, 383 entries, with the `zoterocollections` field for the 5 sub-corpora) and `raw_data/Survey2026.survey.json` (the bundle SciLEx 0.1.0 wrote at the release: 35 parts, public disclosure). | SR1, UCR23 |
| Collection profile | `mappings/collections/survey2026.json`: the 90 dimensions of the grid, from `annotation_grid.csv`. LPWC roles: `TASK` task; `DATASET_EVAL` evalDataset; `DATASET_TRAIN` trainDataset; `DATASET` dataset; `PTM`, `MODEL`, `BASE_SYSTEM` model; `ARCHI`, `ARCHI_COMPONENT` method; `DATASET_CREATED` introducedBy → `DATASET_EVAL`. Lineage: TACREV and ReTACRED revise TACRED, ReDocRED revises DocRED, FewRel2.0 derives from FewRel. | UCR3, UCR22 |
| Roles | `evalDataset` and `trainDataset` (`ap_profile.py`, schema): the codes lift to `lpwcp:usesDataset` **and** to `sxv:evaluatesOn` / `sxv:trainsOn`. The datasets of the reported results are the values of the `evalDataset` dimension when the grid has one, else of the `dataset` dimension (`_role_dimension`). | UCR23, GCQ64, D43 |
| Proposals | New tag origin `proposal` (`sxv:ProposalTags`): a `<DIM>-AUTO:` tag is a concept of `coding/<DIM>-AUTO`, never lifted into LPWC and not a code of the grid. Pattern in `_scilex-defaults.json`. | AR13, D44 |
| Bundle-carried tags | `tags.bundle_carried` (`_scilex-defaults.json`): `ANNOT:`, `ANNOT_VALID_BY:`, `DELETED_BY:`, `AGREEMENT_COPY:`, `SCREEN:` are not mapped as codes when the profile names a bundle; the bundle parts `assignments`, `excluded` and `screening` carry them (iter9). | SR1 |
| Defaults | `_scilex-defaults.json` declares `CITATIONS`, `REFERENCES`, `CITATIONS_PER_YEAR`, `CITED_IN_CORPUS`, `PAGERANK`, `QUALITY`, `VENUE_RANK`, `BK` (origin scilex) and `KEEP`, `ADDED_BY` (origin workflow). | UCR10 |
| Ontology 0.11.0 | `sxv:evaluatesOn`, `sxv:trainsOn` (⊑ `lpwcp:usesDataset`); the scheme `sxv:TagOrigins` with its five concepts (used since iter4, declared now), `sxv:ProposalTags` among them. | UCR23, AR13 |
| Shapes (general) | `collection-item`: exactly one collection **besides** its sub-corpora (told apart by `/subcorpus/` in the IRI); `sxv:evaluatesOn` / `sxv:trainsOn` point to `lpwc:dataset`. `kg-dataset`: a sub-corpus states its collection (`dcterms:isPartOf`), the collection states the profile and the source. | UCR15 |
| CQ (general) | `gcq64-dataset-uses`: "coded as evaluated on", "coded as trained on". New `gcq40-pending-proposals`. | GCQ64, GCQ40 |
| CQ (specific, UCE) | `uce-train-vs-eval-datasets`, `uce-coded-vs-reported`, `uce-eval-settings`, `uce-llm-role-per-year`, `uce-paper-types`. | — |
| Mapping speed | `sparql/03e-results.ru`: the agents of the results are resolved in a sub-select (700 s → 160 s). `scripts/build_iteration.py`: graphs above 200,000 triples are written by `write_turtle` (same triples as rdflib, checked on `re-slr.ttl`; 8 s instead of more than 20 min). Survey2026 builds in 7 minutes. | NFR |
| X-DigCheck | The mirror project had gone from the local X-DigCheck. New project `scilex-lpwc-ap-local-mirror-6bff1c`; `scripts/xdc_report.py` reads the API address and the project from `XDC_API` / `XDC_PROJECT` (the API is behind the web container, port 8090). | — |
| Graffoo | Both views regenerated; the profile view now shows the evaluation pattern on real data. | — |
| ORSD | §10: decisions D43, D44, statuses, plan. `todo.md` regenerated. | — |

## What the graph holds (Survey2026)

`rdf_data/survey2026.ttl`: **992,248 triples**.

| Part of the review | In the graph |
|---|---|
| Papers | 373 collection items (`lpwc:paper`), 5 sub-corpora, 6,050 expressions with the cited-only works, 1,539 persons |
| Grid codes | 89 grid schemes, 2,995 values; every code is an `oa:Annotation` (25,223 classifying) |
| Dataset uses | 809 paper–dataset pairs `sxv:evaluatesOn`, 509 `sxv:trainsOn` |
| Pending proposals | 71 `-AUTO` schemes, 358 proposed values |
| Campaigns | 3 campaigns, 1 model, 1,413 proposals with their decisions (accepted 1,285, corrected 125, rejected 3) |
| Screening, exclusions | 182 screening decisions, 164 exclusions (156 moderating annotations on the papers of the graph) |
| Journal | 107 activities |
| **Reported results** | **34,009 evaluations** on 247 papers, 464 datasets or versions, 2,576 systems; every one has a numeric value and a review; 32,455 have a metric, 6,723 name the model that read the table |

Not in the graph:
- 1,433 of the 35,442 kept results: they are on 12 papers that are not in the bibliography of the
  release (9 are listed by the bundle as `in_bibliography: false`).
- 1,641 results without a metric name and 1,785 without a system: the source gives none.
- Bundle parts the profile does not map yet: `config_versions`, `config_parameters`,
  `criteria_versions`, `criteria`, `keep` (kept as `KEEP:` codes), `paper_types` (kept as
  `PAPER_TYPE:` codes, without their origin), `annotation_history`, `annotation_codes`, `paper_log`,
  `enrichment`, `zotero`. They are the iter5 plan (SR2–SR11: protocol, snapshots, acquisition).
- The table context of the scores (`kind`, `caption`, row and column labels, cell): the bundle of
  the release does not export it (SciLEx request SX-25, now implemented in SciLEx, see below).

## Result (X-DigCheck)

<!-- XDC-RESULT -->

## SciLEx side (changed in the SciLEx working tree, not committed)

- `scilex/kg/bundle.py`: the `results` part exports `kind`, `caption`, `row_label`,
  `column_label`, `cell` and `task` (**SX-25**). On Survey2026: 7,198 results get a kind and a
  cell, 7,038 a caption. The profile maps them since iter10.
- `scilex/kg/profile.py`: `named_role` gives `DATASET_EVAL` / `DATASET_TRAIN` the roles
  `evalDataset` / `trainDataset`, `BASE_SYSTEM` model, `ARCHI_COMPONENT` method and
  `DATASET_CREATED` introducedBy, when the pinned profile knows the role; the grid's `lpwc`
  column accepts the new roles.
- Tests added in `tests/test_kg.py` and `tests/test_kg_bundle.py` (31 pass).
- Still to do in SciLEx: write the `zoterocollections` field into the `.bib` it saves next to the
  graph, so that a release is self-contained (here the membership was read back from the graph
  SciLEx built at the release).

## Still open

- **The 12 papers with results but no bibliography entry.** Either they left the Zotero library
  after their results were kept, or their keys changed. To check in SciLEx.
- **Metric spellings.** 475 spellings (F1, F1 Score, Micro-F1, micro-F1, P, Prec., ...). They are
  merged only when they differ by case and punctuation. An alignment table of metrics (as for the
  book series) would answer SCQ4.1 properly.
- **Dataset spellings.** Of the 464 datasets of the results, 53 are also coded in `DATASET_EVAL`:
  the results name subsets and settings (`LAMA-Google-RE`) the coders do not.
- **`DERIVED_FROM`.** The grid records the lineage per paper (the dataset this paper creates derives
  from X); the profile's lineage is declared once per grid. Not lifted yet.
- **`KEEP` and the criteria.** An exception to a criterion needs the criteria as resources (iter5 plan).

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter11          # all five collections
.venv/Scripts/python iterations/iter11/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter11
.venv/Scripts/python scripts/orsd_todo.py iterations/iter11
```

X-DigCheck: `scripts/xdc_publish.sh`, then give the snapshot to X-DigCheck and sync, then
`XDC_PROJECT=scilex-lpwc-ap-local-mirror-6bff1c python scripts/xdc_report.py iterations/iter11`.
In this iteration the snapshot was copied into the X-DigCheck container
(`docker cp .xdc/serve/scilex-lpwc-ap.git kg-endpoint-validator-api-1:/tmp/xdc-mirror/`) and the
project registered with `file:///tmp/xdc-mirror/scilex-lpwc-ap.git`, because the git daemon of
`xdc_publish.sh --serve` could not be started from the assistant's session.
