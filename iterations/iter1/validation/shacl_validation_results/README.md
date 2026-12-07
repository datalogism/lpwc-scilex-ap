# Iteration 1: SHACL results (X-DigCheck)

**X-DigCheck score: 10 / 24 (shape, target class) pairs pass, which is 41.7 %.**
Source: project `scilex-lpwc-ap-local-mirror-262504`, iteration `iter1`, computed 2026-11-10T12:48Z.

- `../xdigcheck_dashboard.json` is the dashboard as X-DigCheck stores it (counts only).
- `xdigcheck_shacl_detail.json` holds the full results. It was produced by running X-DigCheck's own code
  (`pipeline.load_iteration_graphs`, `find_shape_files`, `iter_node_shapes`, `cbd_subgraph`,
  `shacl_validate`) inside its container on the cloned iteration. It is the same computation as the
  dashboard, with the pyshacl report kept instead of only its count.

## How X-DigCheck evaluates shapes (and why that matters)

X-DigCheck does **not** validate the whole KG against the whole shapes graph. Its procedure is as follows.

1. Each shape **file** is parsed on its own.
2. For each `sh:NodeShape` with `sh:targetClass C`, it takes the instances of `C`. The membership test uses
   no inference.
3. It builds a subgraph:
   - the CBD of those instances, meaning their outgoing triples plus blank nodes;
   - plus **only the `rdf:type`** of every IRI those triples point to.
4. It validates that subgraph against the **whole file**, using `inference=rdfs`.
5. A pair fails as soon as pyshacl's `conforms` is false, so a single `sh:Warning` is enough. The
   `violations` number counts only results of severity `sh:Violation`, which is why some failing pairs
   show 0.

The iter1 shapes were written for whole-graph validation, so most failures come from that mismatch:

| Artefact | What happens in the subgraph | Results it produced |
|---|---|---|
| **Nested `sh:node` on linked nodes** (roles → agents, paper → identifier / citation count / role) | The linked node is present with its type only, so every `minCount` on it fails | `pro:withRole`, `pro:isHeldBy`, `foaf:name`, `foaf:familyName`, `literal:hasLiteralValue`, `datacite:usesIdentifierScheme`, `c4o:hasGlobalCount*`: about 9 k results |
| **Inverse paths** (`^pro:isDocumentContextFor` in `AgentRoleShape`) | Incoming triples are never in the subgraph | 1,287, one per role |
| **Several targeted shapes in one file** | A linked node whose type is targeted by *another* shape of the file is validated with no properties | `CitedOnlyWorkShape` (cited works), `CodingConceptShape` (`skos:inScheme`, `skos:prefLabel`), `LpwcNamedEntityShape` (`foaf:name`), `ScholarlyPaperShape` in other classes' runs |
| **One shape with several target classes** (`ScholarlyPaperShape` → JournalArticle / ProceedingsPaper / BookChapter) | Papers of the *other* classes, cited by the papers under test, are targeted with their type only | `dcterms:title` / `foaf:name` minCount on cited papers and venues |
| **All UCD SPARQL shapes in one file** | All 4 shapes fire in each of the 4 runs | The same 9 `BinaryDimensionShape` warnings, reported four times |

## Real defects in the data (to correct in iteration 2)

| # | Finding | Evidence (X-DigCheck run) | Root cause |
|---|---|---|---|
| D1 | **294 persons have no `foaf:familyName`**, and **76 have two `foaf:givenName`** | `PersonShape → foaf:Person` (the persons' own triples are in the subgraph) | `bib2json.py` handles only the `Last, First` form. For `First Last` names it puts the whole name in `given`. The same person written both ways gets both values. |
| D2 | **2 persons have two `foaf:familyName`** (e.g. *Axel-Cyrille Ngonga Ngomo*) | `PersonShape` | `Ngonga Ngomo, Axel-Cyrille` and `Axel-Cyrille Ngonga Ngomo` split differently. |
| D3 | **63 publisher roles have no `pro:isHeldBy`** | `AgentRoleShape → pro:RoleInTime` | The role's subject template uses only `{ID}`, so the role is minted even when there is no publisher. Some entries also hold the string `nan`, an export artefact. |
| D4 | **Multi-valued ISSN fields** give one identifier such as `id/issn/22104968%2C%2015700844` | `VenueShape → fabio:Journal` (IRIs in the results) | `issn` holds "print, online" ISSNs separated by commas. |
| D5 | **9 `LINEARIZEDGRAPH_BIN` values are not binary** (`(s,p,o)`, `JsonData`, `p(s,o)`, …) | `ucd:BinaryDimensionShape` (specific level) | This is a **source / grid finding**. The review uses the `_BIN` dimension to describe the linearisation format, so it goes to the review team. The shape works as intended. |
| D6 | One conference has several `sxv:eventPlace` values | `ConferenceShape` (Warning) | Already known: the "Findings 2021" event title covers several events. |

## Passing pairs

`OrganizationShape`, `IdentifierShape`, `EmbodimentShape`, `VenueShape → AcademicProceedings / Book`,
`CitationCountShape`, `LpwcNamedEntityShape → task / model / method`, `KGDatasetShape`.
