# iter8: SHACL results (X-DigCheck), generated summary

X-DigCheck score: **22 / 28** (shape, target class) pairs pass (78.6 %). Full results: `xdigcheck_shacl_detail.json`.

| Shape | Target class | Instances | Status | Results (severity × constraint) |
|---|---|---:|---|---|
| `AgentRoleShape` (agent-role.shapes.ttl) | `RoleInTime` | 5027 | pass |  |
| `AnnotationShape` (annotation.shapes.ttl) | `Annotation` | 12252 | pass |  |
| `CitationCountShape` (citation-count.shapes.ttl) | `GlobalCitationCount` | 1083 | pass |  |
| `CitedWorkShape` (cited-work.shapes.ttl) | `Expression` | 6097 | pass |  |
| `CodingConceptShape` (coding-concept.shapes.ttl) | `Concept` | 1689 | pass |  |
| `CollectionItemShape` (collection-item.shapes.ttl) | `paper` | 1083 | pass |  |
| `ConferenceEditionShape` (conference-edition.shapes.ttl) | `Conference` | 134 | fail | 1 × Warning: eventPlace Several places for one edition: the eventtitles of its papers probably name different even |
| `ConferenceShape` (conference.shapes.ttl) | `conference` | 104 | pass |  |
| `EmbodimentShape` (embodiment.shapes.ttl) | `Manifestation` | 1356 | pass |  |
| `IdentifierShape` (identifier.shapes.ttl) | `Identifier` | 7309 | fail | 1 × Violation:  DOI values are lower-case, prefix-free DOIs (10.NNNN/...); ISSN values are NNNN-NNNC. |
| `KGDatasetShape` (kg-dataset.shapes.ttl) | `Dataset` | 4 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `task` | 55 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `dataset` | 190 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `model` | 89 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `method` | 94 | pass |  |
| `OrganizationShape` (organization.shapes.ttl) | `Organization` | 139 | pass |  |
| `OutOfGridValueShape` (out-of-grid-value.shapes.ttl) | `OutOfGridValue` | 0 | no_data |  |
| `PersonShape` (person.shapes.ttl) | `Person` | 3701 | fail | 1 × Violation: familyName A person has exactly one family name. |
| `BookShape` (venue-book.shapes.ttl) | `Book` | 35 | pass |  |
| `JournalShape` (venue-journal.shapes.ttl) | `Journal` | 291 | fail | 11 × Violation: title Less than 1 values on <…>->dcterms:title |
| `ProceedingsShape` (venue-proceedings.shapes.ttl) | `AcademicProceedings` | 120 | pass |  |
| `BookSeriesShape` (venue-series.shapes.ttl) | `BookSeries` | 25 | pass |  |
| `ScoreValueShape` (uca-score-values.shapes.ttl) | `Concept` | 1689 | pass |  |
| `AnnotatorScoreShape` (ucb-annotator-score-values.shapes.ttl) | `Concept` | 1689 | pass |  |
| `EntityIdShape` (ucc-entity-id.shapes.ttl) | `Concept` | 1689 | pass |  |
| `DonePaperCodedShape` (ucd-done-paper-coded.shapes.ttl) | `paper` | 1083 | pass |  |
| `InterpretableTagShape` (ucd-interpretable-tag.shapes.ttl) | `Concept` | 1689 | pass |  |
| `TaskImplicationShape` (ucd-task-implication.shapes.ttl) | `paper` | 1083 | fail | 82 × Warning:  Paper coded with TASK https://w3id.org/scilex/data/re-slr/coding/TASK/relationclassif but<br>45 × Warning:  Paper coded with TASK https://w3id.org/scilex/data/re-slr/coding/TASK/relationidentificati |
