# Mappings — iteration 2: SciLEx BibLaTeX → RDF (SciLEx-AP)

```
raw_data/<collection>.bib
   │  (1) scripts/bib2json.py            generic BibLaTeX → JSON (no domain logic)
   ▼
raw_data/<collection>.json             tables: entries · creators (ordered) · lists (keywords) · identifiers (issn, isbn)
   │  (2) rml/scilex-bib.rml.ttl         RML-Core + RML-FNML, run by morph-kgc 2.10.0
   │      functions/scilex_udfs.py       FnO functions (sxfn:) = all SciLEx/review-specific parsing
   ▼
raw graph
   │  (3) sparql/01..05-*.ru             SPARQL UPDATE refinement, applied in order (Oxigraph)
   ▼
rdf_data/scilex-re-slr.ttl
```

Run all three stages with `python scripts/build_iteration.py iterations/iter2`.

**Changed in iter2 (correction, driven by the iter1 X-DigCheck report):**

- `bib2json.py` applies the BibTeX name rules and repairs the lossy `, Given Family` form (451 names).
- `bib2json.py` drops `nan` / `None` field values.
- `bib2json.py` splits `issn` / `isbn` into an `identifiers` table and normalises ISSNs.
- RML: `:ListedIdentifier`. Every collection item is typed `lpwc:paper`.
- `01-literals.ru` moves ISSN / ISBN to the container.
- `02-agent-roles.ru` removes roles held by nobody.

## (1) Generic JSON

`bib2json.py` applies only BibLaTeX syntax rules. It converts LaTeX to Unicode and removes
protective braces. It splits name lists on ` and ` with 1-based positions and splits each name with
the BibTeX rules (First von Last / von Last, Jr, First). When one person is written both ways, the
explicit `Last, First` form wins. It splits separated lists (`keywords`) on top-level commas and
multi-valued identifier fields (`issn`, `isbn`) on `,` `;` or spaces. Every field is kept except
null tokens (`nan`, `None`). There is one export repair: SciLEx/Zotero pushes write some names as
`, Given Family`, with the whole name in the given part (ORSD D4), and these are re-split.

## (2) RML + FnO

| Triples map | Produces |
|---|---|
| `:BibliographicResource` | `br/<key>`: FaBiO type (`sxfn:fabioType`), title, short title, abstract, date, language, rights, volume / number, identifiers, embodiment, venue (`sxfn:entityIri`), LPWC conference, publisher role, outgoing `cito:cites` (`sxfn:noteCitationTargets`, exploded) |
| `:IncomingCitation` | `<citing> cito:cites br/<key>` from the note's `citing` list (exploded *subject*) |
| `:Embodiment` | `br/<key>/re/1`: URL (`sxfn:urlIri`, only valid http(s)), access date, page range |
| `:DoiIdentifier`, `:ArxivIdentifier`, `:ListedIdentifier` (+`Link`) | `id/<scheme>/<value>` (`datacite:Identifier`). ISSN / ISBN come one row per value from the `identifiers` table. |
| `:Journal`, `:BookContainer`, `:Conference` | venues: `fabio:Journal`, `fabio:AcademicProceedings` / `fabio:Book`, `lpwc:conference` |
| `:PublisherRole`, `:PublisherAgent` | `ar/<key>/publisher/1` → `ra/org/<slug>` |
| `:CreatorRole`, `:CreatorContext`, `:Person` | `ar/<key>/<field>/<n>` (`pro:withRole` via `sxfn:proRole`, `sxv:position`) → `ra/person/<slug>` |
| `:CodingAnnotation`, `:CodingConcept` | `br/<key> dcterms:subject coding/<DIM>/<key>`; concept in scheme `coding/<DIM>` (`sxfn:codingConcept`, `sxfn:codingScheme`) |

FnO functions (`https://w3id.org/scilex/fn#`) are used **only for IRI-valued term maps**. morph-kgc
2.10.0 crashes on literal-valued FnO results, and 2.8.1 does not explode list results, so the
literal derivations are done in step (3).

## (3) SPARQL refinement

| File | Does |
|---|---|
| `01-literals.ru` | types dates (`xsd:date` / `gYearMonth` / `gYear`), splits `prism:pageRange` into start / end page, normalises DOI values, moves ISSN / ISBN from the item to its container |
| `02-agent-roles.ru` | `oco:hasNext` between consecutive roles of the same list; removes roles held by nobody (entries without publisher) |
| `03-citations.ru` | merges `br/doi/<doi>` stubs into corpus papers with the same DOI; types the remaining (cited-only) works and gives them a DOI identifier; adds C4O global citation counts |
| `04-coding.ru` | `skos:altLabel` / `skos:prefLabel` from raw tags; LPWC lifting (TASK → `hasTask`, DATASET → `usesDataset`, PTM / MODEL → `hasModel`, ARCHI → `hasMethod`, DATASET_CREATED → `introducedBy`); PTM ≡ MODEL alignment |
| `05-dataset.ru` | `dcat:Dataset` description of the KG + `prov:wasDerivedFrom` the source file |

## Coding-tag normalisation (UCD grid)

`DIM:value` tags: the dimension is upper-cased and de-typo'd (`TASL→TASK`, `DATSET/DARASET→DATASET`).
Values get a key:
- `?` becomes `unknown`; `NSP` / `Ns` become `not-specified`; `None` becomes `none`.
- `10^k`, `10ᵏ` and `10°` become `1e<k>` for `NB*` dimensions.
- Any other value is lower-cased alphanumerics, so `NER` = `Ner` and `RelationClassif` = `Relationclassif`.

Tags without a prefix go to `WORKFLOW` (DONE, TO_EXCLUDE?, EXAMPLE, STAR, TOCKECH, …) or `TOPIC`.
Tags that cannot be parsed go to `UNPARSED`. Iteration 2+ should move these tables into a
per-collection grid declaration (ORSD UCR3, D22).
