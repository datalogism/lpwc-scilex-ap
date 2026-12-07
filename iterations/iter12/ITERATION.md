# Iteration 12: the ontology in modules, linked to the CQs

- **Status:** built (2026-12-06). X-DigCheck: see [Result](#result-x-digcheck).
- **Type:** extension  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Fable 5.2), AI assistant for the module plan, the generator, the
    rebuild and this note. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** the profile must be deliverable as **modules**, so that each module can be linked
  to competency questions at two levels: **general** (every SciLEx review) and **specific** (the
  questions of one review's analysis grid). Until iter11 the ontology had two technical modules
  (`00-ap-core`, `10-reused-terms`) that say where a term comes from, not what it is for.
  Second reason: the bundle of the Survey2026 release had no table context for the scores (SX-25).
- **Built on:** iter11.

## Design

Two levels, as for the CQs and the shapes:

| Level | Module | Holds | Linked CQs |
|---|---|---|---|
| general | 10 thematic modules, `ontology/modules/general/<id>.ttl` | the classes, properties and individuals of the profile; every term is in **exactly one** module | `gcq*`, and the `uc?-*` that use its terms |
| specific | one per review grid, `ontology/modules/specific/<slug>-grid.ttl` | the dimensions of that grid as `skos:ConceptScheme`s, with their question, value type and LPWC role | the `uc?-*` of that review |

The general modules: `core`, `bibliography`, `agents`, `citations`, `venues`, `collection`,
`coding-grid`, `ml-content`, `workflow`, `results`. A general module never holds a dimension of
one review.

How a CQ is linked to modules:

- **general modules**: computed. A CQ requires the modules of the ontology terms its query uses.
  No hand-kept table to drift from the queries.
- **grid module**: a specific CQ requires the grid module of its review (prefix `uca`…`uce`), and
  the generator lists the grid dimensions its query names.

The links are stored three ways, all generated:

- `ontology/modules/index.ttl`: modules as `sxv:OntologyModule` (`sxv:moduleLevel`
  `sxv:GeneralLevel` / `sxv:SpecificLevel`), CQs as `sxv:CompetencyQuestion`, `dcterms:requires`
  from a CQ to its modules and from a grid module to the general modules it relies on;
- `ontology/modules/cq-modules.json`: the same for scripts;
- `ontology/modules/README.md`: module × CQ tables to read.

`ontology/scilex-lpwc-ap.ttl` stays the one canonical file (X-DigCheck and SciLEx read it). It is
the union of the general modules without their module headers (checked: 821 triples, none lost).

## Changes

| Area | Change | Requirement |
|---|---|---|
| Module plan | `ontology/modules/modules.json`: the ten general modules and the terms each claims (prefixed names, `*` wildcard, an exact name wins). | NFR (modularity) |
| Generator | `scripts/ontology_modules.py iterations/iterN`: fails when a term of the canonical file is unclaimed or claimed twice; writes `general/`, `specific/`, `index.ttl`, `cq-modules.json`, `README.md`. A grid declared by name patterns (UCC, `KE_*`) gets the dimensions found in its graph. | NFR |
| Ontology 0.12.0 | `sxv:OntologyModule`, `sxv:CompetencyQuestion`, `sxv:moduleLevel`, `sxv:ModuleLevels` (`sxv:GeneralLevel`, `sxv:SpecificLevel`); reused `dcterms:requires`, `dcterms:hasPart`. `build_ontology.py` binds `bibo`, `void`, `oa`. | — |
| Data | `raw_data/Survey2026.survey.json` rewritten by the patched SciLEx (SX-25): the results carry `kind`, `caption`, `row_label`, `column_label`, `cell`. All five graphs rebuilt at 0.12.0. | UCR23 |
| Graffoo | Both views regenerated. | — |
| ORSD | §10 and `todo.md`. | — |

## What it gives

- 176 terms in 10 general modules (core 9, bibliography 35, agents 14, citations 6, venues 14,
  collection 7, coding-grid 25, ml-content 14, workflow 35, results 17).
- 4 grid modules: `chdo-lifecycle-grid` (11 dimensions), `goblin-wg11-survey-grid` (51),
  `re-slr-grid` (35), `survey2026-grid` (90). `t84-tools` has no grid.
- 57 CQs linked, none without a module. Examples:
  - `gcq01-papers` → bibliography, collection;
  - `gcq64-dataset-uses` → agents, ml-content, results;
  - `uce-coded-vs-reported` → agents, coding-grid, ml-content, results + `survey2026-grid`.
- `rdf_data/survey2026.ttl`: 1,023,306 triples. Of the 34,009 evaluations, 6,723 now have the
  kind of their table and the cell read, 6,563 the caption, 5,615 the row label, 5,389 the column label.

## Result (X-DigCheck)

<!-- XDC-RESULT -->

## Limits

- A module is a file and a set of terms, not an `owl:Ontology` with `owl:imports`: the terms are
  mostly reused (SPAR, LPWC, PROV, SKOS) and the profile declares their use, it does not own them.
- The CQ → module link reads the terms of the query. A CQ that reaches a module only through a
  property path with a wildcard would miss it; none does today.
- Shapes are not split by module yet. They follow the same two levels (`shapes/manual/general`,
  `shapes/manual/<use case>`); linking each shape to its module is the natural next step.
- The grid modules describe dimensions, not their values: the values are data (`rdf_data/`).

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter12
.venv/Scripts/python iterations/iter12/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/ontology_modules.py iterations/iter12
.venv/Scripts/python scripts/graffoo.py iterations/iter12
.venv/Scripts/python scripts/orsd_todo.py iterations/iter12
```
