# iter8: CQ results (X-DigCheck)

Run on X-DigCheck's Fuseki, scoped to this iteration's ontology + data graphs (`default-graph-uri`), exactly as X-DigCheck runs them. X-DigCheck scores the top-level `cq/*.rq`; the level comes from the file name (`gcq*` general, `ucd-*` etc. specific).

X-DigCheck score: **34 / 34** (100.0 %). Raw rows: `xdigcheck_cq_results.json`.

| Level | CQ | Rows | Status | First rows |
|---|---|---:|---|---|
| general | `gcq01-papers` | 1083 | ok | UCA: t84-tools · noauthor_2d_2025 · noauthor_2d_2025 · JournalArticle · 2025 · 2D and 3D Semantic Segmentation for Inte; UCA: t84-tools · noauthor_3d_2021 · noauthor_3d_2021 · JournalArticle · 2021 · 3D SURVEYING, SEMANTIC ENRICHMENT AND VI · isprs-annals-viii-m-1-2021-155-2021; UCA: t84-tools · noauthor_3d_2023 · noauthor_3d_2023 · JournalArticle · 2023 · From 3D point clouds to HBIM: Applicatio · j.autcon.2023.104936 |
| general | `gcq02-papers-per-year` | 68 | ok | UCA: t84-tools · 2019 · 14; UCA: t84-tools · 2020 · 18; UCA: t84-tools · 2021 · 22 |
| general | `gcq03-authors` | 5 | ok | 1 · Qingyu · Tan · Xu; 2 · Lu · Xu · Bing; 3 · Lidong · Bing · Ng |
| general | `gcq04-abstract-link-oa` | 4 | ok | UCA: t84-tools · 503 · 503 · 503 · 263; UCB: chdo-lifecycle · 90 · 88 · 89 · 70; UCC: goblin-wg11-survey · 280 · 229 · 255 · 47 |
| general | `gcq05-internal-citations` | 213 | ok | yohan_bonescki_gumiel_temporal_2021 · bethard_semeval-2016_2016 · SemEval-2016 Task 12: Clinical TempEval; chen_zero-shot_2023 · bosselut_comet_2019 · COMET: Commonsense Transformers for Auto; zhao_exploration_2022 · chen_zs-bert_2021 · ZS-BERT: Towards Zero-Shot Relation Extr |
| general | `gcq06-coauthors` | 25 | ok | Maosong Sun · Zhiyuan Liu · 11; Peng Li · Zhiyuan Liu · 9; Yankai Lin · Zhiyuan Liu · 9 |
| general | `gcq07-most-cited` | 20 | ok | ji_survey_2022 · A Survey on Knowledge Graphs: Representa · 2022 · 615; tjong_kim_sang_introduction_2003 · Introduction to the CoNLL-2003 Shared Ta · 2003 · 610; noauthor_circular_2019 · Circular economy strategies for adaptive · 2019 · 526 |
| general | `gcq08-venues` | 630 | ok | noauthor_transfer_2019 · AcademicProceedings · 18th BioNLP Workshop and Shared Task · Association for Computational Linguistic · BioNLP; wroblewskaSemanticRulesRepresentation201 · AcademicProceedings · 2013 6th International Conference on Hum · IEEE; noauthor_docred-fe_2023 · AcademicProceedings · 2023 IEEE International Conference on Ac · IEEE · ICASSP |
| general | `gcq11-conference-editions` | 134 | ok | UCA: t84-tools · ACM Multimedia · 2024 · 1; UCA: t84-tools · ACM SIGMM Conference on Multimedia Syste · 2024 · 1; UCA: t84-tools · IEEE Joint Conference on Digital Librari · 2024 · 1 |
| general | `gcq17-paper-tasks` | 210 | ok | tiange_xu_brief_2020 · A Brief Review of Relation Extraction Ba · RelationClassif, EndToEndRE; lingfeng_zhong_comprehensive_2023 · A Comprehensive Survey on Automatic Know · RelationIdentification, NER, Entitytypin; zheng_comprehensive_2024 · A Comprehensive Survey on Document-Level · RelationIdentification, EventExtraction |
| general | `gcq18-paper-methods-models` | 141 | ok | bassignana_what_2022; bosselut_comet_2019; cabot_redrm_2023 · BART / Mbart |
| general | `gcq19-paper-datasets` | 126 | ok | zheng_comprehensive_2024 · A Comprehensive Survey on Document-Level · 20 · ACE2005, DOCRED, ReDocRED, MUC, Biored, ; bassignana_what_2022 · What do You Mean by Relation Extraction? · 17 · DOCRED, Conll04, FewRel, NYT, SciERC, Se; noauthor_deepstruct_2022 · DeepStruct: Pretraining of Language Mode · 16 · ACE2005, Ontonotes, ADE, Conll04, FewRel |
| general | `gcq37-annotated-papers` | 8 | ok | UCA: t84-tools · (not annotated) · 482 · 0; UCA: t84-tools · (unknown annotator) · 21 · 21; UCB: chdo-lifecycle · (not annotated) · 40 · 0 |
| general | `gcq50-non-paper-items` | 13 | ok | UCA: t84-tools · Expression · 13 · Active Lighting Recurrence by Parallel L · open_access · 0; UCA: t84-tools · Book · 13 · The Analysis of Cultural Heritage in the · 0; UCB: chdo-lifecycle · ReportDocument · 8 · REEVALUATE D2.4 – Identification and dig · open_access / Creative Commons Attributi · 0 |
| general | `gcq51-grid-dimensions` | 129 | ok | UCA: t84-tools · CITAT · undeclared · 3 · 0 · 240; UCA: t84-tools · CITED_BY_DATASET · undeclared · 6 · 0 · 4; UCA: t84-tools · COLLECT_KW1 · undeclared · 23 · 0 · 503 |
| general | `gcq52-uninterpretable-tags` | 2 | ok | interpreted by a grid dimension · 1785 · 1002 · WIKIpedia / SOURCE:Wikipedia / SOURCE:Ta; uninterpretable · 0 · 0 |
| general | `gcq53-value-states` | 198 | ok | UCA: t84-tools · CITAT · value · 240; UCA: t84-tools · CITED_BY_DATASET · value · 4; UCA: t84-tools · COLLECT_KW1 · value · 503 |
| general | `gcq54-workflow-status` | 15 | ok | UCB: chdo-lifecycle · OutOfScope · 40; UCB: chdo-lifecycle · star · 1; UCC: goblin-wg11-survey · WF_ToCheck · 62 |
| general | `gcq61-implication-violations` | 127 | ok | UCD: re-slr · bassignana_what_2022 · RelationClassif · Relationextraction · relationclassif; UCD: re-slr · cabot_redrm_2023 · RelationClassif · Relationextraction · relationclassif; UCD: re-slr · chen_knowprompt_2022 · RelationClassif · Relationextraction · relationclassif |
| general | `gcq62-members-vs-cited` | 3 | ok | cited-only (outside the collection) · 6043; collection member · 1083; member cited by another member · 81 |
| specific | `uca-scores` | 20 | ok | noauthor_three-dimensional_2023 · Three-Dimensional Point Cloud Semantic S · 10 · 5 · 100; noauthor_automated_2021 · Automated mapping of cultural heritage i · 9 · 4 · 10; noauthor_dsc-net_2024 · DSC-Net: learning discriminative spatial · 9 · 5 · 1 |
| specific | `uca-search-matrix` | 59 | ok | Semantic Segmentation · Cultural Heritage · 96; Image Classification · Cultural Heritage · 83; Object Detection · Cultural Heritage · 78 |
| specific | `ucb-annotator-scores` | 3 | ok | FFDS-JS · 16 · 14 · 1; UEDIN-SB · 16 · 15 · 0; UNIBO-CR · 33 · 15 · 0 |
| specific | `ucb-lifecycle-steps` | 8 | ok | 1 · 10; 2 · 15; 3 · 22 |
| specific | `ucc-described-entities` | 4 | ok | M · 36 · 35 · CHEKG, OntoCompo, OTTR, SHACLMethodology; Q · 11 · 11 · ShExLODLibraries, ValidatingLDPortals, S; R · 9 · 9 · OntoMe, SHACLBasedODP, ODP2SHACL, EODP,  |
| specific | `ucc-entity-links` | 78 | ok | APPLIESMETHOD · MultiLevelArchitectureReusable2026 · M:OTTR; EXTENDS · angelisCHEKGCollaborativeHybrid2024 · M:CHEKG · M:ExtHCOME; EXTENDS · cortesSHACLSuitableData2025 · Q:SHACLDataQuality · Q:LDQualitySurvey |
| specific | `ucd-scq0.14-task-hierarchy` | 116 | ok | zheng_comprehensive_2024 · A Comprehensive Survey on Document-Level · RelationIdentification; noauthor_constituency_2019 · A Constituency Parsing Tree based Method · RelationClassif; schneider_decade_2022 · A Decade of Knowledge Graphs in Natural  · RelationIdentification |
| specific | `ucd-scq1.8-systematic-surveys` | 7 | ok | lingfeng_zhong_comprehensive_2023 · A Comprehensive Survey on Automatic Know; schneider_decade_2022 · A Decade of Knowledge Graphs in Natural ; nora_madi_grammar_2019 · Grammar checking and relation extraction |
| specific | `ucd-scq2.11-datasets-created` | 19 | ok | ckb · CKB · noauthor_document-level_2019 · Document-Level N-ary Relation Extraction; comet · COMET · bosselut_comet_2019 · COMET: Commonsense Transformers for Auto; docred · DOCRED · yao_docred_2019 · DocRED: A Large-Scale Document-Level Rel |
| specific | `ucd-scq2.2-granularity` | 4 | ok | Sentences · 140; Document · 100; NSP · 4 |
| specific | `ucd-scq2.6-magnitudes` | 8 | ok | NBDATASET · 28 · 0 · 0.428571428571428571428571 · 1; NBDOC · 52 · 1 · 3.653846153846153846153846 · 6; NBENTITY · 50 · 1 · 3.92 · 7 |
| specific | `ucd-scq3.3-top-datasets` | 25 | ok | tacred · TACRED · 28 · Tacred; docred · DOCRED · 27 · Docred / DocRED / DocRed; nyt · NYT · 27 · Nyt |
| specific | `ucd-scq3.9-pretrained-models` | 86 | ok | BERT · 67 · 2023, 2019, 2021, 2020, 2022, 2024; Glove · 24 · 2019, 2020, 2021, 2022; Roberta · 22 · 2020, 2021, 2022, 2023, 2024 |
| specific | `ucd-workflow-exclusion` | 26 | ok | pang_deep_2019 · A Deep Neural Network Model for Joint En · DONE, EXAMPLE, TOCKECH, TO_EXCLUDE?; noauthor_partition_2021 · A Partition Filter Network for Joint Ent · DONE, TOCKECH, TO_EXCLUDE?; yuan_relation-specific_2020 · A Relation-Specific Attention Network fo · DONE, TOCKECH, TO_EXCLUDE? |
