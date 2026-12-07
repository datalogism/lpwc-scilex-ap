# iter2: SHACL results (X-DigCheck), generated summary

X-DigCheck score: **21 / 24** (shape, target class) pairs pass (87.5 %). Full results: `xdigcheck_shacl_detail.json`.

| Shape | Target class | Instances | Status | Results (severity × constraint) |
|---|---|---:|---|---|
| `AgentRoleShape` (agent-role.shapes.ttl) | `RoleInTime` | 1224 | pass |  |
| `CitationCountShape` (citation-count.shapes.ttl) | `GlobalCitationCount` | 210 | pass |  |
| `CitedWorkShape` (cited-work.shapes.ttl) | `Expression` | 6047 | pass |  |
| `CodingConceptShape` (coding-concept.shapes.ttl) | `Concept` | 799 | pass |  |
| `CollectionItemShape` (collection-item.shapes.ttl) | `paper` | 210 | pass |  |
| `ConferenceShape` (conference.shapes.ttl) | `conference` | 72 | fail | 1 × Warning: eventPlace Several places for one conference: its eventtitle probably names more than one event (e.g. |
| `EmbodimentShape` (embodiment.shapes.ttl) | `Manifestation` | 210 | pass |  |
| `IdentifierShape` (identifier.shapes.ttl) | `Identifier` | 6269 | pass |  |
| `KGDatasetShape` (kg-dataset.shapes.ttl) | `Dataset` | 1 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `task` | 51 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `dataset` | 190 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `model` | 87 | pass |  |
| `LpwcEntityShape` (lpwc-entity.shapes.ttl) | `method` | 94 | pass |  |
| `OrganizationShape` (organization.shapes.ttl) | `Organization` | 21 | pass |  |
| `PersonShape` (person.shapes.ttl) | `Person` | 798 | pass |  |
| `BookShape` (venue-book.shapes.ttl) | `Book` | 1 | pass |  |
| `JournalShape` (venue-journal.shapes.ttl) | `Journal` | 25 | pass |  |
| `ProceedingsShape` (venue-proceedings.shapes.ttl) | `AcademicProceedings` | 63 | pass |  |
| `BinaryDimensionShape` (ucd-binary-dimension.shapes.ttl) | `Concept` | 799 | fail | 1 × Warning:  Value Subject: s Object: o Relation: p of binary dimension https://w3id.org/scilex/data/re<br>1 × Warning:  Value HeadEntity: s TailEntity: o Relation:p of binary dimension https://w3id.org/scilex/d<br>1 × Warning:  Value p(s,o) p(s,o) of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEARI<br>1 × Warning:  Value JsonData of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEARIZEDGR<br>1 × Warning:  Value None of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEARIZEDGRAPH_<br>1 × Warning:  Value [s]s[r]p[o]... of binary dimension https://w3id.org/scilex/data/re-slr/coding/LINEAR |
| `DonePaperCodedShape` (ucd-done-paper-coded.shapes.ttl) | `paper` | 210 | pass |  |
| `GranularityValuesShape` (ucd-granularity-values.shapes.ttl) | `Concept` | 799 | pass |  |
| `InterpretableTagShape` (ucd-interpretable-tag.shapes.ttl) | `Concept` | 799 | pass |  |
| `OrderOfMagnitudeShape` (ucd-order-of-magnitude.shapes.ttl) | `Concept` | 799 | pass |  |
| `TaskImplicationShape` (ucd-task-implication.shapes.ttl) | `paper` | 210 | fail | 82 × Warning:  Paper coded with TASK https://w3id.org/scilex/data/re-slr/coding/TASK/relationclassif but<br>45 × Warning:  Paper coded with TASK https://w3id.org/scilex/data/re-slr/coding/TASK/relationidentificati |
