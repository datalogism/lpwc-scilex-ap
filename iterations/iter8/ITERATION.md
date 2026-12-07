# Iteration 8: venue chain

- **Status:** built (2026-11-12); X-DigCheck report in `validation/`.
- **Type:** new graphlet  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the venue analysis, the mapping, the shapes,
    the CQ and this note. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** ORSD §10.c (iter8, formerly iter7) and the iter7 report. Up to iter7, each BibLaTeX
  `eventtitle` gave one `lpwc:conference` with the place on it. Eventtitles mix levels (`AAAI` for
  14 papers of several years, `ACL 2019 7`, `WWW '22: The ACM Web Conference 2022`), so one node
  gathered several events and places: the "Findings 2021" warning of the `conference` shape since
  iter2. Book series written as journals (LNCS `0302-9743` in *Series* / ISSN) stayed untitled
  journals (iter7).
- **Built on:** iter7.

## Changes

| Area | Change | Requirement |
|---|---|---|
| Conference series | `lpwc:conference` = the **series** (LPWC level), IRI `conference/<series>`. The series key drops years (`2019`, `'22`, `-23`), ordinals (`21st`), edition numbers (`ACL 2019 7`) and a subtitle after an acronym (`iPRES 2025: The 21st …` → `iPRES`). `lpwcp:hasConference` points to it, as before. | VR5 |
| Conference edition | New `bibo:Conference` per series and year, IRI `conference/<series>/<year>`: `dcterms:isPartOf` the series, `dcterms:date` (`xsd:gYear`, from the eventtitle, else the paper's date), `rdfs:label` the raw eventtitle(s), `sxv:eventPlace`. Papers and their proceedings are `bibo:presentedAt` the edition. | VR4 |
| Book series as journals | `mappings/alignments/book-series-issn.json`: ISSNs of book series often exported as journals (LNCS, CEUR-WS, CCIS, LNBIP, AISC, LNNS, LNEE, SCI, FAIA…). A `fabio:Journal` with one of them becomes a `fabio:BookSeries` and is named from the table (`{{KNOWN_SERIES}}`, `sparql/07-venue-chain.ru`). | VR9 |
| Mapping | FnO functions `conferenceSeriesIri`, `conferenceEditionIri`. **morph-kgc 2.10 crashes on FnO literals** (`KeyError: 'reference_results'`), so the series name and the year are computed in `sparql/07` (the raw eventtitle is staged on the series and deleted in `99`). | — |
| Shapes | `conference` = series shape (one name; no place). New `conference-edition` (series, year, label; one place = warning, which moved here). `collection-item`: at most one `bibo:presentedAt`. | VR4 |
| CQ | New `gcq11-conference-editions`. | GCQ11 |
| Ontology 0.8.0 | BIBO reused (`bibo:Conference`, `bibo:presentedAt`; usage-inferred declarations, since the BIBO source could not be fetched); `sxv:eventPlace` now on the edition. | NFR3 |

## Result on the data (before X-DigCheck)

| Collection | Series | Editions | Editions with several places |
|---|---:|---:|---|
| re-slr | 42 | 72 | `findings/2021`: *Findings* is published with ACL and EMNLP, two events |
| t84-tools | 45 | 44 | — |
| chdo-lifecycle | 3 | 3 | — |
| goblin-wg11-survey | 14 | 15 | — |

LNCS and FAIA "journals" are now named book series (t84-tools, goblin-wg11-survey).

## Still open

- Series spelled differently are not merged: `ACL` vs. `Annual Meeting of the Association for
  Computational Linguistics`; `EMNLP` vs. `Conference on Empirical Methods in Natural Language
  Processing (EMNLP)`. Matching by acronym or DBLP key (VR5) is the next step.
- *Findings of ACL / EMNLP* is a publication venue, not an event; it needs the booktitle to tell
  which main conference it goes with.
- BibLaTeX `location` is sometimes the publisher's city (`Cham`), not the event's place.
- SciLEx side: `docs/ontology-dev/developments.md` SX-23 (venue fields of the Zotero push).

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter8
.venv/Scripts/python iterations/iter8/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter8
.venv/Scripts/python scripts/orsd_todo.py iterations/iter8
```
