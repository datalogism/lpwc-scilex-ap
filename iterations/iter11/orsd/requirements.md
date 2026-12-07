# Ontology Requirements Specification Document (ORSD) — Iteration 5

## A general Linked Papers With Code application profile for literature collections (SciLEx-AP)

| | |
|---|---|
| **Iteration** | iter5, **complete survey record** (copied from iter4). Changes: §1 (goal 8), §3, §4 (UC11–UC14), new **§5septies**, §6.d (group J, GCQ66–GCQ75), §7.b, §8 (D29–D37), §9, §10. |
| **Status** | Draft v0.5, for review by the Champion. Drafted 2026-11-12 with assistance from Claude Code (Anthropic). Per [`AI_USAGE.md`](../../../AI_USAGE.md), a human must review it before it counts as approved. The v0.1 text (2026-11-10) is unchanged outside the sections listed above. |
| **SciLEx side** | The SciLEx developments this ORSD needs are listed in SciLEx's `docs/ontology-dev/` (IDs `SX-n`, cross-referenced to the `SR` requirements of §5septies). |
| **Base ontology** | [Linked Papers With Code](https://linkedpaperswithcode.com) (LPWC), Färber & Lamprecht, [arXiv:2310.20475](https://arxiv.org/abs/2310.20475) |
| **Primary data producer** | [SciLEx](https://github.com/Wimmics/SciLEx) — collection, deduplication, filtering, enrichment, export to Zotero / BibTeX / RDF |
| **Related profile** | [chdo-lpwc](https://codeberg.org/cringwald/chdo-lpwc) — Cultural Heritage extension of LPWC (specialised; see §2) |
| **Inputs read** | SciLEx `scilex/rdf/` (converter, mappings, provenance, citation graph, `queries/*.rq`), `scilex/export_to_bibtex.py`, `scilex/Zotero/zotero_api.py`, `scilex/PapersWithCode/` (ADR 0006), `docs/reference/bibtex-export.md`; the four use-case libraries in `../raw_data/` (§4bis); chdo-lpwc `orsd/ORSD.md` and `odp/linkedpaperswithcode-ontology.ttl`. **iter5:** SciLEx working tree of 2026-11-12 (commit `40b48cc9` plus uncommitted changes): `docs/reference/review-files.md`, `docs/reference/tags.md`, `docs/modules/*.md`, `docs/kg/provenance-proposal.md`, `scilex/kg/build.py`, `scilex/tagging/grid.py`, `scilex/gui/services/{journal,paper_log,screening,agreement,collection_roles,kg_export,kg_import}.py`; `iterations/iter4/ITERATION.md` |

Items marked *(to confirm)* are design proposals, not observed behaviour. Turtle snippets are
illustrative.

---

## 1. Purpose

Provide a **general, reusable application profile** that describes *literature collections* —
sets of scholarly papers gathered by a systematic search — with LPWC as the backbone for the
machine-learning side (tasks, methods, datasets, models, evaluations, repositories) and standard
bibliographic vocabularies for the rest.

The profile must:

1. **Describe papers the LPWC way**, so that a collection can be merged with, queried alongside,
   or linked to the LPWC knowledge graph.
2. **Be domain-agnostic**: it covers any discipline SciLEx can collect (CS, biomedicine, humanities…);
   domain-specific needs (e.g. Cultural Heritage evaluation contexts) are left to *extensions*.
3. **Make the three SciLEx outputs interoperable**: a paper exported as a **Zotero item**, as a
   **BibTeX entry**, and as **RDF** must map onto the same ontology terms, with documented,
   testable crosswalks (round-trip where possible).
4. **Follow the life of a review**: a collection grows over several collect runs, snowballing
   rounds and manual additions, and a KG can be exported at any stage (§5bis).
5. **Distinguish keywords by origin** (search, bonus, metadata, enrichment, suggestion) and
   **represent annotations** from human campaigns and automatic annotators, including manual
   validation of papers and annotations of annotations (§5ter).
6. **Describe the SciLEx configuration** that produced the collection (search, filters, ranking,
   LLM screening, enrichment), so every KG is interpretable and reproducible (§5sexies).
7. **Formalise the SciLEx vocabulary** (`https://w3id.org/scilex/vocab#`), whose ~12 terms are
   emitted today without any ontology defining them, and validate exports with SHACL.
8. **Record a whole SciLEx survey** (iter5, §5septies). The KG dump of a review holds everything
   SciLEx knows about it, not only what its Zotero library holds: configuration, eligibility
   criteria, screening, sub-corpora, the annotation grid and workflow, agreement studies, the
   workflow journal, how each paper entered, enrichment runs, citation metrics and the PRISMA
   counts. A review can be **restored** from its dump, and the dump can be **published** with the
   survey paper at a chosen disclosure level.

## 2. Positioning: core → general profile → domain extensions

```
LPWC core (odp/, untouched)
   └── SciLEx-AP  ← this ORSD: general, bibliographic + collection + Zotero/BibTeX crosswalk
          ├── chdo-lpwc        (Cultural Heritage: regimes, protocols, domains, periods…)
          └── <other domain extensions>
```

| | chdo-lpwc | SciLEx-AP (this profile) |
|---|---|---|
| Unit of description | Evaluations of ML methods on CH material | Papers in a literature collection |
| Scope | 4 CH task families, survey result tables | Any domain, any paper SciLEx collects |
| Evaluation detail | Regime, task setting, protocol, typed results (R1–R20) | Links paper → task / method / dataset / model / repository only; evaluation results optional |
| Bibliographic detail | Minimal (`Paper`, `Source`) | Full: type, venue, authors (ordered), identifiers, access |
| Collection provenance | Survey tables | Search run, query, source APIs, screening scores |
| Tool interoperability | — | Zotero and BibTeX crosswalks |

Design consequences:

- SciLEx-AP **must not depend on** chdo-lpwc; chdo-lpwc (or any other extension) **may import**
  SciLEx-AP and specialise it (e.g. `chdo:CHEvaluation ⊑ lpc:evaluation`).
- SciLEx-AP **reuses chdo-lpwc's findings on the LPWC base** (§6.c) rather than rediscovering them.

## 3. Scope

**In scope (iter1)**

| Area | Content |
|---|---|
| SciLEx configuration | The effective `scilex.yml` (search, filters, citations, ranking, LLM screening, report, enrichment), versioned per run, user-set vs. default values, SciLEx version — secrets excluded (§5sexies) |
| Contribution categories | What a paper contributes — dataset, benchmark, model/method, review, empirical study, tool… — several per paper, independent of the bibliographic type, with origin (§5quinquies) |
| Venues | Journals (ISSN, volume, issue, publisher), conference series / editions / proceedings, workshops, preprint servers, venue rankings — modelled by the profile because LPWC only has `lpc:conference` (B7, §5quater) |
| Bibliographic core | Item type, title, abstract, date, language, rights, venue link, volume / issue / pages, publisher, identifiers (DOI, arXiv ID, source-API ID, ISBN/ISSN), landing page, PDF link, keywords, authors (ordered) and editors |
| LPWC links | Paper → task, method, dataset/benchmark, model, framework, (official) repository, conference, LPWC paper page; repository → stars |
| Collection lifecycle | A collection as a growing corpus: several collect runs (initial, `--resume`, incremental `--since`), snowballing rounds, manual additions/removals; how each paper entered (§5bis) |
| Collection provenance | Each run / activity (`prov:Activity`), its query configuration, the source API(s) and source records each paper came from, deduplication |
| KG snapshots | A KG can be produced **at any stage** (after collect, aggregation, filtering, enrichment, snowballing, Zotero curation); each snapshot is versioned and states which stage it reflects |
| Screening / curation | Citation counts, quality score, relevance score, venue rank, open-access status, presence flags, LLM screening decision *(to confirm)* |
| Keywords | Search keyword groups and bonus terms (per run), terms that retrieved each paper, API metadata keywords, suggested keywords — each with its origin |
| Annotations | Human annotation campaigns (several annotators, schemes, agreement), automatic annotations (LLM screening, enrichment, classifiers) with agent and confidence, manual validation of papers, annotations of annotations |
| Citations | `bibo:cites` / `bibo:citedBy` between papers |
| Interoperability | Zotero item type/field/tag/extra ↔ BibTeX type/field ↔ RDF term crosswalks |
| Validation | SHACL shapes (`shapes/automatic/`, `shapes/manual/`) |
| **Survey record (iter5)** | Every file SciLEx keeps for a review (inventory in §5septies.a): the input is a **survey bundle** (Zotero BibLaTeX export + `survey.json`), not the `.bib` alone; disclosure levels; restore (KG → review); completeness manifest |

**Out of scope (iter1)**

- Typed evaluation results, protocols, regimes (→ chdo-lpwc or a later graphlet).
- Author disambiguation and affiliations beyond what source APIs give (ORCID optional).
- Analysis outputs (co-authorship communities, clusters, snowball sampling). In iter5 they stay
  out, except **keyword suggestions** (KR, GCQ35) and the **citation metrics** that eligibility
  criteria use (SR13).
- Full text; Zotero-only structures (attachments, notes, relations, saved searches).

**Out of scope (iter5)**

- Raw API answers (one JSON file per API and query): only their identity (API, query, source
  identifier, date) is recorded, not their payload (D35).
- Caches (`*_cache.json`, `*.db`), GUI state (`gui_run_history.json`, `review_state.yml`,
  `explore_selection.csv`), charts and figures. These are derived data or local state, not
  research provenance.
- Secrets: `keys.yml`, `review_keys.yml`, VPN credentials, e-mails used for "polite" API access
  (CFG7, SR18).

## 4. Intended end-users and uses

| ID | User | Main uses |
|---|---|---|
| U1 | Researchers doing systematic reviews | UC1, UC3, UC5, UC6 |
| U2 | SciLEx developers | UC1, UC2, UC4 |
| U3 | Knowledge-graph practitioners | UC4, UC7 |
| U4 | Data stewards (INFINITY WP5) | UC2, UC7 |
| U5 | Authors of domain extensions (e.g. chdo-lpwc) | UC8 |

| ID | Use |
|---|---|
| UC1 | Export a SciLEx collection to RDF conforming to the profile. |
| UC2 | Validate the export with SHACL (X-DigCheck). |
| UC3 | Answer review questions in SPARQL (overview, per year, most cited, by relevance, by task…). |
| UC4 | **Convert between Zotero, BibTeX and RDF** without losing the LPWC and provenance information. |
| UC5 | Re-import a Zotero library curated by hand (tags edited, items removed) as RDF. |
| UC6 | Trace every paper to its collection run, query and source API(s). |
| UC7 | Link a collection to the LPWC knowledge graph (and to OpenAlex / DOI metadata). |
| UC8 | Extend the profile for a domain without changing its terms. |
| UC9 | Produce a KG **at any point** of a review (e.g. right after the first collect, then again after snowballing and screening) and compare snapshots. |
| UC10 | Know **how each paper entered** the corpus (API collect, snowballing from which seed, manual addition) and in which run. |
| UC11 | **Dump a whole review** as one KG (iter5): bibliography *and* the review's protocol, decisions, annotation workflow, history and metrics. Desktop app ⑧ Export → Knowledge graph, `scilex-build-kg`. |
| UC12 | **Restore a review** from its dump on another machine or by another team (Workspace → New review → From a knowledge graph), with the same criteria, screening, sub-corpora, grid, annotators and history. |
| UC13 | **Publish the survey record** with the survey paper (Zenodo, a SPARQL endpoint) at a chosen disclosure level: public, team or full (SR17). |
| UC14 | **Audit a review**: a reviewer of the survey paper checks, in SPARQL, how each reported number was obtained, which criteria excluded which papers, and who decided what. |

---

## 4bis. First use cases (iter1 test collections)

The profile must cover the four collections in [`../raw_data/`](../raw_data/) (each as a Zotero
BibLaTeX export `.bib` plus its JSON parse `.json`). They span four domains and four maturity
levels, which is what makes them a good test of *generality*.

| ID | Collection | Items | Domain | State | What it exercises |
|---|---|---|---|---|---|
| UCA | `8.4Tools` (INFINITY T8.4) | 503 (379 article, 98 inproceedings, 13 book, 13 misc) | ML tasks × Cultural Heritage | **Raw SciLEx output**, enriched, not screened | Search matrix `Collect_KW1` (23 task terms) × `Collect_KW2` (6 CH domains); `REL_SCORE`, `QUALI_SCORE`, `CITAT`; sparse PwC/HF enrichment (`TASK`, `PTM`, `FRAMEWORK`, `GITHUB_STARS`, `CITED_BY_DATASET`, legacy `HaveHF`); presence tags; plain tag `DATASET` (contribution category); citation dict in `note`; **ISSN in `series`**; `rights` = OA status (`open_access` / `restricted`) |
| UCB | `CHDO_Lifecycle` | 90 (68 article, 8 report, 8 inproceedings, 2 unpublished, 2 book, 2 misc) | Cultural Heritage digital-object lifecycle | **Curated, multi-annotator** | Acquisition tags `SciLexCollected` (83) vs `ManuallyAdded` (7); exclusion `OutOfScope` (40); annotator assignment `ANNOT:CR/JS/SB`; **per-annotator relevance scores** `UNIBO-CR:0–2`, `UEDIN-SB:score:0–2`, `FFDS-JS:score-0–2` (institution–initials prefixes, three syntaxes); grid `LifecycleStep` (codes 1–8 of a lifecycle model), `Ontology` (63 open values, variants `CIDOC-CRM` / `CIDOC CRM`), `Tool` (84 open values), `ToolType`, `SemWebTechno`, `PROJECT`/`Project`, `Standard`; explicit `None`; free-text comment tags ("Full paper behind paywall", "not CHDO") |
| UCC | `GOBLIN-WG1.1_Survey` | 280 (96 article, 71 inproceedings, **39 software, 13 online**, 25 incollection, 24 misc, 8 unpublished…) | Knowledge-engineering methods & tools | **Curated, large grid** | ~35 grid dimensions with namespaced prefixes `KE_*` (tool category, lifecycle phase, formalism, licence, interface, import/export, LLM role, evidence, contribution…), renamed SciLEx tags `SCR_REL` / `SCR_QUALI` / `SCR_CITAT` / `COL_KW1–2`, workflow tags `WF_ToCheck` / `WF_Stub` / `WF_ToAdd` / `WF_DeleteCandidate` / `WF_Star`; **described-entity IDs** `KE_ID:T:Eddy` (T = tool, M = methodology, Q = quality approach, R = resource) and **typed links between entities** `LINK_implementedBy`, `LINK_extends`, `LINK_testedWith`, `LINK_reusesResource`; `annotation` = provenance from a source spreadsheet row; `note` = `OpenAlex: W…`, `original-date`; `rights` = software licences (MIT, Apache-2.0, Proprietary) |
| UCD | `SciLex_RE_SystLitReview` | 210 (162 inproceedings, 40 article, …) | NLP — relation extraction | **Completed systematic review** | Grid reusing the PwC prefixes `TASK`, `DATASET`, `PTM`, `ARCHI` **as manual annotations**, plus `LANG`, `GRANULARITY`, `SOURCE` (KBs), `DOMAIN`, `LEARNINGMETHOD`, `DatasetSplit`, `INPUT`, `BENCHMARKTYPE`, `DATASET_CREATED`; booleans `*_BIN` (0/1/?/NSP); **orders of magnitude** `NBTYPEREL:10^1` / `10¹`, `NBTRIPLES:10⁵`; workflow tags `DONE`, `TOCKECH`, `TO_EXCLUDE?`, `STAR`, `EXAMPLE`; prefix typos (`DATSET`, `DARASET`, `TASL`, `ARCHi`, `INput`); `annotation` = "Comment: Accepted by EMNLP 2022"; citation dict in `note` |

### 4bis.a Requirements derived from the use cases

| ID | Requirement | Evidence |
|---|---|---|
| UCR1 | **BibLaTeX input** (Zotero / Better BibTeX export) is supported, not only SciLEx BibTeX: `date`, `journaltitle`, `booktitle`, `eventtitle`, `location`, `langid`, `urldate`, `shorttitle`, `eprint`/`eprinttype`, `institution`, `editor`, `issn`, `isbn`, `annotation`, `note`, `version` are in the crosswalk (§5.c). | all four |
| UCR2 | **Items are not only papers**: software, online resources (websites, docs), collections, reports, unpublished work are first-class items of a collection (`schema:SoftwareSourceCode` / `schema:SoftwareApplication`, `schema:WebPage`, `bibo:Report`…), with licence and version for software. | UCC (39 software, 13 online), UCB (8 report) |
| UCR3 | **Per-collection tag grammar**: each collection declares, in a machine-readable **grid declaration** (`mappings/`), its prefixes → dimensions, prefix aliases (renamings such as `SCR_REL` = `REL_SCORE`, `COL_KW1` = `Collect_KW1`) and **typo variants** (`DATSET`, `DARASET` → `DATASET`), value normalisation (`CIDOC CRM` → `CIDOC-CRM`, `10^1` = `10¹`) and the origin of each prefix (SciLEx-generated, enrichment, manual grid, workflow). The core ontology stays grid-free (§6.d). | UCB, UCC, UCD |
| UCR4 | **Typed dimension values**: closed categorical (SKOS concept), **open categorical** creating reconcilable entities (`Tool`, `Ontology`, `DATASET`: 63–209 distinct values), boolean, integer count, **order of magnitude** (10^k), ordinal score (0–2), **codes referring to an external model** (`LifecycleStep:3` = step 3 of a lifecycle model). | UCB, UCC, UCD |
| UCR5 | **Absence vs. uncertainty**: distinguish *none / not applicable* (`None`, `Absent`), *unknown to the annotator* (`?`, `Unknown`) and *not specified in the paper* (`NSP`, `Nsp`, `NotSpecified`). | UCB, UCC, UCD |
| UCR6 | **Annotator attribution from tags**: assignment tags (`ANNOT:CR`) and annotator-scoped prefixes (`UNIBO-CR`, `UEDIN-SB`, `FFDS-JS` = institution–initials) map to `prov:Agent`s with affiliation; per-annotator scores on the same paper are kept separately (AR4) and support agreement (AR6). When no attribution exists, the annotator is the collection's (unknown) curator. | UCB |
| UCR7 | **Workflow / screening status tags** (`WF_ToCheck`, `TOCKECH`, `DONE`, `WF_Stub`, `WF_ToAdd`, `WF_DeleteCandidate`, `TO_EXCLUDE?`, `OutOfScope`, `STAR`/`WF_Star`, `EXAMPLE`) map to a shared SKOS scheme of statuses (to-check, done, stub, to-add, delete-candidate, excluded, starred, exemplar) feeding validation (AR12) and exclusion (LR6). | UCB, UCC, UCD |
| UCR8 | **Acquisition tags** (`SciLexCollected`, `ManuallyAdded`) map to acquisition methods (LR3). | UCB |
| UCR9 | **Described entities and their links**: an item can *describe* an entity (tool, methodology, quality approach, resource — `KE_ID:T:Eddy`), and entities can be linked by typed relations (`LINK_implementedBy`, `LINK_extends`, `LINK_testedWith`, `LINK_reusesResource`). The profile provides a generic `scilex:describes` (item → entity) and lets the grid declare entity types and link properties. | UCC |
| UCR10 | **Same prefix, different origin**: `TASK`, `DATASET`, `PTM`, `ARCHI` are PwC enrichment in UCA but **manual annotations** in UCD; the grid declaration (UCR3) or the annotation provenance decides, and both can coexist on one paper. | UCA vs. UCD |
| UCR11 | **Overloaded fields are parsed by pattern**: `note` (Python-dict citation data `{'citing_dois', 'cited_dois', 'nb_cited', 'nb_citation'}` or `{'citing', 'cited'}`; `OpenAlex: W…`; `PDF URL:`; `Archive ID:`; `original-date:`; `Series Title:`), `annotation` (comments; spreadsheet-row provenance), `series` (ISSN instead of series), `rights` (OA status vs. licence). | all four |
| UCR12 | **Free-text tags and comments** (e.g. "Full paper behind paywall", "useful for data capture") become comments (`oa:commenting`) on the item, optionally typed as exclusion reasons. | UCB, UCD |
| UCR13 | **Raw and curated collections alike**: a raw SciLEx export (UCA) and a curated library (UCB–UCD) are both valid inputs; the snapshot's pipeline stage (LR7) says which. | UCA vs. others |

### 4bis.b Lessons from a published review built with SciLEx (UCD)

UCD is the corpus of a systematic review of relation extraction (2019–2024) submitted to *TGDK*,
whose method section describes the full SciLEx workflow and whose first-round reviews point at
problems a KG would prevent. Numbers below are those reported in the manuscript.

| Fact from the review | Requirement |
|---|---|
| 2,160 queries = (6 RE keywords × 6 years × 9 APIs) + (6 RE × 4 survey keywords × 6 years × 9 APIs); a **tertiary study** (review of surveys) first, then the primary review on RE keywords alone | **UCR14** A query is the unit (keyword combination × year × API); runs group queries; a collection can have **phases** (e.g. tertiary study, primary study) with their own query sets, sharing one corpus. |
| 3,894 papers collected (77 surveys, 250 dataset papers, 3,567 model papers) → C1–C7 → ~1,500 → impact filters → **202** (34 surveys, 70 datasets, 104 models); Zotero sub-collections per category | **UCR15** **Sub-corpora** by contribution category (§5quinquies) are first-class and map to Zotero sub-collections; PRISMA counts are **computed** per stage and per sub-corpus, never typed by hand. |
| C7 exception: "a paper presenting both a model and a dataset is annotated twice" (34 + 70 + 104 = 208 > 202) | **UCR16** The annotation target can be a **paper in a role** (paper-as-model, paper-as-dataset), so one paper can carry two annotation sets without being duplicated. |
| Inclusion/exclusion criteria C1–C7, each with Exclusion / Inclusion / **Exceptions**; impact filters IF1–IF5 **differing by category** (journal IF > 10 from SCImago, CORE 2023 A*/A, ≥ 1 citation/year, dataset reused ≥ 2 times, survey ≥ 3 citations); reviewer asks which were applied automatically vs. manually | **UCR17** **Selection criteria** are entities (ID, text, scope = sub-corpora, threshold, external source and edition, exceptions); every inclusion / exclusion records the criterion (or exception) applied, **how** (automatic filter / manual decision / LLM) and **by whom**. |
| Grid of 32 dimensions, each with a question, a datatype (Bin / Quali / Quanti in powers of 10), **applicability per sub-corpus**, 5 derived from PwC; guidelines refined in 4 rounds (V6) | **UCR18** A grid dimension states its question, value type, **applicable sub-corpora**, origin (manual / derived from enrichment); grids and guidelines are **versioned** and annotations point to the version used. |
| Cross-annotation study: random 10 % sample per sub-corpus (4 surveys, 4 datasets, 10 models), 5 annotators, 3 per paper, ≤ 20 min per paper; Krippendorff's α with MASI per dimension **and per sub-corpus**; then single-expert re-annotation; reviewer asks for a post-hoc audit sample | **UCR19** Annotation campaigns have **types** (pilot, cross-annotation, full annotation, consolidation, audit), a **sample** (with sampling method), and agreement measures per dimension × sub-corpus; consolidation by an expert is an adjudication (AR5). |
| Task subsumption errors flagged by reviewers (RC ticked without RE, NER missing for RE datasets) | **UCR20** Grid values can form a **hierarchy with implication rules** (RI ⊂ RC ⊂ RE; NER ⊂ RE) expressed in the grid (SKOS `broader`) and checked by SHACL, to detect inconsistent annotations. |
| Citation network of 190 DOI papers expanded by 1-hop references to 6,253 papers, nodes coloured model / dataset / survey / out-of-scope | **UCR21** The KG distinguishes **collection members** from **cited-only** papers (and excluded ones), and records how the network was expanded (direction, hops). |
| TACRED → TACREV → Re-TACRED; DocRED → Re-DocRED → DocRED-FE; dataset "family trees" | **UCR22** **Dataset lineage**: datasets can be versions / corrections / extensions / translations of other datasets (`prov:wasRevisionOf`, `prov:wasDerivedFrom` or LPWC `hasVariant`), so results on different versions are never silently merged. |
| 25 models × 29 datasets of micro-F1 results consolidated from Papers with Code and prior surveys; reviewer: present them as third-party results; asks to separate datasets used for **training** vs **evaluation** | **UCR23** Evaluation results (LPWC `evaluation` / `evaluationresult`) carry their **source** (PwC, a survey, the paper itself), the **dataset version**, metric and value; a paper's use of a dataset is **qualified** (trained on / evaluated on / introduced / extended). |
| Every quantitative claim of the paper links to a Zotero tag filter (e.g. `GRANULARITY:Document` in the datasets sub-collection); reviewers found ~20 inconsistent counts (INC6) | **UCR24** Survey claims are **backed by queries**: a claim can reference the (specific) CQ and the snapshot that produce its number, so counts are reproducible and consistent across the paper. |
| Reviewers point to missing papers (TANL, ASP) and duplicates in the library | **UCR25** Post-review additions (with reason "reviewer suggestion") and **duplicate detection / merge** decisions are recorded like other acquisition and validation events. |

---

## 5. Interoperability requirements: Zotero ↔ BibTeX ↔ ontology

SciLEx holds one record per paper (aggregated CSV) and serialises it three ways. Today each
exporter has its own ad-hoc mapping; **the profile is the pivot** that all three must agree on.

```
             ┌───────────── Zotero item (JSON, Web API) ─────────────┐
 SciLEx      │  itemType, fields, creators, tags, extra, collections │
 record ─────┼───────────── BibTeX entry (.bib) ─────────────────────┼──► SciLEx-AP (RDF)
 (CSV)       │  @type, fields, keywords, pwcurl, archiveprefix…      │
             └───────────── RDF (converter.py) ──────────────────────┘
```

### 5.a Requirements

| ID | Requirement |
|---|---|
| IR1 | Every **Zotero item type** and **BibTeX entry type** produced by SciLEx maps to exactly one profile class (table 5.b). |
| IR2 | Every **Zotero field** and **BibTeX field** produced by SciLEx maps to one profile property, or is explicitly declared *not mapped* with a reason (table 5.c). |
| IR3 | **Prefixed tags/keywords** (`TASK:`, `PTM:`, `ARCHI:`, `DATASET:`, `FRAMEWORK:`, `GITHUB_STARS:`, `CITED_BY_DATASET:`, `CITAT:`, `QUALI_SCORE:`, `HavePDF`, `HavePWC`, `HaveGithub`) are parsed into typed statements, not left as `dcterms:subject` strings (table 5.d). Plain tags stay `dcterms:subject`. |
| IR4 | Values that Zotero can only hold in **`extra`** (`Archive ID:`, `PDF URL:`, `Papers with Code:`) follow a fixed `Key: value` line syntax and map back to properties. |
| IR5 | The **Zotero collection** an item is pushed to corresponds to the profile's collection run. |
| IR6 | The crosswalks are **machine-readable** (in `mappings/`, e.g. a SKOS/SSSOM table or RML/YARRRML) and are the single source used by the SciLEx exporters and tests *(to confirm)*. |
| IR7 | Known lossy steps are documented and, where possible, removed: `bookSection` → `journalArticle` on Zotero push; authors written to `firstName` only; `Manuscript` → `@misc`; `preprint` → `@misc`. |
| IR8 | **Round-trip test**: record → BibTeX → RDF and record → Zotero → RDF give the same graph, up to the documented losses. |

### 5.b Type crosswalk

| SciLEx `itemType` (= Zotero) | BibTeX (export) | RDF today (`mappings.py`) | Profile class *(to confirm)* |
|---|---|---|---|
| `journalArticle` | `@article` | `bibo:AcademicArticle` | `lpc:paper` + `bibo:AcademicArticle` (+ `fabio:JournalArticle`) |
| `conferencePaper` | `@inproceedings` | `bibo:AcademicArticle`, `dcterms:isPartOf` `bibo:Proceedings` | `lpc:paper` + `bibo:AcademicArticle` (+ `fabio:ConferencePaper`) |
| `bookSection` | `@incollection` (Zotero push: becomes `journalArticle`) | `bibo:BookSection` | `lpc:paper` + `bibo:BookSection` |
| `book` | `@book` | `bibo:Book` | `bibo:Book` |
| `preprint` | `@misc` | `bibo:Document` | `lpc:paper` + `fabio:Preprint` |
| `Manuscript` | `@misc` (docs say `@unpublished`) | `bibo:Document` | `bibo:Manuscript` |
| `thesis` | `@phdthesis` / `@mastersthesis` | `bibo:Thesis` | `bibo:Thesis` |
| `report` | `@techreport` | `bibo:Report` | `bibo:Report` |
| (other) | `@misc` | `bibo:Document` | `bibo:Document` |

`lpc:` = `https://linkedpaperswithcode.com/class/` (LPWC class IRIs are **lower-case**:
`lpc:paper`, `lpc:task`, …), `lpp:` = `https://linkedpaperswithcode.com/property/`.

### 5.c Field crosswalk

| SciLEx record | Zotero field | BibTeX field | RDF today | Profile property *(to confirm)* |
|---|---|---|---|---|
| title | `title` | `title` | `dcterms:title` | `dcterms:title` |
| abstract | `abstractNote` | `abstract` | `dcterms:abstract` | `dcterms:abstract` |
| authors (`;`-separated) | `creators[]` (all in `firstName`) | `author` (`and`) | `dcterms:creator` → `foaf:Person` (unordered) | `dcterms:creator` + `bibo:authorList` (ordered) |
| date | `date` | `year` (+ `month`) | `dcterms:date` (`xsd:gYear[Month]`) | `dcterms:date` (LPWC: `dcterms:date xsd:date`) |
| DOI | `DOI` | `doi` | `bibo:doi`; subject IRI `https://doi.org/…` | `bibo:doi`; IRI policy §6.b |
| url | `url` | `url` | `schema:url` | `schema:url` (LPWC: `lpp:hasURLAbstract`) |
| pdf_url | `extra` "PDF URL:" | `file` | `schema:contentUrl` | `schema:contentUrl` / `fabio:hasURL` |
| archive (source API) | `archive` | `archiveprefix` | `scilex:collectedFrom` (literal) | `scilex:retrievedFrom` → `scilex:SourceAPI` |
| archiveID | `archiveLocation` or `extra` "Archive ID:" | `eprint` | `dcterms:identifier` | `scilex:sourceIdentifier` on a `scilex:SourceRecord` |
| arXiv id (PwC) | — | (in DOI `10.48550/arXiv.*`) | — | `fabio:hasArXivID` (LPWC) |
| journal / conference | `publicationTitle` / `conferenceName` (+ `proceedingsTitle`) | `journal` / `booktitle` | `bibo:journal` / `dcterms:isPartOf` | venue chain of §5quater (journal / proceedings → edition → series) + `lpp:hasConference` when the LPWC conference is known |
| ISSN / ISBN | `ISSN` / `ISBN` | `issn` / `isbn` | on the paper | on the venue (`bibo:issn` journal, `bibo:isbn` proceedings/book) |
| journalAbbreviation | `journalAbbreviation` | — | — | `bibo:shortTitle` on the venue |
| serie | `series` | `series` | `dcterms:isPartOf` (literal — clashes with IRI use) | `bibo:series` *(to confirm)* |
| volume / issue / pages | `volume` / `issue` / `pages` | `volume` / `number` / `pages` | `bibo:volume` / `bibo:number` / `bibo:pages`, `pageStart`, `pageEnd` | same (`bibo:issue` for issue) |
| publisher | `publisher` | `publisher` | `dcterms:publisher` (literal) | `dcterms:publisher` |
| language / rights | `language` / `rights` | `language` / `copyright` | `dcterms:language` / `dcterms:rights` | same |
| tags | `tags[]` | `keywords` | `dcterms:subject` | see 5.d |
| pwc_url | `extra` "Papers with Code:" | `pwcurl` | `scilex:papersWithCodeUrl` | `scilex:papersWithCodeUrl` + `owl:sameAs`/`skos:closeMatch` LPWC paper |
| github_repo | `archiveLocation` | `howpublished` | `schema:codeRepository` | `lpp:hasOfficialRepository` / `lpp:hasRepository` → `lpc:repository` |
| citations (count) | tag `CITAT:n` | `citationcount` | `schema:citationCount` | `schema:citationCount` (exact) |
| references / cited_by | — | `references` / `cited_by` | `bibo:cites` / `bibo:citedBy` | same |
| relevance_score | — | `relevancescore` | `scilex:relevanceScore` | `scilex:relevanceScore` (`xsd:decimal`, 0–10) |
| quality_score | tag `QUALI_SCORE:n` | — | — | `scilex:qualityScore` (`xsd:decimal`) |
| collect name | Zotero `collections[]` | (file name) | `scilex:Collection` (not linked to papers) | paper `prov:wasGeneratedBy` collection |

### 5.d Tag crosswalk (Zotero tags = BibTeX `keywords`)

| Tag pattern | Origin | Profile statement *(to confirm)* |
|---|---|---|
| `TASK:<name>` | PwC `tasks` | paper `lpp:hasTask` → `lpc:task` |
| `PTM:<name>` | PwC `methods` (known pre-trained models) | paper `scilex:usesModel` → `lpc:model` |
| `ARCHI:<name>` | PwC `methods` (architectures) | paper `lpp:hasMethod` → `lpc:method` |
| `DATASET:<name>` | PwC `evaluated_benchmarks` | paper `lpp:usesDataset` → `lpc:dataset` |
| `FRAMEWORK:<name>` | PwC `introduced_frameworks` | repository `lpp:hasFramework` |
| `GITHUB_STARS:<n>` | repository stars | repository `scilex:githubStars` (`xsd:integer`) |
| `CITED_BY_DATASET:<name>` | datasets citing the paper | `lpc:dataset` `lpp:introducedBy` / `scilex:citedByDataset` paper |
| `Collect_KW<i>:<term>` | search keyword(s) of the query that retrieved the paper (`collect_keywords`, union over duplicates) | paper `scilex:matchedSearchTerm` → `scilex:SearchTerm` of keyword group *i* (§5ter) |
| `BK:<term>` (pipe-separated in CSV) | bonus keyword matched in title/abstract | paper `scilex:matchedBonusTerm` → `scilex:SearchTerm` (role bonus) |
| `<DIM>:<value>` set by annotators | annotation campaign (Zotero group library) | `oa:Annotation` with `oa:hasBody` = value of dimension `DIM` (§5ter) |
| `CITAT:<k>` | log₁₀ bucket of citations | derived; not stored (recomputable from `schema:citationCount`) |
| `QUALI_SCORE:<n>` | quality score 0–10 | `scilex:qualityScore` |
| `HavePDF` / `HavePWC` / `HaveGithub` | presence flags | derived; not stored (SPARQL `EXISTS`) |
| any other tag | bonus / collect keywords, user tags | `dcterms:subject` (literal) |

---

## 5bis. Collection lifecycle requirements: incremental runs, acquisition paths, snapshots

A SciLEx review is not a single run. The same collection (`collect_name`, one `scilex.yml`) grows
over time:

```
scilex.yml ──► collect run 1 ──► (resume) run 1' ──► incremental run 2 (--since) ──► aggregate/dedup
                                                                                        │
       manual additions (Zotero / BibTeX / DOI list) ──────────────────────────────────►├──► corpus vN
                                                                                        │
       snowballing round k (backward / forward / both, from seeds, depth k) ───────────►┘
                                                    filter ─► enrich (PwC, citations) ─► screen ─► Zotero curation
                     KG snapshot can be exported after ANY of these steps ▲
```

| ID | Requirement |
|---|---|
| LR1 | A **collection** (`scilex:Collection`, the long-lived corpus) is distinct from the **activities** that feed it (`scilex:CollectRun`, `scilex:SnowballRound`, `scilex:ManualAddition`, all ⊑ `prov:Activity`). One collection has many activities. |
| LR2 | A **collect run** records its start/end time, its mode (initial, resumed, incremental with `since` date), the query configuration used (keywords, years, APIs, filters — the `scilex.yml` actually in force) and the APIs queried; a resumed run is linked to the run it continues (`prov:wasInformedBy`). |
| LR3 | Every paper records **how it entered** the corpus (`scilex:acquisitionMethod`: `api-collect` / `snowball-backward` / `snowball-forward` / `manual` / `import`) and **which activity** added it (`prov:wasGeneratedBy` or `scilex:addedBy`), with the date. A paper found by several paths keeps all of them. |
| LR4 | A **snowballing round** records its direction (backward / forward / both), its depth (`snowball_depth`), its seed papers, and the citation link each candidate came from (`bibo:cites` / `bibo:citedBy` to the seed). |
| LR5 | A **manual addition** records who added the paper (`prov:wasAssociatedWith` a `foaf:Person` / `prov:Agent`), when, and through which channel (Zotero item, BibTeX file, DOI list). |
| LR6 | Papers **removed** (filtered out, rejected at screening, deleted in Zotero) are recorded as an exclusion with stage and reason, rather than silently dropped *(to confirm — needed for PRISMA-style reporting)*. |
| LR7 | A KG **snapshot** can be produced after any pipeline stage. Each snapshot is a dataset (`dcat:Dataset` / `prov:Entity`, `void:Dataset`) with a version, generation time, the **stage** it reflects (`collected`, `aggregated`, `filtered`, `enriched`, `snowballed`, `screened`, `curated`), the collection it describes and the activities it includes. |
| LR8 | Snapshots are **cumulative and comparable**: the same paper keeps the same IRI across snapshots and runs (IRI policy §6.b), so two snapshots can be diffed (papers added / removed / enriched). |
| LR9 | Snapshot validation is **stage-aware**: fields that only exist after a stage (e.g. PwC links, relevance score, screening decision) are optional in earlier snapshots; SHACL shapes are layered (base shapes + per-stage shapes) *(to confirm)*. |
| LR10 | Per-paper values that change over time (citation counts, GitHub stars, scores) are attached to the snapshot/date they were observed at *(to confirm: simple per-snapshot graphs vs. reified observations)*. |

Illustrative:

```turtle
ex:coll-llm-kg a scilex:Collection ; dcterms:title "llm-kg" .

ex:run-1 a scilex:CollectRun ; scilex:ofCollection ex:coll-llm-kg ;
    scilex:runMode scilex:Initial ; prov:startedAtTime "2026-10-03T09:00:00"^^xsd:dateTime ;
    scilex:queriedAPI scilex:OpenAlex, scilex:SemanticScholar .
ex:run-2 a scilex:CollectRun ; scilex:ofCollection ex:coll-llm-kg ;
    scilex:runMode scilex:Incremental ; scilex:since "2026-10-03"^^xsd:date .
ex:snow-1 a scilex:SnowballRound ; scilex:ofCollection ex:coll-llm-kg ;
    scilex:direction scilex:Backward ; scilex:depth 1 ; prov:used <https://doi.org/10.1/seed> .

<https://doi.org/10.1/p42> a lpc:paper ;
    scilex:acquisition [ scilex:acquisitionMethod scilex:SnowballBackward ;
                         scilex:addedBy ex:snow-1 ; scilex:fromSeed <https://doi.org/10.1/seed> ] .

ex:kg-llm-kg-v3 a dcat:Dataset ; scilex:describesCollection ex:coll-llm-kg ;
    scilex:pipelineStage scilex:Enriched ; prov:generatedAtTime "2026-10-20T14:00:00"^^xsd:dateTime ;
    prov:wasDerivedFrom ex:kg-llm-kg-v2 .
```

---

## 5ter. Keywords and annotation requirements

### Keywords: several origins, not one bag of `dcterms:subject`

Today every keyword ends up as a `dcterms:subject` literal (BibTeX `keywords`), whatever its origin.
A SciLEx survey actually holds distinct kinds:

| Kind | Where it comes from in SciLEx | Attached to |
|---|---|---|
| **Search keywords** | `search.keywords` in `scilex.yml`: 1 group (OR) or 2 groups (group 1 AND group 2) | the query / collect run; and the papers they retrieved (`Collect_KW<i>:` tags) |
| **Bonus keywords** | `search.bonus_keywords`; matched on title/abstract, raise the relevance score (`BK:` tags) | the collection config; matched papers |
| **Metadata keywords** | returned by APIs: author keywords, subjects, Semantic Scholar `fieldsOfStudy` / `s2FieldsOfStudy`, OpenAlex concepts/topics *(to confirm per API)* | the paper (via its source record) |
| **Enrichment keywords** | Papers with Code (`TASK:`, `PTM:`, …) | the paper → LPWC entities (§5.d) |
| **Suggested keywords** | `scilex/keyword_suggestions/` (frequent corpus terms absent from the config, per cluster) | the collection / a snapshot |
| **Annotation labels** | set by researchers (below) | the paper, via an annotation |

| ID | Requirement |
|---|---|
| KR1 | Every keyword records its **origin** (search, bonus, metadata + which API, enrichment, suggestion, annotation) — no undifferentiated `dcterms:subject` except for legacy data. |
| KR2 | **Search keywords** are modelled as part of the query: keyword groups, their boolean logic (OR inside a group, AND between groups), the year range and APIs — attached to the collect run that used them, since the query can change between runs. |
| KR3 | Each paper records **which search terms retrieved it** (and through which API/run), and which bonus terms it matched. |
| KR4 | Metadata keywords keep the **source API** and, when given, the vocabulary they come from (e.g. S2 fields of study, OpenAlex concept IRIs → reused as IRIs). |
| KR5 | Keywords can be **normalised/aligned** (`skos:Concept` with `skos:altLabel`, `skos:closeMatch` to Wikidata / OpenAlex / LPWC tasks) without losing the original string. |

### Annotation campaigns

Papers may also be described by **annotation campaigns** in which several researchers label the
same papers (screening decision, relevance, task, method family, dimension values…), typically
through Zotero tags of the form `DIMENSION:value` in a shared group library; agreement between
annotators is then measured (legacy `annotation_agreement` module in SciLEx).

| ID | Requirement |
|---|---|
| AR1 | An **annotation campaign** has a title, a period, a coordinator, participants (`prov:Agent` / `foaf:Person`), the collection or snapshot it covers, and an **annotation scheme**. |
| AR2 | The **annotation scheme** declares its dimensions and allowed values (SKOS concept scheme per dimension, e.g. `INCLUSION: include / exclude / maybe`, `TASK: …`), with guidelines and version. |
| AR3 | Each label is an **annotation** (W3C Web Annotation `oa:Annotation`): target = the paper, body = a value of a dimension, `dcterms:creator` = the annotator, `dcterms:created` = date, `oa:motivatedBy` (e.g. `oa:classifying`, `oa:assessing`), campaign it belongs to. |
| AR4 | **Several annotators** can label the same paper on the same dimension; disagreements are kept, not overwritten. |
| AR5 | An optional **adjudicated / consensus** value is distinguished from individual labels and linked to the annotations it resolves (`prov:wasDerivedFrom`). |
| AR6 | **Agreement measures** (e.g. Cohen's / Fleiss' κ, Krippendorff's α, % agreement) are recorded per campaign and dimension, with the annotator set and the papers involved. |
| AR7 | Annotation labels round-trip with **Zotero tags** (`DIM:value`, author of the tag = annotator when available) and BibTeX `keywords`, per §5. |
| AR8 | Annotations are **domain-agnostic**: a domain extension (e.g. chdo-lpwc) supplies its own schemes, not new annotation classes. |
| AR9 | Annotators can be **people or software**. Automatic annotators (`prov:SoftwareAgent`) include the LLM relevance screening (OpenRouter: model, prompt/version, temperature), Papers with Code enrichment (title-match score), rule-based filters, keyword extraction / suggestion, and future classifiers. Each automatic annotation records the agent, its version/configuration and, when available, a **confidence** score. |
| AR10 | Manual and automatic annotations use the **same model** (`oa:Annotation`), so they can be compared (e.g. agreement between LLM screening and human screening, AR6). |
| AR11 | **Enrichment statements are annotations too** when they are uncertain: a PwC task/method/dataset link or a metadata keyword can be represented as an automatic annotation (with match score) so that it can be validated *(to confirm: reified for all, or only on demand)*. |
| AR12 | **Paper-level validation**: a paper (its inclusion and/or its metadata) can be **manually validated** by a researcher; the validation records who, when, status (`validated` / `rejected` / `needs-review`), scope (inclusion, metadata, enrichment) and an optional comment. |
| AR13 | **Annotations of annotations**: any annotation (manual or automatic) can itself be the target of another annotation that **validates, rejects, corrects or comments** it (`oa:hasTarget` an `oa:Annotation`, `oa:motivatedBy oa:assessing` / `oa:editing` / `oa:moderating` / `oa:commenting`); a correction points to the replacement value. Chains are allowed (a review of a review). |
| AR14 | The **current accepted value** of a dimension for a paper can be derived from the annotation graph (latest validated / adjudicated annotation wins); rejected annotations are kept for traceability. |

Illustrative:

```turtle
ex:query-run-2 a scilex:Query ;
    scilex:keywordGroup [ scilex:groupIndex 1 ; scilex:term "RAG", "Retrieval Augmented Generation" ] ,
                        [ scilex:groupIndex 2 ; scilex:term "Knowledge Graph" ] ;
    scilex:yearRange "2023-2025" ; scilex:queriedAPI scilex:OpenAlex .
ex:run-2 scilex:usedQuery ex:query-run-2 .

<https://doi.org/10.1/p42> scilex:matchedSearchTerm ex:term-rag ;
    scilex:metadataKeyword [ rdfs:label "Question answering" ; scilex:keywordSource scilex:SemanticScholar ] .

ex:campaign-1 a scilex:AnnotationCampaign ; scilex:covers ex:kg-llm-kg-v3 ;
    scilex:usesScheme ex:scheme-inclusion ; prov:wasAssociatedWith ex:alice, ex:bob .

ex:ann-17 a oa:Annotation ; scilex:inCampaign ex:campaign-1 ;
    oa:hasTarget <https://doi.org/10.1/p42> ; oa:hasBody ex:inclusion-include ;
    oa:motivatedBy oa:classifying ; dcterms:creator ex:alice ; dcterms:created "2026-10-21"^^xsd:date .

# automatic annotation by the LLM screener
ex:llm-screener-v2 a prov:SoftwareAgent ; rdfs:label "SciLEx LLM screening" ;
    scilex:model "openrouter/<model-id>" ; scilex:promptVersion "screening-v2" .
ex:ann-18 a oa:Annotation ; scilex:inCampaign ex:campaign-1 ;
    oa:hasTarget <https://doi.org/10.1/p42> ; oa:hasBody ex:inclusion-exclude ;
    oa:motivatedBy oa:classifying ; dcterms:creator ex:llm-screener-v2 ; scilex:confidence 0.62 .

# a researcher rejects the automatic label (annotation on an annotation)
ex:ann-19 a oa:Annotation ; oa:hasTarget ex:ann-18 ;
    oa:motivatedBy oa:assessing ; scilex:validationStatus scilex:Rejected ;
    scilex:correctedValue ex:inclusion-include ; dcterms:creator ex:bob .

# paper-level manual validation
ex:val-3 a scilex:Validation ; oa:hasTarget <https://doi.org/10.1/p42> ;
    scilex:validationScope scilex:Metadata ; scilex:validationStatus scilex:Validated ;
    dcterms:creator ex:alice ; dcterms:created "2026-10-22"^^xsd:date .

ex:agreement-1 a scilex:AgreementMeasure ; scilex:inCampaign ex:campaign-1 ;
    scilex:dimension ex:scheme-inclusion ; scilex:measure "Fleiss kappa" ; scilex:value 0.71 .
```

---

## 5quater. Venue requirements (journals, conferences, proceedings, preprint servers)

LPWC only knows `lpc:conference` (finding B7). A literature review needs the venue of **every**
paper, of any type, because venue drives filtering (item-type whitelist), ranking (venue type in
the relevance score, CORE/SJR ranks) and reporting (papers per venue).

What SciLEx has today:

| Source | Venue information |
|---|---|
| Unified record | `journalAbbreviation`, `serie`, `volume`, `issue`, `pages`, `publisher`, `itemType`; venue name from APIs (S2 `venue` / `publicationVenue` / `journal`, OpenAlex `primary_location.source`, DBLP venue, …) |
| Zotero | `publicationTitle` / `conferenceName` / `proceedingsTitle`, `journalAbbreviation`, `series`, `volume`, `issue`, `pages`, `publisher`, `ISSN`, `ISBN` |
| BibTeX | `journal` / `booktitle`, `series`, `volume`, `number`, `pages`, `publisher`, `issn`, `isbn` |
| RDF today | journal → `{base}journal/{slug}` `bibo:Journal`; booktitle → `{base}proceedings/{slug}` `bibo:Proceedings` via `dcterms:isPartOf`; series as a literal `dcterms:isPartOf`; no identifiers on venues |
| Ranking | Optional CORE (conferences) / SJR (journals) ranks (`scilex/data/venue_rankings/`) |

| ID | Requirement |
|---|---|
| VR1 | Every paper has **at most one publication venue** of a typed kind: **journal** (`bibo:Journal` / `fabio:Journal`), **conference proceedings** (`bibo:Proceedings`), **book** (for chapters), **preprint server / repository** (arXiv, bioRxiv, HAL, SSRN — `fabio:Repository`/`schema:Collection` *(to confirm)*), **workshop**, **report series**, or **unknown**. |
| VR2 | Journals carry name, abbreviation, ISSN / eISSN, publisher and external IDs (OpenAlex source, Wikidata, DBLP journal key, ISSN-L) when available. |
| VR3 | The **issue chain** is explicit when known: journal → volume → issue → article (`fabio:JournalVolume`, `fabio:JournalIssue`, `frbr:partOf` / `dcterms:isPartOf`), or at least `bibo:volume` / `bibo:issue` / pages on the article. |
| VR4 | Conferences are split into **series** (ACL), **edition / event** (ACL 2023: year, place, dates — `bibo:Conference` / `schema:Event`), and **proceedings** (`bibo:Proceedings`, ISBN, publisher, `bibo:presentedAt` the event); workshops are events linked to their parent conference. |
| VR5 | `lpc:conference` is aligned to the **series** level (`skos:closeMatch` / `owl:sameAs` per instance, matched via DBLP URL or acronym); `lpp:hasConference` is still emitted when the LPWC conference is known, for compatibility. |
| VR6 | **Venue identity is stable and deduplicated** across APIs and runs: the same journal named differently by S2, OpenAlex and DBLP resolves to one IRI (ISSN or OpenAlex/DBLP ID first, normalised-name slug last). |
| VR7 | **Venue rankings** (CORE rank, SJR quartile/score) are attached to the venue (series for CORE, journal for SJR) **with the ranking edition/year**, not to the paper. |
| VR8 | Venue data round-trips with Zotero (`publicationTitle`, `conferenceName`, `proceedingsTitle`, `ISSN`, `ISBN`, `series`) and BibTeX (`journal`, `booktitle`, `series`, `issn`, `isbn`) per §5. |
| VR9 | The series-literal clash is fixed: `series` → `bibo:series` (or a series entity), never a literal `dcterms:isPartOf`. |

Illustrative:

```turtle
# journal article
<https://doi.org/10.1/j1> a lpc:paper, bibo:AcademicArticle, fabio:JournalArticle ;
    dcterms:isPartOf ex:tkde-vol-35-issue-4 ; bibo:pageStart 101 ; bibo:pageEnd 118 .
ex:tkde-vol-35-issue-4 a fabio:JournalIssue ; bibo:issue "4" ; dcterms:isPartOf ex:tkde-vol-35 .
ex:tkde-vol-35 a fabio:JournalVolume ; bibo:volume "35" ; dcterms:isPartOf ex:tkde .
ex:tkde a bibo:Journal ; dcterms:title "IEEE Transactions on Knowledge and Data Engineering" ;
    bibo:shortTitle "IEEE TKDE" ; bibo:issn "1041-4347" ; dcterms:publisher ex:ieee ;
    scilex:venueRank [ scilex:rankingSystem scilex:SJR ; scilex:rankValue "Q1" ; scilex:rankingYear 2024 ] .

# conference paper
<https://doi.org/10.1/c1> a lpc:paper, bibo:AcademicArticle, fabio:ConferencePaper ;
    dcterms:isPartOf ex:acl-2023-proceedings ; lpp:hasConference <https://linkedpaperswithcode.com/conference/acl> .
ex:acl-2023-proceedings a bibo:Proceedings ; bibo:isbn "978-1-959429-72-2" ; bibo:presentedAt ex:acl-2023 .
ex:acl-2023 a bibo:Conference ; scilex:editionOf ex:acl-series ; dcterms:date "2023"^^xsd:gYear ; schema:location "Toronto" .
ex:acl-series a scilex:ConferenceSeries ; bibo:shortTitle "ACL" ;
    skos:closeMatch <https://linkedpaperswithcode.com/conference/acl> ;
    scilex:venueRank [ scilex:rankingSystem scilex:CORE ; scilex:rankValue "A*" ; scilex:rankingYear 2023 ] .
```

---

## 5quinquies. Paper contribution categories (dataset, benchmark, review, model…)

Besides its **bibliographic type** (journal article, conference paper, preprint… — §5.b, one per
paper), a paper has one or more **contribution categories**: what kind of research object it
contributes. These are orthogonal: a *review* can be a journal article or a preprint; a single
paper can introduce both a *dataset* and a *model*.

Candidate categories *(to confirm, SKOS scheme `scilex:ContributionCategory`)*:

| Category | Meaning | Typical LPWC link |
|---|---|---|
| `dataset` | introduces a dataset / corpus / resource | `lpc:dataset lpp:introducedBy` the paper |
| `benchmark` | introduces an evaluation benchmark, shared task, leaderboard or protocol | `lpc:dataset` used as benchmark, `lpc:evaluation` |
| `model` / `method` | proposes a model, architecture, algorithm or method | `lpc:method` / `lpc:model` `lpp:introducedBy` the paper |
| `methodology` / `framework` | proposes a methodology, process or conceptual framework (UCC `KE_CONTRIBUTION:Methodology`, `Framework`) | — |
| `metric-set` | proposes metrics or a quality model (UCC `KE_CONTRIBUTION:MetricSet`) | — |
| `review` | survey / systematic review / meta-analysis (sub-categories) | — |
| `empirical-study` | evaluation or comparison of existing methods, reproducibility study | `lpp:hasEvaluation` |
| `tool` / `software` | presents a software tool, library or framework | `lpc:repository`, `lpp:hasFramework` |
| `ontology` / `knowledge-resource` | presents an ontology, KG, lexicon | — |
| `position` / `other` | position paper, vision, editorial, other | — |

What SciLEx has today: Semantic Scholar `publicationTypes` (`Review`, `Dataset`, `MetaAnalysis`,
`Study`, `Editorial`, `CaseReport`, `ClinicalTrial`…), OpenAlex `type` (`review`, `dataset`),
PubMed publication type (`Review`), PwC `introduced_frameworks` and the methods/datasets a paper
introduces — but **aggregation collapses them into one `itemType`** (`review` → `journalArticle`),
so the information is lost before export.

| ID | Requirement |
|---|---|
| CR1 | A paper can have **zero, one or several** contribution categories, independent of its bibliographic type (no `rdf:type` mixing: `scilex:contributionCategory` → `skos:Concept`). |
| CR2 | The categories form a **SKOS hierarchy** (e.g. `review` > `systematic-review`, `meta-analysis`, `survey`; `benchmark` ⊑ `dataset`?) that domain extensions can refine. |
| CR3 | Categories are aligned with external vocabularies: FaBiO (`fabio:ReviewArticle`, …), Semantic Scholar `publicationTypes`, OpenAlex work types, PubMed publication types, ORKG / DataCite resource types *(to confirm)* via `skos:closeMatch`. |
| CR4 | Each category assignment records its **origin**, like any annotation (§5ter): source API metadata (e.g. S2 `Review`), **derived** from LPWC (paper introduces a dataset / method), **automatic** classifier or LLM (with confidence), or **manual** annotation — and can be validated (AR12–AR13). |
| CR5 | When a paper introduces a dataset, benchmark, model or tool, the category is **linked to the introduced entity** (`lpp:introducedBy` inverse, or `scilex:introduces` → `lpc:dataset` / `lpc:model` / `lpc:method` / `lpc:repository`), so "dataset papers" and "the datasets they introduce" are both queryable. |
| CR6 | SciLEx aggregation keeps the raw API type information (S2 `publicationTypes`, OpenAlex `type`, PubMed type) instead of only the collapsed `itemType`, so categories can be exported. *(requirement on SciLEx)* |
| CR7 | Categories round-trip with Zotero / BibTeX as prefixed tags / keywords (e.g. `CONTRIB:review`, `CONTRIB:dataset`) *(to confirm prefix)*, per §5.d. |

Illustrative:

```turtle
<https://doi.org/10.1/d7> a lpc:paper, fabio:ConferencePaper ;
    scilex:contributionCategory scilex:cat-dataset, scilex:cat-model ;
    scilex:introduces <https://linkedpaperswithcode.com/dataset/xyz>, ex:model-abc .

# origin of one assignment (annotation, §5ter)
ex:ann-30 a oa:Annotation ; oa:hasTarget <https://doi.org/10.1/d7> ;
    oa:hasBody scilex:cat-dataset ; oa:motivatedBy oa:classifying ;
    dcterms:creator scilex:agent-lpwc-derivation .

<https://doi.org/10.1/r3> a lpc:paper, fabio:JournalArticle ;
    scilex:contributionCategory scilex:cat-systematic-review .
scilex:cat-systematic-review skos:broader scilex:cat-review ; skos:closeMatch fabio:ReviewArticle .
```

---

## 5sexies. SciLEx configuration as part of the KG

The `scilex.yml` of a review determines *which* papers are in the collection (search, filters,
ranking cut-off, LLM threshold) and *what* was added to them (enrichment). To make a KG
interpretable and reproducible, the configuration must be described in the KG itself, and linked to
the activities that used it.

`scilex.yml` sections (from `scilex.yml.example`):

| Section | Main keys | Pipeline stage it governs |
|---|---|---|
| (root) | `name`, `output_dir` | collection identity |
| `search` | `keywords` (1–2 groups), `bonus_keywords`, `years`, `apis`, `max_articles_per_query`, `semantic_scholar_mode`, `since` | collect |
| `collect` | `enabled`, `vpn` | collect |
| `filters` | `item_types`, `always_keep`, `require`, `min_authors`, `abstract_words`, `abstract_quality`, `check_year_range`, `citations` | aggregate / filter |
| `citations` | `fetch`, `fallbacks`, `discrepancy_threshold` | citation enrichment |
| `ranking` | `enabled`, `max_papers`, `weights` (keywords / quality / itemtype / citations), `itemtype_weights`, `venue_ranking` | ranking |
| `llm_screening` | `enabled`, `topic`, `model`, `threshold`, `max_papers`, `workers`, prices | LLM screening |
| `report` | `quality_report`, `track_duplicates`, `prisma` | reporting |
| `enrichment` | `paperswithcode` (+ `fuzzy_match_threshold`, cache…), `recover_dois`, `doi_recovery_min_similarity`, `unpaywall`, `author_hindex` | enrichment |

| ID | Requirement |
|---|---|
| CFG1 | A **configuration** (`scilex:Configuration`, ⊑ `prov:Plan`) is a first-class entity, versioned, with a content hash, linked to the collection and to **every activity that used it** (`prov:qualifiedAssociation` / `prov:hadPlan`). Since the config can change between runs (LR2), each run points to the exact version in force. |
| CFG2 | The KG stores the **effective** configuration (after defaults and migration, as `scilex config show` reports it), and for each value whether it was **set by the user or a default** — so a reader knows which choices were deliberate. |
| CFG3 | The configuration is decomposed into **sections mirroring `scilex.yml`** (search, collect, filters, citations, ranking, LLM screening, report, enrichment), each linked to the pipeline stage / activity it governs. |
| CFG4 | **Semantically important parameters are typed properties**: search query (keyword groups and logic, years, APIs, `since` — reuses `scilex:Query`, §5ter), item-type whitelist (→ item-type concepts, §5.b), required fields, min authors, abstract length bounds, ranking weights and cut-off, venue ranking switch, LLM model / topic / threshold (the LLM agent of AR9 is described from it), PwC fuzzy-match threshold. |
| CFG5 | **All other keys** are captured generically (`scilex:Parameter`: key path, value, datatype, default-or-set), so new SciLEx options need no ontology change. |
| CFG6 | The **SciLEx software version** (and config schema version) used by each activity is recorded (`prov:SoftwareAgent` + version), as config semantics can change between releases (e.g. `enrichment.huggingface` → `paperswithcode`, ADR 0006). |
| CFG7 | **Secrets are never exported**: nothing from `keys.yml` (API keys, Zotero key, e-mails) and no `vpn` credentials; the KG only records *which* optional services were used (e.g. Unpaywall on/off). |
| CFG8 | The original `scilex.yml` text can be attached (`schema:text` or a linked file + hash) so the configuration can be **re-run exactly**; conversely, a `scilex.yml` can be regenerated from the KG *(to confirm)*. |
| CFG9 | The `llm_screening.topic` (and the search keywords) are the closest thing to the review's **research question**; they are linked to the review's research questions / annotation grid when those exist (§6.d, specific level). |

Illustrative:

```turtle
ex:cfg-llm-kg-v2 a scilex:Configuration ; scilex:ofCollection ex:coll-llm-kg ;
    scilex:configVersion 2 ; scilex:contentHash "sha256:…" ; scilex:scilexVersion "1.4.0" ;
    scilex:hasSection ex:cfg2-search, ex:cfg2-filters, ex:cfg2-ranking, ex:cfg2-llm .

ex:cfg2-search a scilex:SearchConfig ; scilex:usedQuery ex:query-run-2 .
ex:cfg2-filters a scilex:FilterConfig ;
    scilex:allowedItemType scilex:journalArticle, scilex:conferencePaper ;
    scilex:requiredField "abstract", "year" ; scilex:minAuthors 2 ;
    scilex:abstractMinWords 50 ; scilex:abstractMaxWords 1000 .
ex:cfg2-ranking a scilex:RankingConfig ; scilex:maxPapers 1000 ;
    scilex:weight [ scilex:criterion scilex:Keywords ; scilex:value 0.45 ] ,
                  [ scilex:criterion scilex:Quality ; scilex:value 0.25 ] .
ex:cfg2-llm a scilex:LLMScreeningConfig ; scilex:enabled false ;
    scilex:model "deepseek/deepseek-v4-flash" ; scilex:topic "" ;
    scilex:parameter [ scilex:keyPath "llm_screening.workers" ; scilex:value 16 ; scilex:isDefault true ] .

ex:run-2 prov:qualifiedAssociation [ a prov:Association ;
    prov:agent scilex:SciLEx-1.4.0 ; prov:hadPlan ex:cfg-llm-kg-v2 ] .
```

---

## 5septies. Complete survey record: the KG dump of a SciLEx review (iter5)

Up to iter4, the KG of a review is built from **one input: the Zotero BibLaTeX export** of its
library (`scilex.kg.build`, SciLEx working tree of 2026-11-12, on commit `40b48cc9`). Everything SciLEx records outside Zotero is
therefore lost: configuration, criteria, screening, team, journal, metrics. Part of what Zotero
does hold is also dropped or flattened on purpose:
- discarded papers (`DELETED_BY:`) and agreement copies are **left out**;
- workflow tags (`SCREEN:`, `ANNOT:`, `KEEP:`…) become, at best, generic coding concepts and lose
  their meaning (who, which criterion);
- metric tags are orders of magnitude, not values.

SciLEx's own documentation says it plainly: *"Everything SciLEx knows about [a review] is a plain
file"* (SciLEx `docs/reference/review-files.md`). iter5 makes the KG **the complete record of
those files**. A survey can then be archived, published with its paper, audited and restored from
its KG alone.

### 5septies.a Inventory: what a SciLEx review records

Sources: SciLEx `docs/reference/review-files.md`, `docs/reference/tags.md`, `docs/modules/*.md`,
`scilex/gui/services/journal.py`, `paper_log.py`, `screening.py`, `agreement.py`,
`scilex/tagging/grid.py`. "Today" means iter4 + the SciLEx working tree of 2026-11-12 (on commit `40b48cc9`).

| Survey artefact | Where | Content | In the KG today | Req. |
|---|---|---|---|---|
| Bibliographic corpus | Zotero library → BibLaTeX | items, creators, venues, identifiers, tags, Extra (citation dict, `Archive ID:`, `PDF URL:`…) | **yes** (iter1–iter4) | §5 |
| Effective configuration | `scilex.yml`, `output/<n>/config_used.yml` | search (keyword groups, years, APIs, `since`), filters, citations, ranking, LLM screening, enrichment, `subcorpora.required`, VPN | SHA-256 hash only (`{{CONFIG_HASH}}`, iter4) | SR3 |
| Configuration versions | `configure` events of `workflow.jsonl` | each save with its fingerprint | no | SR3, SR10 |
| Eligibility criteria | `criteria.yml` | C1–C9 + custom rules: id, EC / IC / exception texts, kind, parameters (metric conditions: op, value, `match`, `missing`), on / off, spared paper types | no | SR4 |
| Exclusions and exceptions | tags `DELETED_BY:filter:<C> <cause>`, `DELETED_BY:<id>`, `KEEP:<C>` | per-paper verdict, cause, who (a rule or a person) | discarded papers **left out** | SR5 |
| Screening | `output/<n>/screening.csv`, tags `SCREEN:*` | `paper_key`, `decision` (Include / Exclude / Maybe), `note`, `updated_at` | no | SR6 |
| Paper types | tags `PAPER_TYPE:<type>` | Benchmark / Review or State of the art / Dataset / Model or Method; set by a person or guessed by Enrich | generic coding concept | SR16 |
| Sub-corpora and roles | Zotero collections, `zotero_collections` column, `collection_roles.yml`, `extension_target.yml` | required sub-corpora, collection roles (automatic / screened), one collection per extension | sub-corpora as `dcat:Dataset` + `void:subset` (iter4); roles and requirement **no** | SR7 |
| Annotation grid | `annotation_grid.csv` | dimension, question, paper types it applies to (datasets / surveys / models) | dimension names (generated collection profile) | SR8, UCR18 |
| Team | `members.yml` | annotators: name, ORCID iD, Zotero user | no | SR8, SR17 |
| Annotation workflow | tags `ANNOT:<id>`, `ANNOT_VALID_BY:<id>` | assignment, validation against the grid | no | SR8 |
| Agreement study | Zotero collections `agreement/<annotator>`, tags `AGREEMENT_COPY:<key>` | blind codes per annotator | copies **left out** | SR9 |
| Agreement measures | ④ Annotate → Compute agreement | Krippendorff's α (MASI) per dimension | **not persisted by SciLEx** | SR9 |
| Merge / adjudication | ④ Annotate → Merge | codes merged (all / majority), codes left to adjudicate | no trace | SR9 |
| Annotation history | `annotation_history.jsonl` | snapshots of the annotation state (papers, codes, per dimension) | no | SR11 |
| Workflow journal | `workflow.jsonl` | one event per action: `at`, `activity`, `agent` (ORCID), `used` (Zotero library + version, file, config fingerprint, profile version), `generated` (counts, columns written), `params`, `status`, `message`, `inferred` | no | SR10 |
| Zotero source | `zotero_source.yml`, `zotero_sync_state.json` | library / group / collection, library version of each sync | no | SR10 |
| How papers entered | `paper_log.json`, columns `extension_origin`, `snowball_depth`, `archive`, `archiveID`, `collect_keywords`, `bonus_keyword_tags` | first-seen date and origin (Collect, Extend collect, Zotero / KG / BibTeX import, Snowball), source APIs and IDs, matching search terms | `Collect_KW` / `BK` tags only | SR12 |
| Snowballing settings | `snowball.yml` | direction, limits, seeds (collections, paper types, eligible only) | no | SR12 |
| Scores | columns `quality_score`, `relevance_score`, `citation_threshold`; legacy tags `QUALI_SCORE`, `REL_SCORE` | | legacy tags only | SR13 |
| Citation network | `zotero_citations.json` (frozen), `citations_cache.json`, `citers_cache.json`, Extra citation dict | references and citing papers | `cito:cites` from the Extra dict | SR13 |
| Citation metrics | columns `metric_*` (`metric_computed_at`), metric tags | citations, references, per year, in-corpus, PageRank, quality, venue rank | no (tags dropped) | SR13 |
| Enrichment values | columns `pwc_*`, `crossref_type` / `_cited_by` / `_funders`, `lpwc_*`, `orkg_*`, `code_license`, `code_repository`, `zenodo_*`, `shortTitle` | per-paper external links and values | `shortTitle`; LPWC via tags; the rest no | SR14 |
| Enrichment runs | `job:analysis-*` events of the journal | source, who, when, columns written, papers updated | no | SR14 |
| Keyword suggestions | `graph_analysis/keyword_suggestions.yml` | suggested search terms | no | SR14, KR |
| PRISMA counts | `filtering_summary.json`, `aggregation_stats.csv`, Overview | identification, duplicates, each filter and criterion, discards, screening | no | SR15 |
| Review owner | `~/.config/scilex/user.yml` | ORCID iD | `dcterms:creator` (iter4) | — |
| Origin KG | `kg_source.yml`, `kg/` | the KG a review was created from | no | SR19 |
| Secrets | `keys.yml`, `review_keys.yml`, VPN | API keys, tokens, e-mails | **never** (must stay so) | SR18 |

### 5septies.b Requirements

| ID | Requirement |
|---|---|
| SR1 | **Survey bundle.** The mapping input is a *survey bundle*: the Zotero BibLaTeX export plus one `survey.json`, which holds every other part of the record (§5septies.a). The profile publishes its JSON Schema (`mappings/survey-bundle.schema.json`, versioned, `schemaVersion`). SciLEx writes the bundle. The profile maps all of it (RML JSONPath + SPARQL UPDATE), so SciLEx adds **no triple after the mapping**. This extends the iter4 rule that SciLEx consumes the profile unchanged. |
| SR2 | **Completeness manifest.** The dump states which bundle parts it holds and, for each, its source file, content hash and row count. It also lists the parts that are absent (step never run), empty, or withheld by the disclosure level (SR17). A reader can tell "no screening was done" from "screening not exported". |
| SR3 | **Configuration in the KG.** The effective configuration (CFG1–CFG8) is mapped from the bundle. Every saved version is kept, from the `configure` events of the journal (fingerprint + date), and each activity points to the version in force. |
| SR4 | **Eligibility criteria are entities** (UCR17). Each criterion has its id (`C1`…), label, EC / IC / exception texts, rule kind, parameters (metric conditions with operator, value, `match`, `missing`), on / off state, spared paper types, and the version of `criteria.yml` it belongs to. *Table for the paper* can be regenerated from the KG. |
| SR5 | **Exclusion decisions** (LR6). Every `DELETED_BY:` tag becomes an exclusion of the paper by a criterion (with its cause) or by a person (ORCID), with the date when known. Every `KEEP:<C>` becomes an exception to criterion C. Discarded papers stay **in** the dump as excluded members (D31), so PRISMA counts and audits work. |
| SR6 | **Screening decisions.** One decision per paper (include / exclude / maybe, from a SKOS scheme), with date, decider when known (D37) and note. The note is withheld at the public level (SR17). Orphan decisions (paper no longer in the corpus) are left out. |
| SR7 | **Sub-corpora and roles** (UCR15). The KG records which sub-corpora are required (`subcorpora.required`), the role of each collection (automatic, screened, extension *n*, agreement copy), and the papers in none of the required ones. A paper kept in two sub-corpora is one paper in two roles (UCR16), not two papers. |
| SR8 | **Team and annotation workflow.** Members (`members.yml`: name, ORCID iD, Zotero user) are agents. Assignments (`ANNOT:`) and validations against the grid (`ANNOT_VALID_BY:`) link a paper to an agent. The grid records, per dimension, its question and the paper types it applies to (UCR18). |
| SR9 | **Agreement study** (AR4–AR6, UCR19). The study is an activity with its sample (papers assigned to ≥ 2 annotators). Each annotator's blind codes become annotations **on the original paper** (never on the copy), attributed to that annotator. The measures are recorded per dimension (α, distance function, number of papers and annotators). So are the merge rule (all / majority) and the codes left to adjudicate (AR5). |
| SR10 | **Workflow journal as PROV-O.** Each `workflow.jsonl` event becomes a `prov:Activity`. Its type comes from a SKOS scheme of SciLEx activities (`created`, `configure`, `criteria`, `job:*`, `consolidate`, `classify`, `extend-*`, `import-*`, `zotero-pull` / `-push` / `-sync-link`, `export-*`…). It records time, agent, `used` (Zotero library + version, configuration version, file, profile version), `generated` (counts), status, and `inferred` for reconstructed events. Local-only events (`rename`, `adopt-output`) are left out (D32). |
| SR11 | **Versions and annotation history.** Each dump is a version of the review (`dcat:Dataset` in a `dcat:DatasetSeries`, `prov:wasRevisionOf` the previous one, LR7). Each `annotation_history.jsonl` snapshot becomes an annotation state: papers, annotated papers, pending papers and codes, overall and per dimension (SciLEx `docs/kg/provenance-proposal.md`). |
| SR12 | **Acquisition** (LR1–LR5, UCR8). Each paper records its first-seen date and origin (`paper_log.json`, `extension_origin`), its snowballing depth, the source APIs and their IDs (`archive`, `archiveID` → source records), and the search / bonus terms that matched it. Each snowballing round records its settings and seeds (`snowball.yml`). |
| SR13 | **Scores and metrics as dated observations** (LR10, D8). The relevance and quality scores and the `metric_*` values are attached to the activity that computed them and to its date (`metric_computed_at`). Metrics also point to the citation snapshot they were computed from (`zotero_citations.json` and its read date). Metric **tags** (orders of magnitude) are not stored, since they can be recomputed. |
| SR14 | **Enrichment provenance** (IR2, AR9, AR11). Each enrichment run records its source, agent, date, columns written and papers updated. Each value it brought stays traceable to that run. This covers Crossref (type, cited-by count, funders, licence), LPWC and ORKG links (`owl:sameAs` / `rdfs:seeAlso`, flagged inferred, D-i4-3), code repository and licence (SPDX), Zenodo deposits (DOI, licence, type, size, downloads), Papers with Code, and keyword suggestions (KR, GCQ35). |
| SR15 | **PRISMA counts from the KG** (UCR15, GCQ57). Counts that the corpus can no longer give (raw records per API, duplicates removed, each aggregation filter) are recorded as outputs of the aggregation activity (`filtering_summary.json`, `aggregation_stats.csv`). Everything else (criteria, discards, screening, included) is computed in SPARQL and must equal SciLEx's Overview for the same review. |
| SR16 | **Paper types are contribution categories** (CR1, CR4). Each `PAPER_TYPE:` becomes a contribution category with its origin: set by a person, guessed by Enrich, or the default guess. |
| SR17 | **Disclosure levels.** A dump is produced at one level. **Public**: bibliography, protocol (configuration, criteria, grid), decisions without notes, counts, metrics, and agents identified by ORCID iD only when the member agreed. **Team**: adds notes, names, per-annotator codes, and the agreement study. **Full**: adds every journal parameter. The level is stated in the manifest (SR2), and a SHACL shape per level checks that nothing above it leaks. Members without consent get a pseudonymous IRI at the public level (D36). |
| SR18 | **No secret, ever** (CFG7). No key, token, password or e-mail address from `keys.yml`, `review_keys.yml`, the VPN settings or URLs reaches the bundle or the KG. A test SPARQL query looks for key-like literals and must return nothing. |
| SR19 | **Restore** (UC12). Restoring a dump rebuilds the review: corpus, `scilex.yml` (effective values), `criteria.yml`, `screening.csv`, `annotation_grid.csv`, `members.yml`, `collection_roles.yml`, `paper_log.json` and the journal, up to the documented losses of the disclosure level. A review created from a dump records `prov:wasDerivedFrom` that dump (`kg_source.yml`). Round-trip test: review → dump → review → dump gives the same graph. |
| SR20 | **Stable IRIs across dumps** (LR8). Papers, criteria, members, dimensions, sub-corpora and journal activities keep their IRIs from one dump of a review to the next, so two dumps can be diffed. This depends on the base-IRI policy (D-i4-1). |
| SR21 | **Stage-aware validation** (LR9). A review with no criteria, screening or annotation yet still gives a conforming dump. Shapes are written per bundle part and apply only when the manifest says the part is present. |

### 5septies.c Illustrative

`survey.json` (sketch; the schema is an iter5 deliverable):

```json
{
  "schemaVersion": 1,
  "review": {"name": "re-slr", "base": "https://w3id.org/scilex/data/re-slr/",
             "owner": "https://orcid.org/0000-0002-1825-0097", "disclosure": "team"},
  "generator": {"name": "SciLEx", "version": "…", "profile": "https://w3id.org/scilex/ap/lpwc/0.5.0"},
  "parts": {"config": {"file": "scilex.yml", "sha256": "…"}, "criteria": {"file": "criteria.yml", "rows": 9},
            "screening": {"file": "screening.csv", "rows": 202}, "agreement": {"status": "absent"}},
  "config":     {"versions": [{"sha256": "…", "at": "…", "effective": {"search": {"keywords": [["…"]]}}}]},
  "criteria":   [{"id": "C9", "kind": "metric", "enabled": true, "ec": "…", "ic": "…", "exception": "…",
                  "params": {"match": "any", "missing": "keep", "conditions": [{"metric": "pagerank", "op": "top_percent", "value": 10}]}}],
  "papers":     [{"key": "smith2023", "first_seen": "2026-10-03", "origin": "Snowball", "snowball_depth": 1,
                  "sources": [{"api": "OpenAlex", "id": "W…"}], "screening": {"decision": "Include", "note": "…", "at": "…"},
                  "excluded": [{"by": "filter:C6", "cause": "no DOI"}], "keep": ["C1"],
                  "metrics": {"computed_at": "…", "citations": 120, "pagerank": 0.0031}}],
  "members":    [{"id": "0000-0001-…", "name": "…", "zotero_user": "…", "consent_public": true}],
  "agreement":  {"studies": []},
  "journal":    [{"at": "…", "activity": "criteria", "agent": {"id": "…"}, "used": {}, "generated": {}, "params": {}}],
  "annotation_history": [], "aggregation": {"filtering_summary": {}, "stats": []}
}
```

Turtle (terms are candidates, §7.b):

```turtle
<{base}criterion/C9> a sxv:EligibilityCriterion ; dcterms:identifier "C9" ;
    sxv:exclusionText "…"@en ; sxv:inclusionText "…"@en ; sxv:exceptionText "…"@en ;
    sxv:criterionKind sxv:MetricRule ; sxv:enabled true ; dcterms:isPartOf <{base}criteria/v/2> .

<{base}br/smith2023> sxv:exclusion [ a sxv:ExclusionDecision ;
        sxv:byCriterion <{base}criterion/C6> ; rdfs:comment "no DOI" ;
        prov:wasGeneratedBy <{base}activity/41> ] ;
    sxv:exceptionTo <{base}criterion/C1> .

<{base}screening/smith2023> a oa:Annotation ; oa:motivatedBy oa:assessing ;
    oa:hasTarget <{base}br/smith2023> ; oa:hasBody sxv:screen-include ;
    dcterms:created "2026-10-21T10:02:00"^^xsd:dateTime ; dcterms:creator <https://orcid.org/0000-0001-…> .

<{base}activity/41> a prov:Activity ; sxv:activityType sxv:act-criteria ;
    prov:endedAtTime "2026-10-20T14:00:00"^^xsd:dateTime ;
    prov:wasAssociatedWith <https://orcid.org/0000-0002-1825-0097> ;
    prov:used <{base}config/v/3> , <{base}zotero/library> .

<{base}br/smith2023> sxv:metricObservation [ sxv:metric sxv:PageRank ; sxv:value 0.0031 ;
        prov:generatedAtTime "2026-10-19T09:00:00"^^xsd:dateTime ;
        prov:wasDerivedFrom <{base}citations/snapshot/2026-10-19> ] .
```

---

## 6. Ontology requirements

### 6.a Non-functional requirements

| ID | Requirement |
|---|---|
| NFR1 | **General**: no class or property is specific to a research domain; domain needs go to extensions (§2). |
| NFR2 | **LPWC-compatible**: a SciLEx-AP paper is an `lpc:paper`; LPWC IRIs are reused unchanged and LPWC data remains valid against the profile. The LPWC base stays untouched in `odp/`. |
| NFR3 | **Reuse first**: LPWC, BIBO, DCTERMS, FaBiO, FOAF, schema.org, PROV-O, SKOS before minting `scilex:` terms; every new term is linked to its closest external term. |
| NFR4 | **Backward compatible** with current SciLEx exports: every emitted IRI keeps working; changes go through `owl:deprecated` + replacement term. |
| NFR5 | Every `scilex:` term has `rdfs:label`, `rdfs:comment`, `rdfs:isDefinedBy`, and a domain/range or a node shape. |
| NFR6 | Namespace `https://w3id.org/scilex/vocab#` resolves; the ontology has an `owl:versionIRI`. |
| NFR7 | OWL 2 DL consistent; SHACL Core shapes that a real SciLEx export passes. |
| NFR8 | Crosswalks of §5 live in `mappings/` and are tested (IR6, IR8). |

### 6.b Design constraints

- **Paper IRI policy**: `https://doi.org/{doi}` when a DOI exists (as today); else the LPWC paper IRI
  when matched; else `{base}/paper/{citation-key}`. Equivalent IRIs linked with `owl:sameAs` *(to confirm)*.
- **Collection provenance** pattern (see §5bis):
  `paper scilex:acquisition [ scilex:acquisitionMethod … ; scilex:addedBy activity ]`,
  `paper prov:wasDerivedFrom sourceRecord`,
  `sourceRecord scilex:retrievedFrom api ; scilex:sourceIdentifier "…" ; prov:wasGeneratedBy collectRun`,
  `activity scilex:ofCollection collection`. Paper IRIs are **stable across runs and snapshots**.
- **Author order** with `bibo:authorList` (RDF list) *(or a role/position pattern — decision D3)*.
- Controlled lists (source APIs, item types, screening decisions) as SKOS concept schemes.

### 6.c Findings on the LPWC base (from chdo-lpwc §4, reused)

| # | Finding | Consequence for SciLEx-AP |
|---|---|---|
| B1 | Twelve LPWC shared property shapes are unsatisfiable (`sh:or` over classes at property level). | Do not reuse the LPWC shapes as is; write per-class node shapes in `shapes/manual/`. |
| B2 | `lpp:metricValue` is `xsd:string`. | iter10: the profile types it `xsd:decimal` (shape `evaluation-result`, scope note in the ontology), so scores can be compared, ranked and thresholded (GCQ77, SCQ4.4–4.5). |
| B3 | `dcterms:language` is a string datatype property in LPWC. | Keep literal language codes (consistent with SciLEx). |
| B4 | No `rdfs:domain`/`rdfs:range` in LPWC. | The profile states domains/ranges for its own terms and constrains LPWC terms via SHACL only. |
| B5 | `lpc:model` carries only `foaf:name`. | Pre-trained models from `PTM:` tags are `lpc:model` with `foaf:name` only. |
| B7 | **Venues are poorly represented.** The only venue class is `lpc:conference` (`dbp:acronym`, `lpp:dblpURL`), reached by `lpp:hasConference`. There is **no journal class**, no ISSN / ISBN, volume, issue, pages, publisher, and no distinction between a conference **series** (ACL), an **edition** (ACL 2023, with place and date) and its **proceedings** volume. Journal articles, book chapters, preprint servers (arXiv, bioRxiv) and workshops cannot be placed. | The profile models venues itself (§5quater) with BIBO/FaBiO and links `lpc:conference` to its conference series; `lpp:hasConference` is kept for LPWC compatibility only. |
| — | LPWC `dcterms:creator` targets `soa:Author` (SemOpenAlex), SciLEx uses `foaf:Person`. | Type authors as `foaf:Person`; `soa:Author` when an OpenAlex author ID is known *(to confirm)*. |

### 6.d Functional requirements — competency questions

Competency questions are organised in **two levels**:

| Level | Scope | Where defined | Answered through |
|---|---|---|---|
| **General CQs (GCQ)** | Hold for **every** SciLEx collection, whatever its research topic: bibliographic description, venues, contribution categories, LPWC links, provenance, snapshots, keywords, annotation mechanics, interoperability | **This ORSD** (below) → `cq/gcqN.rq` | The profile's own terms |
| **Specific CQs (SCQ)** | Derived from the **research questions of one review** | Per review, alongside its **annotation grid** — *not in this document* | The annotation grid's dimensions and values (§5ter, AR1–AR2) and the generic annotation terms |

The profile therefore hard-codes no review-specific dimension: a review's research questions are
turned into an annotation grid (one SKOS scheme per dimension), and its specific CQs are written
over the annotations made with that grid. The general CQs on annotations (group H) only cover the
**mechanics** (who annotated what, agreement, validation), never the content of a grid.

Example of the specific level: [`cq/specific/ucd_re_review_scq.md`](../cq/specific/ucd_re_review_scq.md)
(relation-extraction review, UCD).

Each GCQ becomes `cq/gcqN.rq` (`# GCQN -- Title` header). "Existing" = already covered by a query
in SciLEx `scilex/rdf/queries/`.

**A. Bibliographic description**

| ID | General competency question | Status |
|---|---|---|
| GCQ1 | What are the title, bibliographic type, year, venue and DOI of each paper in a collection? | Existing (`select_papers_overview.rq`) |
| GCQ2 | How many papers were published per year? | Existing (`select_papers_per_year.rq`) |
| GCQ3 | Who are the authors of a paper, in order? | New |
| GCQ4 | Which papers have an abstract, a PDF link, or are open access? | New |
| GCQ5 | Which papers of the collection cite each other? | Existing (`construct_citation_graph.rq`) |
| GCQ6 | Which authors co-authored papers in the collection? | Existing (`construct_coauthor_network.rq`) |
| GCQ7 | Which papers are the most cited, and the most relevant (relevance score)? | Existing (`select_most_cited.rq`, `papers_by_relevance.rq`) |

**B. Venues** (§5quater)

| ID | General competency question | Status |
|---|---|---|
| GCQ8 | In which journal (volume, issue, ISSN, publisher) or proceedings / conference edition was a paper published? | New (B7) |
| GCQ9 | How many papers per venue and per venue type (journal / conference / workshop / preprint server)? | New |
| GCQ10 | Which papers appeared in venues of a given rank (CORE, SJR), according to which ranking edition? | New (VR7) |
| GCQ11 | Which editions of a conference series are represented, and which LPWC conference do they match? | New (VR4, VR5) |
| GCQ12 | Which preprints have a later published version in a journal or proceedings? | New *(to confirm)* |

**C. Contribution categories** (§5quinquies)

| ID | General competency question | Status |
|---|---|---|
| GCQ13 | What are the contribution categories of a paper (dataset, benchmark, model, review…), and where does each assignment come from? | New |
| GCQ14 | Which papers of the collection are reviews / surveys? | New |
| GCQ15 | Which datasets, benchmarks, models or tools are introduced by papers of the collection, and by which papers? | New |
| GCQ16 | How many papers per contribution category, per year? | New |

**D. LPWC description**

| ID | General competency question | Status |
|---|---|---|
| GCQ17 | Which tasks does a paper address? | New (literal → `lpc:task`) |
| GCQ18 | Which methods and models does a paper use? | New |
| GCQ19 | Which datasets / benchmarks is a paper evaluated on? | New |
| GCQ20 | What is the (official) code repository of a paper, its framework and stars? | Partly existing |
| GCQ21 | Which LPWC resource corresponds to a paper, task, method or dataset? | New |
| GCQ22 | For a given task, which papers of the collection address it, and which datasets are most used for it? | New |

**E. Collection lifecycle and provenance** (§5bis)

| ID | General competency question | Status |
|---|---|---|
| GCQ23 | Which collect runs, snowballing rounds and manual additions fed a collection, in which order and with which settings? | New |
| GCQ24 | How did a given paper enter the corpus (API collect, snowballing from which seed and direction, manual — by whom), and when? | New |
| GCQ25 | From which source API(s), with which source identifier, and in which run was a paper retrieved? | New |
| GCQ26 | How many papers did each API and each acquisition method contribute, before and after deduplication, and per snowballing depth? | New |
| GCQ27 | Which papers were added by the last incremental run / last snowballing round? | New |
| GCQ28 | Which papers were excluded, at which stage and why? | New (LR6) |

**E'. Configuration** (§5sexies)

| ID | General competency question | Status |
|---|---|---|
| GCQ46 | Which configuration (version, SciLEx version) was in force for each run / pipeline stage of a collection? | New |
| GCQ47 | What were the search, filter, ranking, LLM-screening and enrichment settings of a collection, and which were set by the user vs. left at default? | New |
| GCQ48 | What changed in the configuration between two runs or two snapshots? | New |
| GCQ49 | Which papers would be affected by a given setting (e.g. excluded by the item-type whitelist, cut by `max_papers`, below the LLM threshold)? | New *(needs LR6 exclusions)* |

**F. Snapshots** (§5bis)

| ID | General competency question | Status |
|---|---|---|
| GCQ29 | Which KG snapshots exist for a collection, at which pipeline stage and date? | New |
| GCQ30 | Which papers were added or removed between two snapshots? | New |
| GCQ31 | How did a paper's citation count (or other time-varying value) evolve across snapshots? | New (LR10) |

**G. Keywords** (§5ter)

| ID | General competency question | Status |
|---|---|---|
| GCQ32 | Which search keyword groups (and boolean logic), years and APIs did each collect run use? | New |
| GCQ33 | Which search / bonus terms retrieved or matched a given paper? | New (data exists as `Collect_KW`/`BK:` tags) |
| GCQ34 | What are the most frequent keywords, by origin (metadata per source API, enrichment, search)? | Partly existing (`select_keyword_frequency.rq`, without origin) |
| GCQ35 | Which keywords are suggested for the collection and absent from its query? | New |

**H. Annotation mechanics** (§5ter — independent of any annotation grid)

| ID | General competency question | Status |
|---|---|---|
| GCQ36 | Which annotation campaigns exist for a collection, with which grid (dimensions, values, version) and which annotators? | New |
| GCQ37 | Which papers were annotated by whom (person or software agent) in a campaign, and which remain unannotated? | New |
| GCQ38 | On which papers and dimensions do annotators disagree, and what is the adjudicated value? | New |
| GCQ39 | What is the inter-annotator agreement per dimension of a campaign, including between automatic and human annotators? | New |
| GCQ40 | Which annotations were produced automatically, by which agent / version, with which confidence? | New |
| GCQ41 | Which papers have been manually validated, by whom, for which scope, and which are still unvalidated? | New |
| GCQ42 | Which annotations were validated, rejected or corrected (annotations of annotations), by whom, and what is the current accepted value? | New |

**H'. Grids and tag interpretation** (§4bis)

| ID | General competency question | Status |
|---|---|---|
| GCQ50 | Which items of a collection are not papers (software, online resources, reports…), and with which licence / version? | New (UCR2) |
| GCQ51 | Which grid dimensions does a collection use, with which value type, and which prefixes / variants map to each? | New (UCR3, UCR4) |
| GCQ52 | Which tags of a collection could not be interpreted by its grid declaration (unknown prefix, unmapped value)? | New (UCR3) |
| GCQ53 | For a dimension, how many papers have a value, *none*, *unknown*, or *not specified*? | New (UCR5) |
| GCQ54 | What is the workflow / screening status of each item (to check, done, stub, delete candidate, excluded, starred)? | New (UCR7) |
| GCQ55 | Which entities (tools, methodologies, resources…) are described by items of the collection, and how are they linked to each other? | New (UCR9) |

**H''. Review protocol** (§4bis.b — UCD lessons)

| ID | General competency question | Status |
|---|---|---|
| GCQ56 | Which phases and queries (keyword combination × year × API) make up a collection, and how many papers did each query return? | New (UCR14) |
| GCQ57 | How many papers are in each sub-corpus at each stage (collected, after criteria, after impact filters, final) — the PRISMA flow, computed? | New (UCR15) |
| GCQ58 | Which selection criterion or exception included / excluded each paper, applied automatically or manually, by whom? | New (UCR17) |
| GCQ59 | Which grid dimensions apply to which sub-corpus, in which grid / guideline version? | New (UCR18) |
| GCQ60 | Which papers formed the sample of a cross-annotation study, and what is the agreement per dimension and sub-corpus? | New (UCR19) |
| GCQ61 | Which annotations violate the implication rules of the grid (e.g. RC without RE)? | New (UCR20) |
| GCQ62 | Which papers are collection members, which are only cited, and which were excluded? | New (UCR21) |
| GCQ63 | Which datasets are versions, corrections or extensions of others, and which results were reported on which version? | New (UCR22, UCR23) |
| GCQ64 | For a paper, which datasets were used for training, for evaluation, introduced or extended? | New (UCR23) |
| GCQ65 | Which query and snapshot produce a given number reported in a survey? | New (UCR24) |

**I. Interoperability** (§5)

| ID | General competency question | Status |
|---|---|---|
| GCQ43 | Which Zotero item type and BibTeX entry type correspond to a paper's class? | New (over `mappings/`) |
| GCQ44 | Which statements about a paper cannot be expressed in Zotero / BibTeX (lossy fields)? | New |
| GCQ45 | Which Zotero tags of a paper correspond to LPWC entities, search terms, categories or annotations, and which are plain subjects? | New |

**J. Complete survey record** (§5septies, iter5)

Several earlier GCQs become answerable only with the survey record. These are GCQ23–GCQ28
(lifecycle), GCQ29–GCQ31 (snapshots), GCQ36–GCQ42 (annotation mechanics), GCQ46–GCQ49
(configuration) and GCQ56–GCQ58 (protocol). iter5 targets them **on a SciLEx-built review**
together with the new questions below.

| ID | General competency question | Status |
|---|---|---|
| GCQ66 | Which parts of the survey record does a dump hold, from which files, at which disclosure level, and which parts are absent or withheld? | New (SR2, SR17) |
| GCQ67 | Which eligibility criteria (exclusion, inclusion, exceptions, parameters) did the review apply, in which version, and how many papers did each exclude or spare? | New (SR4, SR5) |
| GCQ68 | What was the screening decision on each paper, when, by whom, and which papers are still to screen? | New (SR6) |
| GCQ69 | Who is on the review team, which papers were assigned to each member, and which did each validate or discard? | New (SR8) |
| GCQ70 | Which events make up the history of the review, in order, by whom, and with which Zotero library version and configuration version? | New (SR10) |
| GCQ71 | Which enrichment runs changed a paper, and which values (LPWC, ORKG, Crossref, Zenodo, code licence) did each bring? | New (SR14) |
| GCQ72 | What were a paper's metrics (citations, citations per year, in-corpus citations, PageRank) at a given citation snapshot? | New (SR13) |
| GCQ73 | Do the PRISMA counts computed from the KG equal those recorded by SciLEx for the same review? | New (SR15) |
| GCQ74 | Which papers are in which sub-corpus and collection role (automatic, screened, extension *n*), and which are in none of the required sub-corpora? | New (SR7) |
| GCQ75 | In an agreement study, which codes did each annotator give, which were merged, and which remain to adjudicate? | New (SR9) |
| GCQ76 | Which results does a paper report (system, its own or a third party's, dataset and version, split, setting, metric, value), from which table, read by which model, kept by whom? | New (iter10, UCR23) |
| GCQ77 | What is the best reported score per dataset (or version) and metric, by which system and paper? | New (iter10, UCR22, UCR23) |
| GCQ78 | Which scores are on another scale than the other scores of the same dataset and metric (a fraction among percentages)? | New (iter10, UCR23) |

---

## 7. Pre-glossary of terms

### 7.a Reused vocabularies

| Prefix | Namespace | Used for |
|---|---|---|
| `lpc:` / `lpp:` | `https://linkedpaperswithcode.com/class/` / `…/property/` | paper, task, method, model, dataset, repository, conference, evaluation |
| `bibo:` | `http://purl.org/ontology/bibo/` | document types, DOI, venue, pages, author list, citations |
| `dcterms:` | `http://purl.org/dc/terms/` | title, abstract, date, creator, subject, rights, language |
| `fabio:` | `http://purl.org/spar/fabio/` | arXiv ID, URL, fine-grained types (preprint, conference paper) |
| `foaf:` | `http://xmlns.com/foaf/0.1/` | persons, names |
| `schema:` | `https://schema.org/` | URL, PDF, citation count, code repository |
| `prov:` | `http://www.w3.org/ns/prov#` | collection run, source records, derivation |
| `skos:` | `http://www.w3.org/2004/02/skos/core#` | controlled lists, close matches |
| `dcat:` / `void:` | `http://www.w3.org/ns/dcat#` / `http://rdfs.org/ns/void#` | KG snapshots as versioned datasets |
| `oa:` | `http://www.w3.org/ns/oa#` | annotations by researchers (Web Annotation) |

### 7.b Candidate `scilex:` terms

| Term | Kind | Status | Meaning / alignment |
|---|---|---|---|
| `scilex:Collection` | Class | Emitted (redefined) | The long-lived corpus of a review (= `collect_name` = Zotero collection), ⊑ `prov:Collection`. Today typed `prov:Activity`: split into the classes below (NFR4) |
| `scilex:CollectRun` | Class | New | ⊑ `prov:Activity`; one execution of the collect step (`scilex:runMode` initial / resumed / incremental, `scilex:since`, `scilex:queriedAPI`, query config) |
| `scilex:SnowballRound` | Class | New | ⊑ `prov:Activity`; `scilex:direction` (backward / forward / both), `scilex:depth`, seeds via `prov:used` |
| `scilex:ManualAddition` | Class | New | ⊑ `prov:Activity`; `prov:wasAssociatedWith` the person, channel (Zotero / BibTeX / DOI list) |
| `scilex:Acquisition` | Class | New | n-ary node: how and when a paper entered (`scilex:acquisitionMethod`, `scilex:addedBy`, `scilex:fromSeed`, date) |
| `scilex:Exclusion` | Class | New *(to confirm)* | stage + reason a paper left the corpus |
| `scilex:KGSnapshot` | Class | New | ⊑ `dcat:Dataset`, `prov:Entity`; `scilex:pipelineStage`, `scilex:describesCollection`, version, `prov:generatedAtTime` |
| `scilex:ofCollection` | Object prop. | New | activity → collection |
| `scilex:ContributionCategory` | SKOS scheme | New | dataset, benchmark, model/method, review (survey, systematic review, meta-analysis), empirical study, tool, knowledge resource, position, other |
| `scilex:contributionCategory` | Object prop. | New | paper → category concept (0..n) |
| `scilex:introduces` | Object prop. | New | paper → introduced `lpc:dataset` / `lpc:model` / `lpc:method` / `lpc:repository`; `owl:inverseOf` `lpp:introducedBy` *(to confirm — LPWC range is a paper)* |
| `scilex:ConferenceSeries` | Class | New | a recurring conference (ACL); `skos:closeMatch` `lpc:conference`; editions are `bibo:Conference` linked by `scilex:editionOf` |
| `scilex:editionOf` | Object prop. | New | conference edition (event) → series |
| `scilex:venueRank` + `scilex:rankingSystem`, `scilex:rankValue`, `scilex:rankingYear` | n-ary pattern | New | CORE / SJR rank of a venue, per ranking edition |
| `scilex:venueType` | Object prop. | New *(maybe redundant with classes)* | → SKOS: journal / conference / workshop / book / preprint-server / report-series / unknown |
| `scilex:GridDeclaration` | Class | New | per-collection description of its tag grammar: prefixes, aliases, typo variants, dimension → `scilex:AnnotationScheme`, value type, origin (UCR3) |
| `scilex:valueType` | Object prop. | New | → SKOS: categorical-closed, categorical-open, boolean, count, order-of-magnitude, ordinal-score, external-code (UCR4) |
| `scilex:NoValue`, `scilex:UnknownValue`, `scilex:NotSpecified` | Individuals | New | special annotation bodies (UCR5) |
| `scilex:WorkflowStatus` | SKOS scheme | New | to-check, done, stub, to-add, delete-candidate, excluded, starred, exemplar (UCR7) |
| `scilex:describes` | Object prop. | New | item → described entity (tool, methodology, resource…) (UCR9) |
| `scilex:Configuration` | Class | New | ⊑ `prov:Plan`; a versioned, hashed `scilex.yml` (effective values), linked to collection and activities |
| `scilex:SearchConfig`, `scilex:FilterConfig`, `scilex:CitationConfig`, `scilex:RankingConfig`, `scilex:LLMScreeningConfig`, `scilex:EnrichmentConfig`, `scilex:ReportConfig` | Classes | New | one per `scilex.yml` section, `scilex:hasSection` |
| `scilex:Parameter` (`scilex:keyPath`, `scilex:value`, `scilex:isDefault`) | Class + props. | New | generic capture of any other config key (CFG5) |
| `scilex:allowedItemType`, `scilex:requiredField`, `scilex:minAuthors`, `scilex:abstractMinWords` / `MaxWords`, `scilex:maxPapers`, `scilex:weight`, `scilex:model`, `scilex:topic`, `scilex:threshold` | Props. | New | typed key parameters (CFG4) |
| `scilex:scilexVersion`, `scilex:configVersion`, `scilex:contentHash` | Datatype props. | New | reproducibility (CFG1, CFG6) |
| `scilex:Query`, `scilex:KeywordGroup` | Classes | New | search configuration of a run: keyword groups (OR inside, AND between), years, APIs |
| `scilex:SearchTerm` | Class | New | ⊑ `skos:Concept`; a search or bonus term (`scilex:termRole` search / bonus) |
| `scilex:matchedSearchTerm`, `scilex:matchedBonusTerm` | Object props. | New | paper → term (from `Collect_KW<i>:` / `BK:` tags) |
| `scilex:metadataKeyword`, `scilex:keywordSource` | Props. | New | API-provided keyword + its origin; IRI when the API gives one |
| `scilex:suggestedKeyword` | Object prop. | New | collection/snapshot → suggested term |
| `scilex:AnnotationCampaign` | Class | New | ⊑ `prov:Activity`; participants, scheme, period, covered snapshot |
| `scilex:AnnotationScheme` | Class | New | ⊑ `skos:ConceptScheme`; one per dimension, versioned |
| `scilex:AgreementMeasure` | Class | New | measure name, value, dimension, annotator set |
| `scilex:inCampaign` | Object prop. | New | annotation / measure → campaign |
| `scilex:Validation` | Class | New | ⊑ `oa:Annotation`; manual validation of a paper or of an annotation (`scilex:validationScope`, `scilex:validationStatus`) |
| `scilex:validationStatus` | Object prop. | New | → SKOS: validated / rejected / needs-review / corrected |
| `scilex:correctedValue` | Object prop. | New | replacement body proposed by a correcting annotation |
| `scilex:confidence` | Datatype prop. | New | `xsd:decimal` 0–1, for automatic annotations (LLM score, PwC title-match score / 100) |
| `scilex:model`, `scilex:promptVersion` | Datatype props. | New | configuration of an automatic annotator (`prov:SoftwareAgent`) |
| `scilex:SourceAPI` | Class (SKOS) | New | SemanticScholar, OpenAlex, IEEE, Arxiv, BioRxiv, Springer, Elsevier, PubMed, PubMedCentral, HAL, DBLP, Istex, OpenAIRE, ORKG |
| `scilex:SourceRecord` | Class | New | ⊑ `prov:Entity`; one API's record before deduplication |
| `scilex:retrievedFrom` | Object prop. | New | source record → API; replaces `scilex:collectedFrom` (literal) |
| `scilex:sourceIdentifier` | Datatype prop. | New | ⊑ `dcterms:identifier`; the API-specific ID (`archiveID`) |
| `scilex:relevanceScore` | Datatype prop. | Emitted | `xsd:decimal`, 0–10 |
| `scilex:qualityScore` | Datatype prop. | New | `xsd:decimal` |
| `scilex:usesModel` | Object prop. | New | paper → `lpc:model` (no LPWC paper→model property exists) |
| `scilex:githubStars` | Datatype prop. | Emitted | domain becomes `lpc:repository` (today on the paper) |
| `scilex:papersWithCodeUrl` | Object prop. | Emitted | paper → PwC page |
| `scilex:task`, `scilex:pretrainedModel`, `scilex:architecture`, `scilex:usesDataset`, `scilex:framework`, `scilex:citedByDataset` | Datatype props. | Emitted | Literal forms; **deprecated** in favour of the LPWC object properties of §5.d, kept for backward compatibility |
| `scilex:huggingFaceUrl` | Object prop. | Emitted (legacy) | deprecated (ADR 0006) |

**Candidate terms for the survey record (iter5, §5septies).** The implemented namespace prefix
is `sxv:` (= `scilex:` above). The candidates reuse PROV-O, DCAT, Web Annotation and SKOS first
(NFR3); each `sxv:` term gets a closest-term link.

| Term | Kind | Meaning / alignment | Req. |
|---|---|---|---|
| `sxv:SurveyRecord` | Class | ⊑ `dcat:Dataset`; one dump of a review at a disclosure level, `dcat:inSeries` the review | SR2, SR11 |
| `sxv:RecordPart` + `sxv:partStatus` (present / absent / empty / withheld), `sxv:sourceFile`, `sxv:contentHash` | Class + props. | manifest entry per bundle part; ⊑ `dcat:Distribution` *(to confirm)* | SR2 |
| `sxv:disclosureLevel` | Object prop. | → SKOS: public / team / full | SR17 |
| `sxv:EligibilityCriterion` | Class | ⊑ `prov:Plan`; `dcterms:identifier`, `sxv:exclusionText`, `sxv:inclusionText`, `sxv:exceptionText`, `sxv:criterionKind` (SKOS), `sxv:enabled`, `sxv:parameter` (reuses `scilex:Parameter`), `sxv:sparesPaperType` | SR4 |
| `sxv:ExclusionDecision`, `sxv:exclusion`, `sxv:byCriterion`, `sxv:exceptionTo` | Class + props. | ⊑ `prov:Entity`; who / which criterion excluded a paper, and its cause; `KEEP:` exceptions | SR5 |
| `sxv:ScreeningScheme` (`include`, `exclude`, `maybe`) | SKOS scheme | body of a screening `oa:Annotation` (`oa:assessing`) | SR6 |
| `sxv:CollectionRole` (automatic, screened, extension, agreement-copy), `sxv:collectionRole`, `sxv:requiredSubcorpus` | SKOS + props. | role of a sub-corpus | SR7 |
| `sxv:assignedTo`, `sxv:validatedBy` | Object props. | paper → `prov:Agent` (ORCID IRI when known) | SR8 |
| `sxv:appliesToPaperType`, `sxv:question` | Props. | grid dimension (`skos:ConceptScheme`) → paper type; its question (`skos:definition` *(to confirm)*) | SR8 |
| `sxv:AgreementStudy` | Class | ⊑ `prov:Activity`; sample, annotators, `sxv:mergeRule` | SR9 |
| `sxv:AgreementMeasure` + `sxv:krippendorffAlpha`, `sxv:distanceFunction`, `sxv:paperCount`, `sxv:annotatorCount` | Class + props. | per dimension of a study (refines `scilex:AgreementMeasure`) | SR9 |
| `sxv:ActivityType` | SKOS scheme | the journal's `activity` values; `sxv:activityType`; `sxv:inferred` (`xsd:boolean`) | SR10 |
| `sxv:zoteroLibraryVersion` | Datatype prop. | Zotero `Last-Modified-Version` read by an activity | SR10 |
| `sxv:AnnotationState`, `sxv:DimensionState` + counts | Classes + props. | as drafted in SciLEx `docs/kg/provenance-proposal.md` | SR11 |
| `sxv:firstSeen`, `sxv:origin` (SKOS: Collect, Extend collect, Zotero / KG / BibTeX import, Snowball), `sxv:snowballDepth` | Props. | on the paper's `scilex:Acquisition` node | SR12 |
| `sxv:MetricObservation` + `sxv:metric` (SKOS: citations, references, citations-per-year, cited-in-corpus, PageRank, quality, venue-rank), `sxv:value` | Class + props. | dated value, `prov:wasDerivedFrom` the citation snapshot; reuse `sosa:Observation` or `qb:Observation` *(to confirm, D8)* | SR13 |
| `sxv:CitationSnapshot` | Class | ⊑ `prov:Entity`; the frozen citation network a metric run used | SR13 |
| `sxv:EnrichmentRun` | Class | ⊑ `prov:Activity`; `sxv:source`, `sxv:columnWritten`, `sxv:papersUpdated` | SR14 |
| `sxv:FlowCount` | Class | a PRISMA count recorded by SciLEx (stage, reason, count) that the corpus cannot recompute | SR15 |
| `sxv:proposedSystem`, `sxv:datasetSplit`, `sxv:evaluationSetting`, `sxv:sourceTable` | Datatype props. | **Emitted (iter10)**; on `lpwc:evaluation`: the paper's own system or a third party's, split, setting, table read | UCR23 |
| `sxv:tableKind`, `sxv:sourceCaption`, `sxv:sourceRowLabel`, `sxv:sourceColumnLabel`, `sxv:sourceCell` | Datatype props. | **Declared (iter10)**, emitted when the bundle gives them (SX-25); on `lpwc:evaluation`: table kind (main / ablation / analysis) and the table context of the score | UCR23 |
| `sxv:metric` | Object prop. | **Emitted (iter10)**; `lpwc:evaluationresult` → concept of the collection's metric scheme (`<base>metric`); `lpwcp:metricName` keeps the spelling | UCR23, SCQ4.1 |

---

## 8. Decisions needed

| # | Decision |
|---|---|
| D1 | LPWC entities: reuse LPWC IRIs (needs name matching; LPWC is a snapshot of the old paperswithcode.com, SciLEx now queries paperswithcode.co) **or** mint `scilex:` entities with `skos:closeMatch` to LPWC? |
| D2 | Format of the machine-readable crosswalk in `mappings/`: SSSOM table, SKOS mapping graph, or RML/YARRRML? |
| D3 | Author order: `bibo:authorList` or role nodes with positions? |
| D4 | Fix the lossy Zotero push (`bookSection` → `journalArticle`, authors in `firstName`) in SciLEx, or only document it? |
| D5 | Which fields are mandatory in the SHACL profile (e.g. title, type, date, ≥ 1 author, DOI or source identifier, `prov:wasGeneratedBy`)? |
| D6 | Should chdo-lpwc be refactored to import SciLEx-AP (shared `lpc:paper` description), or stay independent? |
| D7 | Snapshots: one named graph per snapshot (TriG), or one file per snapshot with a VoID/DCAT description? |
| D8 | Time-varying values (citations, stars, scores): overwrite per snapshot, or keep dated observations? |
| D9 | Record exclusions (LR6) in the KG for PRISMA-style flow reporting, or keep only included papers? |
| D10 | Annotator identity from Zotero: Zotero tags carry no author in the Web API — take it from the group library user who last modified the item, from a per-annotator tag prefix, or from a separate annotation file? |
| D11 | Is screening (include/exclude) itself an annotation campaign (one model for both), or a separate pipeline stage? |
| D12 | Metadata keywords: keep per-API literals only, or align them to a shared vocabulary (OpenAlex topics, Wikidata) from iter1? |
| D13 | Reify every enrichment statement as an automatic annotation (heavy, fully validatable), or only the uncertain ones (below a confidence threshold) / on demand? |
| D14 | Rule for the "current accepted value" (AR14): latest validation wins, adjudicator wins, or majority vote? |
| D18 | Contribution categories: which list for iter1 (the 8 above, or a published scheme such as FaBiO / DataCite / ORKG), and is `benchmark` a sub-category of `dataset`? |
| D19 | Contribution categories as plain triples (`scilex:contributionCategory`) plus annotations for provenance, or only as annotations? |
| D22 | Format of the per-collection grid declaration (UCR3): YAML next to `scilex.yml`, SKOS + custom terms in Turtle, or SSSOM? Who writes it — the review owner, or inferred then validated? |
| D23 | Open-categorical values (`Tool`, `Ontology`, `DATASET`): mint one entity per normalised value and reconcile later (Wikidata, LPWC), or keep literals until reconciled? |
| D24 | Should the four use-case libraries be **normalised once** (prefix typos, value variants) in Zotero, or only through the grid declaration at conversion time? |
| D25 | Non-paper items (UCR2): are they `lpc:paper`s at all, or a separate `scilex:Item` superclass with papers, software and online resources as subclasses? |
| D26 | "Paper in a role" (UCR16): a role node per (paper, contribution category), or annotations qualified by the role they apply to? |
| D27 | Selection criteria (UCR17): model them in the profile (generic criterion / exception / decision), or reuse an existing SLR / PRISMA vocabulary if one fits? |
| D28 | Evaluation results (UCR23): reuse LPWC `evaluation` / `evaluationresult` as is (string metric values, finding B2) or adopt the typed results of chdo-lpwc? |
| D20 | Configuration granularity: typed properties for which keys (CFG4 list) vs. generic `scilex:Parameter` for the rest — and is a config→`scilex.yml` regeneration (CFG8) a goal? |
| D21 | Store the raw `scilex.yml` text in the KG, or only a hash + file reference? |
| D15 | Venue granularity: full FaBiO chain (journal → volume → issue; series → edition → proceedings) or flat (venue entity + `bibo:volume`/`bibo:issue` literals on the paper)? |
| D16 | Venue IRIs: mint `scilex:` IRIs keyed by ISSN / OpenAlex source / DBLP key, or reuse external IRIs directly (OpenAlex `S…`, Wikidata, DBLP streams)? |
| D17 | Venue ranking on the series or on the edition (CORE ranks change across editions)? |

**Survey record (iter5).** "Proposed" is the answer this ORSD suggests. Each one is to be
confirmed by the Champion.

| # | Decision | Proposed |
|---|---|---|
| D29 | **Bundle format** (SR1): one `survey.json` with a JSON Schema, the native files (`*.yml`, `*.csv`, `*.jsonl`) read directly by RML, or RDF parts written by SciLEx? | One `survey.json` (+ the `.bib`). It gives one versioned contract, JSONPath iterators in RML, and no SciLEx file layout in the profile. |
| D30 | **Who turns the bundle into RDF**: the profile (RML + SPARQL over `survey.json`) or SciLEx (rdflib code)? | The profile. SciLEx's post-mapping triples (iter4 A-list) move into it. |
| D31 | **Discarded papers** (`DELETED_BY:`): in the dump as excluded members, or left out as today? | In the dump, flagged as excluded (SR5). Analyses filter them out in SPARQL. This also answers D9 (exclusions recorded). |
| D32 | **Journal granularity**: every event, or research events only (no `rename`, `adopt-output`; failed jobs?) | Research events, failed jobs included with their status. Local file-layout events are left out. |
| D33 | **Per-annotator codes**: everything as `oa:Annotation` (AR3), or `oa:Annotation` only where an annotator is known (agreement copies, validations) and `dcterms:subject` for the consensus codes? | Only where an annotator is known. Full AR3 stays its own step (D19-like trade-off). |
| D34 | **Graph layout**: one Turtle file, or TriG with one named graph per part (bibliography, protocol, decisions, team, history, metrics)? Linked to D7. | TriG with named graphs: the disclosure level then drops whole graphs. A Turtle merge is still offered for tools without quads. |
| D35 | **Raw API records**: identity only (API, query, source ID, date), a payload hash, or the payload? | Identity + hash. Payloads stay on disk and can be large or under licence. |
| D36 | **Personal data**: default disclosure level, how members consent to being named, pseudonymisation of the others. | Default `public`. `members.yml` gets a `consent_public` flag. Members without it get `{base}agent/<n>` at the public level. |
| D37 | **Screening decider**: `screening.csv` has no `decided_by`. Should SciLEx add it, or should the KG take the decider from the journal or Zotero? | SciLEx adds `decided_by` (ORCID) going forward. Older decisions get an unknown agent. |

## 9. Next steps (iter5)

1. Champion review of §5septies, group J and D29–D37. Iteration type: **mapping + new graphlet**
   (survey record).
2. Copy the iter4 build to `iterations/iter5/` (`ontology/`, `mappings/`, `shapes/`, `cq/`,
   `raw_data/`) and keep iter4's interfaces (collection profile, placeholders).
3. Write `mappings/survey-bundle.schema.json` (SR1, D29), then **one real SciLEx review** as
   `raw_data/<review>/` (`.bib` + `survey.json`). It must be built by SciLEx (SX-1 in SciLEx's
   `docs/ontology-dev/`); UCD's published review is the first candidate.
4. Ontology module `ontology/modules/30-survey-record.ttl` (terms of §7.b, iter5 table), with
   Graffoo diagrams (`python scripts/graffoo.py iterations/iter5`), as in every iteration.
5. RML triples maps over `survey.json` + SPARQL `06-protocol.ru`, `07-decisions.ru`,
   `08-team-agreement.ru`, `09-history.ru`, `10-metrics-enrichment.ru`.
6. Shapes per bundle part and per disclosure level (SR17, SR21); a no-secret check (SR18).
7. CQs `gcq66`–`gcq75` and the earlier GCQs of group J's preamble, scored in X-DigCheck
   (`xdc_publish.sh` → sync → `xdc_report.py`).
8. Restore round-trip test with SciLEx (SR19, SX-10).

---

## 10. Status after iteration 10 (mapping; built 2026-12-02, X-DigCheck pending)

This section is updated at the end of **every** iteration (each iteration's `orsd/` carries its own
copy). The file `todo.md` next to it is **derived** from it by
`python scripts/orsd_todo.py iterations/iterN`. Edit the statuses here, not in `todo.md`.

- Status values are `done`, `partial` and `deferred`. Any requirement not listed in 10.b is `todo`.
- "Evidence" names the X-DigCheck CQ or shape that shows the requirement is met (see `../validation/`).

**X-DigCheck reports** (project `scilex-lpwc-ap-local-mirror-262504`, 2026-11-12):

| Iteration | KG triples | CQs | Shapes | Undeclared classes / properties |
|---|---:|---:|---:|---:|
| iter3 | 131,913 | 29 / 30 | 22 / 28 (78.6 %) | 0 / 1 |
| iter4 | 133,303 | 29 / 30 | 21 / 28 (75.0 %) | 2 / 6 |
| iter5 (step 1) | 133,576 | 29 / 30 | 22 / 28 (78.6 %) | 0 / 0 |
| iter6 | 182,696 | 33 / 33 | 21 / 27 (77.8 %) | 0 / 0 |
| iter7 | 183,104 | 33 / 33 | 21 / 27 (77.8 %) | 0 / 0 |
| iter8 | 183,875 | 34 / 34 | 22 / 28 (78.6 %) | 0 / 0 |

iter9 (workflow provenance) and iter10 (reported results) are **not evaluated yet**: their parts of
the survey bundle (`campaigns`, `proposals`, …, `results`) exist only in SciLEx releases, and none is
stored here. The four use-case graphs are unchanged since iter8 (iter10: only the profile version
IRI differs). The statuses below marked iter9/iter10 are built and tested on a local test bundle,
not X-DigCheck evidence; they are evaluated once a SciLEx release with kept results is added.

iter8 findings:
- `conference` (series, 104 instances) now **passes**: the place moved to the editions.
- New `conference-edition` (134 editions) fails on its warning only: `findings/2021` has two places,
  because *Findings* is published with both ACL and EMNLP. Same finding as before, at the right level.
- `venue-journal`: 13 → **11** untitled journals (LNCS and FAIA retyped as book series; the 11 left
  are in goblin-wg11-survey, which has no SciLEx collection folder).
- New CQ `gcq11-conference-editions` answers (134 rows).
- Unchanged: one identifier, one person, the 127 UCD rule violations, `out-of-grid-value` with no data.

### 10.a Decisions taken (or provisionally taken) so far

| # | Status | Answer in iter1 |
|---|---|---|
| D1 | provisional | SciLEx entities are minted (`coding/<DIM>/<value>`) and typed with LPWC classes. There is no LPWC IRI reuse or `skos:closeMatch` yet. |
| D2 | **taken** (iter1) | RML-Core + RML-FNML (FnO functions in Python), run by morph-kgc, then a SPARQL UPDATE refinement stage. See `mappings/README.md`. |
| D3 | **taken** (iter1) | OCDM agent roles: `pro:RoleInTime` + `oco:hasNext`, plus `sxv:position` (1-based). `bibo:authorList` is not used. |
| D4 | provisional (iter2) | The lossy SciLEx/Zotero name form `, Given Family` is repaired at conversion (`bib2json.py`, 451 names). Fixing the push in SciLEx is still recommended. |
| D5 | provisional | Collection items require citation key, one FaBiO type, title and a citation count, and have at most one DOI. Authorship is checked by CQs (GCQ3 / GCQ6), not by shapes (iter2). |
| D15 | provisional | Flat venues (`frbr:partOf` journal / proceedings / book; volume and issue as literals). |
| D23 | provisional | One SKOS concept per normalised value, with raw spellings as `skos:notation` / `skos:altLabel`. |
| D25 | provisional (iter2) | Every collection item is `lpwc:paper` plus one FaBiO type. A separate item superclass for software and web pages is still open and depends on UCC. |
| D39 | **taken** (iter10) | Reported results use the LPWC evaluation model (`lpwcp:hasEvaluation` → `lpwc:evaluation` → `lpwcp:hasEvaluationResult` → `lpwc:evaluationresult`), one evaluation per score. `lpwcp:metricValue` is an `xsd:decimal` in this profile (B2). Source: `prov:wasDerivedFrom` the reporting paper; reader: `prov:wasAttributedTo` the model; the person who kept it: an `oa:Annotation` (`oa:assessing`, body `sxv:Accepted` / `sxv:Corrected`) like the decisions on proposals (iter9). |
| D40 | provisional (iter10) | A named dataset version (dataset + version in a result) is a dataset of its own, `<dataset>/version/<v>`, `dcterms:isVersionOf` the dataset (which gets `lpwcp:hasVariant`); results on two versions are never merged. The dataset itself is the concept of the collection's LPWC `dataset` dimension, so results and grid codes meet. A version the grid declares in its `lineage` is that coded dataset instead (Re-TACRED of TACRED → `coding/DATASET/retacred`). Lineage between coded datasets is declared per dimension in the collection profile (`lineage`: `revisionOf` → `prov:wasRevisionOf`, `derivedFrom` → `prov:wasDerivedFrom`, `sameAs` → `skos:exactMatch`; `sparql/03f`). |
| D41 | provisional (iter10) | Systems are `lpwc:model` concepts of `<base>model`, keyed like grid values (R-BERT = RBERT) and `skos:exactMatch` the value of the same key of a model / method dimension (PTM, MODEL, ARCHI); a generic name ("Ours", "Proposed model", "Baseline") is minted under its paper (`br/<key>/model/<name>`). The paper's own system is `lpwcp:introducedBy` the paper. Spellings that differ by more than case and punctuation (BERT-base / BERT) are not merged. |
| D42 | provisional (iter10) | Fields SciLEx Annotator records but the bundle does not export yet (task, table kind, caption, row / column labels, raw cell) are mapped when present (`lpwcp:hasTask`, `sxv:tableKind`, `sxv:source*`), so the profile needs no change when SciLEx adds them (request SX-25). Best-score questions keep to main tables. |
| D38 | **taken** (iter6) | An implication rule of a grid is `sxv:implies` (⊑ `skos:semanticRelation`), not `skos:broader`: a premise is a step that requires the value, not a kind of it. A rule is satisfied by the required value or any narrower one (`skos:broader*`). Violations: GCQ61. |

### 10.b Requirement status

| ID | Status | Iter | Evidence / remaining work |
|---|---|---|---|
| UCR1 | partial | 1–2 | BibLaTeX parsed generically. iter2 adds BibTeX name rules and multi-valued ISSN / ISBN. `annotation`, `version` and `institution` are not mapped. |
| UCR2 | partial | 1–3 | `software` → `fabio:ComputerProgram`, `online` → `fabio:WebContent`. UCC is mapped (iter3, `rdf_data/goblin-wg11-survey.ttl`); software versions as `prism:versionIdentifier`. No licence. |
| UCR3 | partial | 1–6 | One collection profile per collection (`mappings/collections/*.json`) with a JSON Schema and SciLEx's reference grammar `_scilex-defaults.json` (iter4). iter6: the grid declaration types values (`values`) and states hierarchy and rules (`broader`, `implies`). Questions per dimension are optional and filled for one dimension only. |
| UCR15 | partial | 4 | Zotero sub-collections → `dcat:Dataset` + `void:subset`, papers `void:inDataset` (RML, iter4). Required sub-corpora and PRISMA per sub-corpus: SR7, SR15. |
| IR4 | partial | 4 | `03b-note-lines.ru`: `Archive ID:`, `PDF URL:`, `Papers with Code:`, `HF URL:`, `OpenAlex:`. Not evaluated. |
| IR5 | partial | 4 | Zotero collections as sub-corpora (see UCR15). The link to the collect run is not modelled. |
| CFG1 | partial | 4 | Configuration hash only (`{{CONFIG_HASH}}`, `05-dataset.ru`). Full configuration: SR3. |
| CFG6 | partial | 4 | `prov:SoftwareAgent` with the SciLEx version (`{{GENERATOR}}`). |
| LR5 | partial | 4 | Dataset `dcterms:creator` / `prov:wasAttributedTo` the review owner's ORCID iD (`{{CREATOR}}`). Per-paper manual additions: SR12. |
| UCR4 | partial | 1, 6 | iter6: value types declared per dimension (`sxv:valueType`); binary, count and magnitude values typed in `rdf:value`; values outside the declaration typed `sxv:OutOfGridValue` (`gcq51-grid-dimensions`, `out-of-grid-value` shape). Open values are not reconciled with external entities yet. |
| UCR5 | done | 1 | `unknown` / `not-specified` / `none` keys. `gcq53-value-states`. |
| UCR7 | partial | 1 | `coding/WORKFLOW` scheme for UCD (`ucd-workflow-exclusion`). There is no shared status scheme. |
| UCR10 | partial | 1 | UCD manual `TASK / DATASET / PTM / ARCHI` lifted to LPWC. The annotation origin is not recorded. |
| UCR11 | partial | 1 | `note` citation dict parsed into `cito:cites`. Other `note` patterns, `annotation`, `series` and `rights` are not parsed. |
| UCR20 | done | 1–2, 6 | Rules declared in the profile (`implies`, `broader` → `sxv:implies`, `skos:broader`, D38). `gcq61-implication-violations`: 127 (paper, rule) pairs in UCD, the same as `ucd-task-implication`. |
| UCR21 | partial | 1–2 | Members (`lpwc:paper`) vs. cited-only works (GCQ62). The expansion (direction, hops) is not recorded. |
| UCR24 | partial | 1 | UCD specific CQs reproduce the review's counts. They are not linked to claims. |
| IR1 | partial | 1 | BibTeX entry type → FaBiO (`sxfn:fabioType`). Zotero item types not covered. |
| IR2 | partial | 1 | The UCD fields are mapped in `mappings/rml/`. There is no field-level crosswalk table. |
| IR3 | partial | 1 | Prefixed tags → SKOS concepts + LPWC lifting. |
| IR6 | done | 1 | RML + FnO + SPARQL UPDATE in `mappings/` (D2). |
| LR7 | partial | 1–4 | `dcat:Dataset` + `prov:wasDerivedFrom` (`05-dataset.ru`); iter4 adds the generating activity and `dcterms:conformsTo` the profile version. No version series or stage: SR11. |
| LR8 | partial | 1 | Paper IRIs come from citation keys, which are stable within one library. The DOI policy (§6.b) is open. |
| LR10 | partial | 1 | C4O `GlobalCitationCount` with a source. It is not dated per snapshot. |
| KR5 | partial | 1 | Coding-value variants are kept as `skos:altLabel`. Metadata keywords are not covered. |
| AR2 | partial | 1 | One SKOS scheme per dimension (`coding/<DIM>`), every value with its raw `skos:notation` (iter2). No value types or questions. |
| AR3 | partial | 6 | One `oa:Annotation` per code (`annotation` shape, `gcq37-annotated-papers`). `dcterms:creator` and `dcterms:created` wait for the survey bundle (SR8). |
| VR1 | partial | 1, 8 | `frbr:partOf` a typed venue (`fabio:Journal` / `AcademicProceedings` / `Book` / `BookSeries`); iter8: conference papers also `bibo:presentedAt` their edition. Preprint servers are not typed. |
| VR4 | partial | 8 | Series (`lpwc:conference`) → edition (`bibo:Conference`: year, place) → papers and proceedings (`bibo:presentedAt`). Workshops are not told from conferences; edition dates are years only. `gcq11-conference-editions`. |
| VR5 | partial | 8 | `lpwc:conference` is the series level (`lpwcp:hasConference`). Not yet aligned to the LPWC conference IRIs, and spelling variants of a series (ACL / Annual Meeting of the ACL) are not merged. |
| VR9 | partial | 3, 8 | `series` names → `fabio:BookSeries`; iter8: book series exported as journals retyped from `mappings/alignments/book-series-issn.json`. |
| GCQ11 | partial | 8 | `gcq11-conference-editions` (editions per series); no match with LPWC conference IRIs yet. |
| VR2 | partial | 1–2, 7 | Journal name + ISSNs (one identifier per value, normalised, on the journal). iter7: journals known only by an ISSN take their name from the survey bundle (`venues`, `dcterms:source` the bundle): 217 → 13 untitled. No publisher or abbreviation on the journal. |
| SR1 | partial | 5, 7 | Reference bundle writer `scripts/survey_bundle.py` (config, queries, sources, aggregation, scores, iter7 `venues`); only `venues` is mapped (`rml/survey-venues.rml.ttl`); iter9 maps the workflow parts and iter10 the `results` part (not evaluated). No bundle JSON Schema yet. |
| VR6 | partial | 1 | Venue IRIs are slugs of the name, so they are deduplicated within one library. |
| CR5 | partial | 1, 10 | `DATASET_CREATED` → `lpwcp:introducedBy` (`ucd-scq2.11-datasets-created`). iter10: the paper's own system in a reported result is `lpwcp:introducedBy` the paper. |
| NFR1 | done | 1 | No domain-specific term in the ontology. The UCD grid lives in data, specific shapes and specific CQs only. |
| NFR2 | done | 2 | All 210 collection items are `lpwc:paper`, and LPWC IRIs are reused unchanged. |
| NFR3 | done | 1 | 78 reused terms, 2 `sxv:` terms. |
| NFR5 | done | 1 | `sxv:position` and `sxv:eventPlace` have label, comment, isDefinedBy, domain and range. |
| NFR6 | partial | 1 | `owl:versionIRI` is set. The w3id namespace does not resolve yet. |
| NFR7 | partial | 1–2 | X-DigCheck shapes 21 / 24. The 3 failures are source-data warnings. OWL 2 DL consistency is not checked. |
| NFR8 | partial | 1 | Crosswalk in `mappings/`. No round-trip test. |
| GCQ1 | done | 1 | `gcq01-papers` (210 rows) |
| GCQ2 | done | 1 | `gcq02-papers-per-year` (19) |
| GCQ3 | done | 1 | `gcq03-authors` (6) |
| GCQ5 | done | 1 | `gcq05-internal-citations` (213) |
| GCQ7 | done | 1 | `gcq07-most-cited` (20). The relevance-score part waits for UCA. |
| GCQ8 | done | 2 | `gcq08-venues` |
| GCQ14 | partial | 1 | Specific only: `ucd-scq1.8-systematic-surveys`. |
| GCQ15 | partial | 1 | Datasets only: `ucd-scq2.11-datasets-created`. |
| GCQ17 | done | 1 | `gcq17-paper-tasks` (206) |
| GCQ18 | done | 2 | `gcq18-paper-methods-models` |
| GCQ19 | done | 1, 10 | `gcq19-paper-datasets` (126 in iter8). iter10: "evaluated on" from the reported results, else the coded datasets flagged "coded as used". |
| UCR22 | partial | 10 | Lineage declared in the grid (`lineage`, `sparql/03f`): in UCD, TACREV and Re-TACRED revise TACRED, Re-DocRED revises DocRED, FewRel 2.0 derives from FewRel, Fewrel2 = Fewrel2.0 (5 triples in `re-slr.ttl`). Versions named in results: the declared dataset, else a version node (`dcterms:isVersionOf`, D40). `gcq63-dataset-versions`, `ucd-scq4.2-mixed-versions`. The NYT family (NYT, NYT10, NYT11) is left to the review team: "NYT" is ambiguous in the codes. Not evaluated. |
| UCR23 | partial | 10 | `rml/survey-results.rml.ttl` + `sparql/03e-results.ru`: kept results as LPWC evaluations with dataset version, split, setting, metric, numeric value, source paper, own vs. third-party system, reader model and keeper (D39). Shapes `evaluation`, `evaluation-result`. Systems reconciled with the grid (D41); task, table kind and table context mapped when exported (D42, SX-25); scale check `gcq78-score-scale`. Training use of a dataset is not recorded by SciLEx (GCQ64). Not evaluated. |
| GCQ63 | partial | 10 | `gcq63-dataset-versions`: declared lineage and versions named in results, with results and coding papers per dataset. Not evaluated. |
| GCQ64 | partial | 10 | `gcq64-dataset-uses`: evaluated on / introduced / coded as used. **Training use has no source**: SciLEx extracts evaluation scores only, and the UCD `DatasetSplit` dimension says how a dataset was split, not what a paper trained on. Needs a grid dimension or an extraction (SX-25). Not evaluated. |
| GCQ76 | partial | 10 | `gcq76-reported-results`. Built and tested on a local test bundle; not evaluated. |
| GCQ77 | partial | 10 | `gcq77-best-results` (main tables only when the table kind is given). Built and tested on a local test bundle; not evaluated. |
| GCQ78 | partial | 10 | `gcq78-score-scale`. Built and tested on a local test bundle; not evaluated. |
| GCQ37 | partial | 6 | `gcq37-annotated-papers`: annotated vs. unannotated papers. The annotator is unknown until the survey bundle (SR8). |
| GCQ51 | done | 6 | `gcq51-grid-dimensions`: value type, values and out-of-grid values per dimension. Prefix variants are in the profile only. |
| GCQ4 | done | 7 | `gcq04-abstract-link-oa` (aggregate aliases fixed in iter6–7; failed in iter3–iter5). |
| GCQ52 | done | 2, 6 | `gcq52-uninterpretable-tags`; iter6 adds the values outside their dimension's declaration. |
| GCQ53 | done | 1 | `gcq53-value-states` (96) |
| GCQ54 | partial | 1 | Specific only: `ucd-workflow-exclusion`. |
| GCQ61 | done | 6 | `gcq61-implication-violations` (general; rules from the grid declaration). |
| GCQ62 | done | 2 | `gcq62-members-vs-cited`. Exclusions are covered by GCQ28. |
| GCQ6 | done | 2 | `gcq06-coauthors` |

### 10.c Iteration plan (updated for iter10)

| Iter | Type | Goal | Driven by |
|---|---|---|---|
| 1 | graphlet | Baseline: UCD → RDF (OCDM / SPAR + LPWC + SKOS coding). | — |
| 2 | correction | **Done.** Shapes written for X-DigCheck's evaluation. Name / publisher / ISSN defects fixed. Specific CQs scored. GCQ6 / 8 / 18 / 52 / 62. | iter1 report |
| 3 | mapping | **Done** (evaluated 2026-11-12). UCA, UCB and UCC mapped with the same pipeline; one collection profile per collection. | UCR1–UCR13, UCR2 |
| 4 | mapping | **Done** (evaluated 2026-11-12). SciLEx integration: declared interfaces (placeholders, collection-profile schema, `_scilex-defaults`), note lines, sub-corpora, minimal provenance. See `../../iter4/ITERATION.md`. | A1–A7, IR3–IR6, NFR6, NFR8 |
| 5 | mapping + new graphlet | **Step 1 done** (iter4 regressions fixed); the rest waits for SciLEx's bundle (SX-1). Complete survey record: survey bundle, protocol (configuration, criteria), decisions (exclusion, screening), team and agreement, journal, acquisition, metrics, enrichment, PRISMA, disclosure levels, restore. It absorbs the former iter5 (annotation provenance) where an annotator is known (D33). | §5septies SR1–SR21, AR4–AR6, LR1–LR10, CFG1–CFG8, UCR15–UCR19 |
| 6 | extension | **Done (2026-11-12).** Grid declaration with value types and `skos:broader` implication rules (former iter4 goal). Split `LINEARIZEDGRAPH_BIN`. Full `oa:Annotation` for every code (AR3). | UCR3, UCR4, UCR20, D22, AR3 |
| 7 | mapping | **Done (2026-11-12).** Venue names from the survey bundle (`venues` part) for journals known only by an ISSN (SciLEx push writes the ISSN into *Series*). | VR2, SR1, iter6 report |
| 8 | new graphlet | **Done (2026-11-12).** Venue chain (series / edition / proceedings; fixes the "Findings 2021" event warning; book series written as journals, chapters exported as `@article`). | VR3–VR5, VR9, iter2 and iter7 reports |
| 9 | mapping | **Built (2026-11-18), not evaluated.** Workflow provenance from the survey bundle: campaigns, automatic proposals and decisions, who set each code, validation, screening, exclusions, journal. | AR1, AR3, AR9, AR12, AR13, LR1, LR5, LR6, UCR6, UCR17 |
| 10 | mapping | **Built (2026-12-02), not evaluated.** Reported results (`results` part): LPWC evaluations with dataset versions, numeric scores, source, reader and keeper; dataset lineage in the grid declaration; systems reconciled with the grid; optional task and table context (SX-25). Waits for a SciLEx release with kept results for X-DigCheck. | UCR22, UCR23, B2, GCQ19, GCQ63, GCQ64, GCQ76–78, SCQ4.1–4.6 |
| 11 | correction | Venue alignment (former iter9 plan): merge series spellings (acronym, DBLP key), match `lpwc:conference` to LPWC IRIs, tell *Findings* from events, publisher city vs. event place. | VR5, VR6, iter8 report |
