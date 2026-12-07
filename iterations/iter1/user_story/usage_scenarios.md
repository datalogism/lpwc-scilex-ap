# Usage scenarios — SciLEx and the SciLEx KG (Iteration 1)

> Narrative, end-to-end scenarios of how a review team uses **SciLEx** and what the **SciLEx KG**
> (an RDF export conforming to SciLEx-AP) brings at each step. They complement the
> [user stories](user_stories.md) (one need each) and the [ORSD](../orsd/requirements.md)
> (requirements). Draft, 2026-11-10, written with assistance from Claude Code — to be reviewed.
>
> Legend: **▶** a SciLEx command that exists today · **◆** what the KG records ·
> **?** a question the KG answers (→ general CQ) · **⚠ new** a tool or behaviour that does not exist
> yet and that this profile requires.

The SciLEx pipeline, with the points where a KG snapshot can be taken (ORSD §5bis):

```
scilex init ─► scilex-collect ─► scilex-aggregate ─► scilex-enrich / -enrich-citations ─► scilex-push-zotero
     │               │  (resume, --since)   │ (filter, rank, LLM)        │                        │
     │               ▼                      ▼                            ▼                        ▼
  scilex.yml     KG@collected          KG@filtered                 KG@enriched           Zotero curation
                                                                                         (annotators, grid)
     scilex-seed / scilex-snowball ─► new papers ─► aggregate again                           │
                                                                                              ▼
                                                                   ⚠ new: Zotero/BibLaTeX → KG@curated
```

---

## S1 — From a research topic to a first explorable KG

**Who:** review lead · **Data:** UCA `8.4Tools` · **Stories:** US1, US9

1. ▶ `scilex init` then edits `scilex.yml`: keyword group 1 = 23 ML tasks (Semantic Segmentation,
   OCR, NER…), group 2 = 6 heritage domains (Cultural Heritage, Digital Humanities…), years, APIs.
   ◆ The configuration (version 1, SciLEx version, user-set vs. default values) — never the API keys.
2. ▶ `scilex-collect` queries the APIs. ◆ A collect run, its query (two keyword groups, AND
   between them), the APIs queried, and per API the source records with their identifiers.
3. ▶ `scilex-aggregate` deduplicates, filters, ranks. ◆ Papers derived from their source records;
   the search terms that retrieved each one (`Collect_KW1/2`); relevance and quality scores;
   (⚠ new) excluded papers with the filter that excluded them.
4. ▶ `scilex-enrich` (Papers with Code) and `scilex-enrich-citations`. ◆ Tasks, methods,
   datasets, repositories as LPWC-aligned entities; citation links and counts.
5. ▶ `scilex-export-turtle` → **KG snapshot @enriched**.
6. The lead explores the KG:
   - ? Which task × domain cells are well covered, which are empty? (GCQ32–GCQ33)
   - ? Which venues and venue types dominate, which are top-ranked? (GCQ8–GCQ10)
   - ? Which papers are open access, most cited, most relevant? (GCQ4, GCQ7)
   - ? How many papers did each API bring, before and after deduplication? (GCQ26)
7. Outcome: the lead drops three unproductive task terms and narrows the years — a **new
   configuration version**, recorded as such.

## S2 — A review that grows over months

**Who:** review lead · **Data:** UCB `CHDO_Lifecycle` · **Stories:** US2, US9

1. Months later, ▶ `scilex-collect` with `search.since: 2026-06-01` (incremental) and
   ▶ `--resume` after an API outage. ◆ Two more collect runs, linked to the configuration in force,
   the resumed one linked to the run it continues.
2. ▶ `scilex-seed` picks seed papers, ▶ `scilex-snowball` (backward, depth 1). ◆ A snowballing
   round with its seeds and direction; each new paper linked to the seed that cited / was cited by it.
3. A colleague adds 7 papers by hand in Zotero (`ManuallyAdded`). ◆ Manual additions, with who and when.
4. ▶ `scilex-export-turtle` → **snapshot v2**; paper IRIs are unchanged from v1.
   - ? Which papers came from the last incremental run? From snowballing, at which depth? By hand? (GCQ24, GCQ27)
   - ? What changed between snapshot v1 and v2, and between configuration v1 and v2? (GCQ30, GCQ48)
   - ? How many papers per acquisition method — numbers for the PRISMA flow diagram? (GCQ26, GCQ28)

## S3 — A multi-institution annotation campaign

**Who:** review lead + three annotators from three institutions · **Data:** UCB · **Stories:** US3, US4, US7

1. ▶ `scilex-push-zotero` sends the collection to a shared Zotero group library.
2. The lead writes the **annotation grid** from the research questions: `LifecycleStep` (codes of
   a lifecycle model), `Ontology`, `Tool`, `ToolType`, `SemWebTechno`, `PROJECT`, a relevance score
   0–2 — and (⚠ new) its **grid declaration** file next to `scilex.yml`.
3. Papers are assigned (`ANNOT:CR/JS/SB`). Each annotator tags in Zotero, with their own
   relevance prefix (`UNIBO-CR:1`, `UEDIN-SB:score:2`, `FFDS-JS:score-0`), marks `OutOfScope`, and
   leaves free comments ("Full paper behind paywall").
4. ⚠ new: the Zotero library (or its BibLaTeX export) is converted to **KG @curated** using the
   grid declaration. ◆ One annotation per tag, with annotator, dimension, value type; comments as
   comments; `OutOfScope` as exclusions; tags the grid could not interpret, listed.
5. The lead checks the campaign:
   - ? Who annotated what, which papers are not annotated yet? (GCQ36–GCQ37)
   - ? Where do annotators disagree on relevance, what is α per dimension? (GCQ38–GCQ39)
   - ? Which tags were not understood (typos, unknown prefixes)? (GCQ52)
6. Disagreements are discussed; the adjudicated value is added as an annotation that resolves the
   individual ones. ◆ Consensus value, linked to the annotations it resolves.

## S4 — LLM-assisted screening checked by humans

**Who:** review lead + annotators · **Data:** any collection (e.g. UCA, 503 papers) · **Stories:** US8

1. The lead enables `llm_screening` (model, topic, threshold) and re-runs ▶ `scilex-aggregate`.
   ◆ The LLM screener as a software agent (model, prompt version), one automatic annotation per
   paper with its score / confidence; the threshold in the configuration.
2. Annotators review a sample in Zotero: accept, reject or correct the LLM decision.
   ◆ Annotations on the LLM annotations (validated / rejected / corrected), with who and when.
3. - ? How well does the LLM agree with humans, per decision? (GCQ39–GCQ40)
   - ? Which LLM exclusions were overturned? What is the current accepted decision per paper? (GCQ42)
   - ? Which papers would a different threshold have kept? (GCQ49)
4. Outcome: the team decides whether the LLM can screen the rest alone, with the evidence in the KG.

## S5 — Writing the survey tables from the KG

**Who:** survey author · **Data:** UCD `RE` review, UCC `GOBLIN` · **Stories:** US5, US6, US11

1. The RE review is annotated with a ~30-dimension grid (`TASK`, `DATASET`, `PTM`, `ARCHI`,
   `LANG`, `GRANULARITY`, `SOURCE`, `LEARNINGMETHOD`, `NBTRIPLES:10⁵`, `*_BIN`…), all as manual
   annotations, coexisting with PwC enrichment that uses the same prefixes.
2. The author writes the review's **specific CQs** (outside the ORSD) over that grid, e.g.
   "document-level RE approaches evaluated on Wikidata-based datasets, by learning method".
3. The KG answers them, and the general CQs give the context columns:
   - ? Venue, year, contribution category (dataset / model / benchmark / review) of each paper (GCQ1, GCQ13)
   - ? Which datasets were introduced by papers of the review (`DATASET_CREATED`)? (GCQ15)
   - ? For how many papers is a dimension *unknown* vs *not specified in the paper*? (GCQ53)
4. For GOBLIN, the author builds a **tool landscape**: tools are entities described by papers,
   software records and web pages (`KE_ID:T:…`), linked by `LINK_implementedBy` / `extends` /
   `testedWith`. ? Which tools implement which methodology, which are still available, under which
   licence? (GCQ50, GCQ55)
5. Outcome: survey tables are regenerated from the KG whenever annotations change.

## S6 — Querying across collections and with LPWC

**Who:** KG engineer · **Data:** all four + LPWC · **Stories:** US11, US10

1. The four snapshots are loaded in one triple store, together with the LPWC graph.
2. Cross-collection and linked-data questions:
   - ? Which tools or ontologies appear both in `CHDO_Lifecycle` and in `GOBLIN` (e.g. CIDOC-CRM, PROV-O, SHACL tools)?
   - ? Which RE datasets of the RE review (FewRel, DocRED…) are also evaluated in LPWC, by which other papers? (GCQ21–GCQ22)
   - ? Which CH papers of `8.4Tools` use a task or model studied in the RE review?
   - ? Which papers are in several collections, and how were they judged in each?
3. These questions work only because papers, venues, tasks, datasets and tools have stable, shared
   IRIs (ORSD §6.b, VR6, D1, D23) — the main payoff of a KG over four separate Zotero libraries.

## S7 — Publishing a reproducible, validated review

**Who:** KG engineer + review lead · **Data:** any collection · **Stories:** US9, US10

1. ▶ `scilex-export-turtle` produces the final snapshot (stage `curated`), with the configuration,
   runs, acquisition, annotations and grid declaration included; no secrets.
2. The snapshot is validated against the SciLEx-AP SHACL shapes in **X-DigCheck** (stage-aware:
   annotation shapes only apply to curated snapshots).
3. It is published with a DOI, next to the BibTeX/Zotero export of the same collection.
4. Another team re-uses it:
   - ? With which exact configuration and SciLEx version was it built? (GCQ46–GCQ47)
   - ? Which papers were excluded, at which stage, why? (GCQ28)
   - They regenerate a `scilex.yml` from the KG (⚠ new, CFG8), re-run the search two years later
     and diff the new snapshot against the published one (GCQ30).

## S8 — Reference case: the relation-extraction systematic review (UCD, TGDK submission)

**Who:** a review team (5 annotators, 1 expert) · **Data:** UCD `SciLex_RE_SystLitReview` ·
**Stories:** US3, US4, US5, US12 · **ORSD:** §4bis.b

This scenario replays a real review built with SciLEx, step by step, and marks what a SciLEx KG
would have recorded or answered. The numbers come from the manuscript.

| Review step (as described in the paper) | SciLEx today | What the KG adds |
|---|---|---|
| **Search plan.** Two keyword sets: 6 RE terms × 4 survey terms (tertiary study), then the 6 RE terms alone; 6 years; 9 digital libraries → 2,160 queries | ▶ `scilex.yml` + `scilex-collect` | ◆ Two phases, 2,160 queries (keywords × year × API), papers per query. ? GCQ56 |
| **Collection & dedup.** 3,894 papers: 77 surveys, 250 dataset papers, 3,567 model papers | ▶ `scilex-aggregate` | ◆ Sub-corpora by contribution category. ? GCQ57 |
| **Enrichment.** PwC / LPWC restricted to 7 RE tasks; DOIs via CrossRef; citations via OpenCitations | ▶ `scilex-enrich`, `scilex-enrich-citations` | ◆ LPWC-aligned tasks, datasets, repositories; citation links. ? GCQ17–GCQ22 |
| **Selection.** Criteria C1–C7 (with exceptions) → ~1,500; impact filters IF1–IF5 by category (SCImago IF > 10, CORE 2023 A*/A, citation rates, dataset reuse) → 202 papers | partly automatic (filters, ranking), partly manual in Zotero | ◆ Each decision with its criterion / exception, automatic or manual, who. PRISMA flow computed, not hand-typed. ? GCQ28, GCQ57, GCQ58 |
| **Grid design.** 32 dimensions (Bin / Quali / Quanti in powers of 10), applicability per sub-corpus, 5 derived from PwC, guidelines V1→V6 over 4 rounds | Zotero tags (`TASK:`, `NBTRIPLES:10⁵`, `*_BIN`…) | ◆ Grid declaration: dimensions, value types, applicability, versions. ? GCQ51, GCQ59 |
| **Cross-annotation.** 10 % random sample per sub-corpus, 5 annotators, 3 per paper; Krippendorff's α (MASI) per dimension and sub-corpus | external scripts (legacy `annotation_agreement`) | ◆ Campaign of type *cross-annotation*, its sample, per-annotator labels, α per dimension × sub-corpus. ? GCQ38–GCQ39, GCQ60 |
| **Consolidation.** One expert re-annotates the 202 papers with the final guidelines; a paper that is both model and dataset is annotated twice | Zotero tags | ◆ Consolidation campaign (adjudication); annotations on the paper *in its role*. ? GCQ42 |
| **Analysis.** Citation network of 190 DOI papers expanded to 6,253 by 1-hop references; tables of datasets per domain; 25 models × 29 datasets of consolidated F1 from PwC and prior surveys; dataset version families (TACRED → TACREV → Re-TACRED) | ▶ `scilex-analyze`, CSV files on GitHub | ◆ Members vs cited-only papers; dataset lineage; results with source and dataset version. ? GCQ62–GCQ64 |
| **Writing.** Each number in the paper links to a Zotero tag filter | Zotero links in the PDF | ◆ Each number linked to the query and snapshot that compute it. ? GCQ65 |
| **Publication.** Zotero group library, consolidated data on GitHub, SciLEx code | three separate places | ◆ One citable, validated KG snapshot (S7) with the grid, the protocol and the data. |

**What the first round of reviews shows.** Many reviewer comments are things the KG would have
caught or answered directly:

- **Inconsistent counts** (e.g. 34 + 70 + 104 = 208 vs 202 papers; 41 + 32 + "the remaining 5" > 70
  datasets; 1,476 + 75 + 48 ≠ "1,500"; "8 surveys (20 %)" vs "7 of 34") → computed by GCQ57 and the
  review's specific CQs from one snapshot, so they cannot disagree.
- **Which criteria were automatic or manual, and how exceptions were decided** → GCQ58.
- **Task subsumption errors** (RC ticked without RE, NER missing for REBEL / REDFm) → the grid's
  implication rules (UCR20), checked by SHACL → GCQ61.
- **Duplicates in the Zotero library** and **missing papers** (TANL, ASP) → duplicate detection
  and post-review additions recorded (UCR25), counts recomputed.
- **Datasets used for training vs evaluation**, and results on **mixed dataset versions** → qualified
  dataset use and dataset lineage (UCR22–UCR23) → GCQ63–GCQ64.
- **Joint analyses of models and datasets** (best model family per dataset type, linearisation vs
  performance, training cost vs performance) → specific CQs that **join** the models sub-corpus, the
  datasets sub-corpus and the consolidated results — hard to do with tag filters, natural in SPARQL.
- **Single-expert annotation**: a post-hoc audit of a sample → a new campaign of type *audit*
  whose agreement with the expert is measured like the cross-annotation (UCR19).

**Outcome.** The revision can be produced as a new snapshot: missing papers added, duplicates
merged, annotations corrected by audit, the grid made consistent, and every table and number
regenerated from the KG, with the diff to the submitted version available (GCQ30).

---

## What the scenarios require that does not exist yet

| ⚠ New capability | Scenarios | ORSD |
|---|---|---|
| RDF export of the full collection state (runs, acquisition, exclusions, configuration), not only the BibTeX-derived graph | S1, S2, S7 | §5bis, §5sexies |
| Zotero library / BibLaTeX → KG converter driven by a per-collection grid declaration | S3, S5, S6 | §4bis UCR1–UCR13, §5 |
| Grid declaration file format | S3, S5 | UCR3, D22 |
| Recording exclusions instead of dropping papers | S1, S2, S7 | LR6, D9 |
| LLM screening and enrichment exported as automatic annotations with confidence | S4 | AR9–AR11, D13 |
| Stable IRIs and entity reconciliation for tools, ontologies, datasets across collections | S6 | §6.b, VR6, D1, D23 |
| `scilex.yml` regeneration from a KG | S7 | CFG8, D20 |
| Query-level provenance (keyword combination × year × API) and collection phases | S8 | UCR14 |
| Selection criteria and impact filters as data, with exceptions and manual / automatic application | S8 | UCR17, D27 |
| Annotation of a paper in a role (model vs dataset), campaign types (cross-annotation, consolidation, audit) with samples | S8 | UCR16, UCR19, D26 |
| Dataset lineage and third-party evaluation results with dataset version and source | S8 | UCR22–UCR23, D28 |
