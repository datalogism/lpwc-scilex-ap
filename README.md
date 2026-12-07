# scilex-lpwc-ap

SciLEx-AP: a general application profile of Linked Papers With Code and OpenCitations/SPAR for
describing literature collections gathered with SciLEx, developed and validated iteration by
iteration with X-DigCheck.

| | |
|---|---|
| Maintainer | Celian Ringwald (University of Bologna) |
| Licence | CC-BY-4.0 |

## Project overview

**SciLEx-AP** (`https://w3id.org/scilex/ap/lpwc`) is an application profile for *literature
collections*: sets of scholarly papers gathered by a systematic search with
[SciLEx](https://github.com/Wimmics/SciLEx). It reuses
[Linked Papers With Code](https://linkedpaperswithcode.com) (LPWC) for the machine-learning side
(tasks, methods, datasets, models, evaluations) and the OpenCitations/SPAR vocabularies for the
bibliographic side, so that a SciLEx collection exported to Zotero, BibTeX or RDF maps onto the
same terms.

The profile is built as a sequence of `iterations/iterN/` folders. Each iteration holds its own
requirements (ORSD), competency questions, ontology, mappings, SHACL shapes, RDF data and
validation results, and is validated by
[X-DigCheck](https://codeberg.org/cringwald/X-DigCheck)'s Repositories feature. See
[`docs/PROJECT-TEMPLATE.md`](docs/PROJECT-TEMPLATE.md) for the folder contract and each
`iterations/iterN/ITERATION.md` for what that iteration changed and why.

Four collections are mapped as use cases: a relation-extraction systematic review (`re-slr`), the
INFINITY T8.4 tools library (`t84-tools`), the CHDO lifecycle library (`chdo-lifecycle`) and the
GOBLIN WG1.1 survey (`goblin-wg11-survey`).

## Installation

### Prerequisites

- Git and Python 3.12
- Python packages: `rdflib`, `morph-kgc`, `pyoxigraph`, `bibtexparser`, `pandas`, `pyyaml`
- [Graphviz](https://graphviz.org/) (optional, to render the Graffoo diagrams as PNG / SVG)
- A running [X-DigCheck](https://codeberg.org/cringwald/X-DigCheck) instance (only to validate an
  iteration)

### Setup

```bash
git clone https://codeberg.org/cringwald/scilex-lpwc-ap
cd scilex-lpwc-ap
python -m venv .venv
.venv/Scripts/activate        # Linux / macOS: source .venv/bin/activate
pip install rdflib morph-kgc pyoxigraph bibtexparser pandas pyyaml
```

## Usage

Every command takes the iteration folder as its argument.

1. Build the RDF data of an iteration from its BibLaTeX sources (`raw_data/*.bib` →
   `rdf_data/<collection>.ttl`):
   ```bash
   python scripts/build_iteration.py iterations/iter10            # --only <slug> for one collection
   ```
2. Regenerate the Graffoo diagrams (`ontology/graffoo/`):
   ```bash
   python scripts/graffoo.py iterations/iter10
   ```
3. Regenerate the progress list `orsd/todo.md` from the ORSD (`orsd/requirements.md`, §10):
   ```bash
   python scripts/orsd_todo.py iterations/iter10
   ```
4. Validate with X-DigCheck: publish a snapshot to the local git mirror, sync the repository in
   X-DigCheck, then export its report into `validation/`:
   ```bash
   scripts/xdc_publish.sh --serve
   python scripts/xdc_report.py iterations/iter10
   ```

A new iteration starts as a copy of the previous one (`iterations/iterN+1/`), with its own
`ITERATION.md`.

## FAQ

**Q: Which iteration should I use?**
A: The latest one that has a filled `validation/` folder; its `ITERATION.md` gives its status.
`final/` will hold the publication-ready ontology and shapes once the profile stabilises; it is
empty for now.

**Q: How do I map my own collection?**
A: Add a collection profile under `iterations/iterN/mappings/collections/<slug>.json` and its
`.bib` export under `raw_data/`, then run `scripts/build_iteration.py`. See
`iterations/iterN/mappings/README.md`.

**Q: Why are there general and specific competency questions and shapes?**
A: General ones hold for any collection; specific ones (`cq/specific/`, `shapes/manual/specific/`)
belong to one use case.

## AI usage declaration

This repository is developed with assistance from **Claude Code** (Anthropic) for the ontology,
mappings, shapes, competency questions and documentation of the iterations. Each `ITERATION.md`
names the AI assistance it received; AI-generated content must be reviewed by a human before it
counts as approved. See [`AI_USAGE.md`](AI_USAGE.md).

## Citation

If you use this profile, please cite it. See [`CITATION.cff`](CITATION.cff) for a machine-readable
citation.

## Repository layout

```
scilex-lpwc-ap/
├── iterations/
│   └── iter1/ … iter10/
│       ├── ITERATION.md            # type, participants, reason, changes
│       ├── orsd/                   # requirements.md (ORSD) + todo.md (generated)
│       ├── cq/                     # competency questions (.rq), general and specific/
│       ├── ontology/
│       │   ├── scilex-lpwc-ap.ttl  # the one canonical ontology file
│       │   ├── modules/
│       │   ├── graffoo/            # generated diagrams
│       │   └── scripts/
│       ├── mappings/               # collection profiles, RML, FnO functions, SPARQL updates
│       ├── shapes/{automatic,manual}/
│       ├── raw_data/               # BibLaTeX exports and their JSON / survey bundles
│       ├── rdf_data/               # one .ttl per collection
│       └── validation/{ontology_gap_analysis,cq_results,shacl_validation_results}/
│
├── final/                          # publication-ready state (empty for now)
│   ├── ontology/
│   ├── shapes/
│   └── docs/
│
├── scripts/
│   ├── build_iteration.py          # raw_data/*.bib → rdf_data/*.ttl (bib2json, RML, SPARQL)
│   ├── bib2json.py                 # generic BibLaTeX → JSON
│   ├── survey_bundle.py            # survey bundle from a SciLEx collection folder
│   ├── graffoo.py                  # Graffoo diagrams of an iteration
│   ├── orsd_todo.py                # orsd/todo.md from the ORSD
│   ├── xdc_publish.sh              # snapshot to the local git mirror X-DigCheck clones
│   └── xdc_report.py, xdc/         # export the X-DigCheck report into validation/
│
└── docs/
    └── PROJECT-TEMPLATE.md         # The iteration folder contract
```
