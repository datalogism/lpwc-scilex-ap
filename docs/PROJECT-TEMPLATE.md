# X-DigCheck Project Template — Iteration-Based Ontology Projects

> This page defines the folder contract that this repository implements. It is the structure
> [X-DigCheck](https://codeberg.org/cringwald/X-DigCheck)'s **Repositories** feature clones and
> walks (`iterations/iterN/…`, discovered by `pipeline.discover_iterations`) — one project =
> a **sequence of versioned iterations**, each independently validated (coverage, SHACL, CQs) and
> dashboarded. It is condensed from `X-DigCheck/docs/wiki/Project-Template.md`, which carries the
> full design rationale and decision log; this copy keeps only what a new project needs to follow
> the contract.
>
> **Reference implementation:** [RupeMagnaOnto](https://codeberg.org/cringwald/RupeMagnaOnto)
> follows this structure for real, across 16 iterations (`iter0`…`iter10`, `iter3_0`…`iter3_4`).
> When in doubt about how a folder is actually used, look there.

---

## Structure

```
project-root/
├── README.md
├── LICENSE
├── AUTHORS.md                       # optional, Olivaw-style
├── CITATION.cff                     # optional
│
├── iterations/
│   ├── iter1/
│   │   ├── ITERATION.md             # number · participants · objective type · reason
│   │   ├── changelog.md             # optional — technical diff vs. prior iteration
│   │   ├── user_story/              # optional — informal motivating scenario(s)
│   │   ├── orsd/                    # optional — Ontology Requirements Spec Document
│   │   ├── cq/
│   │   │   ├── cq1.rq               # one .rq per competency question
│   │   │   └── cq2.rq
│   │   ├── ontology/
│   │   │   ├── <name>.ttl           # exactly ONE canonical/merged ontology file at this level
│   │   │   ├── modules/             # per-module split files + *-modular.ttl shell + catalog, if any
│   │   │   ├── graffoo/             # optional — Graffoo diagrams live here, not in a sibling schema/
│   │   │   └── scripts/             # optional — build/consistency-check scripts for this iteration
│   │   ├── mappings/                # optional — alignments to external ontologies
│   │   ├── shapes/
│   │   │   ├── automatic/           # generated via owl2shacl.py
│   │   │   └── manual/              # hand-authored constraints
│   │   ├── rdf_data/                # sample or complete KG for this iteration
│   │   ├── raw_data/                # optional — pre-RDF source data
│   │   └── validation/
│   │       ├── ontology_gap_analysis/
│   │       ├── cq_results/
│   │       └── shacl_validation_results/
│   ├── iter2/
│   │   └── … (same bundle)
│   └── iter2_1/                     # a branch/patch iteration off iter2 (no underscore before the leading digit)
│
├── scripts/                         # repo-specific automation (metrics aggregation, dataviz, etc.)
│
└── final/                           # last-validated, publication-ready state
    ├── ontology/                    # merged/versioned modules, ready to publish under a permanent URI
    ├── shapes/
    └── docs/                        # primer, versioned changelog
```

**The "one file" rule**: `ontology/` holds exactly one canonical ontology file directly inside it —
the merged/self-contained one. Everything else — the module split, the `*-modular.ttl`
owl:imports shell, any Protégé catalog, build/consistency scripts, diagrams — goes in a subfolder.

---

## Folder by folder

**`ITERATION.md`** — the iteration-description file: iteration number, people involved, and the
*reason* for the iteration.

```markdown
# Iteration 2

- **Type:** correction          <!-- graphlet | correction | mapping -->
- **Participants:** C. Ringwald, ...
- **Reason:** SHACL validation of iter1 surfaced 3 cardinality violations
  on :Observation; this iteration fixes the shapes and re-validates.
- **Supersedes:** iter1
```

Leave `Type`/`Participants`/`Reason` as literal `TBD` until you actually know them — don't guess
project history.

Three objective *types* are worth naming explicitly, since they change what else in the bundle is
expected to move:

| Type | Typically touches | Typically empty |
|---|---|---|
| **graphlet** (new module) | `ontology/modules/`, `cq/`, `rdf_data/`, `ontology/graffoo/` | `mappings/` |
| **correction** (post-validation fix) | whatever `validation/` flagged in the prior iteration | `user_story/`, `orsd/` |
| **mapping** (align to another ontology) | `mappings/`, `ontology/` (subClassOf/subPropertyOf axioms) | `rdf_data/`, `raw_data/` |

**`changelog.md`** — optional. Unlike `ITERATION.md`, it's a **conceptual/technical diff** against
the previous iteration ("OWL/XML → Turtle", "CIDOC-CRM alignment (new)", "Observation/Result
semantics changed", …) — a design-log note, not a metadata field. Keep both if you want the
"who/why" and the "what changed" recorded separately.

**`user_story/`, `orsd/`** — optional, upstream-of-CQ requirements artefacts. Include them only for
iterations where a written requirements trail matters (grant deliverables, multi-partner sign-off).

**`cq/`** — one `.rq` per competency question:

```turtle
# CQ1 -- List all sites and their names
PREFIX : <http://example.org/onto#>
SELECT ?s ?name WHERE {
  ?s a :Site ; :hasName ?name .
}
```

The leading `# CQN -- Title` comment block is parsed into the CQ's display title; everything from
the first `PREFIX`/`SELECT`/… line onward is the query body run against the iteration's scoped
graphs. File naming is free-form (`cq1.rq`, `cq-A1-survey-figure.rq`, …) — the pipeline globs
`*.rq`.

**`ontology/<name>.ttl`** — the single canonical file, per the "one file" rule above. The pipeline
parses every RDF file under `ontology/` recursively, so a canonical file plus a `modules/`
subfolder needs no special handling.

**`ontology/modules/`** — module split for iterations that outgrow a single file, plus a
`*-modular.ttl` owl:imports shell and its Protégé catalog when present.

**`ontology/scripts/`** — build/consistency-check scripts specific to that iteration's module
split. Anchor sibling paths off `Path(__file__).parent.parent` (one level deeper than the
iteration root).

**`mappings/`** — optional; alignment axioms to external ontologies, kept out of
`ontology/modules/` so a "mapping iteration" has an obvious, reviewable diff.

**`shapes/automatic/`, `shapes/manual/`** — split by provenance, not by target class; both are
parsed together, so the split is for human review/traceability.

**`rdf_data/`** — the iteration's instance data (ABox), sample or complete.

**`raw_data/`** — optional, pre-RDF source material (CSVs, spreadsheets, field survey exports)
that `rdf_data/` was generated from. Purely documentary — never parsed by X-DigCheck.

**`ontology/graffoo/`** — Graffoo diagrams, **produced in every iteration** with
`python scripts/graffoo.py iterations/iterN` (rdflib only; PNG/SVG need Graphviz `dot`). Two views:
`<name>-profile` (classes and properties as used by `rdf_data/`, with usage counts) and
`<name>-axioms` (the ontology's own subClassOf / equivalentClass / domain / range axioms). Each
view is written as `.graphml` (yEd, the editable Graffoo format), `.dot`, `.png` and `.svg`, in
Graffoo notation (yellow classes, green datatypes, pink individuals, blue object properties, green
data properties). This is where diagrams live — **not** a sibling top-level `schema/`.

**`validation/{ontology_gap_analysis,cq_results,shacl_validation_results}/`** — typed, git-tracked
validation output, split by type rather than kept as flat dated reports.

---

## Repo-level folders

**`scripts/`** — repo-specific automation that isn't part of X-DigCheck itself: cross-iteration
metrics aggregation, dashboard generation, rendered-docs generation, etc.

**`final/`** — the last validated, publication-ready state: merged ontology modules under their
permanent versionIRI, the shapes that ship with them, and a primer. The thing external consumers
`owl:imports`, as opposed to `iterations/*/ontology/` which is working history. Treat it as
aspirational/optional rather than something to expect fully populated from day one.

**Worth adding as the project matures**: a repo-level `tests/` folder distinct from any one
iteration (fixtures used by a test suite, not iteration snapshots), and — if the project ever
handles human-subjects or community heritage data — a domain-governance layer (`docs/ethics/`,
already present in this template).

---

## What X-DigCheck's pipeline actually reads

| Template folder | Pipeline behaviour |
|---|---|
| `iterations/iterN/` | Discovered by regex `^iter(\d+)(?:_(\d+))?$` — folder must be literally `iterN` or `iterN_M`, no underscore before the leading digit. |
| `ontology/`, `ontology/modules/` | Parsed recursively (`rglob`), with a loose-top-level-file fallback. |
| `shapes/` | Checked first, falling back to `shapes_set/` if empty (legacy naming). |
| `cq/*.rq` | Looked up first, falls back to `docs/tests/`. |
| `rdf_data/` | Checked first, then `data/`, then falls back to loose `*knowledge-graph*.ttl` files. |
| `raw_data/`, `mappings/`, `ontology/graffoo/`, `ontology/scripts/`, `user_story/`, `orsd/`, `changelog.md` | Not read at all — documentary only. |
| `validation/*` | Not read back — the pipeline computes coverage/SHACL/CQ metrics in-memory and stores them in its own database; nothing is written back to this folder from the dashboard side. |
| `ITERATION.md` | Not ingested — purely documentary unless/until X-DigCheck's schema grows a matching column. |

---

## Checklist

```
□ Create iterations/iter1/ (no underscore before the digit)
□ ITERATION.md — number, participants, type (graphlet|correction|mapping), reason
□ [optional] changelog.md — technical diff vs. the prior iteration
□ cq/cqN.rq — one per competency question, "# CQN -- Title" header + SPARQL body
□ ontology/<name>.ttl — exactly ONE canonical file at this level
  □ ontology/modules/*.ttl (module split, *-modular.ttl shell + catalog if present)
  □ ontology/graffoo/ — EVERY iteration: python scripts/graffoo.py iterations/iterN
    (Graffoo .graphml/.dot/.png/.svg, profile + axioms views)
  □ ontology/scripts/ (build/consistency scripts), as needed
□ shapes/automatic/ (owl2shacl.py output) + shapes/manual/ (hand-authored)
□ rdf_data/ — sample or complete instance data
□ [optional] raw_data/, mappings/, user_story/, orsd/
□ [optional] validation/{ontology_gap_analysis,cq_results,shacl_validation_results}/
             — export via analyze_ontology.py / validate_shapes.py CLIs
□ Repeat for iter2/, iter2_1/, … as the project evolves
□ final/ — merged, versioned, publication-ready ontology once iterations stabilize
□ Register the repo in X-DigCheck (Git Integration page) → Repositories dashboard
  picks up every iterations/iterN/ folder automatically
```
