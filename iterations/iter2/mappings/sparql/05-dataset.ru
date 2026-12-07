# 05 -- Dataset-level metadata (DCAT + PROV), as OCDM does for its own datasets.

PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX dcat:    <http://www.w3.org/ns/dcat#>
PREFIX prov:    <http://www.w3.org/ns/prov#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>

INSERT DATA {
  <https://w3id.org/scilex/data/re-slr/>
      a dcat:Dataset ;
      dcterms:title "SciLEx systematic literature review on Relation Extraction"@en ;
      dcterms:description "Bibliographic records, citation links and review coding of the SciLEx relation-extraction systematic literature review, mapped to the scilex-lpwc-ap application profile (OCDM/SPAR + Linked Papers With Code)."@en ;
      dcterms:conformsTo <https://w3id.org/scilex/ap/lpwc> ;
      prov:wasDerivedFrom <https://w3id.org/scilex/data/re-slr/source/SciLex_RE_SystLitReview.bib> .

  <https://w3id.org/scilex/data/re-slr/source/SciLex_RE_SystLitReview.bib>
      a prov:Entity ;
      rdfs:label "SciLex_RE_SystLitReview.bib (Zotero BibLaTeX export of the SciLEx RE review)"@en .
}
