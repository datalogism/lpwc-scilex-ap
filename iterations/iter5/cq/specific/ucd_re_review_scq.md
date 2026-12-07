# Specific competency questions — UCD: Relation Extraction systematic review (2019–2024)

> **Level: specific** (ORSD §6.d). These questions belong to *one* review, the relation-extraction
> systematic review built with SciLEx (collection `SciLex_RE_SystLitReview`, use case UCD, scenario
> [S8](../../user_story/usage_scenarios.md)). They are answered over the review's **annotation grid**
> (32 dimensions) plus the generic SciLEx-AP terms, and they build on the general CQs (GCQ).
> Draft, 2026-11-10, written with assistance from Claude Code — to be reviewed.
>
> Each SCQ gives: the research question it serves · what it reproduces in the manuscript
> (section / figure / table) · the grid dimensions (Zotero tag prefixes) and profile terms it needs ·
> the value **reported in the manuscript** (to be checked by the query) · the reviewer comment it
> answers, if any (IDs as in the manuscript: `[INC6]`, `[ANA7]`…).
> SPARQL versions (`scq-ucd-N.rq`) will follow once the SciLEx-AP terms are fixed.

**Sub-corpora:** S = surveys, D = dataset papers, M = model papers (UCR15). A paper that is both a
model and a dataset paper is annotated in each role (UCR16).

---

## RQ0 — Review protocol and corpus (methodology, §3)

| ID | Specific competency question | Reproduces | Needs | Reported | Reviewer |
|---|---|---|---|---|---|
| SCQ0.1 | How many queries were run, per phase (tertiary study vs primary study), keyword combination, year and API? | §3.1 formula (2,160 queries) | queries, phases (UCR14) | 2,160 | |
| SCQ0.2 | How many papers were collected per sub-corpus before selection? | §3.4 | sub-corpora (UCR15) | 77 S / 250 D / 3,567 M (3,894) | `[INC6]` "more than 3,000 / 3,800" |
| SCQ0.3 | How many papers remain in each sub-corpus after criteria C1–C7, after impact filters IF1–IF5, and in the final corpus? | PRISMA flowchart; §3.2, §3.4 | selection decisions, criteria (UCR17) | ~1,500 → 34 S / 70 D / 104 M | `[INC6]` 1,476 + 75 + 48 ≠ 1,500 |
| SCQ0.4 | How many distinct papers are in the final corpus, and which are annotated in two roles (model and dataset)? | §1.4 | paper-in-role (UCR16) | 202 papers, 208 role annotations | `[INC6]` 208 vs 202; `[ANA7]` "15 cases" vs ~6 |
| SCQ0.5 | Which criterion or exception excluded or included each paper, applied automatically or manually, by whom? | Table 2 | criteria, exceptions, decisions | — | `[MET1]` |
| SCQ0.6 | Which model papers passed IF1 by journal impact factor (> 10, SCImago) or by conference rank (CORE 2023 A*/A), and which by citation rate (IF2)? | §3.2.2 | venue rank (VR7), citation counts, IF criteria | — | `[MET5]` TANL / ASP excluded |
| SCQ0.7 | Which dataset papers were kept because reused ≥ 2 times by model papers (IF3) or because they extend such a dataset (IF4)? | §3.2.2 | DATASET annotations on M, dataset lineage (UCR22) | — | |
| SCQ0.8 | Which papers of the final corpus are duplicates (same work, several Zotero items)? | — | duplicate detection (UCR25) | — | `[RES2]` |
| SCQ0.9 | Which papers were added after the reviews (e.g. TANL, ASP, SpERT, PL-Marker), and why? | — | post-review additions (UCR25) | — | `[MET5]`, `[ADD5]`, `[ADD8]` |

## RQ0' — Annotation process (§3.3)

| ID | Specific competency question | Reproduces | Needs | Reported | Reviewer |
|---|---|---|---|---|---|
| SCQ0.10 | Which grid dimensions apply to surveys, datasets and models, with which value type (Bin / Quali / Quanti) and which are derived from PwC? | Table 3 | grid declaration (UCR18) | 32 dimensions, 5 from PwC | `[INC6]` 32 vs "thirty" |
| SCQ0.11 | Which papers formed the cross-annotation sample, per sub-corpus, and which 3 annotators labelled each? | §3.3.1 | campaign sample (UCR19) | 4 S, 4 D, 10 M; 5 annotators | |
| SCQ0.12 | What is Krippendorff's α (MASI) per dimension and sub-corpus in the cross-annotation study? | Figs. 2–4, Table 3 | agreement measures (AR6) | e.g. S: SurveyMethodo α = 1; low on Domain, SynthGeneration, DatatypeProp, ObjectProp | |
| SCQ0.13 | Which final annotations by the expert differ from the cross-annotators' labels on the sample papers? | §3.4 | consolidation vs. campaign (AR5) | — | `[MIS*]`, `[CLM6]` audit |
| SCQ0.14 | Which annotations violate the task hierarchy (RC without RE, RI without RC, RE dataset without NER)? | Tables 8–9 | grid implication rules (UCR20) | — | `[INC3]`, `[INC4]` |

---

## RQ1 — Publication trends, community organisation, survey coverage (§3.4, §4)

| ID | Specific competency question | Reproduces | Needs | Reported | Reviewer |
|---|---|---|---|---|---|
| SCQ1.1 | How many papers per year, per sub-corpus (collected vs selected)? | Figs. 5, 9, 13 | dates, sub-corpora, stages | S peak 2022; M peak > 600 in 2021 (collected) | `[INC6]` 67 vs 77 surveys |
| SCQ1.2 | What is the distribution of venue types (journal / conference / workshop / preprint / web page) per sub-corpus? | Figs. 6, 10, 14 | venue types (§5quater) | S mostly journals; D and M mostly conferences | |
| SCQ1.3 | Which venues publish most surveys, dataset papers, model papers? | §3.4 text | venues (VR1–VR4) | ACM CSUR, SWJ, TGDK; ACL, EMNLP; SemEval | |
| SCQ1.4 | What share of each sub-corpus has a DOI, OpenCitations data, a PwC entry, a code repository? | Figs. 7, 11, 15 | identifiers, enrichment, repositories | M: all on PwC, minority with code | |
| SCQ1.5 | What share of each sub-corpus is open, partially open, or closed access? | Figs. 8, 12, 16 | OA status | ~½ of S behind paywall | |
| SCQ1.6 | In the citation network (members + 1-hop references), which papers have the highest centrality, per sub-corpus, using citations **received** rather than given? | §4.1, Fig. 17 | citation links, members vs cited-only (UCR21) | S as hubs | `[CLM4]` tautology of out-degree; `[MET2]` |
| SCQ1.7 | Which communities (Louvain clusters) exist, and which dataset paper is central in each? | §4.1.3 | analysis outputs linked to snapshot | 40+ clusters, modularity 0.7 | `[CLM1]` quantify "centred on a dataset" |
| SCQ1.8 | Which surveys follow a systematic methodology (`SURVEY_METHODO_BIN:1`)? | §4.2 | SURVEY_METHODO_BIN | 8 (or 7) of 34 | `[INC6]` 8 vs 7, 20 % vs 24 % |
| SCQ1.9 | How are surveys distributed by benchmark type (qualitative / quantitative / both)? | §4.2 | BENCHMARKTYPE | 12 quali, 13 both, 5 quanti | `[INC6]` 12 + 13 + 5 ≠ 34 |
| SCQ1.10 | Which tasks (NER, CR, ET, EL, RC, RE, other) does each survey cover? | Table 5 | TASK on S | — | |
| SCQ1.11 | For each survey: architectures, PTMs, languages, granularity, domain, number of models and datasets covered? | Table 4 | ARCHI, PTM, LANG, GRANULARITY, DOMAIN, NBMODEL, NBDATASET on S | — | |
| SCQ1.12 | Which surveys address Semantic Web technologies, cost, reusability? | Table 6 | SemanticWebTechno, COSTEVAL_BIN, reuse dimension | 2 SW, 1 cost | `[MIS7]` |

## RQ2 — Dataset design and knowledge-base roots (§5)

| ID | Specific competency question | Reproduces | Needs | Reported | Reviewer |
|---|---|---|---|---|---|
| SCQ2.1 | How many dataset papers support each task, applying the task hierarchy (RI ⊂ RC ⊂ RE; NER ⊂ RE)? | Fig. 18 | TASK on D + implication rules | RI 47, NER 40, RE 35, EL 22, RC 20… | `[INC3]` RC < RE impossible |
| SCQ2.2 | How many datasets are sentence-only, document-only, or both? | §5.2 | GRANULARITY on D | 41 / 32 / 5 | `[INC1]` sums > 70 |
| SCQ2.3 | How many datasets are English-only, English + other languages, non-English only, per language? | §5.3 | LANG on D | "97 % English"; AR 3, ZH 5, ES 4 | `[INC2]` |
| SCQ2.4 | How many datasets were fully, partially or not manually annotated? | §5.4 | MANUALANNOTATION on D | 33 full, 17 partial | |
| SCQ2.5 | Which text sources and knowledge bases underlie each dataset, and which source pairs are most common (Wikipedia + Wikidata…)? | §5.5, §5.7.1 | SOURCE on D | Wikipedia 28; WP + WD 17 of 23 | `[INC6]` 28 vs 23 vs 40 % |
| SCQ2.6 | Min / mean / max of documents, sentences, triples, relation types, entities and entity types across datasets (orders of magnitude), compared to Wikidata / DBpedia / YAGO / Freebase? | Table 7 | NBDOC, NBSENT, NBTRIPLES, NBTYPEREL, NBENTITY, NBTYPEENTITY (10^k) | triples mean 10⁴, relations mean 10¹ | `[PRE3]` plot; `[ANA2]` long tail |
| SCQ2.7 | How many datasets have string, date, numeric values, and object properties (URIs)? | §5.6 | DATATYPEPROP, OBJECTPROPERTIES_BIN on D | String 62, Date 15, Values 8, ObjProp 29 | low α on ObjProp |
| SCQ2.8 | How are datasets distributed by domain (encyclopedic, news, biomedical, scientific, other)? | §5.7 | DOMAIN on D | ½ encyclopedic, ¼ news | `[PRE9]` absolute counts |
| SCQ2.9 | Which datasets are versions, corrections, extensions or translations of others (dataset families)? | Figs. 19–20 | dataset lineage (UCR22) | TACRED → TACREV → Re-TACRED; DocRED → Re-DocRED → DocRED-FE | |
| SCQ2.10 | For each dataset: year, tasks, granularity, languages, sources, datatypes, manual annotation, NER tool, synthetic generation, negative examples? | Tables 8–9 | all D dimensions | — | `[INC3]` |
| SCQ2.11 | Which datasets were introduced by model papers (`DATASET_CREATED`)? | §6.1 | DATASET_CREATED, paper-in-role | 15 (DocRED, REBEL, SynthIE, GenIE…) | `[ANA7]` 15 vs ~6 |
| SCQ2.12 | Are corrected or extended datasets adopted more (used by more model papers) than their originals? | — (new) | lineage + DATASET on M | — | `[ANA1]` |

## RQ3 — Model evolution and dataset dependency (§6)

| ID | Specific competency question | Reproduces | Needs | Reported | Reviewer |
|---|---|---|---|---|---|
| SCQ3.1 | How many model papers are sentence-only, document-only, both? | §6.1 | GRANULARITY on M | 58 / 32 / 13 | `[INC6]` sum 103 ≠ 104 |
| SCQ3.2 | How many model papers are English-only, English + other, per language? | §6.1 | LANG on M | 103 EN; ZH 15, AR 9 | `[INC2]` |
| SCQ3.3 | Which datasets are used by most model papers, and how many distinct datasets are used? | Fig. 21 | DATASET on M | ~100 datasets; DocRED ~20 % | |
| SCQ3.4 | How many model papers use each dataset **for training** vs **for evaluation**? | — (new) | qualified dataset use (UCR23) | — | `[ANA7]` |
| SCQ3.5 | How many model papers are evaluated on datasets with < 10², 10²–10³, ≥ 10³ relation types? | Fig. 22 | NBTYPEREL on M (or on used D) | > 85 % below 10²; 4 models ≥ 10³ | `[INC6]` 85 % vs 25 % vs 4 |
| SCQ3.6 | Which tasks do model papers address (RC, end-to-end RE, NER, RI, CR, QA, ET, G2T, EL, evidence extraction)? | Fig. 23 | TASK on M | RC ~70 %, E2E RE ~30 % | `[INC4]` |
| SCQ3.7 | Which input types do models take (text, NER, embeddings, graph, POS…)? | Fig. 24 | INPUT on M | — | |
| SCQ3.8 | How many architectural components are used, and how many appear in a single paper? Which families per year? | Figs. 25–26 | ARCHI on M, year | 78 components, 40+ singletons | `[CLM7]` 2019 cut-off |
| SCQ3.9 | Which pre-trained models are used, split by encoder vs encoder-decoder vs decoder-only? | Figs. 27, 30; §6.4.2 | PTM on M (+ PTM family) | BERT 13, RoBERTa 16, BART 11… | `[MIS2]` encoder ≠ RC only |
| SCQ3.10 | Which encoder-based models perform full extraction (end-to-end RE), and which decoder-only models extract directly vs generate synthetic data? | §6.4.2 | ARCHI / PTM × TASK on M | — | `[MIS1]`, `[MIS2]`, `[CLM6]` |
| SCQ3.11 | How many models use negative examples, synthetic data, a custom loss, a custom decoding, a linearised graph? | §6.5–6.6 | USENEGATIVEEXAMPLE_BIN, SYNTHGENERATION_BIN, LOSSUPDATE_BIN, DECODINGMETHOD_BIN, LINEARIZEDGRAPH_BIN | ½ neg. ex., 4 synth., 70 % custom loss | |
| SCQ3.12 | What is the distribution of learning methods (fine-tuning, pre-training, few-shot, zero-shot, prompt-based, contrastive, continual…)? | Fig. 31 | LEARNINGMETHOD on M | fine-tuning 70 % | |
| SCQ3.13 | How many models output strings only, URIs only, both, dates, numeric values? | §6.6 | DATATYPEPROP, OBJECTPROPERTIES_BIN on M | 41 strings, 39 URIs, 20 both | `[MIS9]` contradicts "SW absent" |
| SCQ3.14 | Which linearisation templates are used, by which models, factorised or not? | Table 10 | LINEARIZEDGRAPH_BIN (+ template value) | 8 templates | `[ADD8]` TANL / ASP |
| SCQ3.15 | Which models report training cost, with which GPU-hours and estimated FLOPs? | Table 11 | COSTEVAL_BIN + cost data | 11 of 104 | `[PRE10]` |

### RQ3 — joint models × datasets questions requested by reviewers (new)

| ID | Specific competency question | Needs | Reviewer |
|---|---|---|---|
| SCQ3.16 | For each dataset type (domain, granularity, source), which model families (architecture / PTM) obtain the best results? | DOMAIN / GRANULARITY / SOURCE on D × ARCHI / PTM on M × results | `[ANA3]`, `[ANA8]` |
| SCQ3.17 | On the same benchmark, do models using negative examples, synthetic data or a custom loss score higher than those that do not? | *_BIN on M × results per dataset version | `[ANA4]` |
| SCQ3.18 | On shared benchmarks (e.g. REBEL vs GenIE vs SynthIE), how does the linearisation template relate to performance? | linearisation × results | `[ANA5]` |
| SCQ3.19 | How does training cost (GPU-hours, FLOPs) relate to performance on shared benchmarks? | cost × results | `[ANA6]` |
| SCQ3.20 | Do domain-specific models (e.g. biomedical PTMs) target domain-specific datasets? | PTM / DOMAIN on M × DOMAIN on D | `[ANA8]` |

## RQ4 — Reproducibility and benchmarking (§7)

| ID | Specific competency question | Reproduces | Needs | Reported | Reviewer |
|---|---|---|---|---|---|
| SCQ4.1 | Which evaluation metrics are reported, and by how many model papers (micro / macro F1, Ign F1, accuracy, Hits@k, BLEU…)? | §7.1 | results (UCR23) | micro-F1 in 85 % | `[DEF10]`, accuracy missing |
| SCQ4.2 | Which results were reported on which **version** of a dataset family, and which models report on mixed versions? | §7.2 | lineage + results with version (UCR22–23) | ≥ 6 of 25 models | |
| SCQ4.3 | Which models and datasets have consolidated results, and from which source (PwC, a survey, the paper)? | §7.3, Fig. 32 | results with source (UCR23) | 25 models × 29 datasets; 14 datasets used > 2 times | `[RES1]` third-party |
| SCQ4.4 | Which benchmarks are saturated (best micro-F1 ≥ threshold), and by how many models? | §7.3 | results, threshold as parameter | NYT-10, WebNLG (6 each); SemEval-2010, Re-TACRED (1) | `[CLM5]`, `[INC5]` FewRel in accuracy |
| SCQ4.5 | How has the best score evolved per year on TACRED, DocRED, WebNLG, NYT-10 (absolute values)? | Figs. 33–36 | results × year | DocRED best 0.67 (DREEAM) | `[ANA9]` early plateaus |
| SCQ4.6 | For few-shot / zero-shot settings, which models report which setting and score on FewRel, FewRel 2.0, FS-TACRED? | §7.4 | results with setting | — | `[MIS3]` zero- vs few-shot |
| SCQ4.7 | Which datasets are built from Wikipedia while the evaluated models' PTMs were pre-trained on Wikipedia (leakage risk)? | — (new) | SOURCE on D × PTM on M (+ PTM pre-training corpus) | — | `[ANA10]` |

## Cross-cutting — Semantic Web integration (RQ1–RQ3)

| ID | Specific competency question | Needs | Reviewer |
|---|---|---|---|
| SCQ5.1 | Across surveys, datasets and models, which produce or use IRIs (object properties), typed literals, RDF serialisations, ontology-constrained decoding? | SemanticWebTechno, OBJECTPROPERTIES_BIN, DATATYPEPROP, DECODINGMETHOD_BIN | `[MIS9]` graded statement |
| SCQ5.2 | Which datasets are grounded in Wikidata / DBpedia identifiers, and which models trained on them output IRIs? | SOURCE on D × OBJECTPROPERTIES_BIN on M × DATASET on M | `[MIS9]` |

## Consistency checks (run before each revision)

These are the reviewers' `[INC*]` comments turned into queries. Each one must hold on the snapshot
before the manuscript is regenerated.

| ID | Check |
|---|---|
| SCQ-C1 | Sub-corpus counts sum to the number of role annotations; distinct papers = role annotations − double-role papers (SCQ0.4). |
| SCQ-C2 | For each single-valued dimension (e.g. GRANULARITY with "both" as a value), the counts per value sum to the sub-corpus size (SCQ2.2, SCQ3.1). |
| SCQ-C3 | Every percentage in the text is computed from the same snapshot as its absolute count (SCQ1.8, SCQ2.7). |
| SCQ-C4 | No task annotation violates the hierarchy (SCQ0.14). |
| SCQ-C5 | Every reported result names a dataset version and a source (SCQ4.2–4.3). |
| SCQ-C6 | No duplicate items in the final corpus (SCQ0.8). |

---

### Dependencies on SciLEx-AP

| These SCQs | rely on (ORSD) |
|---|---|
| SCQ0.x | UCR14–UCR17, UCR25, LR6, VR7 · GCQ56–GCQ58 |
| SCQ0.10–0.14 | UCR18–UCR20, AR1–AR6 · GCQ59–GCQ61 |
| SCQ1.x | §5quater, UCR21 · GCQ1–GCQ10, GCQ62 |
| SCQ2.x, SCQ3.x | grid declaration (UCR3–UCR5), paper-in-role (UCR16), lineage (UCR22) · GCQ13–GCQ22, GCQ63–GCQ64 |
| SCQ4.x | results with source and version (UCR23) · GCQ63 |
| SCQ-Cx | UCR15, UCR20, UCR24 · GCQ57, GCQ61, GCQ65 |
