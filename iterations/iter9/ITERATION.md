# Iteration 9: workflow provenance

- **Status:** built (2026-11-18); not yet validated with X-DigCheck (`validation/` empty).
- **Type:** mapping  <!-- graphlet | correction | mapping | extension -->
- **Participants:**
  - C. Ringwald (Champion).
  - Claude Code (Anthropic, Opus 5.5), AI assistant for the bundle parts (SciLEx side), the
    mapping, the shapes, the CQs and this note. A human contributor must review its work, per
    [`AI_USAGE.md`](../../AI_USAGE.md).
- **Reason:** a SciLEx release (a corpus filed in Zotero, then dumped as RDF) must carry the whole
  survey workflow: who did what, who annotated what, what was validated. Up to iter8 the survey
  bundle held most of it (journal, assignments, screening, exclusions) but the profile mapped only
  `venues`: the 14 k code annotations of the RE review had no creator, and the only
  `prov:Activity` was the mapping itself.
- **Built on:** iter8.

## Changes

| Area | Change | Requirement |
|---|---|---|
| Bundle (SciLEx) | New parts `campaigns`, `campaign_agents`, `proposals`, `proposal_codes`, `proposal_models`, `code_provenance`, `results` (`scilex/kg/bundle.py`). One identity per person (ORCID iD, user name, name and Zotero id are aliases); automatic annotators are `model:<id>`. | SR8, AR9 |
| Mapping | `rml/survey-workflow.rml.ttl` stages the rows (`urn:scilex:staging#wf*`); `sparql/03d-workflow.ru` resolves agents and builds the triples; `sparql/08-workflow-statuses.ru` declares the statuses used; `sparql/99` deletes the staging. | — |
| Agents | ORCID iD as is; pseudonym / user name -> `agent/<x>` (`prov:Agent`, `foaf:name` when the dump's level gives it); `model:<id>` -> `agent/model/<id>` and `filter:<C>` -> `agent/filter/<C>` (`prov:SoftwareAgent`, `rdfs:label`). | AR9, UCR6 |
| Campaigns | `campaign/<id>` a `sxv:AnnotationCampaign` (⊑ `prov:Activity`): title, identifier, `prov:startedAtTime`, `prov:wasAssociatedWith` its annotators and models. | AR1 |
| Proposals | One `oa:Annotation` per proposed value, `br/<key>/proposal/<campaign>/<DIM>/<value>`: target the paper, body the concept, `oa:classifying`, `dcterms:creator` the model(s), `sxv:confidence`, `dcterms:created`, `prov:wasGeneratedBy` the campaign. Proposed values get their coding concepts like the codes. | AR9, AR10 |
| Decisions | `<proposal>/review`: target the proposal, body `sxv:Accepted` / `sxv:Corrected` / `sxv:Rejected`, `oa:assessing`, creator and date of the decision. The codes a person set are `prov:wasDerivedFrom` the proposals. | AR13, AR14 |
| Codes | `dcterms:creator` (and `dcterms:created`) of each code annotation: the person who accepted or corrected it, else the paper's assigned annotators (ANNOT:). | AR3, UCR6 |
| Papers | `sxv:assignedAnnotator`; validation `br/<key>/validation/<md5>` (body `sxv:Validated`, `oa:assessing`); screening decision `br/<key>/screening` (body `sxv:Include` / `sxv:Exclude` / `sxv:Maybe`); exclusion `br/<key>/exclusion/<md5>` (body `sxv:Excluded`, `oa:moderating`, `sxv:criterion`, cause in `rdfs:comment`). | AR12, LR6, UCR17 |
| Journal | `activity/journal/<n>` a `sxv:WorkflowActivity` (⊑ `prov:Activity`): `sxv:activityType`, `dcterms:description`, `prov:wasAssociatedWith`, `prov:endedAtTime`; the dataset `prov:wasInfluencedBy` every activity and campaign. | LR1, LR5 |
| Ontology 0.9.0 | `sxv:AnnotationCampaign`, `sxv:WorkflowActivity`, `sxv:activityType`, `sxv:confidence`, `sxv:assignedAnnotator`, `sxv:criterion`, scheme `sxv:WorkflowStatuses` (accepted, corrected, rejected, validated, include, exclude, maybe, excluded). | — |
| Shapes | `annotation`: target a paper **or an annotation**; motivations `oa:assessing`, `oa:moderating` added; creator a `prov:Agent` or `prov:SoftwareAgent`; `prov:wasDerivedFrom` an annotation; `prov:wasGeneratedBy` a campaign. New `software-agent`, `annotation-campaign`, `workflow-activity`. | AR3, AR13 |
| CQ | New `gcq23-workflow-activities` (partial), `gcq28-exclusions`, `gcq36-campaigns`, `gcq40-automatic-annotations`, `gcq41-validated-papers`, `gcq42-decisions-on-annotations`; `gcq37` now names the annotators. | GCQ23, 28, 36, 37, 40–42 |

## Result on the data (before X-DigCheck)

The four use-case collections (`rdf_data/`) are unchanged: their bundles, written by
`scripts/survey_bundle.py`, have no workflow parts (same sizes as iter8).

On a SciLEx release of the RE review (385 papers, bundle of 1 179 papers; built by SciLEx, not
stored here): 379 k triples (152 k with iter8). 11 725 automatic proposals by 10 models and filters;
11 725 decisions (8 233 accepted, 3 477 corrected, 15 rejected); 8 414 codes with their person,
4 757 of them derived from a proposal; 5 772 codes without a known author (coded before SciLEx kept
decisions, no ANNOT: assignment); 216 exclusions by eligibility filters; 859 journal activities;
11 campaigns. SHACL: no new result; the iter8 results remain (two `void:inDataset` per paper of two
sub-corpora; sub-corpus datasets without `dcterms:conformsTo` / `prov:wasDerivedFrom`).

## Still open

- The **results** the papers report (`results` part: dataset, system, metric, score, who kept
  them) are in the bundle but not mapped: they need an evaluation-result model and a decision on
  dataset versions (UCR22).
- Screening decisions have no decider in files written before SciLEx recorded `decided_by` (SX-5).
- Pending proposals (`-AUTO` tags with no decision) are left out: they are not codes yet.
- Agreement studies (`agreement_*` parts, AR6) are still unmapped.
- An exclusion of a paper absent from the graph (a release keeps only the papers kept) is left out.

## How to rebuild

```bash
.venv/Scripts/python scripts/build_iteration.py iterations/iter9
.venv/Scripts/python iterations/iter9/ontology/scripts/build_ontology.py
.venv/Scripts/python scripts/graffoo.py iterations/iter9
.venv/Scripts/python scripts/orsd_todo.py iterations/iter9
```

SciLEx side: `python -m scilex.kg.sync_profile --local ../scilex-lpwc-ap`, then a release from
Consolidate → Release → "Download RDF".
