# 03e -- iter10: results the papers report (rml/survey-results.rml.ttl). ORSD UCR22, UCR23.
#
# After 03d (agents resolved: st:wfAgentIri) and before 04 (labels of every concept, the
# result datasets and metrics included) and 08 (statuses used as bodies). Without a survey
# bundle, or without a `results` part, there are no staging triples and nothing changes.
# Only results on papers of the graph are kept.
#
# Pattern (Linked Papers With Code evaluation model, values typed by the profile):
#
#   br/<key> lpwcp:hasEvaluation evaluation/<id>
#   evaluation/<id> a lpwc:evaluation
#       lpwcp:hasModel   model/<system>       (br/<key>/model/<system> for a generic name: "Ours")        (lpwcp:introducedBy br/<key> when it is the paper's own system)
#       lpwcp:hasDataset coding/<DATASET>/<d>  (a version: the coded dataset the grid's lineage names,
#                                              else .../<d>/version/<v>, dcterms:isVersionOf the dataset)
#       lpwcp:hasTask coding/<TASK>/<t>       (when the bundle gives the task)
#       sxv:datasetSplit, sxv:evaluationSetting, sxv:proposedSystem, sxv:sourceTable, sxv:tableKind,
#       sxv:sourceCaption / sourceRowLabel / sourceColumnLabel / sourceCell (when the bundle gives them)
#       prov:wasDerivedFrom br/<key>           (source: the paper itself, read from its table)
#       prov:wasAttributedTo agent/model/<id>  (the model that read the table)
#       lpwcp:hasEvaluationResult evaluation/<id>/result
#   evaluation/<id>/result a lpwc:evaluationresult
#       lpwcp:metricName "micro-F1" ; sxv:metric metric/micro-f1 ; lpwcp:metricValue 71.5 (xsd:decimal)
#   evaluation/<id>/review a oa:Annotation   (target the evaluation, body sxv:Accepted | sxv:Corrected,
#       oa:assessing, dcterms:creator the person who kept it, dcterms:created)
#
# Steps: (a) evaluations of the papers of the graph; (b) systems; (c) datasets and versions;
# (d) split, setting, table; (e) metric and value; (f) extraction and review provenance.

PREFIX rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd:     <http://www.w3.org/2001/XMLSchema#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX foaf:    <http://xmlns.com/foaf/0.1/>
PREFIX skos:    <http://www.w3.org/2004/02/skos/core#>
PREFIX prov:    <http://www.w3.org/ns/prov#>
PREFIX oa:      <http://www.w3.org/ns/oa#>
PREFIX lpwc:    <https://linkedpaperswithcode.com/class/>
PREFIX lpwcp:   <https://linkedpaperswithcode.com/property/>
PREFIX sxv:     <https://w3id.org/scilex/vocab#>
PREFIX st:      <urn:scilex:staging#>

# (a) one evaluation per kept result, on the papers of the graph
INSERT {
  ?br a lpwc:paper ; lpwcp:hasEvaluation ?ev .
  ?ev a lpwc:evaluation , prov:Entity ;
      dcterms:identifier ?id ;
      prov:wasDerivedFrom ?br ;
      lpwcp:hasEvaluationResult ?er .
  ?er a lpwc:evaluationresult .
  ?r st:resEval ?ev ; st:resResult ?er .
}
WHERE {
  ?r st:resId ?id ; st:resPaper ?br .
  FILTER EXISTS { ?br dcterms:title ?title }
  BIND (IRI(CONCAT("{{BASE}}evaluation/", ENCODE_FOR_URI(?id))) AS ?ev)
  BIND (IRI(CONCAT(STR(?ev), "/result")) AS ?er)
} ;

# (b) systems. A generic name ("Ours", "Proposed model", "Baseline") names a different system in
# every paper: it gets an IRI under the paper, not a shared one.
INSERT { ?r st:resModel ?m }
WHERE {
  ?r st:resEval ?ev ; st:resPaper ?br ; st:resSystem ?name ; st:resSystemIri ?shared .
  FILTER (?name != "")
  BIND (REGEX(STR(?name),
        "^(ours|our (model|method|approach|system|framework)|(the )?proposed( model| method| approach| system)?|this work|baselines?|full model)$",
        "i") AS ?generic)
  BIND (IF(?generic, IRI(CONCAT(STR(?br), "/model/", STRAFTER(STR(?shared), "{{BASE}}model/"))), ?shared) AS ?m)
} ;
# lpwc:model is a skos:Concept in this profile (ontology 00-ap-core): systems form the
# collection's scheme <{{BASE}}model>, labelled by sparql/04 from their notation.
INSERT {
  ?ev lpwcp:hasModel ?m .
  ?m a lpwc:model , skos:Concept ; skos:inScheme <{{BASE}}model> ; skos:notation ?name .
  <{{BASE}}model> a skos:ConceptScheme ; skos:prefLabel "systems of the reported results"@en .
}
WHERE { ?r st:resEval ?ev ; st:resModel ?m ; st:resSystem ?name } ;
INSERT { ?m foaf:name ?name }
WHERE {
  { SELECT ?m (MIN(?n) AS ?name) WHERE { ?r st:resModel ?m ; st:resSystem ?n } GROUP BY ?m }
  FILTER NOT EXISTS { ?m foaf:name ?any }
} ;
INSERT { ?ev sxv:proposedSystem ?proposed }
WHERE {
  ?r st:resEval ?ev ; st:resProposed ?p .
  BIND (LCASE(STR(?p)) IN ("true", "1") AS ?proposed)
} ;
# the paper's own system is introduced by the paper (ORSD CR5)
INSERT { ?m lpwcp:introducedBy ?br }
WHERE { ?r st:resEval ?ev ; st:resModel ?m ; st:resPaper ?br . ?ev sxv:proposedSystem true } ;
# a system with the key of a value of a model / method dimension of the grid (PTM, MODEL, ARCHI)
# is that value (D41)
INSERT { ?m skos:exactMatch ?code }
WHERE {
  VALUES (?scheme ?lpwcProp ?lpwcClass) {
{{LPWC_LIFTING}}
  }
  FILTER (?lpwcClass IN (lpwc:model, lpwc:method))
  ?r st:resModel ?m .
  FILTER (STRSTARTS(STR(?m), "{{BASE}}model/"))
  BIND (IRI(CONCAT(STR(?scheme), "/", STRAFTER(STR(?m), "{{BASE}}model/"))) AS ?code)
  ?code a skos:Concept .
} ;

# (c) datasets: the concept of the collection's dataset dimension (shared with the grid codes),
# or a named version of it (UCR22)
INSERT {
  ?d a skos:Concept , lpwc:dataset ;
     skos:inScheme ?scheme ;
     skos:notation ?notation .
  ?scheme a skos:ConceptScheme .
}
WHERE {
  ?r st:resEval ?ev ; st:resDataset ?d ; st:resDatasetNotation ?notation .
  BIND (IRI(REPLACE(STR(?d), "/[^/]*$", "")) AS ?scheme)
} ;
INSERT { ?d foaf:name ?name }
WHERE {
  { SELECT ?d (MIN(?n) AS ?name) WHERE { ?r st:resEval ?ev ; st:resDataset ?d ; st:resDatasetName ?n } GROUP BY ?d }
  FILTER NOT EXISTS { ?d foaf:name ?any }
  FILTER NOT EXISTS { ?coded dcterms:subject ?d }  # a grid code: sparql/04 names it from its label
} ;
# a version the grid's lineage declares (Re-TACRED of TACRED) is that coded dataset (sparql/03f
# links it to the original); it gets its concept here when no paper codes it
INSERT {
  ?v a skos:Concept , lpwc:dataset ; skos:inScheme ?scheme ; skos:notation ?notation .
}
WHERE {
  ?r st:resEval ?ev ; st:resVersionIri ?v ; st:resVersionNotation ?notation .
  BIND (IRI(REPLACE(STR(?v), "/[^/]*$", "")) AS ?scheme)
} ;
INSERT { ?v foaf:name ?name }
WHERE {
  { SELECT ?v (MIN(?n) AS ?name) WHERE { ?r st:resEval ?ev ; st:resVersionIri ?v ; st:resVersionNotation ?t ; st:resVersion ?n } GROUP BY ?v }
  FILTER NOT EXISTS { ?v foaf:name ?any }
  FILTER NOT EXISTS { ?coded dcterms:subject ?v }
} ;
# any other named version: a dataset of its own, in the same scheme, never merged with the original
INSERT {
  ?v a lpwc:dataset , skos:Concept ;
     skos:inScheme ?scheme ;
     skos:notation ?notation ;
     dcterms:isVersionOf ?d ;
     foaf:name ?name .
  ?d lpwcp:hasVariant ?version .
}
WHERE {
  { SELECT ?v ?d (MIN(?vn) AS ?version) (MIN(?dn) AS ?dname) (MIN(?dt) AS ?tag)
    WHERE { ?r st:resEval ?ev ; st:resVersionIri ?v ; st:resDataset ?d ; st:resVersion ?vn ;
               st:resDatasetName ?dn ; st:resDatasetNotation ?dt .
            FILTER (CONTAINS(STR(?v), "/version/")) }
    GROUP BY ?v ?d }
  BIND (IRI(REPLACE(STR(?d), "/[^/]*$", "")) AS ?scheme)
  BIND (CONCAT(?dname, " (", ?version, ")") AS ?name)
  BIND (CONCAT(?tag, " (", ?version, ")") AS ?notation)
} ;
INSERT { ?ev lpwcp:hasDataset ?target }
WHERE {
  ?r st:resEval ?ev ; st:resDataset ?d .
  OPTIONAL { ?r st:resVersionIri ?v }
  BIND (COALESCE(?v, ?d) AS ?target)
} ;

# (c') task, when the bundle gives it: the concept of the collection's task dimension
INSERT {
  ?ev lpwcp:hasTask ?t .
  ?t a skos:Concept , lpwc:task ; skos:inScheme ?scheme ; skos:notation ?notation .
}
WHERE {
  ?r st:resEval ?ev ; st:resTask ?t ; st:resTaskNotation ?notation .
  BIND (IRI(REPLACE(STR(?t), "/[^/]*$", "")) AS ?scheme)
} ;

# (d) split, setting, source table, table kind and the cell as the paper writes it
INSERT { ?ev sxv:tableKind ?kind }
WHERE { ?r st:resEval ?ev ; st:resKind ?kind . FILTER (?kind != "") } ;
INSERT { ?ev sxv:sourceCaption ?v }
WHERE { ?r st:resEval ?ev ; st:resCaption ?v . FILTER (?v != "") } ;
INSERT { ?ev sxv:sourceRowLabel ?v }
WHERE { ?r st:resEval ?ev ; st:resRowLabel ?v . FILTER (?v != "") } ;
INSERT { ?ev sxv:sourceColumnLabel ?v }
WHERE { ?r st:resEval ?ev ; st:resColumnLabel ?v . FILTER (?v != "") } ;
INSERT { ?ev sxv:sourceCell ?v }
WHERE { ?r st:resEval ?ev ; st:resCell ?v . FILTER (?v != "") } ;
INSERT { ?ev sxv:datasetSplit ?split }
WHERE { ?r st:resEval ?ev ; st:resSplit ?split . FILTER (?split != "") } ;
INSERT { ?ev sxv:evaluationSetting ?setting }
WHERE { ?r st:resEval ?ev ; st:resSetting ?setting . FILTER (?setting != "") } ;
INSERT { ?ev sxv:sourceTable ?table }
WHERE {
  ?r st:resEval ?ev ; st:resTable ?t .
  FILTER (REGEX(STR(?t), "^[0-9]+$"))
  BIND (xsd:integer(?t) AS ?table)
} ;

# (e) metric (a concept of the collection's metric scheme, keeping the spelling) and value
INSERT {
  ?er lpwcp:metricName ?metric ; sxv:metric ?mc .
  ?mc a skos:Concept ; skos:inScheme <{{BASE}}metric> ; skos:notation ?metric .
  <{{BASE}}metric> a skos:ConceptScheme ; skos:prefLabel "evaluation metrics"@en .
}
WHERE { ?r st:resResult ?er ; st:resMetric ?metric ; st:resMetricIri ?mc . FILTER (?metric != "") } ;
INSERT { ?er lpwcp:metricValue ?value }
WHERE {
  ?r st:resResult ?er ; st:resValue ?raw .
  FILTER (REGEX(STR(?raw), "^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)([eE][+-]?[0-9]+)?$"))
  BIND (xsd:decimal(xsd:double(STR(?raw))) AS ?value)
} ;

# (f) provenance: the model that read the table, the person who kept or corrected the result
# (iter11: the agents are resolved once, in a sub-select; joining every result with every staging
# node of the same agent made this step quadratic on a review with 35,000 results)
INSERT { ?ev prov:wasAttributedTo ?agent }
WHERE {
  { SELECT DISTINCT ?a ?agent WHERE { ?n st:wfAgent ?a ; st:wfAgentIri ?agent . FILTER (?a != "") } }
  ?r st:resExtractor ?a ; st:resEval ?ev .
} ;
INSERT {
  ?ra a oa:Annotation ;
      oa:hasTarget ?ev ;
      oa:hasBody ?status ;
      oa:motivatedBy oa:assessing .
}
WHERE {
  ?r st:resEval ?ev ; st:resOutcome ?outcome .
  VALUES (?outcome ?status) { ("kept" sxv:Accepted) ("corrected" sxv:Corrected) }
  BIND (IRI(CONCAT(STR(?ev), "/review")) AS ?ra)
} ;
INSERT { ?ra dcterms:creator ?agent }
WHERE {
  { SELECT DISTINCT ?a ?agent WHERE { ?n st:wfAgent ?a ; st:wfAgentIri ?agent . FILTER (?a != "") } }
  ?r st:resReviewer ?a ; st:resEval ?ev .
  BIND (IRI(CONCAT(STR(?ev), "/review")) AS ?ra)
  FILTER EXISTS { ?ra a oa:Annotation }
} ;
INSERT { ?ra dcterms:created ?t }
WHERE {
  ?r st:resEval ?ev ; st:resAt ?at .
  FILTER (REGEX(?at, "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"))
  BIND (IRI(CONCAT(STR(?ev), "/review")) AS ?ra)
  FILTER EXISTS { ?ra a oa:Annotation }
  BIND (STRDT(SUBSTR(?at, 1, 19), xsd:dateTime) AS ?t)
}
