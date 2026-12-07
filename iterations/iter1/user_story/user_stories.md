# User stories — Iteration 1 (SciLEx-AP)

> Informal motivating scenarios upstream of the [ORSD](../orsd/requirements.md). Each story is
> grounded in one of the four test collections in [`../raw_data/`](../raw_data/) (UCA–UCD, ORSD
> §4bis) and traced to requirements and general competency questions (GCQ). Personas are roles,
> not real people. Draft, 2026-11-10, written with assistance from Claude Code — to be reviewed.
> For end-to-end narratives of SciLEx + SciLEx KG usage, see [usage_scenarios.md](usage_scenarios.md).

## Personas

| ID | Persona | Typical collection |
|---|---|---|
| P1 | **Review lead** — designs the search, owns the `scilex.yml`, writes the research questions and the annotation grid | all |
| P2 | **Annotator** — a researcher (possibly from a partner institution) who screens and labels papers in a shared Zotero library | UCB, UCC, UCD |
| P3 | **Survey author** — writes a survey/deliverable chapter from a curated collection (tables of tools, datasets, results) | UCA, UCC |
| P4 | **KG engineer** — converts collections to RDF, links them to LPWC / OpenAlex, publishes and validates them | all |
| P5 | **SciLEx developer** — maintains collectors, exporters and the RDF converter | all |

---

## US1 — Turn a raw SciLEx collection into a KG right away

**Use case:** UCA `8.4Tools` (503 items, not yet screened)

> *As a* review lead (P1), *I want* to export the raw output of a SciLEx collection as a KG
> immediately after collect and enrichment, *so that* I can explore what the 23 × 6 search matrix
> returned before investing in screening.

**Scenario.** The T8.4 search crossed 23 ML task terms (Semantic Segmentation, OCR, NER…) with 6
heritage domains (Cultural Heritage, Digital Humanities…). Before screening, the lead wants to see
which task × domain cells are well populated, which venues dominate and which papers are open access.

**Acceptance criteria**
- The KG states it is an `enriched`-stage snapshot (not screened) of the `8.4Tools` collection.
- Each paper knows which `Collect_KW1` × `Collect_KW2` terms retrieved it.
- ISSNs found in `series` land on the journal, not on a series; `rights: open_access` becomes an OA status, not a licence.
- Citation data hidden in `note` (`citing_dois`, `cited_dois`, `nb_citation`…) becomes `bibo:cites` and counts.

**Traces:** LR7, KR2–KR3, VR2, UCR11, UCR13 · GCQ1, GCQ4, GCQ9, GCQ29, GCQ32–GCQ33

---

## US2 — Know where each paper came from

**Use case:** UCB `CHDO_Lifecycle` (83 `SciLexCollected`, 7 `ManuallyAdded`)

> *As a* review lead (P1), *I want* every paper to record whether it was found by a SciLEx run,
> by snowballing or added by hand, *so that* I can report the search flow honestly (PRISMA) and
> re-run the search later without losing manual additions.

**Acceptance criteria**
- `SciLexCollected` / `ManuallyAdded` tags become acquisition methods; manual additions record who and when when known.
- A later incremental run (`since`) adds papers without duplicating existing ones (stable IRIs).
- `OutOfScope` (40 papers) is recorded as an exclusion, not a deletion.

**Traces:** LR1–LR5, LR6, LR8, UCR8 · GCQ23, GCQ24, GCQ26–GCQ28

---

## US3 — Compare annotators' relevance judgements

**Use case:** UCB `CHDO_Lifecycle` (three annotators from three institutions)

> *As an* annotator (P2) *and* review lead (P1), *I want* each annotator's relevance score to be
> stored separately with who gave it, *so that* we can measure agreement, discuss disagreements and
> record the consensus.

**Scenario.** Papers are assigned with `ANNOT:CR/JS/SB`; each annotator scores relevance 0–2 with
their own prefix and syntax (`UNIBO-CR:1`, `UEDIN-SB:score:2`, `FFDS-JS:score-0`).

**Acceptance criteria**
- The three prefixes map to three annotators (with affiliation) and one shared dimension *relevance (0–2)*, despite the three value syntaxes.
- Papers scored by several annotators keep all scores; disagreements are listable; an adjudicated value can be added.
- Agreement (e.g. Krippendorff's α) can be computed and stored per dimension.

**Traces:** AR1–AR6, UCR3, UCR6 · GCQ36–GCQ39

---

## US4 — Apply my own annotation grid without changing the ontology

**Use cases:** UCC `GOBLIN-WG1.1` (~35 `KE_*` dimensions), UCD `RE` review (~30 dimensions)

> *As a* review lead (P1), *I want* to declare my grid (prefixes, dimensions, allowed values,
> value types) in a small file next to my collection, *so that* my Zotero tags become typed,
> queryable annotations without asking anyone to extend the ontology.

**Acceptance criteria**
- A grid declaration maps prefixes to dimensions, with aliases (`SCR_REL` = `REL_SCORE`, `COL_KW1` = `Collect_KW1`) and typo variants (`DATSET`, `DARASET` → `DATASET`).
- Value types are respected: closed lists (`KE_INTERFACE`: Web / Desktop / …), booleans (`*_BIN`), orders of magnitude (`NBTRIPLES:10⁵` = `10^5`), codes (`LifecycleStep:3`).
- *None*, *unknown* (`?`) and *not specified* (`NSP`) are kept distinct.
- Tags the grid cannot interpret are reported, not silently dropped.

**Traces:** AR2, AR8, UCR3–UCR5 · GCQ51–GCQ53

---

## US5 — Answer my research questions from the annotations

**Use case:** UCD `RE` systematic review

> *As a* survey author (P3), *I want* to write the specific competency questions of my review
> (e.g. "which relation-extraction approaches are evaluated at document level on Wikidata-based
> datasets?") over the annotations, *so that* the tables of my survey are generated from the KG.

**Acceptance criteria**
- Specific CQs are written per review over its grid (not in the general ORSD) and run on the KG.
- Manual `TASK`/`DATASET`/`PTM`/`ARCHI` annotations are distinguished from PwC enrichment using the same prefixes.
- `DATASET_CREATED` marks dataset contribution (the paper introduces a dataset).

**Traces:** §6.d (two levels), UCR10, CR4–CR5, CFG9 · GCQ13, GCQ15 (general side)

---

## US6 — Describe tools and methodologies, not only papers

**Use case:** UCC `GOBLIN-WG1.1` (39 software, 13 online items; `KE_ID`, `LINK_*`)

> *As a* survey author (P3), *I want* tools, methodologies and resources to be entities of their
> own, described by papers, software records or web pages, and linked to each other, *so that* I
> can produce a landscape of ontology-engineering tools (which methodology a tool implements, which
> tool tests what).

**Acceptance criteria**
- Software and online items are valid members of a collection, with licence and version.
- `KE_ID:T:Eddy` makes the item *describe* the tool Eddy; `T:` / `M:` / `Q:` / `R:` give the entity type.
- `LINK_implementedBy`, `LINK_extends`, `LINK_testedWith`, `LINK_reusesResource` become relations between entities.
- Several items about the same tool resolve to one entity.

**Traces:** UCR2, UCR9, D25 · GCQ50, GCQ55

---

## US7 — Track the screening workflow

**Use cases:** UCC (`WF_ToCheck`, `WF_Stub`, `WF_DeleteCandidate`…), UCD (`DONE`, `TOCKECH`, `TO_EXCLUDE?`, `STAR`)

> *As a* review lead (P1), *I want* to see at any time which items are still to check, done,
> stubs, delete candidates or starred, *so that* I can manage the annotation campaign and know
> when it is finished.

**Acceptance criteria**
- Workflow tags of different collections map to one shared status scheme.
- Status changes are dated when the source allows; the status of a snapshot is queryable.

**Traces:** UCR7, AR12, LR6 · GCQ41, GCQ54

---

## US8 — Validate what the machine proposed

**Use cases:** UCA (PwC enrichment, LLM screening option), any curated collection

> *As an* annotator (P2), *I want* to accept, reject or correct automatic labels (LLM relevance,
> PwC task/dataset links, contribution categories) and to mark a paper's metadata as checked,
> *so that* the KG says what was verified by a human and what was not.

**Acceptance criteria**
- Automatic annotations carry their agent (model / version) and confidence.
- A validation or correction is an annotation on the annotation; rejected labels remain traceable.
- The current accepted value per paper and dimension can be queried.

**Traces:** AR9–AR14 · GCQ40–GCQ42

---

## US9 — Reproduce and compare collections

**Use cases:** UCA (search matrix), UCB (search `Cultural Heritage` × `lifecycle`)

> *As a* KG engineer (P4), *I want* the KG to contain the configuration that produced it (search,
> filters, ranking, LLM, enrichment) and the SciLEx version, *so that* anyone can understand why a
> paper is (not) in the collection and re-run the search.

**Acceptance criteria**
- Each run points to the exact configuration version in force; user-set and default values are distinguished.
- No secret from `keys.yml` is ever exported.
- Two snapshots / two configurations can be diffed.

**Traces:** CFG1–CFG9, LR8 · GCQ30, GCQ46–GCQ49

---

## US10 — Go back and forth between Zotero, BibTeX and the KG

**Use cases:** all four (Zotero BibLaTeX exports)

> *As a* KG engineer (P4) *and* SciLEx developer (P5), *I want* a documented crosswalk between
> Zotero items, (Bib)BibLaTeX entries and the profile, *so that* curated Zotero libraries can be
> converted to RDF and back without losing tags, comments or venue data.

**Acceptance criteria**
- BibLaTeX fields (`journaltitle`, `eventtitle`, `langid`, `urldate`, `annotation`…) and SciLEx BibTeX fields both map to the profile.
- Overloaded fields (`note`, `annotation`, `series`, `rights`) are parsed by pattern.
- Free-text tags become comments; a round-trip test documents remaining losses.

**Traces:** IR1–IR8, UCR1, UCR11–UCR12 · GCQ43–GCQ45

---

## US11 — Link the collection to LPWC

**Use cases:** UCD (tasks, datasets, models annotated by hand), UCA (PwC enrichment)

> *As a* KG engineer (P4), *I want* tasks, datasets, models and methods of a collection to be
> linked to their Linked Papers With Code counterparts, *so that* the collection can be queried
> together with LPWC (e.g. other papers evaluated on FewRel or DocRED).

**Acceptance criteria**
- Values such as `DATASET:Docred`, `TASK:NER`, `PTM:BERT` become entities matched (or matchable) to LPWC.
- The paper's venue is fully described even though LPWC only knows conferences.

**Traces:** §5.d, B7, VR5, D1, D23 · GCQ17–GCQ22, GCQ8, GCQ11

---

## US12 — Answer reviewers from the KG

**Use case:** UCD `RE` review (TGDK submission, first-round reviews) — see [S8](usage_scenarios.md)

> *As a* survey author (P3), *I want* every number, table and selection decision of my survey to
> be computed from one KG snapshot, *so that* the paper is internally consistent and I can answer
> reviewers (counts, criteria, missing papers, joint analyses) by re-running queries rather than
> re-counting by hand.

**Acceptance criteria**
- PRISMA counts per stage and sub-corpus are computed (no hand-typed totals that disagree).
- Each inclusion / exclusion shows the criterion or exception applied, automatic or manual.
- Papers added after review and merged duplicates are recorded; all counts update in a new snapshot.
- Grid implication rules (RI ⊂ RC ⊂ RE, NER ⊂ RE) flag inconsistent annotations.
- Joint models × datasets × results questions can be written as specific CQs.

**Traces:** UCR14–UCR25 · GCQ28, GCQ30, GCQ56–GCQ65

---

## Traceability summary

| Story | UCA | UCB | UCC | UCD | Main ORSD sections |
|---|:-:|:-:|:-:|:-:|---|
| US1 Raw KG | ● | | | | §5bis, §5ter keywords, §5quater, §4bis |
| US2 Provenance | | ● | | | §5bis |
| US3 Annotator agreement | | ● | | | §5ter annotations |
| US4 Own grid | | | ● | ● | §4bis, §5ter |
| US5 Research questions | | | | ● | §6.d, §5quinquies |
| US6 Tools & methodologies | | | ● | | §4bis (UCR2, UCR9) |
| US7 Workflow | | | ● | ● | §4bis (UCR7) |
| US8 Validation | ● | ● | ● | ● | §5ter (AR9–AR14) |
| US9 Reproducibility | ● | ● | | | §5sexies |
| US10 Zotero/BibTeX | ● | ● | ● | ● | §5 |
| US11 LPWC links | ● | | | ● | §5.d, §5quater |
| US12 Answer reviewers | | | | ● | §4bis.b, §6.d |
