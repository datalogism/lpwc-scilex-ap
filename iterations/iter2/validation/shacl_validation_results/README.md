# Iteration 2: SHACL results (X-DigCheck), interpretation

**21 / 24 pairs pass (87.5 %)**; the per-pair table is in [`summary.md`](summary.md). The shapes
follow the rules in [`../../shapes/manual/README.md`](../../shapes/manual/README.md), so there are
no evaluation artefacts any more. All three remaining failures are **warnings about the source
data**, to be passed to the review team:

| Pair | Results | Finding | Where it should be fixed |
|---|---:|---|---|
| `ucd:TaskImplicationShape → lpwc:paper` | **82** papers coded `TASK:RelationClassif` and **45** coded `TASK:RelationIdentification` without `RelationExtraction` / `EndToEndRE` | The annotators treated "RC ⇒ RE" as implicit. This is exactly the inconsistency the TGDK reviewers pointed at (ORSD UCR20). | Either code RE explicitly, or declare the hierarchy RI ⊂ RC ⊂ RE as `skos:broader` in a **grid declaration** (iteration plan: extension) and infer the implied values. Afterwards the shape should only flag contradictions. |
| `ucd:BinaryDimensionShape → skos:Concept` | 9 values | `LINEARIZEDGRAPH_BIN` holds format descriptions (`(s,p,o)`, `JsonData`, `p(s,o)`, `HeadEntity: s TailEntity: o Relation:p`, …), not 0 / 1. Commas inside the values also split the tags. | Grid: split into `LINEARIZEDGRAPH_BIN` (0/1) and a `LINEARIZEDGRAPH_FORMAT` dimension, or recode. |
| `sxsh:ConferenceShape → lpwc:conference` | 1 conference | The `eventtitle` "Findings 2021" covers several events (EMNLP / ACL Findings), so one conference gets several places. | Source data: use distinct event titles. Model: the venue chain iteration (series / edition, VR4). |

## Data defects of iter1, now fixed (X-DigCheck evidence)

| iter1 defect | iter2 |
|---|---|
| D1/D2: person names (294 without family name, 76 with two given names, 2 with two family names) | `PersonShape` **passes** |
| D3: 63 publisher roles held by nobody | `AgentRoleShape` **passes** |
| D4: "print, online" ISSN pairs minted as one identifier | `IdentifierShape` (ISSN syntax) and `JournalShape` **pass** |
| Rule shapes never evaluated (`targetSubjectsOf`, escaped IRIs) | Now evaluated: `DonePaperCodedShape` passes and `TaskImplicationShape` reports the finding above |
