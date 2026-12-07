# ORSD progress / to-do list (derived)

Generated from `requirements.md` §10 (status after iteration 1) with `python scripts/orsd_todo.py iterations/iter1`. **Do not edit by hand**: change §10 of the ORSD and regenerate.

Legend: [x] done · [~] partial · [ ] to do · [-] deferred

## Progress

| Group | done | partial | to do | deferred | total | progress |
|---|---:|---:|---:|---:|---:|---|
| Use-case requirements (§4bis) | 1 | 10 | 14 | 0 | 25 | ██░░░░░░░░ 24% |
| Interoperability (§5) | 1 | 3 | 4 | 0 | 8 | ███░░░░░░░ 31% |
| Collection lifecycle (§5bis) | 0 | 3 | 7 | 0 | 10 | ██░░░░░░░░ 15% |
| Keywords (§5ter) | 0 | 1 | 4 | 0 | 5 | █░░░░░░░░░ 10% |
| Annotation (§5ter) | 0 | 1 | 12 | 1 | 14 | ░░░░░░░░░░ 4% |
| Venues (§5quater) | 0 | 3 | 6 | 0 | 9 | ██░░░░░░░░ 17% |
| Contribution categories (§5quinquies) | 0 | 1 | 6 | 0 | 7 | █░░░░░░░░░ 7% |
| Configuration (§5sexies) | 0 | 0 | 9 | 0 | 9 | ░░░░░░░░░░ 0% |
| Non-functional (§6.a) | 3 | 4 | 1 | 0 | 8 | ██████░░░░ 62% |
| General CQs (§6.d) | 8 | 8 | 49 | 0 | 65 | ██░░░░░░░░ 18% |
| **All** | **13** | **34** | **112** | **1** | **160** | 19% (done + ½ partial) |

## Next: partially met

- [~] **UCR1** — BibLaTeX parsed generically (`scripts/bib2json.py`). Name parsing is incomplete (iter1 SHACL D1). `annotation`, `version` and `institution` are not mapped. _(since iter 1)_
- [~] **UCR2** — `software` → `fabio:ComputerProgram`, `online` → `fabio:WebContent`. No licence or version. Untested until UCC is mapped. _(since iter 1)_
- [~] **UCR3** — The UCD grid is hard-coded in `mappings/functions/scilex_udfs.py`. It needs a grid declaration (D22). _(since iter 1)_
- [~] **UCR4** — All values are SKOS concepts. Booleans and orders of magnitude are not typed literals. _(since iter 1)_
- [~] **UCR7** — `coding/WORKFLOW` scheme for UCD (`ucd-workflow-exclusion`). There is no shared status scheme. _(since iter 1)_
- [~] **UCR10** — UCD manual `TASK / DATASET / PTM / ARCHI` lifted to LPWC. The annotation origin is not recorded. _(since iter 1)_
- [~] **UCR11** — `note` citation dict parsed into `cito:cites`. Other `note` patterns, `annotation`, `series` and `rights` are not parsed. _(since iter 1)_
- [~] **UCR20** — `ucd:TaskImplicationShape` (SHACL). Not yet expressed as `skos:broader` in a grid declaration. _(since iter 1)_
- [~] **UCR21** — Cited-only works are minimal `fabio:Expression`s without `dcterms:identifier`. The expansion is not recorded. _(since iter 1)_
- [~] **UCR24** — UCD specific CQs reproduce the review's counts. They are not linked to claims. _(since iter 1)_
- [~] **IR1** — BibTeX entry type → FaBiO (`sxfn:fabioType`). Zotero item types not covered. _(since iter 1)_
- [~] **IR2** — The UCD fields are mapped in `mappings/rml/`. There is no field-level crosswalk table. _(since iter 1)_
- [~] **IR3** — Prefixed tags → SKOS concepts + LPWC lifting. _(since iter 1)_
- [~] **LR7** — Minimal `dcat:Dataset` + `prov:wasDerivedFrom` (`05-dataset.ru`). _(since iter 1)_
- [~] **LR8** — Paper IRIs come from citation keys, which are stable within one library. The DOI policy (§6.b) is open. _(since iter 1)_
- [~] **LR10** — C4O `GlobalCitationCount` with a source. It is not dated per snapshot. _(since iter 1)_
- [~] **KR5** — Coding-value variants are kept as `skos:altLabel`. Metadata keywords are not covered. _(since iter 1)_
- [~] **AR2** — One SKOS scheme per dimension (`coding/<DIM>`). No value types or questions. _(since iter 1)_
- [~] **VR1** — `frbr:partOf` a typed venue (`fabio:Journal` / `AcademicProceedings` / `Book`). _(since iter 1)_
- [~] **VR2** — Journal name + ISSN. Multi-valued ISSN fields are not split (iter1 SHACL D4). No publisher. _(since iter 1)_
- [~] **VR6** — Venue IRIs are slugs of the name, so they are deduplicated within one library. _(since iter 1)_
- [~] **CR5** — `DATASET_CREATED` → `lpwcp:introducedBy` (`ucd-scq2.11-datasets-created`). _(since iter 1)_
- [~] **NFR2** — LPWC IRIs are reused unchanged. Only 206 / 210 items are `lpwc:paper`. _(since iter 1)_
- [~] **NFR6** — `owl:versionIRI` is set. The w3id namespace does not resolve yet. _(since iter 1)_
- [~] **NFR7** — X-DigCheck shapes 10 / 24 (`../validation/shacl_validation_results/`). _(since iter 1)_
- [~] **NFR8** — Crosswalk in `mappings/`. No round-trip test. _(since iter 1)_
- [~] **GCQ8** — Data present (journal, volume, ISSN). No CQ yet. _(since iter 1)_
- [~] **GCQ14** — Specific only: `ucd-scq1.8-systematic-surveys`. _(since iter 1)_
- [~] **GCQ15** — Datasets only: `ucd-scq2.11-datasets-created`. _(since iter 1)_
- [~] **GCQ18** — Data present (`hasModel`, `hasMethod`). No general CQ. _(since iter 1)_
- [~] **GCQ52** — `coding/UNPARSED` scheme + `ucd:InterpretableTagShape`. No CQ. _(since iter 1)_
- [~] **GCQ54** — Specific only: `ucd-workflow-exclusion`. _(since iter 1)_
- [~] **GCQ61** — `ucd:TaskImplicationShape`. No CQ. _(since iter 1)_
- [~] **GCQ62** — Members (`dcterms:identifier`) vs. cited-only. Exclusions are not recorded. _(since iter 1)_

## Use-case requirements (§4bis)

- [~] **UCR1** BibLaTeX input (Zotero / Better BibTeX export) is supported, not only SciLEx BibTeX: date, journaltitle, booktitle, eventtitle,…  
  ↳ BibLaTeX parsed generically (`scripts/bib2json.py`). Name parsing is incomplete (iter1 SHACL D1). `annotation`, `version` and `institution` are not mapped.
- [~] **UCR2** Items are not only papers: software, online resources (websites, docs), collections, reports, unpublished work are first-class …  
  ↳ `software` → `fabio:ComputerProgram`, `online` → `fabio:WebContent`. No licence or version. Untested until UCC is mapped.
- [~] **UCR3** Per-collection tag grammar: each collection declares, in a machine-readable grid declaration (mappings/), its prefixes → dimens…  
  ↳ The UCD grid is hard-coded in `mappings/functions/scilex_udfs.py`. It needs a grid declaration (D22).
- [~] **UCR4** Typed dimension values: closed categorical (SKOS concept), open categorical creating reconcilable entities (Tool, Ontology, DAT…  
  ↳ All values are SKOS concepts. Booleans and orders of magnitude are not typed literals.
- [x] **UCR5** Absence vs. uncertainty: distinguish *none / not applicable* (None, Absent), *unknown to the annotator* (?, Unknown) and *not s…  
  ↳ `unknown` / `not-specified` / `none` keys. `gcq53-value-states`.
- [ ] **UCR6** Annotator attribution from tags: assignment tags (ANNOT:CR) and annotator-scoped prefixes (UNIBO-CR, UEDIN-SB, FFDS-JS = instit…
- [~] **UCR7** Workflow / screening status tags (WF_ToCheck, TOCKECH, DONE, WF_Stub, WF_ToAdd, WF_DeleteCandidate, TO_EXCLUDE?, OutOfScope, ST…  
  ↳ `coding/WORKFLOW` scheme for UCD (`ucd-workflow-exclusion`). There is no shared status scheme.
- [ ] **UCR8** Acquisition tags (SciLexCollected, ManuallyAdded) map to acquisition methods (LR3).
- [ ] **UCR9** Described entities and their links: an item can *describe* an entity (tool, methodology, quality approach, resource — KE_ID:T:E…
- [~] **UCR10** Same prefix, different origin: TASK, DATASET, PTM, ARCHI are PwC enrichment in UCA but manual annotations in UCD; the grid decl…  
  ↳ UCD manual `TASK / DATASET / PTM / ARCHI` lifted to LPWC. The annotation origin is not recorded.
- [~] **UCR11** Overloaded fields are parsed by pattern: note (Python-dict citation data {'citing_dois', 'cited_dois', 'nb_cited', 'nb_citation…  
  ↳ `note` citation dict parsed into `cito:cites`. Other `note` patterns, `annotation`, `series` and `rights` are not parsed.
- [ ] **UCR12** Free-text tags and comments (e.g. "Full paper behind paywall", "useful for data capture") become comments (oa:commenting) on th…
- [ ] **UCR13** Raw and curated collections alike: a raw SciLEx export (UCA) and a curated library (UCB–UCD) are both valid inputs; the snapsho…
- [ ] **UCR14** A query is the unit (keyword combination × year × API); runs group queries; a collection can have phases (e.g. tertiary study, …
- [ ] **UCR15** Sub-corpora by contribution category (§5quinquies) are first-class and map to Zotero sub-collections; PRISMA counts are compute…
- [ ] **UCR16** The annotation target can be a paper in a role (paper-as-model, paper-as-dataset), so one paper can carry two annotation sets w…
- [ ] **UCR17** Selection criteria are entities (ID, text, scope = sub-corpora, threshold, external source and edition, exceptions); every incl…
- [ ] **UCR18** A grid dimension states its question, value type, applicable sub-corpora, origin (manual / derived from enrichment); grids and …
- [ ] **UCR19** Annotation campaigns have types (pilot, cross-annotation, full annotation, consolidation, audit), a sample (with sampling metho…
- [~] **UCR20** Grid values can form a hierarchy with implication rules (RI ⊂ RC ⊂ RE; NER ⊂ RE) expressed in the grid (SKOS broader) and check…  
  ↳ `ucd:TaskImplicationShape` (SHACL). Not yet expressed as `skos:broader` in a grid declaration.
- [~] **UCR21** The KG distinguishes collection members from cited-only papers (and excluded ones), and records how the network was expanded (d…  
  ↳ Cited-only works are minimal `fabio:Expression`s without `dcterms:identifier`. The expansion is not recorded.
- [ ] **UCR22** Dataset lineage: datasets can be versions / corrections / extensions / translations of other datasets (prov:wasRevisionOf, prov…
- [ ] **UCR23** Evaluation results (LPWC evaluation / evaluationresult) carry their source (PwC, a survey, the paper itself), the dataset versi…
- [~] **UCR24** Survey claims are backed by queries: a claim can reference the (specific) CQ and the snapshot that produce its number, so count…  
  ↳ UCD specific CQs reproduce the review's counts. They are not linked to claims.
- [ ] **UCR25** Post-review additions (with reason "reviewer suggestion") and duplicate detection / merge decisions are recorded like other acq…

## Interoperability (§5)

- [~] **IR1** Every Zotero item type and BibTeX entry type produced by SciLEx maps to exactly one profile class (table 5.b).  
  ↳ BibTeX entry type → FaBiO (`sxfn:fabioType`). Zotero item types not covered.
- [~] **IR2** Every Zotero field and BibTeX field produced by SciLEx maps to one profile property, or is explicitly declared *not mapped* wit…  
  ↳ The UCD fields are mapped in `mappings/rml/`. There is no field-level crosswalk table.
- [~] **IR3** Prefixed tags/keywords (TASK:, PTM:, ARCHI:, DATASET:, FRAMEWORK:, GITHUB_STARS:, CITED_BY_DATASET:, CITAT:, QUALI_SCORE:, Have…  
  ↳ Prefixed tags → SKOS concepts + LPWC lifting.
- [ ] **IR4** Values that Zotero can only hold in extra (Archive ID:, PDF URL:, Papers with Code:) follow a fixed Key: value line syntax and …
- [ ] **IR5** The Zotero collection an item is pushed to corresponds to the profile's collection run.
- [x] **IR6** The crosswalks are machine-readable (in mappings/, e.g. a SKOS/SSSOM table or RML/YARRRML) and are the single source used by th…  
  ↳ RML + FnO + SPARQL UPDATE in `mappings/` (D2).
- [ ] **IR7** Known lossy steps are documented and, where possible, removed: bookSection → journalArticle on Zotero push; authors written to …
- [ ] **IR8** Round-trip test: record → BibTeX → RDF and record → Zotero → RDF give the same graph, up to the documented losses.

## Collection lifecycle (§5bis)

- [ ] **LR1** A collection (scilex:Collection, the long-lived corpus) is distinct from the activities that feed it (scilex:CollectRun, scilex…
- [ ] **LR2** A collect run records its start/end time, its mode (initial, resumed, incremental with since date), the query configuration use…
- [ ] **LR3** Every paper records how it entered the corpus (scilex:acquisitionMethod: api-collect / snowball-backward / snowball-forward / m…
- [ ] **LR4** A snowballing round records its direction (backward / forward / both), its depth (snowball_depth), its seed papers, and the cit…
- [ ] **LR5** A manual addition records who added the paper (prov:wasAssociatedWith a foaf:Person / prov:Agent), when, and through which chan…
- [ ] **LR6** Papers removed (filtered out, rejected at screening, deleted in Zotero) are recorded as an exclusion with stage and reason, rat…
- [~] **LR7** A KG snapshot can be produced after any pipeline stage. Each snapshot is a dataset (dcat:Dataset / prov:Entity, void:Dataset) w…  
  ↳ Minimal `dcat:Dataset` + `prov:wasDerivedFrom` (`05-dataset.ru`).
- [~] **LR8** Snapshots are cumulative and comparable: the same paper keeps the same IRI across snapshots and runs (IRI policy §6.b), so two …  
  ↳ Paper IRIs come from citation keys, which are stable within one library. The DOI policy (§6.b) is open.
- [ ] **LR9** Snapshot validation is stage-aware: fields that only exist after a stage (e.g. PwC links, relevance score, screening decision) …
- [~] **LR10** Per-paper values that change over time (citation counts, GitHub stars, scores) are attached to the snapshot/date they were obse…  
  ↳ C4O `GlobalCitationCount` with a source. It is not dated per snapshot.

## Keywords (§5ter)

- [ ] **KR1** Every keyword records its origin (search, bonus, metadata + which API, enrichment, suggestion, annotation) — no undifferentiate…
- [ ] **KR2** Search keywords are modelled as part of the query: keyword groups, their boolean logic (OR inside a group, AND between groups),…
- [ ] **KR3** Each paper records which search terms retrieved it (and through which API/run), and which bonus terms it matched.
- [ ] **KR4** Metadata keywords keep the source API and, when given, the vocabulary they come from (e.g. S2 fields of study, OpenAlex concept…
- [~] **KR5** Keywords can be normalised/aligned (skos:Concept with skos:altLabel, skos:closeMatch to Wikidata / OpenAlex / LPWC tasks) witho…  
  ↳ Coding-value variants are kept as `skos:altLabel`. Metadata keywords are not covered.

## Annotation (§5ter)

- [ ] **AR1** An annotation campaign has a title, a period, a coordinator, participants (prov:Agent / foaf:Person), the collection or snapsho…
- [~] **AR2** The annotation scheme declares its dimensions and allowed values (SKOS concept scheme per dimension, e.g. INCLUSION: include / …  
  ↳ One SKOS scheme per dimension (`coding/<DIM>`). No value types or questions.
- [-] **AR3** Each label is an annotation (W3C Web Annotation oa:Annotation): target = the paper, body = a value of a dimension, dcterms:crea…  
  ↳ Plain `dcterms:subject` links. `oa:Annotation` is planned as a new-graphlet iteration (10.c).
- [ ] **AR4** Several annotators can label the same paper on the same dimension; disagreements are kept, not overwritten.
- [ ] **AR5** An optional adjudicated / consensus value is distinguished from individual labels and linked to the annotations it resolves (pr…
- [ ] **AR6** Agreement measures (e.g. Cohen's / Fleiss' κ, Krippendorff's α, % agreement) are recorded per campaign and dimension, with the …
- [ ] **AR7** Annotation labels round-trip with Zotero tags (DIM:value, author of the tag = annotator when available) and BibTeX keywords, pe…
- [ ] **AR8** Annotations are domain-agnostic: a domain extension (e.g. chdo-lpwc) supplies its own schemes, not new annotation classes.
- [ ] **AR9** Annotators can be people or software. Automatic annotators (prov:SoftwareAgent) include the LLM relevance screening (OpenRouter…
- [ ] **AR10** Manual and automatic annotations use the same model (oa:Annotation), so they can be compared (e.g. agreement between LLM screen…
- [ ] **AR11** Enrichment statements are annotations too when they are uncertain: a PwC task/method/dataset link or a metadata keyword can be …
- [ ] **AR12** Paper-level validation: a paper (its inclusion and/or its metadata) can be manually validated by a researcher; the validation r…
- [ ] **AR13** Annotations of annotations: any annotation (manual or automatic) can itself be the target of another annotation that validates,…
- [ ] **AR14** The current accepted value of a dimension for a paper can be derived from the annotation graph (latest validated / adjudicated …

## Venues (§5quater)

- [~] **VR1** Every paper has at most one publication venue of a typed kind: journal (bibo:Journal / fabio:Journal), conference proceedings (…  
  ↳ `frbr:partOf` a typed venue (`fabio:Journal` / `AcademicProceedings` / `Book`).
- [~] **VR2** Journals carry name, abbreviation, ISSN / eISSN, publisher and external IDs (OpenAlex source, Wikidata, DBLP journal key, ISSN-…  
  ↳ Journal name + ISSN. Multi-valued ISSN fields are not split (iter1 SHACL D4). No publisher.
- [ ] **VR3** The issue chain is explicit when known: journal → volume → issue → article (fabio:JournalVolume, fabio:JournalIssue, frbr:partO…
- [ ] **VR4** Conferences are split into series (ACL), edition / event (ACL 2023: year, place, dates — bibo:Conference / schema:Event), and p…
- [ ] **VR5** lpc:conference is aligned to the series level (skos:closeMatch / owl:sameAs per instance, matched via DBLP URL or acronym); lpp…
- [~] **VR6** Venue identity is stable and deduplicated across APIs and runs: the same journal named differently by S2, OpenAlex and DBLP res…  
  ↳ Venue IRIs are slugs of the name, so they are deduplicated within one library.
- [ ] **VR7** Venue rankings (CORE rank, SJR quartile/score) are attached to the venue (series for CORE, journal for SJR) with the ranking ed…
- [ ] **VR8** Venue data round-trips with Zotero (publicationTitle, conferenceName, proceedingsTitle, ISSN, ISBN, series) and BibTeX (journal…
- [ ] **VR9** The series-literal clash is fixed: series → bibo:series (or a series entity), never a literal dcterms:isPartOf.

## Contribution categories (§5quinquies)

- [ ] **CR1** A paper can have zero, one or several contribution categories, independent of its bibliographic type (no rdf:type mixing: scile…
- [ ] **CR2** The categories form a SKOS hierarchy (e.g. review > systematic-review, meta-analysis, survey; benchmark ⊑ dataset?) that domain…
- [ ] **CR3** Categories are aligned with external vocabularies: FaBiO (fabio:ReviewArticle, …), Semantic Scholar publicationTypes, OpenAlex …
- [ ] **CR4** Each category assignment records its origin, like any annotation (§5ter): source API metadata (e.g. S2 Review), derived from LP…
- [~] **CR5** When a paper introduces a dataset, benchmark, model or tool, the category is linked to the introduced entity (lpp:introducedBy …  
  ↳ `DATASET_CREATED` → `lpwcp:introducedBy` (`ucd-scq2.11-datasets-created`).
- [ ] **CR6** SciLEx aggregation keeps the raw API type information (S2 publicationTypes, OpenAlex type, PubMed type) instead of only the col…
- [ ] **CR7** Categories round-trip with Zotero / BibTeX as prefixed tags / keywords (e.g. CONTRIB:review, CONTRIB:dataset) *(to confirm pref…

## Configuration (§5sexies)

- [ ] **CFG1** A configuration (scilex:Configuration, ⊑ prov:Plan) is a first-class entity, versioned, with a content hash, linked to the coll…
- [ ] **CFG2** The KG stores the effective configuration (after defaults and migration, as scilex config show reports it), and for each value …
- [ ] **CFG3** The configuration is decomposed into sections mirroring scilex.yml (search, collect, filters, citations, ranking, LLM screening…
- [ ] **CFG4** Semantically important parameters are typed properties: search query (keyword groups and logic, years, APIs, since — reuses sci…
- [ ] **CFG5** All other keys are captured generically (scilex:Parameter: key path, value, datatype, default-or-set), so new SciLEx options ne…
- [ ] **CFG6** The SciLEx software version (and config schema version) used by each activity is recorded (prov:SoftwareAgent + version), as co…
- [ ] **CFG7** Secrets are never exported: nothing from keys.yml (API keys, Zotero key, e-mails) and no vpn credentials; the KG only records *…
- [ ] **CFG8** The original scilex.yml text can be attached (schema:text or a linked file + hash) so the configuration can be re-run exactly; …
- [ ] **CFG9** The llm_screening.topic (and the search keywords) are the closest thing to the review's research question; they are linked to t…

## Non-functional (§6.a)

- [x] **NFR1** General: no class or property is specific to a research domain; domain needs go to extensions (§2).  
  ↳ No domain-specific term in the ontology. The UCD grid lives in data, specific shapes and specific CQs only.
- [~] **NFR2** LPWC-compatible: a SciLEx-AP paper is an lpc:paper; LPWC IRIs are reused unchanged and LPWC data remains valid against the prof…  
  ↳ LPWC IRIs are reused unchanged. Only 206 / 210 items are `lpwc:paper`.
- [x] **NFR3** Reuse first: LPWC, BIBO, DCTERMS, FaBiO, FOAF, schema.org, PROV-O, SKOS before minting scilex: terms; every new term is linked …  
  ↳ 78 reused terms, 2 `sxv:` terms.
- [ ] **NFR4** Backward compatible with current SciLEx exports: every emitted IRI keeps working; changes go through owl:deprecated + replaceme…
- [x] **NFR5** Every scilex: term has rdfs:label, rdfs:comment, rdfs:isDefinedBy, and a domain/range or a node shape.  
  ↳ `sxv:position` and `sxv:eventPlace` have label, comment, isDefinedBy, domain and range.
- [~] **NFR6** Namespace https://w3id.org/scilex/vocab# resolves; the ontology has an owl:versionIRI.  
  ↳ `owl:versionIRI` is set. The w3id namespace does not resolve yet.
- [~] **NFR7** OWL 2 DL consistent; SHACL Core shapes that a real SciLEx export passes.  
  ↳ X-DigCheck shapes 10 / 24 (`../validation/shacl_validation_results/`).
- [~] **NFR8** Crosswalks of §5 live in mappings/ and are tested (IR6, IR8).  
  ↳ Crosswalk in `mappings/`. No round-trip test.

## General CQs (§6.d)

- [x] **GCQ1** What are the title, bibliographic type, year, venue and DOI of each paper in a collection?  
  ↳ `gcq01-papers` (210 rows)
- [x] **GCQ2** How many papers were published per year?  
  ↳ `gcq02-papers-per-year` (19)
- [x] **GCQ3** Who are the authors of a paper, in order?  
  ↳ `gcq03-authors` (6)
- [ ] **GCQ4** Which papers have an abstract, a PDF link, or are open access?
- [x] **GCQ5** Which papers of the collection cite each other?  
  ↳ `gcq05-internal-citations` (213)
- [ ] **GCQ6** Which authors co-authored papers in the collection?
- [x] **GCQ7** Which papers are the most cited, and the most relevant (relevance score)?  
  ↳ `gcq07-most-cited` (20). The relevance-score part waits for UCA.
- [~] **GCQ8** In which journal (volume, issue, ISSN, publisher) or proceedings / conference edition was a paper published?  
  ↳ Data present (journal, volume, ISSN). No CQ yet.
- [ ] **GCQ9** How many papers per venue and per venue type (journal / conference / workshop / preprint server)?
- [ ] **GCQ10** Which papers appeared in venues of a given rank (CORE, SJR), according to which ranking edition?
- [ ] **GCQ11** Which editions of a conference series are represented, and which LPWC conference do they match?
- [ ] **GCQ12** Which preprints have a later published version in a journal or proceedings?
- [ ] **GCQ13** What are the contribution categories of a paper (dataset, benchmark, model, review…), and where does each assignment come from?
- [~] **GCQ14** Which papers of the collection are reviews / surveys?  
  ↳ Specific only: `ucd-scq1.8-systematic-surveys`.
- [~] **GCQ15** Which datasets, benchmarks, models or tools are introduced by papers of the collection, and by which papers?  
  ↳ Datasets only: `ucd-scq2.11-datasets-created`.
- [ ] **GCQ16** How many papers per contribution category, per year?
- [x] **GCQ17** Which tasks does a paper address?  
  ↳ `gcq17-paper-tasks` (206)
- [~] **GCQ18** Which methods and models does a paper use?  
  ↳ Data present (`hasModel`, `hasMethod`). No general CQ.
- [x] **GCQ19** Which datasets / benchmarks is a paper evaluated on?  
  ↳ `gcq19-paper-datasets` (126)
- [ ] **GCQ20** What is the (official) code repository of a paper, its framework and stars?
- [ ] **GCQ21** Which LPWC resource corresponds to a paper, task, method or dataset?
- [ ] **GCQ22** For a given task, which papers of the collection address it, and which datasets are most used for it?
- [ ] **GCQ23** Which collect runs, snowballing rounds and manual additions fed a collection, in which order and with which settings?
- [ ] **GCQ24** How did a given paper enter the corpus (API collect, snowballing from which seed and direction, manual — by whom), and when?
- [ ] **GCQ25** From which source API(s), with which source identifier, and in which run was a paper retrieved?
- [ ] **GCQ26** How many papers did each API and each acquisition method contribute, before and after deduplication, and per snowballing depth?
- [ ] **GCQ27** Which papers were added by the last incremental run / last snowballing round?
- [ ] **GCQ28** Which papers were excluded, at which stage and why?
- [ ] **GCQ46** Which configuration (version, SciLEx version) was in force for each run / pipeline stage of a collection?
- [ ] **GCQ47** What were the search, filter, ranking, LLM-screening and enrichment settings of a collection, and which were set by the user vs…
- [ ] **GCQ48** What changed in the configuration between two runs or two snapshots?
- [ ] **GCQ49** Which papers would be affected by a given setting (e.g. excluded by the item-type whitelist, cut by max_papers, below the LLM t…
- [ ] **GCQ29** Which KG snapshots exist for a collection, at which pipeline stage and date?
- [ ] **GCQ30** Which papers were added or removed between two snapshots?
- [ ] **GCQ31** How did a paper's citation count (or other time-varying value) evolve across snapshots?
- [ ] **GCQ32** Which search keyword groups (and boolean logic), years and APIs did each collect run use?
- [ ] **GCQ33** Which search / bonus terms retrieved or matched a given paper?
- [ ] **GCQ34** What are the most frequent keywords, by origin (metadata per source API, enrichment, search)?
- [ ] **GCQ35** Which keywords are suggested for the collection and absent from its query?
- [ ] **GCQ36** Which annotation campaigns exist for a collection, with which grid (dimensions, values, version) and which annotators?
- [ ] **GCQ37** Which papers were annotated by whom (person or software agent) in a campaign, and which remain unannotated?
- [ ] **GCQ38** On which papers and dimensions do annotators disagree, and what is the adjudicated value?
- [ ] **GCQ39** What is the inter-annotator agreement per dimension of a campaign, including between automatic and human annotators?
- [ ] **GCQ40** Which annotations were produced automatically, by which agent / version, with which confidence?
- [ ] **GCQ41** Which papers have been manually validated, by whom, for which scope, and which are still unvalidated?
- [ ] **GCQ42** Which annotations were validated, rejected or corrected (annotations of annotations), by whom, and what is the current accepted…
- [ ] **GCQ50** Which items of a collection are not papers (software, online resources, reports…), and with which licence / version?
- [ ] **GCQ51** Which grid dimensions does a collection use, with which value type, and which prefixes / variants map to each?
- [~] **GCQ52** Which tags of a collection could not be interpreted by its grid declaration (unknown prefix, unmapped value)?  
  ↳ `coding/UNPARSED` scheme + `ucd:InterpretableTagShape`. No CQ.
- [x] **GCQ53** For a dimension, how many papers have a value, *none*, *unknown*, or *not specified*?  
  ↳ `gcq53-value-states` (96)
- [~] **GCQ54** What is the workflow / screening status of each item (to check, done, stub, delete candidate, excluded, starred)?  
  ↳ Specific only: `ucd-workflow-exclusion`.
- [ ] **GCQ55** Which entities (tools, methodologies, resources…) are described by items of the collection, and how are they linked to each other?
- [ ] **GCQ56** Which phases and queries (keyword combination × year × API) make up a collection, and how many papers did each query return?
- [ ] **GCQ57** How many papers are in each sub-corpus at each stage (collected, after criteria, after impact filters, final) — the PRISMA flow…
- [ ] **GCQ58** Which selection criterion or exception included / excluded each paper, applied automatically or manually, by whom?
- [ ] **GCQ59** Which grid dimensions apply to which sub-corpus, in which grid / guideline version?
- [ ] **GCQ60** Which papers formed the sample of a cross-annotation study, and what is the agreement per dimension and sub-corpus?
- [~] **GCQ61** Which annotations violate the implication rules of the grid (e.g. RC without RE)?  
  ↳ `ucd:TaskImplicationShape`. No CQ.
- [~] **GCQ62** Which papers are collection members, which are only cited, and which were excluded?  
  ↳ Members (`dcterms:identifier`) vs. cited-only. Exclusions are not recorded.
- [ ] **GCQ63** Which datasets are versions, corrections or extensions of others, and which results were reported on which version?
- [ ] **GCQ64** For a paper, which datasets were used for training, for evaluation, introduced or extended?
- [ ] **GCQ65** Which query and snapshot produce a given number reported in a survey?
- [ ] **GCQ43** Which Zotero item type and BibTeX entry type correspond to a paper's class?
- [ ] **GCQ44** Which statements about a paper cannot be expressed in Zotero / BibTeX (lossy fields)?
- [ ] **GCQ45** Which Zotero tags of a paper correspond to LPWC entities, search terms, categories or annotations, and which are plain subjects?
