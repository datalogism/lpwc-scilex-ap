# 08 -- iter9: the workflow statuses used as annotation bodies by sparql/03d (decisions on
# proposals, paper validation, screening, exclusion), declared in the graph as SKOS concepts
# of sxv:WorkflowStatuses so that the coding-concept and annotation shapes hold. After 04,
# which would give them a second skos:prefLabel. Only the statuses the graph uses.

PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX oa:   <http://www.w3.org/ns/oa#>
PREFIX sxv:  <https://w3id.org/scilex/vocab#>

INSERT {
  ?status a skos:Concept ;
      skos:inScheme sxv:WorkflowStatuses ;
      skos:prefLabel ?label ;
      skos:notation ?notation .
  sxv:WorkflowStatuses a skos:ConceptScheme ;
      skos:prefLabel "review workflow statuses"@en .
}
WHERE {
  VALUES (?status ?notation) {
    (sxv:Accepted "accepted") (sxv:Corrected "corrected") (sxv:Rejected "rejected")
    (sxv:Validated "validated") (sxv:Include "include") (sxv:Exclude "exclude")
    (sxv:Maybe "maybe") (sxv:Excluded "excluded")
  }
  FILTER EXISTS { ?annotation oa:hasBody ?status }
  BIND (STRLANG(?notation, "en") AS ?label)
}
