# Iteration 5 (proposal): complete survey record

- **Status:** step 1 built and evaluated (2026-11-12): iter4 regressions fixed, X-DigCheck CQs 29 / 30,
  shapes 22 / 28, 0 undeclared terms. The survey record (SR1–SR21) is not built yet; it waits for
  SciLEx's bundle (SX-1). iter6 is built on this step.
- **Type:** mapping + new graphlet  <!-- graphlet | correction | mapping -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the inventory of SciLEx's review files,
    the ORSD draft and this proposal. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** up to iter4, the KG of a SciLEx review is the mapping of **its Zotero BibLaTeX
  export only**. SciLEx keeps much more about a review, in plain files of the review folder:
  configuration versions, eligibility criteria, screening decisions, sub-corpus roles, team,
  assignments and validations, agreement studies, the workflow journal, how each paper entered,
  enrichment runs, citation metrics and PRISMA counts. None of it reaches the KG. Discarded
  papers and agreement copies are even left out on purpose. iter5 makes the KG the **complete
  record of a survey**: it can be archived, published with the survey paper, audited in SPARQL
  and restored into SciLEx.
- **Supersedes:** iter4 (its interfaces are kept: collection profile, placeholders,
  `_scilex-defaults`).

## Before starting

**Done on 2026-11-12.** iter3 and iter4 were evaluated in X-DigCheck. The reports are in their
`validation/` folders, and the baseline is in ORSD §10. iter4 scores CQs 29 / 30 and shapes 21 / 28
(75 %), against 22 / 28 for iter3. iter5 must also fix iter4's regressions:
- `collection-item.shapes.ttl` fails on a second `frbr:embodiment` (`PDF URL:`);
- 2 classes and 6 properties are used by the KG but not declared in the ontology.

## Scope

The ORSD's new **§5septies** inventories every file of a review (SciLEx
`docs/reference/review-files.md`) and states what reaches the KG today. It then sets 21
requirements, **SR1–SR21**. In short:

| Part of the record | Source in SciLEx | Requirements |
|---|---|---|
| Input contract: **survey bundle** = `.bib` + `survey.json` (JSON Schema in the profile), manifest of parts | new | SR1, SR2 |
| Protocol: effective configuration (all versions), eligibility criteria | `scilex.yml`, `criteria.yml`, journal | SR3, SR4 |
| Decisions: exclusions and exceptions, screening, paper types | `DELETED_BY:` / `KEEP:` tags, `screening.csv`, `PAPER_TYPE:` | SR5, SR6, SR16 |
| Sub-corpora and collection roles | Zotero collections, `collection_roles.yml`, `subcorpora.required` | SR7 |
| Team, assignment, validation, agreement study | `members.yml`, `ANNOT:` / `ANNOT_VALID_BY:`, `agreement/<annotator>` | SR8, SR9 |
| History: journal as PROV-O, versions, annotation states | `workflow.jsonl`, `annotation_history.jsonl` | SR10, SR11 |
| Acquisition, scores, metrics, enrichment | `paper_log.json`, `snowball.yml`, `metric_*`, `lpwc_*`, `orkg_*`, `zenodo_*`… | SR12–SR14 |
| PRISMA counts | `filtering_summary.json`, `aggregation_stats.csv` | SR15 |
| Disclosure levels, secrets, restore, stable IRIs, stage-aware shapes | — | SR17–SR21 |

New CQs: **GCQ66–GCQ75** (group J). Decisions: **D29–D37**. Proposed answers are in ORSD §8.

## Work split with SciLEx

Most of SR1–SR21 needs SciLEx to *write* data it does not write today, or to stop dropping data.
These developments are listed in SciLEx's **`docs/ontology-dev/`** (`SX-1`…), each linked to the
SR it serves. The profile side (this repository) owns:
- the bundle schema;
- the ontology module `30-survey-record.ttl`;
- the RML / SPARQL mapping of the bundle;
- shapes per part and per disclosure level;
- the CQs.

SciLEx's role is to write the bundle and run the profile **unchanged** (D30).

## Acceptance criteria

| Check | Target |
|---|---|
| A real SciLEx review (UCD, rebuilt in SciLEx) dumped from its bundle, with no SciLEx post-mapping triple | yes |
| Manifest (GCQ66) lists every part of §5septies.a, present / absent / withheld | yes |
| GCQ66–GCQ75 and the earlier GCQs of group J's preamble answered on that review | 100 % non-empty where the part is present |
| PRISMA counts from SPARQL (GCQ73) = SciLEx Overview | equal |
| Restore round-trip (review → dump → review → dump) | isomorphic graphs, up to the documented losses |
| Public dump: no note, no name of a member without consent, no secret (SR17, SR18) | 0 violations |
| X-DigCheck | no regression on iter4's baseline (to be measured) |

## Out of scope

- Full `oa:Annotation` for every code (AR3) and the grid value types and implication rules: iter6.
- Venue chain: iter7.
- Raw API payloads, caches, GUI state (ORSD §3, D35).

## How to rebuild (once built)

```bash
.venv/Scripts/python scripts/orsd_todo.py iterations/iter5      # after each §10 change
.venv/Scripts/python scripts/build_iteration.py iterations/iter5
.venv/Scripts/python iterations/iter5/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter5
# SciLEx side
python -m scilex.kg.sync_profile --local ../scilex-lpwc-ap
scilex-build-kg --disclosure team                               # SX-1, SX-6
```
