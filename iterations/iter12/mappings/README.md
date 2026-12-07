# Mappings — iteration 3: SciLEx BibLaTeX → RDF (SciLEx-AP)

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

Run all three stages with `python scripts/build_iteration.py iterations/iter3` (`--only <slug>` for one collection).

**Since iter3, one pipeline maps every collection.** `mappings/collections/<slug>.json` is a
*collection profile*. It gives:
- the collection's slug, which also sets its IRI namespace (`https://w3id.org/scilex/data/<slug>/`);
- its source `.bib` file, title, description and use case (UCA–UCD);
- its **tag grammar**: declared dimensions (names or regex patterns), dimension aliases (typos and
  renamings such as `TASL`→`TASK` or `SCR_REL`→`REL_SCORE`), the `DIM/value` slash form, and plain
  tags grouped as `WORKFLOW`, `ACQUISITION`, `PRESENCE` or `CONTRIBUTION`.

For each profile, `scripts/build_iteration.py`:
1. fills the `{{BASE}}`, `{{JSON}}`, `{{TITLE}}`, ... placeholders of `rml/*.rml.ttl` and
   `sparql/*.ru`;
2. points the FnO functions at the profile (`SCILEX_PROFILE`);
3. writes `rdf_data/<slug>.ttl`.

| Collection | Use case | Profile | Output |
|---|---|---|---|
| SciLEx RE systematic review | UCD | `re-slr.json` | `rdf_data/re-slr.ttl` |
| INFINITY T8.4 tools (raw SciLEx) | UCA | `t84-tools.json` | `rdf_data/t84-tools.ttl` |
| CHDO lifecycle (multi-annotator) | UCB | `chdo-lifecycle.json` | `rdf_data/chdo-lifecycle.ttl` |
| GOBLIN WG1.1 KE survey | UCC | `goblin-wg11-survey.json` | `rdf_data/goblin-wg11-survey.ttl` |
| Survey2026 RE review (SciLEx release with results) | UCE | `survey2026.json` | `rdf_data/survey2026.ttl` |

The profile is the first step towards the grid declaration of ORSD UCR3 / D22. Value types,
questions and hierarchies are planned for the extension iteration.

**New in iter3**

`bib2json.py`:
- plain quotes are protected from the LaTeX decoder, which turned `'nb_cited'` into `ŉb_cited`;
- placeholders cannot collide any more;
- the second lossy name form `, Given, Family` is repaired;
- name variants that differ only in punctuation, case or accents are harmonised.

FnO functions:
- slugs are Unicode- and accent-aware; with ASCII-only slugs, Cyrillic names had collapsed into one
  person, `ra/person/unnamed`;
- `sxfn:seriesIssnIris` / `sxfn:seriesIri` read `series` as ISSNs (raw SciLEx) or as a book-series
  name;
- citation notes in the `{'citing_dois', 'cited_dois', 'nb_citations', 'source'}` form are read too.

RML:
- `void:inDataset` gives collection membership;
- ISSNs come from `series`;
- `prism:versionIdentifier` holds software versions;
- `:BookSeries` (`fabio:BookSeries`) is part of the proceedings / book chain;
- the note is copied to a staging predicate.

SPARQL:
- `01` completes ISSN identifiers minted from IRIs, and makes an ISSN-only journal for journal
  articles without `journaltitle`;
- `03` takes the global citation count from `nb_citations` with its source API, and drops the
  staging triples;
- `05` writes one `dcat:Dataset` per collection.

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

## New in iter11 (Survey2026, a complete SciLEx release)

- `collections/survey2026.json`: the 90 dimensions of the review's grid, generated from its
  `annotation_grid.csv`, with the survey bundle SciLEx wrote at the release (`raw_data/Survey2026.survey.json`)
  and the Zotero export (`raw_data/Survey2026.bib`, with the `zoterocollections` field for the sub-corpora).
- LPWC roles `evalDataset` and `trainDataset` (`ap_profile.py` `LPWC_ROLES`, `LPWC_QUALIFIED`): the
  dimension's codes are lifted to `lpwcp:usesDataset` and to `sxv:evaluatesOn` / `sxv:trainsOn`. The
  datasets of the reported results are the values of the `evalDataset` dimension when the grid has
  one (`functions/scilex_udfs.py` `_role_dimension`), so results and codes meet on one IRI.
- Tag origin `proposal`: `<DIM>-AUTO:` tags (automatic proposals waiting for a person) go to schemes
  of their own, `coding/<DIM>-AUTO`, typed `sxv:ProposalTags`; they are never lifted into LPWC.
- `tags.bundle_carried` (in `_scilex-defaults.json`): the tags the survey bundle carries as parts
  (`ANNOT:`, `ANNOT_VALID_BY:`, `DELETED_BY:`, `AGREEMENT_COPY:`, `SCREEN:`) are not mapped as
  codes when the profile names a bundle.
- `_scilex-defaults.json` also declares the citation-metric tags (`CITATIONS`, `PAGERANK`...), `BK`,
  `KEEP` and `ADDED_BY`.
- `sparql/03e-results.ru`: the agents of the results are resolved in a sub-select (the step went
  from 700 s to 160 s on 35,442 results).
- `scripts/build_iteration.py` writes graphs above 200,000 triples with its own Turtle writer
  (rdflib's needed more than 20 minutes for 992,248 triples; same triples, 8 s).
