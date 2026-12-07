"""Build an iteration's RDF data from its raw BibLaTeX source.

    raw_data/*.bib  --(1) scripts/bib2json.py (generic)-->            raw_data/*.json
                    --(2) mappings/rml/*.rml.ttl + functions (morph-kgc)--> raw graph
                    --(3) mappings/sparql/*.ru, applied in file-name order (Oxigraph)--> rdf_data/<name>.ttl

Usage:
    python scripts/build_iteration.py iterations/iter1 [--name scilex-re-slr] [--skip-sparql]
    python scripts/build_iteration.py iterations/iter3 [--only <slug>]

Since iter3, an iteration may hold collection profiles (mappings/collections/<slug>.json).
The pipeline then runs once per collection: the RML and SPARQL files are templates whose
{{BASE}} / {{JSON}} / {{TITLE}} / ... placeholders are filled from the profile, the FnO
functions read the profile through SCILEX_PROFILE, and each collection gives
rdf_data/<slug>.ttl in its own namespace https://w3id.org/scilex/data/<slug>/.

The RML sources are relative paths ("raw_data/...json"), so stage 2 runs with
the iteration folder as working directory.

Since iter4, the mapping interface lives in the iteration itself
(mappings/ap_profile.py): profiles are merged with the reference profiles they
`extend` (mappings/collections/_*.json, which are not collections), the
placeholders follow a declared contract with their escaping, an unknown
placeholder fails the build, and the FnO functions read the effective profile.
SciLEx imports the same module from the released profile (final/mappings/).
"""

import argparse
import importlib.util
import io
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import morph_kgc
import pyoxigraph
from rdflib import Graph

sys.path.insert(0, str(Path(__file__).parent))
import bib2json  # noqa: E402

PREFIXES = {
    "dcterms": "http://purl.org/dc/terms/",
    "foaf": "http://xmlns.com/foaf/0.1/",
    "skos": "http://www.w3.org/2004/02/skos/core#",
    "fabio": "http://purl.org/spar/fabio/",
    "frbr": "http://purl.org/vocab/frbr/core#",
    "cito": "http://purl.org/spar/cito/",
    "c4o": "http://purl.org/spar/c4o/",
    "pro": "http://purl.org/spar/pro/",
    "datacite": "http://purl.org/spar/datacite/",
    "literal": "http://www.essepuntato.it/2010/06/literalreification/",
    "prism": "http://prismstandard.org/namespaces/basic/2.0/",
    "oco": "https://w3id.org/oc/ontology/",
    "lpwc": "https://linkedpaperswithcode.com/class/",
    "lpwcp": "https://linkedpaperswithcode.com/property/",
    "dcat": "http://www.w3.org/ns/dcat#",
    "prov": "http://www.w3.org/ns/prov#",
    "sxv": "https://w3id.org/scilex/vocab#",
    "void": "http://rdfs.org/ns/void#",
}
DATA_NS = "https://w3id.org/scilex/data/"


def collection_prefixes(slug):
    base = f"{DATA_NS}{slug}/"
    return {"br": base + "br/", "ar": base + "ar/", "ra": base + "ra/", "id": base + "id/",
            "coding": base + "coding/"}


# rdflib's Turtle serializer needs more than half an hour on a million triples (iter11: the
# reported results of a review). Above this size the graph is written by write_turtle below.
FAST_TURTLE_ABOVE = 200_000
_LOCAL = __import__("re").compile(r"[A-Za-z_][A-Za-z0-9_-]*\Z")


def write_turtle(g: Graph, out: Path, prefixes: dict) -> None:
    """Plain Turtle, one block per subject, sorted: the same triples as g.serialize, written
    in seconds. An IRI is abbreviated only when its local part is a plain name."""
    from rdflib import BNode, Literal, URIRef
    from rdflib.namespace import RDF, XSD

    spaces = sorted(((ns, pfx) for pfx, ns in prefixes.items()), key=lambda x: -len(x[0]))
    spaces.append((str(XSD), "xsd"))
    cache: dict = {}

    def iri(term) -> str:
        s = str(term)
        hit = cache.get(s)
        if hit is None:
            hit = f"<{s}>"
            for ns, pfx in spaces:
                if s.startswith(ns) and _LOCAL.match(s[len(ns):]):
                    hit = f"{pfx}:{s[len(ns):]}"
                    break
            cache[s] = hit
        return hit

    def node(term) -> str:
        if isinstance(term, URIRef):
            return iri(term)
        if isinstance(term, BNode):
            return f"_:{term}"
        text = Literal(str(term)).n3()  # the quoted, escaped lexical form
        if term.language:
            return f"{text}@{term.language}"
        if term.datatype and term.datatype != XSD.string:
            return f"{text}^^{iri(term.datatype)}"
        return text

    by_subject: dict = {}
    for s, p, o in g:
        by_subject.setdefault(s, {}).setdefault(p, []).append(o)
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        for pfx, ns in sorted({**prefixes, "xsd": str(XSD)}.items()):
            fh.write(f"@prefix {pfx}: <{ns}> .\n")
        fh.write("\n")
        for s in sorted(by_subject, key=str):
            lines = []
            for p in sorted(by_subject[s], key=lambda x: (x != RDF.type, str(x))):
                objects = ", ".join(sorted({node(o) for o in by_subject[s][p]}))
                lines.append(f"    {'a' if p == RDF.type else iri(p)} {objects}")
            fh.write(f"{node(s)}\n" + " ;\n".join(lines) + " .\n\n")


def save(g: Graph, out: Path, prefixes: dict) -> None:
    if len(g) > FAST_TURTLE_ABOVE:
        write_turtle(g, out, prefixes)
    else:
        for prefix, ns in prefixes.items():
            g.bind(prefix, ns, override=True)
        g.serialize(out, format="turtle", encoding="utf-8")


def expand(text: str, values: dict) -> str:
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def stage1(it: Path) -> None:
    for bib in sorted((it / "raw_data").glob("*.bib")):
        out = bib.with_suffix(".json")
        data = bib2json.convert(bib)
        import json

        out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[1] {bib.name}: {len(data['entries'])} entries, {len(data['creators'])} creators, "
              f"{len(data['lists'])} list items")


def stage2(it: Path, mappings=None) -> Graph:
    mappings = mappings or sorted((it / "mappings" / "rml").glob("*.rml.ttl"))
    udfs = it / "mappings" / "functions" / "scilex_udfs.py"
    config = (
        "[CONFIGURATION]\n"
        "output_format=N-TRIPLES\n"
        f"udfs={udfs.resolve().as_posix()}\n"
        "[DataSource]\n"
        f"mappings={','.join(m.resolve().as_posix() for m in mappings)}\n"
    )
    cwd = os.getcwd()
    os.chdir(it)
    try:
        g = morph_kgc.materialize(config)
    finally:
        os.chdir(cwd)
    print(f"[2] RML ({', '.join(m.name for m in mappings)}): {len(g)} triples", flush=True)
    return g


def stage3(it: Path, g: Graph, values=None) -> Graph:
    """Apply the SPARQL UPDATE files in order, with Oxigraph (rdflib's engine is too slow
    for the citation-stub merge on ~30k triples)."""
    store = pyoxigraph.Store()
    store.load(g.serialize(format="nt", encoding="utf-8"), mime_type="application/n-triples")
    for ru in sorted((it / "mappings" / "sparql").glob("*.ru")):
        before, t0 = len(store), time.perf_counter()
        store.update(expand(ru.read_text(encoding="utf-8"), values or {}))
        print(f"[3] {ru.name}: {before} -> {len(store)} triples ({time.perf_counter() - t0:.1f}s)", flush=True)
    buf = io.BytesIO()
    store.dump(buf, mime_type="application/n-triples", from_graph=pyoxigraph.DefaultGraph())
    return Graph().parse(data=buf.getvalue().decode("utf-8"), format="nt")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("iteration", type=Path)
    ap.add_argument("--name", default="scilex-re-slr")
    ap.add_argument("--skip-sparql", action="store_true")
    ap.add_argument("--only", help="per-collection mode: build only this collection slug")
    args = ap.parse_args()

    it = args.iteration
    profiles = sorted(p for p in (it / "mappings" / "collections").glob("*.json")
                      if not p.name.startswith("_"))  # _*.json: reference profiles (iter4)
    if profiles:
        for prof in profiles:
            p = json.loads(prof.read_text(encoding="utf-8"))
            if args.only and p["slug"] != args.only:
                continue
            build_collection(it, prof, p, args.skip_sparql)
        return
    stage1(it)
    g = stage2(it)
    if not args.skip_sparql:
        g = stage3(it, g)
    for prefix, ns in {**PREFIXES, **collection_prefixes("re-slr")}.items():
        g.bind(prefix, ns, override=True)
    out = it / "rdf_data" / f"{args.name}.ttl"
    g.serialize(out, format="turtle", encoding="utf-8")
    print(f"--> {out} ({len(g)} triples)")


def load_interface(it: Path):
    """The iteration's mapping interface (mappings/ap_profile.py, iter4+), or None."""
    path = it / "mappings" / "ap_profile.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(f"ap_profile_{it.name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_collection(it: Path, prof: Path, p: dict, skip_sparql: bool) -> None:
    api = load_interface(it)
    if api is not None:
        return build_collection_v4(it, prof, api, skip_sparql)
    slug, bib = p["slug"], it / "raw_data" / p["source"]
    print(f"=== {slug} ({p.get('use_case', '')}): {bib.name}", flush=True)
    data = bib2json.convert(bib)
    js = bib.with_suffix(".json")
    js.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[1] {bib.name}: {len(data['entries'])} entries, {len(data['creators'])} creators, "
          f"{len(data['lists'])} list items, {len(data['identifiers'])} identifiers")
    values = {"BASE": f"{DATA_NS}{slug}/", "JSON": f"raw_data/{js.name}", "SLUG": slug,
              "TITLE": p["title"], "DESCRIPTION": p["description"], "SOURCE": p["source"],
              "USE_CASE": p.get("use_case", "")}
    os.environ["SCILEX_PROFILE"] = str(prof.resolve())
    with tempfile.TemporaryDirectory() as tmp:
        mappings = []
        for m in sorted((it / "mappings" / "rml").glob("*.rml.ttl")):
            out = Path(tmp) / m.name
            out.write_text(expand(m.read_text(encoding="utf-8"), values), encoding="utf-8")
            mappings.append(out)
        g = stage2(it, mappings)
    if not skip_sparql:
        g = stage3(it, g, values)
    for prefix, ns in {**PREFIXES, **collection_prefixes(slug)}.items():
        g.bind(prefix, ns, override=True)
    out = it / "rdf_data" / f"{slug}.ttl"
    g.serialize(out, format="turtle", encoding="utf-8")
    print(f"--> {out} ({len(g)} triples)", flush=True)


def build_collection_v4(it: Path, prof: Path, api, skip_sparql: bool) -> None:
    """iter4+: effective profile, declared placeholder contract, strict expansion."""
    eff = api.load_profile(prof)
    slug, bib = eff["slug"], it / "raw_data" / eff["source"]
    print(f"=== {slug} ({eff.get('use_case', '')}): {bib.name}", flush=True)
    data = bib2json.convert(bib)
    js = bib.with_suffix(".json")
    js.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[1] {bib.name}: {len(data['entries'])} entries, {len(data['creators'])} creators, "
          f"{len(data['lists'])} list items, {len(data['identifiers'])} identifiers, "
          f"{len(data.get('subcorpora', []))} sub-corpus rows")
    values = api.placeholder_values(eff, f"raw_data/{js.name}")
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["SCILEX_PROFILE"] = str(api.write_effective_profile(eff, Path(tmp) / f"{slug}.effective.json"))
        mappings = []
        for m in sorted((it / "mappings" / "rml").glob("*.rml.ttl")):
            if "survey" in m.name and not eff.get("survey"):
                continue  # iter7: survey-bundle mappings run only when the profile names a bundle
            out = Path(tmp) / m.name
            out.write_text(api.expand(m.read_text(encoding="utf-8"), values, m.name), encoding="utf-8")
            mappings.append(out)
        g = stage2(it, mappings)
    if not skip_sparql:
        g = stage3_strict(it, g, api, values)
    out = it / "rdf_data" / f"{slug}.ttl"
    t0 = time.perf_counter()
    save(g, out, {**PREFIXES, **base_prefixes(eff["base"])})
    print(f"--> {out} ({len(g)} triples, written in {time.perf_counter() - t0:.0f}s)", flush=True)


def base_prefixes(base: str) -> dict:
    return {k: base + k + "/" for k in ("br", "ar", "ra", "id", "coding")}


def stage3_strict(it: Path, g: Graph, api, values: dict) -> Graph:
    """stage3 with the strict expansion of the iteration's interface."""
    store = pyoxigraph.Store()
    store.load(g.serialize(format="nt", encoding="utf-8"), mime_type="application/n-triples")
    for ru in sorted((it / "mappings" / "sparql").glob("*.ru")):
        before, t0 = len(store), time.perf_counter()
        store.update(api.expand(ru.read_text(encoding="utf-8"), values, ru.name))
        print(f"[3] {ru.name}: {before} -> {len(store)} triples ({time.perf_counter() - t0:.1f}s)", flush=True)
    buf = io.BytesIO()
    store.dump(buf, mime_type="application/n-triples", from_graph=pyoxigraph.DefaultGraph())
    return Graph().parse(data=buf.getvalue().decode("utf-8"), format="nt")


if __name__ == "__main__":
    main()
