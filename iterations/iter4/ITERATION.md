# Iteration 4 (proposal): SciLEx integration

- **Status:** proposal, nothing built yet. To be reviewed by the Champion.
- **Type:** mapping  <!-- graphlet | correction | mapping -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the integration analysis and this
    proposal. Its work is to be reviewed by a human contributor per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** SciLEx now builds a knowledge graph of any review with this profile: the
  `scilex-build-kg` command and the *Knowledge graph* export of the desktop app. It pins a copy of
  the profile (`scilex/kg/ap/`, refreshed by `python -m scilex.kg.sync_profile`), exports the
  review's Zotero library as BibLaTeX, runs the iter3 templates with a collection profile it
  generates from the review, and validates with the general shapes.

  Rebuilding the four iter3 collections through SciLEx gives **the same number of triples as
  `scripts/build_iteration.py`**. Only a handful of triples differ (table below). But to get
  there, SciLEx has to adapt the profile in **seven places**. Each one is a hidden contract that
  the next iteration can break without notice. This iteration turns them into declared
  interfaces, so that SciLEx consumes the profile **unchanged**. It also maps the SciLEx data
  that the profile does not cover yet.
- **Supersedes:** iter3 (data unchanged; the interfaces and the coverage of SciLEx inputs grow).

## Evidence: SciLEx vs. `build_iteration.py` on iter3

The four collection profiles were used as they are, through SciLEx's pipeline (bibtexparser 2
port of `bib2json.py`, morph-kgc 2.10.0, pyoxigraph).

| Collection | Triples (both) | Differing triples | Cause |
|---|---:|---:|---|
| re-slr (UCD) | 67,876 | 1 | dataset `rdfs:label` (`{{USE_CASE}}`) |
| t84-tools (UCA) | 34,168 | 4 | label; `~` read as no-break space by one decoder and as a space by the other |
| chdo-lifecycle (UCB) | 7,378 | 6 | `\textbar`, `$^{\textrm{st}}$`, `,,` vs `„` |
| goblin-wg11-survey (UCC) | 22,491 | 7 | label; `\textbar` in titles, `~` |

## What SciLEx has to adapt today (the seven hidden contracts)

| # | Adaptation in SciLEx | Why it is fragile | Requirement |
|---|---|---|---|
| A1 | Installs from a working tree or `main`, since the repository has **no tag, no release and an empty `final/`**. iter2–iter3 exist only locally. | SciLEx cannot pin a version others can fetch. `w3id.org/scilex/ap/lpwc` does not resolve. | NFR6 |
| A2 | Fills `{{BASE}}`, `{{JSON}}`, `{{TITLE}}`… by **reading `scripts/build_iteration.py`**. Escaping is guessed: `TITLE` / `DESCRIPTION` go inside SPARQL strings, and `SOURCE` goes inside an IRI. | The placeholder set and its escaping are not documented. A new placeholder fails the build. | IR6, NFR8 |
| A3 | The base IRI must be `https://w3id.org/scilex/data/<slug>/`, because the FnO functions **rebuild it from the slug**. | A review cannot choose its namespace, and slugs can collide between users. | LR8, §6.b |
| A4 | **Ports `bib2json.py` to bibtexparser 2**, the version SciLEx uses. Both versions cannot be installed together. 4 decoding cases still differ (table above). | Every `bib2json` change must be ported by hand. | IR8 |
| A5 | **Rewrites `scilex_udfs.py` as ASCII**, because morph-kgc reads the functions file in the locale encoding (cp1252 on Windows; `⁰¹²` and `⚠️` crash it). | Silent crash on Windows. | NFR7 |
| A6 | **Generates the collection profile** from the review's `annotation_grid.csv`. It adds SciLEx's own prefixes (`Collect_KW\d+`, `QUALI_SCORE`, `REL_SCORE`, `CITAT`, `HavePDF`…) and a `90-scilex-grid-lifting.ru` for grid dimensions named `SAT_TASK`, `SAT_DATASET`… that `04-coding.ru` does not lift. | The LPWC lifting is hard-coded to the UCD dimension names. | UCR3, D22, IR3 |
| A7 | **Isolates the citation dict** of the Zotero `note`. SciLEx's push writes `Archive ID:`, `PDF URL:` and `Papers with Code:` lines after it, and `ast.literal_eval` then fails on the whole note, losing every `cito:cites` of the paper. | Silent loss of the citation graph. | IR4 |

SciLEx also adds triples **after** the mapping that belong in the profile:
- the dataset's creator (the user's ORCID);
- sub-corpora (the Zotero collections of a review loaded from a whole group library);
- `dcterms:conformsTo` the version IRI.

## Proposed changes

| Area | Change | Removes | Requirement |
|---|---|---|---|
| Release | Each iteration is tagged (`v0.4.0`…) and copied to **`final/`** (`ontology/`, `shapes/general/`, `mappings/`), with a `final/MANIFEST.json` (version IRI, placeholders, input JSON schema version, minimum morph-kgc). The w3id redirect is registered. | A1 | NFR6 |
| Mapping interface | `mappings/README.md` documents the **placeholder contract**: name, meaning, where it appears and its escaping (`TITLE` / `DESCRIPTION`: SPARQL string; `SOURCE`: IRI segment). The build fails on unknown placeholders. | A2 | IR6, NFR8 |
| Collection profile | A **JSON Schema** for `mappings/collections/*.json` (`collection-profile.schema.json`). New optional keys: **`base`**, which the functions read instead of rebuilding it from `slug` (A3); per dimension, **`lpwc`** (`task` / `dataset` / `model` / `method` / `introducedBy`), so that `04-coding.ru` lifts any grid (A6); and **`origin`** (`scilex`, `enrichment`, `grid`, `workflow`), the origin of each prefix that UCR3 asks for. | A3, A6 | UCR3, D22 |
| SciLEx reference profile | `mappings/collections/_scilex-defaults.json`: SciLEx's own prefixes (`Collect_KW\d+` → `ACQUISITION`, `QUALI_SCORE`, `REL_SCORE`, `CITAT`, presence tags), merged into every collection profile. | A6 | IR3, UCR13 |
| `bib2json` | Moves to **bibtexparser 2** (`parse_single_name_into_parts` gives the same split), or becomes a small package that both repositories import. The 4 decoding cases get fixtures. | A4 | IR8 |
| FnO functions | The file is kept **ASCII** (`\u` escapes), checked by `scripts/validate.sh`. | A5 | NFR7 |
| SciLEx `extra` | `note` parsing reads the citation dict wherever it is, and maps the `Key: value` lines: `Archive ID:` → `datacite:Identifier` (arXiv / OpenAlex…), `PDF URL:` → a second embodiment, `Papers with Code:` → `owl:sameAs` the LPWC paper. | A7 | IR4 |
| Sub-corpora | Rows of a review loaded from several Zotero collections carry `zotero_collections`. Each collection becomes a `dcat:Dataset` / `void:subset` of the review dataset, and papers point to it with `void:inDataset`. | SciLEx post-processing | IR5, UCR15 |
| Provenance (minimal) | The dataset gets `dcterms:creator` and `prov:wasAttributedTo` the user's **ORCID** (new placeholder `{{CREATOR}}`), `prov:wasGeneratedBy` a `prov:Activity` with the **SciLEx version** (`prov:SoftwareAgent`), the **profile version**, and the hash of the `scilex.yml` in force. No secret is exported. | SciLEx post-processing | LR5, LR7, CFG1, CFG6, CFG7 |
| Acquisition | SciLEx columns map to LR3: `extension_origin` (paper added by *Extend collect*), `snowball_depth` → `sxv:acquisitionMethod` (`api-collect`, `snowball-backward/forward`, `import`). | — | LR1, LR3, LR4 |
| Enrichment | SciLEx's *Enrich* step adds `lpwc_paper`, `lpwc_tasks/methods/datasets`, `orkg_paper`, `orkg_research_problems`, `crossref_type`, `crossref_cited_by`. Map them: `owl:sameAs` for the LPWC / ORKG paper; `lpwcp:hasTask` etc. to the LPWC IRIs, flagged `sxv:declarationInferred` to tell them from the review's own coding; C4O count with Crossref as source. Otherwise declare them *not mapped* with a reason. | — | IR2, NFR2 |
| Tests | `tests/scilex/`: a raw SciLEx export, a Zotero BibLaTeX export with `extra` lines, and a grid. Expected triple counts and CQ answers. Two checks: **round-trip** (record → BibTeX → RDF and record → Zotero → RDF give the same graph) and **SciLEx conformance** (the SciLEx-generated collection profile validates against the schema). | — | IR8, NFR8 |

The ontology module: **no new class** is expected. New `sxv:` properties only if LR3 needs them
(`sxv:acquisitionMethod`), with a closest-term link (NFR3). Ontology 0.4.0 has
`owl:priorVersion` 0.3.0.

## Acceptance criteria

| Check | Target |
|---|---|
| SciLEx installs `final/` of the tag with no adaptation (A1–A7 removed from SciLEx) | yes |
| The four use cases: `scilex-build-kg` vs `build_iteration.py` | 0 differing triples |
| A new SciLEx review without a curated profile (generated profile only) | 100 % of general shape pairs |
| X-DigCheck | no regression on iter2 (21 / 21 CQs, ≥ 21 / 24 shape pairs) |
| Citation links kept for papers whose `note` has `extra` lines (UCA, pushed by SciLEx) | 100 % |
| ORSD | IR3, IR4, IR5, IR6, NFR6, NFR8 → done; UCR3, LR3, LR7 → partial or better |

## Decisions to take

| # | Question |
|---|---|
| D-i4-1 | **Base IRI of a SciLEx review**: `data/<slug>/` (collisions between users) vs `data/<zotero-library>/<slug>/` vs a user-chosen base. This is part of the IRI policy (§6.b) left open since iter1. |
| D-i4-2 | **Where the grid declaration lives** (D22): SciLEx's `annotation_grid.csv` plus a generated collection profile (proposed), or a profile file edited by the review owner. |
| D-i4-3 | **Enrichment links in the graph**: do LPWC / ORKG links found by SciLEx go into the review's graph (flagged as inferred), or into a separate enrichment graph? |
| D-i4-4 | **Version range**: which profile versions a SciLEx release accepts (`MANIFEST.json` → SciLEx checks the input schema version). |

## Out of scope (later iterations)

- Codes as `oa:Annotation` with annotator and campaign (AR3): its own graphlet iteration.
- History of a review: versions as a DCAT series, annotation state per snapshot. This is drafted
  in SciLEx's `docs/kg/provenance-proposal.md` and builds on the minimal provenance above.
- An ORKG push module on the SciLEx side.

## How to rebuild (once built)

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter4
.venv/Scripts/python iterations/iter4/ontology/scripts/build_ontology.py
scripts/release.sh v0.4.0                         # copies the build to final/, tags
# SciLEx side
python -m scilex.kg.sync_profile                  # installs the v0.4.0 release
python -m pytest tests/test_kg.py
scilex-build-kg --config <review>/scilex.yml      # one review
```
