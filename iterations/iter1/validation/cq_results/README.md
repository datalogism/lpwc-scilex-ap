# Iteration 1: CQ results (X-DigCheck)

Every query was run on X-DigCheck's Fuseki (`kg` dataset), scoped to this iteration's ontology and data graphs (`default-graph-uri`), the same way X-DigCheck runs them.
X-DigCheck itself only collects the top-level `cq/*.rq` (the **general** level, used for the 8/8 = 100 % pass rate). The **specific** level (`cq/specific/`) was run with the same request but does not count towards that metric.

Raw rows: `xdigcheck_cq_results.json`.

| Level | CQ | Rows | Status | First rows |
|---|---|---:|---|---|
| general | `gcq01-papers` | 210 | ok | agarwal_knowledge_2021 · agarwal_knowledge_2021 · ProceedingsPaper · 2021 · Knowledge Graph Based Synthetic Corpus G · 2021.naacl-main.278; alt_tacred_2020 · alt_tacred_2020 · ProceedingsPaper · 2020 · TACRED Revisited: A Thorough Evaluation  · arxiv.2004.14855; amaral_wdv_2022 · amaral_wdv_2022 · ProceedingsPaper · 2022 · WDV: A Broad Data Verbalisation Dataset  · 978-3-031-19433-7_32 |
| general | `gcq02-papers-per-year` | 19 | ok | 2002 · 1; 2003 · 1; 2004 · 2 |
| general | `gcq03-authors` | 6 | ok | 1 · Qingyu · Tan · Xu; 2 · Lu · Xu · Bing; 3 · Lidong · Bing · Ng |
| general | `gcq05-internal-citations` | 213 | ok | yohan_bonescki_gumiel_temporal_2021 · bethard_semeval-2016_2016 · SemEval-2016 Task 12: Clinical TempEval; chen_zero-shot_2023 · bosselut_comet_2019 · COMET: Commonsense Transformers for Auto; zhao_exploration_2022 · chen_zs-bert_2021 · ZS-BERT: Towards Zero-Shot Relation Extr |
| general | `gcq07-most-cited` | 20 | ok | ji_survey_2022 · A Survey on Knowledge Graphs: Representa · 2022 · 615; tjong_kim_sang_introduction_2003 · Introduction to the CoNLL-2003 Shared Ta · 2003 · 610; riedel_modeling_2010-2 · Modeling relations and their mentions wi · 2010 · 389 |
| general | `gcq17-paper-tasks` | 206 | ok | tiange_xu_brief_2020 · A Brief Review of Relation Extraction Ba · RelationClassif, EndToEndRE; lingfeng_zhong_comprehensive_2023 · A Comprehensive Survey on Automatic Know · RelationIdentification, NER, Entitytypin; zheng_comprehensive_2024 · A Comprehensive Survey on Document-Level · RelationIdentification, EventExtraction |
| general | `gcq19-paper-datasets` | 126 | ok | zheng_comprehensive_2024 · A Comprehensive Survey on Document-Level · 20 · ACE2005, DOCRED, ReDocRED, MUC, Biored, ; bassignana_what_2022 · What do You Mean by Relation Extraction? · 17 · DOCRED, Conll04, FewRel, NYT, SciERC, Se; noauthor_deepstruct_2022 · DeepStruct: Pretraining of Language Mode · 16 · ACE2005, Ontonotes, ADE, Conll04, FewRel |
| general | `gcq53-value-states` | 96 | ok | ARCHI · unknown · 4; ARCHI · value · 134; BENCHMARKTYPE · unknown · 3 |
| specific | `ucd-scq0.14-task-hierarchy` | 116 | ok | zheng_comprehensive_2024 · A Comprehensive Survey on Document-Level · RelationIdentification; noauthor_constituency_2019 · A Constituency Parsing Tree based Method · RelationClassif; schneider_decade_2022 · A Decade of Knowledge Graphs in Natural  · RelationIdentification |
| specific | `ucd-scq1.8-systematic-surveys` | 7 | ok | lingfeng_zhong_comprehensive_2023 · A Comprehensive Survey on Automatic Know; schneider_decade_2022 · A Decade of Knowledge Graphs in Natural ; nora_madi_grammar_2019 · Grammar checking and relation extraction |
| specific | `ucd-scq2.11-datasets-created` | 19 | ok | ckb · CKB · noauthor_document-level_2019 · Document-Level N-ary Relation Extraction; comet · COMET · bosselut_comet_2019 · COMET: Commonsense Transformers for Auto; docred · DOCRED · yao_docred_2019 · DocRED: A Large-Scale Document-Level Rel |
| specific | `ucd-scq2.2-granularity` | 4 | ok | Sentences · 140; Document · 100; NSP · 4 |
| specific | `ucd-scq2.6-magnitudes` | 8 | ok | NBDATASET · 28 · 0 · 0.428571428571428571428571 · 1; NBDOC · 52 · 1 · 3.653846153846153846153846 · 6; NBENTITY · 50 · 1 · 3.92 · 7 |
| specific | `ucd-scq3.3-top-datasets` | 25 | ok | tacred · TACRED · 28 · Tacred; docred · DOCRED · 27 · Docred / DocRED / DocRed; nyt · NYT · 27 · Nyt |
| specific | `ucd-scq3.9-pretrained-models` | 84 | ok | BERT · 67 · 2023, 2019, 2021, 2020, 2022, 2024; Glove · 24 · 2019, 2020, 2021, 2022; Roberta · 22 · 2020, 2021, 2022, 2023, 2024 |
| specific | `ucd-workflow-exclusion` | 26 | ok | pang_deep_2019 · A Deep Neural Network Model for Joint En · DONE, EXAMPLE, TOCKECH, TO_EXCLUDE?; noauthor_partition_2021 · A Partition Filter Network for Joint Ent · DONE, TOCKECH, TO_EXCLUDE?; yuan_relation-specific_2020 · A Relation-Specific Attention Network fo · DONE, TOCKECH, TO_EXCLUDE? |
