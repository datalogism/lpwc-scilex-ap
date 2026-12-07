# Iteration 7: venue names from the survey bundle

- **Status:** built (2026-11-12); X-DigCheck report in `validation/`.
- **Type:** mapping  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the diagnosis, the bundle part, the mapping
    and this note. A human contributor must review its work, per [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** the iter6 X-DigCheck report. The main failing shape since iter3 is
  `venue-journal.shapes.ttl`: **217 journals without a title** (t84-tools 173, chdo-lifecycle 33,
  goblin-wg11-survey 11). Cause: SciLEx's Zotero push writes the ISSN into Zotero's *Series*
  field and drops the venue name, so the BibLaTeX export has `series = {0004-4024}` and no
  `journaltitle`. The name is still in the SciLEx collection folder: `aggregated_results.csv`,
  column `journalAbbreviation` (the full name the API returned), next to the ISSN in `serie`.
- **Built on:** iter6. First use of the iter5 survey bundle (SR1) in the mapping.

## Changes

| Area | Change | Requirement |
|---|---|---|
| Survey bundle | New part **`venues`** in `scripts/survey_bundle.py`: per paper, `journal` (name), `issn`, `conference`, from `aggregated_results.csv`, joined to the citation keys by DOI, else normalised title. Bundles written for t84-tools (`CulturalHeritageAItoolsDOMAINSoft`, 482 venues) and chdo-lifecycle (`CDHOLifecycle`, 79 venues). goblin-wg11-survey and re-slr have no SciLEx collection folder here. | SR1, VR2, VR8 |
| Profiles | `t84-tools.json` names its bundle (`"survey"`); chdo-lifecycle already did. | SR1 |
| Mapping | `rml/survey-venues.rml.ttl` stages the venue name on the paper; `sparql/06-survey-venues.ru` gives an untitled journal the name its papers carry (most frequent, then smallest), with `dcterms:source` the bundle. `sparql/99` deletes the staging triples. `build_iteration.py` runs `rml/*survey*.rml.ttl` only for profiles that name a bundle. | VR2 |
| Profile / ontology | 0.7.0. No new term. | — |
| CQ fix (iter6) | `gcq04-abstract-link-oa` reused its counted variables as aggregate aliases ("Variable used when already in-scope"); it failed in iter3–iter6. Fixed in iter6 and iter7. | GCQ4 |

## Result on the data (before X-DigCheck)

| Collection | Untitled journals iter6 | iter7 | Left |
|---|---:|---:|---|
| t84-tools | 173 | 2 | `0302-9743` (LNCS, a book series typed journal: the item is a chapter); `2352-751X` (no name in SciLEx either) |
| chdo-lifecycle | 33 | 0 | — |
| goblin-wg11-survey | 11 | 11 | no SciLEx collection folder: a curated library |

## Still open

- **SciLEx (to report, SX):** the Zotero push should write the venue name to *Publication* and the
  ISSN to *ISSN*, not to *Series*. The bundle is a workaround for libraries already pushed.
- Book series written as journals (LNCS) and chapters exported as `@article`: venue chain
  (VR3–VR5, VR9), next venue iteration.

## How to rebuild

```bash
python scripts/survey_bundle.py ../SciLEx/output/CulturalHeritageAItoolsDOMAINSoft \
    iterations/iter7/raw_data/8.4Tools.json --out iterations/iter7/raw_data/8.4Tools.survey.json
python scripts/survey_bundle.py ../SciLEx/output/CDHOLifecycle \
    iterations/iter7/raw_data/CHDO_Lifecycle.json --out iterations/iter7/raw_data/CHDO_Lifecycle.survey.json
.venv/Scripts/python scripts/build_iteration.py iterations/iter7
.venv/Scripts/python iterations/iter7/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter7
.venv/Scripts/python scripts/orsd_todo.py iterations/iter7
```

`survey_bundle.py` needs PyYAML and pandas (system Python here; the project venv lacks PyYAML).
