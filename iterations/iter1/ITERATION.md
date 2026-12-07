# Iteration 1 — initial iteration (baseline)

- **Type:** graphlet  <!-- graphlet | correction | mapping -->
- **Participants:** C. Ringwald (Champion; requirements, use cases, review data); Claude Code
  (Anthropic, Opus 5.5) as AI assistant for the ontology digest, mapping pipeline, ontology build,
  shapes and CQ queries — to be reviewed by a human contributor per [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** First cut of the SciLEx application profile (SciLEx-AP). It turns one real SciLEx
  collection — the relation-extraction systematic review (use case **UCD**,
  `raw_data/SciLex_RE_SystLitReview.bib`, 210 items) — into RDF through a declarative mapping
  pipeline. The profile reuses the OpenCitations Data Model on the SPAR ontologies for bibliographic
  and citation data, and Linked Papers With Code (LPWC) for ML content. The result is evaluated in
  X-DigCheck, and that first report is the baseline that iteration 2 corrects.
- **Supersedes:** — (initial iteration)
- **Diagrams:** `ontology/graffoo/scilex-lpwc-ap-profile.png` (profile as used by the data) and
  `scilex-lpwc-ap-axioms.png` (ontology axioms), Graffoo notation, from `python scripts/graffoo.py iterations/iter1`
  (`.graphml` editable in yEd).

## What this iteration contains

| Folder | Content |
|---|---|
| `odp/proposed_ontologies.md` | Digest of candidate ontologies. Core: LPWC + OCDM/SPAR (FaBiO, CiTO, C4O, PRO, DataCite, FRBR). Complements: DCTERMS, FOAF, SKOS, PROV, DCAT, CRediT (forward-looking). Includes a per-ontology rating of the pasted catalogue. |
| `orsd/requirements.md` | ORSD v0.1 (draft, AI-assisted): purpose, use cases UCA–UCD, Zotero ↔ BibTeX ↔ RDF crosswalks, lifecycle, annotation, venue and configuration requirements, GCQ1–65, decisions D1–D28. |
| `user_story/` | User stories and usage scenarios. |
| `raw_data/` | Four use-case libraries (Zotero BibLaTeX exports): UCA `8.4Tools`, UCB `CHDO_Lifecycle`, UCC `GOBLIN-WG1.1_Survey`, **UCD `SciLex_RE_SystLitReview`** (the one mapped here), plus their generic JSON parse. |
| `mappings/` | The bib → RDF pipeline: RML + FnO functions + SPARQL UPDATE refinement (see [`mappings/README.md`](mappings/README.md)). |
| `rdf_data/scilex-re-slr.ttl` | UCD as RDF (≈ 67.6 k triples): 210 items, 1,077 ordered creator roles, 220 identifiers, 10.4 k citation links, coding scheme as SKOS, LPWC links. |
| `ontology/scilex-lpwc-ap.ttl` | Canonical ontology (built by `ontology/scripts/build_ontology.py`): header and `sxv:` extension (`sxv:position`, `sxv:eventPlace`), LPWC ↔ FaBiO/SKOS alignments, MIREOT declarations of the 78 reused terms the data actually uses. |
| `shapes/manual/general/` | SHACL shapes of the profile, valid for **any** SciLEx collection. |
| `shapes/manual/specific/` | SHACL shapes of the **UCD coding grid** (tag grammar, binary / order-of-magnitude dimensions, closed lists, task implication rule RC/RI ⇒ RE, completeness of `DONE` papers). |
| `cq/gcq*.rq` | General CQs (ORSD numbering): GCQ1, 2, 3, 5, 7, 17, 19, 53. |
| `cq/specific/` | UCD-specific CQs (SCQ numbering of `ucd_re_review_scq.md`): SCQ0.14, 1.8, 2.2, 2.6, 2.11, 3.3, 3.9, plus workflow status. |
| `validation/` | X-DigCheck reports for this iteration (coverage, SHACL, CQ results). |

## Main design decisions taken here

| # | Decision | Rationale |
|---|---|---|
| 1 | **OCDM entity layout** (`br/ ar/ ra/ id/ re/`), SPAR terms for types, roles, identifiers, embodiments, citations | Mergeable with OpenCitations Meta/Index. FaBiO types follow the OCDM 2.1.0 type table. |
| 2 | **LPWC for ML content**: `lpwcp:hasTask / usesDataset / hasModel / hasMethod / hasConference / introducedBy` | NFR2 (LPWC compatibility). Coded `TASK / DATASET / PTM+MODEL / ARCHI / DATASET_CREATED` are lifted onto LPWC terms. |
| 3 | **Author order** = OCDM `pro:RoleInTime` + `oco:hasNext`, plus `sxv:position` | Answers ORSD D3 for this iteration. "First author" becomes a one-hop query. |
| 4 | **Identifiers reified** (`datacite:Identifier` + `literal:hasLiteralValue`) and DOI normalised | OCDM pattern. Citation stubs `br/doi/<doi>` are merged into corpus papers by DOI. |
| 5 | **Review coding as SKOS**: one scheme per dimension (`coding/<DIM>`), concepts with normalised keys, raw spellings as `skos:notation` / `skos:altLabel`, placeholders `unknown / not-specified / none` | UCR3–UCR5 at minimum cost. Annotation provenance (`oa:Annotation`, AR3) is deferred. |
| 6 | **Two levels** for CQs and SHACL shapes: general (profile) vs. specific (one review's grid) | ORSD §6.d. The profile hard-codes no review-specific dimension. |
| 7 | **No `owl:imports`**: reused terms are declared MIREOT-style, with no domains/ranges copied | Keeps X-DigCheck's analysis local. Constraints live in SHACL. |
| 8 | Paper IRIs = `https://w3id.org/scilex/data/re-slr/br/<citation-key>` | Stable within this collection. The ORSD's DOI-based IRI policy (§6.b) is still open. |

## Known limitations (input to the next iterations)

- Only UCD is mapped. UCA, UCB and UCC are parsed to JSON but not yet mapped.
- The coding grid (dimensions, typos, special values) is hard-coded in
  `mappings/functions/scilex_udfs.py`. It should become a machine-readable **grid declaration**
  (UCR3).
- Coding values are plain `dcterms:subject` links. The ORSD asks for `oa:Annotation`s with annotator
  and campaign (AR3), sub-corpora (UCR15) and paper-in-role (UCR16).
- `*_BIN` and `NB*` values are SKOS concepts, not typed literals (UCR4).
- Venues are flat (`frbr:partOf` journal / proceedings / book; `prism:volume` / `prism:number`
  literals). There is no journal → volume → issue chain and no series / edition / proceedings split
  (VR3–VR4).
- No collection lifecycle, configuration or snapshot provenance beyond a minimal `dcat:Dataset`
  (LR*, CFG*).
- **Source data issues found:** entry `schneider_decade_2022` has a `url` field that swallowed a
  whole nested BibTeX entry (now ignored by `sxfn:urlIri`); prefix typos (`DATSET`, `DARASET`,
  `TASL`, `ARCHi`, `INput`); commas inside `LINEARIZEDGRAPH_BIN` values split tags (→
  `coding/UNPARSED`); `eventtitle` "Findings 2021" covers several events.
- Tooling: morph-kgc 2.10.0 cannot emit literal FnO results (KeyError `reference_results`), so
  literal derivations are done in SPARQL. rdflib's SPARQL engine is too slow for the citation
  merge, so the SPARQL stage runs on Oxigraph.

## How to rebuild

```bash
python -m venv .venv && .venv/Scripts/pip install morph-kgc==2.10.0 bibtexparser==1.4.3 pyoxigraph rdflib
.venv/Scripts/python scripts/build_iteration.py iterations/iter1          # raw_data -> rdf_data
.venv/Scripts/python iterations/iter1/ontology/scripts/build_ontology.py  # rdf_data -> ontology
```
