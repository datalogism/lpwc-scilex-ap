# Iteration 1 — Proposed ontologies for the SciLEx application profile

> Digest of candidate ontologies to reuse for describing SciLEx output (`scilex-lpwc-ap`).
> Core choices: **Linked Papers With Code (LPWC)** for the ML layer and the
> **OpenCitations Data Model (OCDM) / SPAR ontologies** for the bibliographic and citation layer.
> Compiled 2026-11-10. Each IRI is marked ✅ when checked against a primary source; anything
> unmarked still needs checking before it is used in axioms or shapes.

---

## 1. What SciLEx data needs to be described

**Aggregated CSV columns** (`output/<collect>/aggregated_results.csv`):
`title, publisher, itemType, authors, language, abstract, archiveID, archive, date, DOI, url,
rights, pages, journalAbbreviation, volume, serie, issue, pdf_url, collect_keywords,
conferenceName, ss_citation_count, ss_reference_count, quality_score, extra, nb_cited,
nb_citation, citation_threshold, relevance_score, bonus_keyword_tags`

**Papers With Code / Hugging Face enrichment** (BibTeX fields → current `scilex:` terms in
`SciLEx/scilex/rdf/mappings.py`):
`task, ptm (pretrained model), archi (architecture), hfdataset, framework, githubstars,
citingdatasets, pwcurl, hfurl, archiveprefix, relevancescore`

**What the current export uses** (`SciLEx/scilex/rdf/namespaces.py`): BIBO, DCTERMS, FOAF,
schema.org, PROV, plus 12 home-grown terms in `https://w3id.org/scilex/vocab#`
(`Collection, collectedFrom, relevanceScore, task, pretrainedModel, architecture, usesDataset,
framework, githubStars, citedByDataset, papersWithCodeUrl, huggingFaceUrl`).

Goal of the profile: replace as many `scilex:` terms as possible with LPWC and OCDM/SPAR terms,
and keep a minimal `scilex:` extension for what nothing else covers (the review pipeline's scores).

---

## 2. Core ontology A — Linked Papers With Code (LPWC)

| | |
|---|---|
| Source ✅ | <https://github.com/metaphacts/linkedpaperswithcode> → `ontologies/linkedpaperswithcode-ontology.ttl` (also `.owl`) |
| Ontology IRI ✅ | `https://linkedpaperswithcode.com/ontology#` (the IRI does **not** resolve: HTTP 404) |
| Class base ✅ | `https://linkedpaperswithcode.com/class/` |
| Property base ✅ | `https://linkedpaperswithcode.com/property/` |
| Prefix | none published — we propose `lpwc:` (classes) and `lpwcp:` (properties) |
| Licence | MIT (repo, © 2023 D. Lamprecht); the TTL itself carries no licence statement |
| Reference | Färber & Lamprecht, *Linked Papers With Code*, ISWC 2023 poster, arXiv:2310.20475 |

**Classes ✅** (lowercase local names): `paper, task, method, dataset, dataloader, model,
evaluation, evaluationresult, repository, repositoryreferences, conference, category, area`;
reuses `https://semopenalex.org/class/Author`. There are no `rdfs:subClassOf` axioms.

**Object properties ✅**: `usedForTask, hasDataLoader, introducedBy, hasDataset,
hasEvaluationResult, hasModel, hasTask, hasEvaluation, usesDataset, hasMethod,
hasOfficialRepository, hasRepositoryReferences, hasRepository, hasConference, hasSubtask,
mainCategory, hasParent`

**Datatype properties ✅**: `hasVariant, numberPapers, modality, introducedByUrl, introducedYear,
codeSnippet, creatorName, hasURLAbstract, metricName, metricValue (xsd:string!),
usesExtraTrainingData, hasFramework, paperMentionsRepository, repositoryMentionsPaper, dblpURL`

**Terms it reuses from other vocabularies ✅**: `dcterms:{title, description, abstract, date,
issued, language, creator}`, `foaf:{name, homepage}`, `fabio:{hasURL, hasArXivID}`,
`dbpprop:{fullname, category, area, acronym}`.

**Characteristics to keep in mind**
- No `rdfs:domain`/`rdfs:range` declarations: domains and ranges exist only as SHACL NodeShapes
  inside the same file. We can reuse those shapes directly in `shapes/automatic/`.
- Instance IRIs ✅ (papers, tasks, methods, conferences, categories):
  `https://linkedpaperswithcode.com/paper/<pwc-slug>`, `…/task/<id>`, `…/method/<slug>`,
  `…/conference/<name-year>`, `…/methods/category/<name>`. Because SciLEx stores `pwcurl`, the
  LPWC paper IRI can be built directly from it, which gives a link to the LPWC KG for free.
- Patterns for dataset, model, evaluation and repository IRIs are not yet confirmed (see
  transformation scripts 02–06).
- Spelling mismatch: the ontology uses `fabio:hasArXivID`, while script `01_papers.py` uses
  `fabio:hasArXivId`. **Check against FaBiO** before reusing either spelling.
- Paperswithcode.com was shut down (2025). SciLEx now enriches from `paperswithcode.co`, so LPWC is
  a frozen snapshot. Reusing its *schema* is fine; links to its *instances* will only cover older
  papers.

---

## 3. Core ontology B — OpenCitations Data Model (OCDM) on SPAR

| | |
|---|---|
| Spec ✅ | *The OpenCitations Data Model* v2.1.0, 2023-02-24 (Daquino, Massari, Peroni, Shotton) — <https://github.com/opencitations/metadata/tree/master/documentation> |
| Ontology ✅ | OCO <https://w3id.org/oc/ontology> (v2.0, 2019-09-19); `oco:` = `https://w3id.org/oc/ontology/` (slash form) |
| Licence | SPAR ontologies are CC-BY 4.0. The OCDM data model document licence was not checked. |

**Entity types ✅**

| OCDM abbr. | Entity | Class |
|---|---|---|
| `br` | bibliographic resource | `fabio:Expression` + subclass |
| `re` | resource embodiment | `fabio:Manifestation` (`DigitalManifestation`, `PrintObject`) |
| `ra` | responsible agent | `foaf:Agent` |
| `ar` | agent role | `pro:RoleInTime` |
| `id` | identifier | `datacite:Identifier` |
| `ci` | citation | `cito:Citation` |
| `be` | bibliographic reference | `biro:BibliographicReference` |
| `de` / `rp` / `pl` | discourse element / in-text pointer / pointer list | `deo:DiscourseElement` / `c4o:InTextReferencePointer` / `c4o:SingleLocationPointerList` |
| `an` | reference annotation | `oa:Annotation` |
| — | dataset / distribution | `dcat:Dataset` / `dcat:Distribution` |
| — | provenance snapshot | `prov:Entity` |

**Properties used by each entity ✅**
- **br**: `dcterms:title`, `fabio:hasSubtitle`, `frbr:partOf`, `frbr:part`, `cito:cites`,
  `prism:publicationDate`, `frbr:embodiment`, `fabio:hasSequenceIdentifier`, `prism:edition`,
  `pro:isDocumentContextFor`, `dcterms:relation`, `datacite:hasIdentifier`
- **ar**: `pro:withRole` (`pro:author | pro:editor | pro:publisher`), `pro:isHeldBy`, `oco:hasNext`
  (author order)
- **ra**: `foaf:name`, `foaf:givenName`, `foaf:familyName`, `dcterms:relation`,
  `datacite:hasIdentifier`
- **re**: `dcterms:format`, `prism:startingPage`, `prism:endingPage`, `frbr:exemplar` (URL)
- **id**: `literal:hasLiteralValue`, `datacite:usesIdentifierScheme`
  (`datacite:doi | orcid | issn | isbn | pmid | pmcid | url | oci …`)
- **ci**: `cito:hasCitingEntity`, `cito:hasCitedEntity`, `cito:hasCitationCreationDate`,
  `cito:hasCitationTimeSpan`, `cito:hasCitationCharacterisation`
- **dataset**: `dcterms:{title, description, issued, modified, license}`, `dcat:{keyword, theme,
  distribution, landingPage}`, `void:{subset, sparqlEndpoint}`
- **prov snapshot**: `prov:{generatedAtTime, invalidatedAtTime, specializationOf, wasDerivedFrom,
  hadPrimarySource, wasAttributedTo}`, `oco:hasUpdateQuery`

**Prefixes ✅**: `fabio: http://purl.org/spar/fabio/`, `frbr: http://purl.org/vocab/frbr/core#`,
`cito: http://purl.org/spar/cito/`, `c4o: http://purl.org/spar/c4o/`,
`datacite: http://purl.org/spar/datacite/`,
`literal: http://www.essepuntato.it/2010/06/literalreification/`,
`pro: http://purl.org/spar/pro/`, `prism: http://prismstandard.org/namespaces/basic/2.0/`,
`biro: http://purl.org/spar/biro/`, `deo: http://purl.org/spar/deo/`,
`doco: http://purl.org/spar/doco/`, `fr: http://purl.org/spar/fr/`, `oa: http://www.w3.org/ns/oa#`,
`co: http://purl.org/co/`, `void: http://rdfs.org/ns/void#`, `foaf: http://xmlns.com/foaf/0.1/`.

**Type mapping in the OCDM JSON-LD context ✅** — this mapping can serve directly as the
SciLEx `itemType` → FaBiO table:
`article→fabio:JournalArticle`, `inproceedings→fabio:ProceedingsPaper`,
`inbook→fabio:BookChapter`, `book→fabio:Book`, `proceedings→fabio:AcademicProceedings`,
`thesis→fabio:Thesis`, `techreport→fabio:ReportDocument`, `dataset→fabio:DataFile`,
`standard→fabio:SpecificationDocument`, `periodical_journal/volume/issue→fabio:Journal/JournalVolume/JournalIssue`,
`series→fabio:Series`, `web content→fabio:WebContent`, `peer review→fr:ReviewVersion`.
There is **no** `fabio:Proceedings` class; use `fabio:AcademicProceedings`.

---

## 4. Candidate catalogue — assessment

Ratings: **Core** = reuse in iter1 · **Use** = reuse for specific fields · **Align** = mapping
only, in `mappings/` · **Skip** = out of scope for SciLEx data.

### 4.1 Bibliographic & scholarly publishing

| Prefix | Ontology | Rating | Role in the profile |
|---|---|---|---|
| fabio | FRBR-aligned Bibliographic Ontology (SPAR) | **Core** | Paper types (`br`), embodiments (`re`), `hasSequenceIdentifier`, URLs |
| cito | Citation Typing Ontology (SPAR) | **Core** | `cito:cites` replaces `bibo:cites`; `cito:Citation` for the citation graph; citation intent later |
| frbr | FRBR core | **Core** | `frbr:partOf` (article → issue → volume → journal), `frbr:embodiment`, `frbr:exemplar` |
| pro | Publishing Roles Ontology (SPAR) | **Core** | Ordered authorship and publisher roles (`ar`) |
| biro | Bibliographic Reference Ontology (SPAR) | Use | Only if SciLEx keeps raw reference strings (`ss_reference_count` → references) |
| doco | Document Components Ontology (SPAR) | Skip (iter1) | Full-text structure; SciLEx has no full text yet |
| pso | Publishing Status Ontology (SPAR) | Use | Preprint vs. published status (arXiv vs. DOI version) |
| scoro | Scholarly Contributions & Roles Ontology (SPAR) | Align | Contributor roles beyond author/editor. v1.10.2 ✅ (`http://purl.org/spar/scoro/2026-10-05`) defines **no** CRediT roles, only near-equivalents (`scoro:data-curator`, `develops-methodology`, `creates-software`, …) → map these to CRediT (§4.5) |
| citof | *unverified* (CiTO-related; check the catalogue entry) | ? | Possibly citation functions; relevant only once intent classification exists |
| bibo | Bibliographic Ontology | **Align** | Current SciLEx export; keep `bibo:` ↔ `fabio:`/`cito:` alignments for backward compatibility |
| frbre / frbrer | FRBR entities (IFLA FRBRer / FRBR extended) | Skip | Library-cataloguing depth; `frbr:` core is enough |
| bibframe | BIBFRAME (LoC) | Skip | Library cataloguing; different Work/Instance model from FaBiO |
| mads | MADS/RDF (LoC authorities) | Skip | Authority records |
| isbd | ISBD elements | Skip | Library cataloguing |
| rdac, rdae, rdafrbr, rdag1–3, rdai, rdam, rdarel, rdarel2, rdarole, rdau, rdaw | RDA element sets | Skip | Library cataloguing (RDA); too fine-grained and no counterpart in SciLEx data |

> The pasted list announces 31 ontologies but contains 28. The missing ones should be checked
> (the SPAR modules `c4o`, `datacite`, `deo`, `fr` are likely candidates and are already used by
> OCDM; see §3).

**SPAR modules used by OCDM but not in the pasted list** — add them to the core:
`c4o` (citation counts: `c4o:hasGlobalCitationFrequency` for `nb_citation` / `ss_citation_count`; check
the exact term), `datacite` (identifiers), `literal` (literal reification).

### 4.2 Agents, persons & organisations

| Prefix | Ontology | Rating | Role |
|---|---|---|---|
| foaf | FOAF | **Core** | `ra` (`foaf:Agent`/`Person`), names; already used by OCDM and LPWC |
| org | W3C Organization Ontology | Use (later) | Author affiliations, if SciLEx collects them from OpenAlex |
| person | W3C ISA Person core | Skip | Overlaps with FOAF; adds nothing for authors |
| bio | BIO biographical vocabulary | Skip | Life events; out of scope |
| agrelon | Agent Relationship Ontology | Skip / Use for analyses | Co-authorship analyses could use `foaf:knows` or a derived relation instead |
| rel | RELATIONSHIP vocabulary | Skip | Social relations |
| part | Participation ontology | Skip | Covered by `pro:RoleInTime` |
| whois | *unverified* | Skip | Not relevant |
| gc | *unverified* | ? | Check the catalogue entry |
| rdaa | RDA agent properties | Skip | Library cataloguing |
| meetups | *unverified* (events) | Skip | Conferences are covered by `lpwc:conference` + `fabio:AcademicProceedings` |

Also consider (not in the list): `https://semopenalex.org/class/Author`, which is already the range
of `dcterms:creator` in LPWC. Aligning it with `foaf:Agent` connects the two cores.

### 4.3 Provenance & versioning

| Prefix | Ontology | Rating | Role |
|---|---|---|---|
| prov | PROV-O | **Core** | Collection runs (`scilex:Collection ⊑ prov:Activity`), source API (`prov:hadPrimarySource`), OCDM snapshots |
| pav | Provenance, Authoring & Versioning | Use | `pav:retrievedFrom`, `pav:retrievedOn`, `pav:version` for the API harvest of each record |
| p-plan | P-Plan | Use (iter3) | The 5-phase filtering pipeline as a plan, with steps and the variables each step uses (thresholds) |

### 4.4 Metadata, vocabularies & data catalogues

| Prefix | Ontology | Rating | Role |
|---|---|---|---|
| dcterms | DCMI Terms | **Core** | title, abstract, language, rights, subject; shared by OCDM and LPWC |
| dcat | DCAT | **Core** | A SciLEx collection published as a `dcat:Dataset` with distributions (TTL/BibTeX/CSV), as OCDM does |
| skos | SKOS | Use | `collect_keywords`, `bonus_keyword_tags` and LPWC task/area hierarchies as concept schemes |
| dcite | DataCite ontology (SPAR `datacite:`) — *check that the prefix is the same* | **Core** | Identifiers (DOI, arXiv, ORCID) per OCDM |
| schema | schema.org | Align | Current export uses `schema:citationCount`, `schema:codeRepository`; keep as alignment for Web/SEO use |
| dce | Dublin Core Elements 1.1 | Skip | Superseded by `dcterms` |
| dctype | DCMI Type vocabulary | Use | `dctype:Software`, `dctype:Dataset` for non-paper resources (repositories, HF datasets) |
| dcam | DCMI Abstract Model | Skip | Meta-level |
| skosxl | SKOS-XL | Skip | Label reification not needed |
| iso-thes, uneskos | ISO 25964 / UNESKOS | Skip | Thesaurus extensions |
| modp, mdr | *unverified* | ? | Check the catalogue entries |
| dbpedia-owl | DBpedia ontology | Align | LPWC already reuses `dbpprop:{fullname, acronym, area, category}`; keep these as-is |

> The list announces 17 ontologies but contains 14.

### 4.5 CRediT — Contributor Roles Taxonomy (NISO)

| | |
|---|---|
| Source ✅ | <https://credit.niso.org/> — ANSI/NISO standard approved 2022 (Z39.104-2022, according to the URL slug only) |
| Licence ✅ | CC-BY 4.0 |
| Machine-readable form | **None found.** NISO publishes no RDF, SKOS or JSON-LD and no namespace. Each role has a page URL and a UUID "Role ID". |
| Rating | **Use** — whenever a source supplies contributor roles (JATS full text, Crossref/OpenAlex where present) |

**The 14 roles ✅** (IRI = role page `https://credit.niso.org/contributor-roles/<slug>/`):
`conceptualization, data-curation, formal-analysis, funding-acquisition, investigation,
methodology, project-administration, resources, software, supervision, validation,
visualization, writing-original-draft, writing-review-editing`.

**Proposed modelling.** NISO publishes no RDF, so the profile ships its own SKOS rendering at
`ontology/modules/credit-skos.ttl`:
- Each role page URL becomes the concept IRI: `a skos:Concept, pro:Role`, with
  `skos:prefLabel`, `skos:definition` and `dcterms:identifier "<UUID>"`, all inside
  `skos:inScheme <https://credit.niso.org/>`.
- The roles plug into the OCDM agent-role pattern unchanged:
  `br pro:isDocumentContextFor [ a pro:RoleInTime ; pro:withRole <https://credit.niso.org/contributor-roles/software/> ; pro:isHeldBy ra ]`.
  `pro:author` stays as the generic authorship role, and CRediT roles are added next to it.
- `skos:closeMatch` mappings to the nearest SCoRO individuals go in `mappings/`.
- Using the role page URLs as identifiers matches what JATS4R recommends
  (<https://jats4r.niso.org/credit-taxonomy/>, *not yet checked*).

**What SciLEx provides today.** The current SciLEx data has **no contributor roles**: `authors` is a
plain ordered list. CRediT is therefore a forward-looking slot in the profile, with a CQ and a SHACL
shape that are optional. It becomes populated once a contributor-role enrichment exists.

---

## 5. Proposed mapping of SciLEx fields to target terms (draft)

| SciLEx field | Target | Source |
|---|---|---|
| (paper) | `a fabio:<Type>, lpwc:paper` (type from `itemType`, OCDM table) | OCDM + LPWC |
| `title` | `dcterms:title` | both |
| `abstract` | `dcterms:abstract` | LPWC |
| `authors` | `pro:isDocumentContextFor [ a pro:RoleInTime ; pro:withRole pro:author ; pro:isHeldBy [ a foaf:Agent ; foaf:givenName ; foaf:familyName ] ; oco:hasNext … ]` | OCDM |
| `DOI` | `datacite:hasIdentifier [ datacite:usesIdentifierScheme datacite:doi ; literal:hasLiteralValue "…" ]` | OCDM |
| `archiveID` (arXiv) | identifier with scheme arXiv, or `fabio:hasArXivID` (spelling to check) | LPWC/FaBiO |
| `date` | `prism:publicationDate` (+ `dcterms:date` for LPWC compatibility) | OCDM |
| `journalAbbreviation`, `volume`, `issue` | `frbr:partOf` chain `JournalIssue → JournalVolume → Journal`, `fabio:hasSequenceIdentifier` | OCDM |
| `conferenceName` | `frbr:partOf fabio:AcademicProceedings` + `lpwcp:hasConference lpwc:conference` | OCDM + LPWC |
| `publisher` | agent role with `pro:publisher` | OCDM |
| `pages` | `frbr:embodiment [ a fabio:Manifestation ; prism:startingPage ; prism:endingPage ]` | OCDM |
| `url`, `pdf_url` | `frbr:embodiment [ a fabio:DigitalManifestation ; frbr:exemplar <url> ; dcterms:format "application/pdf" ]` | OCDM |
| `language`, `rights` | `dcterms:language`, `dcterms:rights` | DCMI |
| `nb_citation`, `ss_citation_count` | C4O global citation count (term to check), one per source API | SPAR C4O |
| citation edges (`bibo:cites`) | `cito:cites` + `cito:Citation` (`ci`) with creation date and time span | OCDM |
| `archive` (source API) | `prov:hadPrimarySource` / `pav:retrievedFrom` | PROV / PAV |
| `task` | `lpwcp:hasTask lpwc:task` | LPWC |
| `hfdataset` | `lpwcp:usesDataset lpwc:dataset` | LPWC |
| `ptm`, `archi` | `lpwcp:hasModel lpwc:model` / `lpwcp:hasMethod lpwc:method` | LPWC |
| repo + `framework` | `lpwcp:hasOfficialRepository [ a lpwc:repository ; fabio:hasURL ; lpwcp:hasFramework ]` | LPWC |
| `pwcurl` | `owl:sameAs <https://linkedpaperswithcode.com/paper/<slug>>` | LPWC |
| `hfurl` | `fabio:hasURL` on the HF model/dataset | FaBiO |
| `collect_keywords`, `bonus_keyword_tags` | `dcterms:subject` → `skos:Concept` | SKOS |
| `githubStars` | **no equivalent** → `scilex:githubStars` on `lpwc:repository` | extension |
| `relevance_score`, `quality_score`, `citation_threshold` | **no equivalent** → `scilex:` extension (or P-Plan variables in iter3) | extension |
| collection run | `scilex:Collection ⊑ prov:Activity`; output `dcat:Dataset` | PROV + DCAT |

---

## 6. Modelling decisions to make in iter1

1. **Two "paper" classes.** OCDM types a paper as `fabio:Expression`; LPWC types it as `lpwc:paper`.
   Proposal: dual-type every SciLEx paper, and in `mappings/` state `lpwc:paper rdfs:subClassOf fabio:Expression`.
2. **Identifiers: reified vs. plain.** OCDM reifies identifiers (`datacite:Identifier` nodes); BIBO
   and LPWC use plain literals (`bibo:doi`, `fabio:hasArXivID`). Proposal: follow OCDM (reified),
   so data can be merged with OpenCitations Meta.
3. **Author order.** Use the OCDM `oco:hasNext` linked list. SciLEx author lists are ordered, so
   this keeps the order without needing `rdf:Seq`.
4. **Our own IRIs.** The export currently mints `http://example.org/pub/`. Proposal: use
   `https://w3id.org/scilex/<collect>/{br,ra,ar,id,re,ci}/<n>`, following the OCDM pattern.
5. **Backward compatibility.** Keep `bibo:`/`schema:` as alignments in `mappings/`, not as
   primary terms.
6. **The `scilex:` extension** shrinks to `Collection, githubStars, relevanceScore, qualityScore,
   citationThreshold`.

## 7. Open checks

- [ ] FaBiO spelling: `hasArXivID` vs `hasArXivId`
- [ ] C4O citation-count term name and pattern (`c4o:hasGlobalCitationFrequency` / `c4o:GlobalCitationCount`)
- [ ] `fabio:Preprint` exists? (for arXiv items, otherwise `fabio:Expression` + PSO status)
- [ ] LPWC instance IRI patterns for dataset / model / repository (transformation scripts 02–06)
- [ ] Catalogue entries marked *unverified*: `citof`, `gc`, `whois`, `meetups`, `modp`, `mdr`, `dcite`
- [ ] Missing catalogue entries (31 vs 28 bibliographic, 17 vs 14 metadata)
- [ ] CRediT: JATS4R identifier convention (role page URL vs. UUID); exact standard number on niso.org
- [ ] Which SciLEx sources expose CRediT roles (Crossref `contributor role`? OpenAlex? none?)
