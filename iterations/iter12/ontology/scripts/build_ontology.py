"""Build the canonical ontology of this iteration (MIREOT-style term reuse).

1. Collect every class, property and vocabulary individual used in ../../rdf_data/*.ttl
   that belongs to a reused namespace (SPAR, DCMI, FOAF, SKOS, PRISM, LPWC, ...).
2. Copy each term's declaration (type, label, definition) from its *source ontology*,
   adding rdfs:isDefinedBy. Domains/ranges are deliberately not copied (no imported
   inferences); constraints live in the SHACL shapes. Terms whose source cannot be
   fetched or does not declare them get a usage-inferred declaration, flagged with
   sxv:declarationInferred true.
3. Write modules/10-reused-terms.ttl and merge it with modules/00-ap-core.ttl into
   ../scilex-lpwc-ap.ttl (the one canonical file, per the template's "one file" rule).

Source ontologies are cached in ontology/scripts/.cache/ (git-ignored).

Usage:  python iterations/iter8/ontology/scripts/build_ontology.py
"""

from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

HERE = Path(__file__).parent
ONTO_DIR = HERE.parent
ITER = ONTO_DIR.parent
CACHE = HERE / ".cache"
SXV = Namespace("https://w3id.org/scilex/vocab#")

# namespace -> (ontology IRI used for rdfs:isDefinedBy, fetch URL or None)
SOURCES = {
    "http://purl.org/spar/fabio/": ("http://purl.org/spar/fabio", "http://purl.org/spar/fabio"),
    "http://purl.org/spar/cito/": ("http://purl.org/spar/cito", "http://purl.org/spar/cito"),
    "http://purl.org/spar/c4o/": ("http://purl.org/spar/c4o", "http://purl.org/spar/c4o"),
    "http://purl.org/spar/pro/": ("http://purl.org/spar/pro", "http://purl.org/spar/pro"),
    "http://purl.org/spar/datacite/": ("http://purl.org/spar/datacite", "http://purl.org/spar/datacite"),
    "http://purl.org/vocab/frbr/core#": ("http://purl.org/vocab/frbr/core", "http://purl.org/vocab/frbr/core.rdf"),
    "http://www.essepuntato.it/2010/06/literalreification/": (
        "http://www.essepuntato.it/2010/06/literalreification",
        "http://www.essepuntato.it/2010/06/literalreification"),
    "https://w3id.org/oc/ontology/": ("https://w3id.org/oc/ontology", "https://w3id.org/oc/ontology"),
    "http://prismstandard.org/namespaces/basic/2.0/": ("http://prismstandard.org/namespaces/basic/2.0/", None),
    "http://purl.org/dc/terms/": (
        "http://purl.org/dc/terms/",
        "https://www.dublincore.org/specifications/dublin-core/dcmi-terms/dublin_core_terms.ttl"),
    "http://xmlns.com/foaf/0.1/": ("http://xmlns.com/foaf/0.1/", "http://xmlns.com/foaf/spec/index.rdf"),
    "http://www.w3.org/2004/02/skos/core#": ("http://www.w3.org/2004/02/skos/core", "http://www.w3.org/2004/02/skos/core.rdf"),
    "http://www.w3.org/ns/dcat#": ("http://www.w3.org/ns/dcat", "https://www.w3.org/ns/dcat.ttl"),
    "http://www.w3.org/ns/prov#": ("http://www.w3.org/ns/prov-o", "https://www.w3.org/ns/prov-o.ttl"),
    "http://rdfs.org/ns/void#": ("http://rdfs.org/ns/void", "http://rdfs.org/ns/void.ttl"),  # iter3: void:inDataset
    "http://www.w3.org/ns/oa#": ("http://www.w3.org/ns/oa", "https://www.w3.org/ns/oa.ttl"),  # iter6: AR3 annotations
    "http://purl.org/ontology/bibo/": (  # iter8: conference editions (bibo:Conference, bibo:presentedAt)
        "http://purl.org/ontology/bibo/",
        "https://raw.githubusercontent.com/structureddynamics/Bibliographic-Ontology-BIBO/master/bibo.xml.owl"),
    "https://linkedpaperswithcode.com/class/": (
        "https://linkedpaperswithcode.com/ontology#",
        "https://raw.githubusercontent.com/metaphacts/linkedpaperswithcode/main/ontologies/linkedpaperswithcode-ontology.ttl"),
    "https://linkedpaperswithcode.com/property/": (
        "https://linkedpaperswithcode.com/ontology#",
        "https://raw.githubusercontent.com/metaphacts/linkedpaperswithcode/main/ontologies/linkedpaperswithcode-ontology.ttl"),
}
SKIP_NS = (str(RDF), str(RDFS), str(OWL), str(XSD))
DECL_TYPES = {OWL.Class, RDFS.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty,
              RDF.Property, OWL.FunctionalProperty, OWL.TransitiveProperty, OWL.NamedIndividual}
LABELS = (RDFS.label, SKOS.prefLabel)
DEFINITIONS = (SKOS.definition, RDFS.comment, URIRef("http://purl.org/dc/terms/description"))


def namespace_of(term: str):
    return next((ns for ns in SOURCES if term.startswith(ns)), None)


def load_source(ns: str) -> Graph:
    _, url = SOURCES[ns]
    g = Graph()
    if url is None:
        return g
    CACHE.mkdir(exist_ok=True)
    cached = CACHE / (url.replace("://", "_").replace("/", "_").replace("#", "_") + ".nt")
    if cached.exists():
        return g.parse(cached, format="nt")
    try:
        g.parse(url)
    except Exception as exc:  # noqa: BLE001 -- any fetch/parse failure -> fallback declarations
        print(f"  ! could not load {url}: {exc.__class__.__name__}")
        return g
    g.serialize(cached, format="nt", encoding="utf-8")
    return g


def pick_english(values):
    values = list(values)
    for v in values:
        if isinstance(v, Literal) and v.language in ("en", None):
            return v
    return values[0] if values else None


def main() -> None:
    data = Graph()
    for ttl in sorted((ITER / "rdf_data").glob("*.ttl")):
        data.parse(ttl)
    print(f"data: {len(data)} triples")

    classes, props, individuals = set(), set(), set()
    for s, p, o in data:
        if p == RDF.type:
            if isinstance(o, URIRef):
                classes.add(o)
            continue
        props.add(p)
        if isinstance(o, URIRef) and namespace_of(str(o)) and not str(o).startswith("https://w3id.org/scilex/"):
            individuals.add(o)
    used = {t for t in classes | props | individuals
            if namespace_of(str(t)) and not str(t).startswith(SKIP_NS)}
    individuals -= classes | props

    sources = {}
    out = Graph()
    inferred = []
    for term in sorted(used, key=str):
        ns = namespace_of(str(term))
        if ns not in sources:
            sources[ns] = load_source(ns)
        src = sources[ns]
        types = {t for t in src.objects(term, RDF.type) if t in DECL_TYPES or term in individuals}
        if not types:
            inferred.append(term)
            if term in classes:
                types = {OWL.Class}
            elif term in individuals:
                types = {OWL.NamedIndividual}
            else:
                objs = list(data.objects(None, term))
                types = {OWL.ObjectProperty if objs and all(isinstance(o, URIRef) for o in objs)
                         else OWL.DatatypeProperty}
            out.add((term, SXV.declarationInferred, Literal(True)))
        if term in individuals:
            types.add(OWL.NamedIndividual)
        for t in types:
            if not isinstance(t, BNode):
                out.add((term, RDF.type, t))
        label = pick_english(o for lp in LABELS for o in src.objects(term, lp))
        out.add((term, RDFS.label, label if label is not None else
                 Literal(str(term).rstrip("/#").rsplit("/", 1)[-1].rsplit("#", 1)[-1], lang="en")))
        definition = pick_english(o for dp in DEFINITIONS for o in src.objects(term, dp))
        if definition is not None:
            out.add((term, SKOS.definition, definition))
        out.add((term, RDFS.isDefinedBy, URIRef(SOURCES[ns][0])))

    out.add((SXV.declarationInferred, RDF.type, OWL.AnnotationProperty))
    out.add((SXV.declarationInferred, RDFS.label, Literal("declaration inferred from usage", lang="en")))
    out.add((SXV.declarationInferred, RDFS.comment, Literal(
        "True when the term's source ontology could not be fetched or does not declare it; "
        "its type was inferred from how the data uses it.", lang="en")))

    core = Graph().parse(ONTO_DIR / "modules" / "00-ap-core.ttl")
    for prefix, ns in core.namespaces():
        out.bind(prefix, ns)
    for prefix, ns in [("fabio", "http://purl.org/spar/fabio/"), ("cito", "http://purl.org/spar/cito/"),
                       ("c4o", "http://purl.org/spar/c4o/"), ("pro", "http://purl.org/spar/pro/"),
                       ("datacite", "http://purl.org/spar/datacite/"), ("frbr", "http://purl.org/vocab/frbr/core#"),
                       ("literal", "http://www.essepuntato.it/2010/06/literalreification/"),
                       ("oco", "https://w3id.org/oc/ontology/"), ("prism", "http://prismstandard.org/namespaces/basic/2.0/"),
                       ("foaf", "http://xmlns.com/foaf/0.1/"), ("dcat", "http://www.w3.org/ns/dcat#"),
                       ("prov", "http://www.w3.org/ns/prov#"), ("lpwc", "https://linkedpaperswithcode.com/class/"),
                       ("lpwcp", "https://linkedpaperswithcode.com/property/"), ("sxv", str(SXV)),
                       ("bibo", "http://purl.org/ontology/bibo/"), ("void", "http://rdfs.org/ns/void#"),
                       ("oa", "http://www.w3.org/ns/oa#")]:
        out.bind(prefix, ns, override=True)

    reused = ONTO_DIR / "modules" / "10-reused-terms.ttl"
    out.serialize(reused, format="turtle", encoding="utf-8")
    merged = core + out
    for prefix, ns in out.namespaces():
        merged.bind(prefix, ns, override=True)
    canonical = ONTO_DIR / "scilex-lpwc-ap.ttl"
    merged.serialize(canonical, format="turtle", encoding="utf-8")

    print(f"reused terms: {len(used)} ({len(classes & used)} classes, {len(props & used)} properties, "
          f"{len(individuals & used)} individuals)")
    print(f"usage-inferred declarations ({len(inferred)}): {', '.join(out.namespace_manager.qname(t) for t in inferred)}")
    print(f"-> {reused.relative_to(ITER)}\n-> {canonical.relative_to(ITER)} ({len(merged)} triples)")


if __name__ == "__main__":
    main()
