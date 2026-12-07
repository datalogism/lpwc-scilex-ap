# Iteration 2: correction of the iter1 X-DigCheck report

- **Type:** correction  <!-- graphlet | correction | mapping -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the analysis of the report, the
    corrections to the pipeline, the shapes and the CQs. Its work is to be reviewed by a human
    contributor per [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** The X-DigCheck report of iter1 scored **8 / 8 CQs** and **10 / 24 shape pairs**
  (see [`../iter1/validation/`](../iter1/validation/README.md)). The analysis found two causes:
  - **Most failures were artefacts.** The iter1 shapes were written for whole-graph validation.
    X-DigCheck validates each class on its instances' own triples, plus only the types of linked
    nodes, file by file.
  - **There were 4 real data defects:**
    - BibTeX names were badly split (294 persons without a family name, 76 with two given names);
    - publisher roles were held by nobody (63);
    - ISSN pairs were minted as one identifier;
    - SPARQL rule shapes could never match, because of a parser quirk.

  This iteration fixes both causes and moves the UCD-specific CQs where X-DigCheck can run them.
- **Supersedes:** iter1
- **Diagrams:** `ontology/graffoo/scilex-lpwc-ap-profile.png` and `scilex-lpwc-ap-axioms.png`, from
  `python scripts/graffoo.py iterations/iter2`.

## What changed (see [`changelog.md`](changelog.md))

| Area | Change | Fixes |
|---|---|---|
| `scripts/bib2json.py` | BibTeX name rules (First von Last / von Last, Jr, First). The explicit `Last, First` form wins across the library. Repair of the lossy `, Given Family` export form (451 names). | iter1 SHACL D1, D2 |
| `scripts/bib2json.py` | `nan` / `None` field values dropped. `issn` / `isbn` split into an `identifiers` table. ISSNs normalised to `NNNN-NNNC`. | D3 (part), D4 |
| `mappings/rml/` | `:ListedIdentifier` (one identifier per ISSN / ISBN value). **Every collection item is `lpwc:paper`**, which is ORSD NFR2 and gives collection items one target class. | D4, NFR2 |
| `mappings/sparql/01` | ISSN / ISBN move from the item to its container (journal, proceedings, book). | VR2 |
| `mappings/sparql/02` | Roles held by nobody are removed. | D3 |
| `shapes/manual/` | Rewritten as **one targeted node shape per file** (15 general + 6 specific), with constraints only on the focus node's own triples, written for X-DigCheck's evaluation ([`shapes/manual/README.md`](shapes/manual/README.md)). The UCD rule shapes now target `lpwc:paper` and use full IRIs. | iter1 artefacts |
| `cq/` | UCD-specific CQs moved to the top level (`ucd-*.rq`) so that X-DigCheck evaluates them. New general CQs: GCQ6, 8, 18, 52 and 62. | ORSD §10.c |
| `ontology/` | Version 0.2.0 (`owl:priorVersion` 0.1.0), rebuilt from the iter2 data. | |
| `orsd/` | Requirement status updated (§10) and `todo.md` regenerated. | |

## Result (X-DigCheck, see [`validation/`](validation/README.md))

| | iter1 | iter2 |
|---|---:|---:|
| CQs | 8 / 8 | **21 / 21** |
| SHACL pairs | 10 / 24 (41.7 %) | **21 / 24 (87.5 %)** |
| Undeclared classes / properties | 0 / 0 | 0 / 0 |

- **Run 1** scored 19 / 24 shapes and 20 / 21 CQs. It showed that SHACL forbids `VALUES` in SPARQL
  constraints, and that 14 derived DATASET concepts had no notation. Both were fixed and re-synced
  as run 2.
- **The 3 remaining failures are source-data findings for the review team:**
  - RelationClassif / RelationIdentification coded without RelationExtraction in 82 + 45 papers;
  - 9 non-binary `LINEARIZEDGRAPH_BIN` values;
  - one event title covering several events.
- The next iterations take them up: the grid declaration (extension) and the venue chain.
- ORSD progress (`orsd/todo.md`): 19 done, 29 partial, 111 to do, 1 deferred, out of 160
  requirements. iter1 stood at 13 / 34 / 112 / 1.

`raw_data/` holds only UCD, the collection mapped here. The other three libraries stay in
`../iter1/raw_data/` until the mapping iteration.

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter2          # raw_data -> rdf_data
.venv/Scripts/python iterations/iter2/ontology/scripts/build_ontology.py  # rdf_data -> ontology
.venv/Scripts/python scripts/graffoo.py iterations/iter2                  # diagrams
.venv/Scripts/python scripts/orsd_todo.py iterations/iter2                # orsd/todo.md
scripts/xdc_publish.sh                                                    # snapshot for X-DigCheck, then sync
```
