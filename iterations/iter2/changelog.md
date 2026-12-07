# Changelog: iter1 → iter2

## Data

- **Person names** are now split with the BibTeX rules. Persons without a family name went from 294
  to 0. Persons with two given names went from 76 to 0, and persons with two family names from 2 to
  0. There are now 798 persons (795 in iter1) because some names merged or split differently.
- **Publisher roles** held by nobody went from 63 to 0, so there are 1,224 roles (1,287 in iter1).
- **ISSN / ISBN** are now one identifier per value (44 values, iter1 had joined pairs). ISSNs are
  normalised. Both are attached to the container: 20 ISSN links on journals.
- **`lpwc:paper`** now types all 210 items (206 in iter1).
- Total: 67,637 triples (67,583 in iter1).

## Model

- No new term. Ontology 0.2.0 has `owl:priorVersion` 0.1.0.
- The ISSN / ISBN placement on the container follows OCDM: the identifier belongs to the resource it
  identifies.

## Shapes

- **iter1:** 2 files with 24 targeted pairs, plus 4 shapes with other targets that X-DigCheck never
  scored.
- **iter2:** 21 files, one targeted shape each, all with `sh:targetClass`.
- Dropped:
  - the inverse-path constraint "a role belongs to exactly one resource";
  - the path-based "a paper has an author role", which needs the role's triples.

  The CQs cover both instead: `gcq03-authors` and `gcq06-coauthors`.
- `ScholarlyPaperShape` and `LpwcPaperShape` are merged into `CollectionItemShape`, with
  `targetClass lpwc:paper`.
- New checks:
  - the ISSN value syntax;
  - a journal identifier is an ISSN or an ISBN;
  - a coding concept keeps its raw `skos:notation`;
  - a citation-count source is typed;
  - the KG description has `prov:wasDerivedFrom`.

## CQs

- `cq/specific/*.rq` moved to `cq/ucd-*.rq`.
- Added `gcq06-coauthors`, `gcq08-venues`, `gcq18-paper-methods-models`,
  `gcq52-uninterpretable-tags` and `gcq62-members-vs-cited`.
