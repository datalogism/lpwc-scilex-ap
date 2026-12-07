# Hand-written SHACL shapes: iteration 2

There are two levels, as for the CQs:

- **`general/`** holds the constraints of the application profile, valid for any SciLEx collection.
- **`specific/`** holds the constraints of one review's coding grid (`ucd-*`: use case UCD). They are all
  `sh:Warning`s for the review team.

## Writing rules (learned from the iter1 X-DigCheck report)

X-DigCheck evaluates each `(sh:NodeShape, sh:targetClass)` pair as follows:

1. it parses **each file alone**;
2. it takes the instances of the class, without inference;
3. it validates a **subgraph** against the whole file. The subgraph is the instances' own triples
   (CBD), plus **only the `rdf:type`** of the IRIs they point to.

A pair fails on any result, a warning included. Under that procedure, iter1's whole-graph-style
shapes produced about 20 k artefact results, so iter2 follows these rules:

| Rule | Why |
|---|---|
| **One targeted node shape per file.** | Another shape of the file would also fire on linked nodes of its class, and those carry only their type. |
| **Only `sh:targetClass`**, never `sh:targetSubjectsOf` / `sh:targetObjectsOf` / `sh:targetNode`. | X-DigCheck lists only `targetClass` pairs. The iter1 shapes using other targets were never scored, and still polluted other runs. |
| A shape with **several target classes** is allowed only when instances of those classes never link to each other. | Otherwise linked instances are validated with only their type. Example: iter1's paper shape over JournalArticle, ProceedingsPaper and BookChapter. |
| **Constrain only the focus node's own triples.** On linked nodes use only `sh:class`, `sh:nodeKind` and `sh:pattern` on the IRI. | The linked node's properties are not in the subgraph. Use no nested `sh:node`, no property paths of length > 1, and no `sh:inversePath`. |
| Facts about a linked node are read from **its IRI**, whose layout the profile fixes (`id/<scheme>/<value>`, `ar/<key>/<role>/<n>`, `coding/<DIM>/<value>`). | Example: "at most one DOI" is a `qualifiedValueShape [ sh:pattern "/id/doi/" ]`. |
| In `sh:sparql`, use **full IRIs, not escaped prefixed names** (`coding:TASK\/x`). | rdflib's SPARQL parser (pyshacl, X-DigCheck) keeps the backslash in the IRI. iter1's `TaskImplicationShape` and `DonePaperCodedShape` could never match. |

Cross-node constraints that need more than this are answered by CQs instead. Examples: "every
agent role belongs to exactly one resource", and "a paper has a first author whose person has a
family name".
