# iter4: SHACL results (X-DigCheck), generated summary

X-DigCheck score: **21 / 28** (shape, target class) pairs pass (75.0 %). Full results: `xdigcheck_shacl_detail.json`.

| Shape | Target class | Instances | Status | Results (severity × constraint) |
|---|---|---:|---|---|
| `AgentRoleShape` (agent-role.shapes.ttl) | `RoleInTime` | 5027 | pass |  |
| `CitationCountShape` (citation-count.shapes.ttl) | `GlobalCitationCount` | 1083 | pass |  |
| `CitedWorkShape` (cited-work.shapes.ttl) | `Expression` | 6097 | pass |  |
| `CodingConceptShape` (coding-concept.shapes.ttl) | `Concept` | 1689 | pass |  |
| `CollectionItemShape` (collection-item.shapes.ttl) | `paper` | 1083 | fail | 1 × Violation: embodiment More than 1 values on br3:noauthor_efficient_2026->frbr:embodiment<br>1 × Violation: embodiment More than 1 values on br3:noauthor_image_2024-2->frbr:embodiment<br>1 × Violation: embodiment More than 1 values on br3:noauthor_idol_2024->frbr:embodiment<br>1 × Violation: embodiment More than 1 values on br3:noauthor_multi-source_2025->frbr:embodiment<br>1 × Violation: embodiment More than 1 values on br3:noauthor_transforming_2019->frbr:embodiment<br>1 × Violation: embodiment More than 1 values on br3:noauthor_vision_2025->frbr:embodiment |
| `ConferenceShape` (conference.shapes.ttl) | `conference` | 135 | fail | 1 × Warning: eventPlace Several places for one conference: its eventtitle probably names more than one event (e.g. |
| `EmbodimentShape` (embodiment.shapes.ttl) | `Manifestation` | 1356 | pass |  |
| `IdentifierShape` (identifier.shapes.ttl) | `Identifier` | 7309 | fail | 1 × Violation:  DOI values are lower-case, prefix-free DOIs (10.NNNN/...); ISSN values are NNNN-NNNC. |
| `KGDatasetShape` (kg-dataset.shapes.ttl) | `Dataset` | 4 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `task` | 55 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `dataset` | 190 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `model` | 89 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `method` | 94 | pass |  |
| `OrganizationShape` (organization.shapes.ttl) | `Organization` | 139 | pass |  |
| `PersonShape` (person.shapes.ttl) | `Person` | 3701 | fail | 1 × Violation: familyName A person has exactly one family name. |
| `BookShape` (venue-book.shapes.ttl) | `Book` | 35 | pass |  |
| `JournalShape` (venue-journal.shapes.ttl) | `Journal` | 294 | fail | 217 × Violation: title Less than 1 values on <…>->dcterms:title |
| `ProceedingsShape` (venue-proceedings.shapes.ttl) | `AcademicProceedings` | 120 | pass |  |
| `BookSeriesShape` (venue-series.shapes.ttl) | `BookSeries` | 22 | pass |  |
| `ScoreValueShape` (uca-score-values.shapes.ttl) | `Concept` | 1689 | pass |  |
| `AnnotatorScoreShape` (ucb-annotator-score-values.shapes.ttl) | `Concept` | 1689 | pass |  |
| `EntityIdShape` (ucc-entity-id.shapes.ttl) | `Concept` | 1689 | pass |  |
| `BinaryDimensionShape` (ucd-binary-dimension.shapes.ttl) | `Concept` | 1689 | fail | 1 × Warning:  Value p(s,o) p(s,o) of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEARI<br>1 × Warning:  Value JsonData of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEARIZEDGR<br>1 × Warning:  Value [s]s[r]p[o]... of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEAR<br>1 × Warning:  Value (entytyType: s, (r:o),...) of binary dimension https://w3id.org/scilex/data/re-slr/c<br>1 × Warning:  Value (s,p,o) of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEARIZEDGRA<br>1 × Warning:  Value <…>s<…> o <…> p <…>... of binary dimension https://w3id.org/scilex/data/re-slr/codin |
| `DonePaperCodedShape` (ucd-done-paper-coded.shapes.ttl) | `paper` | 1083 | pass |  |
| `GranularityValuesShape` (ucd-granularity-values.shapes.ttl) | `Concept` | 1689 | pass |  |
| `InterpretableTagShape` (ucd-interpretable-tag.shapes.ttl) | `Concept` | 1689 | pass |  |
| `OrderOfMagnitudeShape` (ucd-order-of-magnitude.shapes.ttl) | `Concept` | 1689 | pass |  |
| `TaskImplicationShape` (ucd-task-implication.shapes.ttl) | `paper` | 1083 | fail | 82 × Warning:  Paper coded with TASK https://w3id.org/scilex/data/re-slr/coding/TASK/relationclassif but<br>45 × Warning:  Paper coded with TASK https://w3id.org/scilex/data/re-slr/coding/TASK/relationidentificati |
