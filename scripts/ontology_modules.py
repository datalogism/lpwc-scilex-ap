"""Split an iteration's ontology into modules and link the modules to the CQs (iter12).

    python scripts/ontology_modules.py iterations/iterN [--check]

Reads
  ontology/scilex-lpwc-ap.ttl            the one canonical file (ontology/scripts/build_ontology.py)
  ontology/modules/modules.json          the module plan: general modules and their terms
  mappings/collections/<slug>.json       the collection profiles (the grid of each review)
  cq/*.rq                                the competency questions

Writes (all generated, never edited by hand)
  ontology/modules/general/<id>.ttl      one module per theme, valid for every SciLEx review
  ontology/modules/specific/<slug>-grid.ttl   one module per review grid: its dimensions
  ontology/modules/index.ttl             the modules, the CQs and the links between them
  ontology/modules/cq-modules.json       the same links, as a table
  ontology/modules/README.md             module x CQ tables

Two levels, as for the CQs and the shapes:
  general   a module of the profile; a general CQ (gcq*) needs general modules only;
  specific  the grid of one review; a specific CQ (uca-, ucb-, ... prefix of its use case)
            needs the grid module of its review and the general modules whose terms it uses.

The link CQ -> module is computed, not declared: a CQ needs the modules of the ontology terms
its query uses, and a specific CQ also needs the grid module of its review. A term of the
canonical file that no module claims, or that two modules claim, fails the run (--check: only
check, write nothing).
"""
from __future__ import annotations

import argparse
import fnmatch
import importlib.util
import json
import re
import sys
from pathlib import Path

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

SXV = Namespace("https://w3id.org/scilex/vocab#")
PROFILE = "https://w3id.org/scilex/ap/lpwc"
BOUND = {"bibo": "http://purl.org/ontology/bibo/", "void": "http://rdfs.org/ns/void#",
         "oa": "http://www.w3.org/ns/oa#", "prov": "http://www.w3.org/ns/prov#",
         "dcat": "http://www.w3.org/ns/dcat#", "skos": "http://www.w3.org/2004/02/skos/core#",
         "dcterms": "http://purl.org/dc/terms/", "sxv": str(SXV)}
PREFIX_RE = re.compile(r"^\s*PREFIX\s+([A-Za-z0-9_-]*):\s*<([^>]+)>", re.I | re.M)
QNAME_RE = re.compile(r"(?<![A-Za-z0-9_<:/#-])([A-Za-z][A-Za-z0-9_-]*):([A-Za-z_][A-Za-z0-9_.-]*)")
DIM_RE = re.compile(r"coding[:/]([A-Z][A-Z0-9_]*(?:-AUTO)?)\b")


def qname(g: Graph, term) -> str:
    try:
        return g.namespace_manager.qname(term)
    except Exception:  # noqa: BLE001 -- an IRI no prefix covers
        return str(term)


def load_api(it: Path):
    path = it / "mappings" / "ap_profile.py"
    spec = importlib.util.spec_from_file_location(f"ap_profile_{it.name}_modules", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def assign(onto: Graph, plan: dict) -> tuple[dict, list, list]:
    """term -> module id, from the plan's qname patterns. Exact names win over patterns."""
    profile_iri = URIRef(PROFILE)
    terms = sorted({s for s in onto.subjects() if isinstance(s, URIRef) and s != profile_iri
                    and (s, RDF.type, OWL.Ontology) not in onto}, key=str)
    owner, unassigned, twice = {}, [], []
    for term in terms:
        q = qname(onto, term)
        exact = [m["id"] for m in plan["modules"] if q in m["terms"]]
        globbed = [m["id"] for m in plan["modules"]
                   if any("*" in p and fnmatch.fnmatchcase(q, p) for p in m["terms"])]
        hits = exact or globbed
        if not hits:
            unassigned.append(q)
        elif len(hits) > 1:
            twice.append((q, hits))
        else:
            owner[term] = hits[0]
    return owner, unassigned, twice


def module_iri(mid: str) -> URIRef:
    return URIRef(f"{PROFILE}/module/{mid}")


def write_general(it: Path, onto: Graph, plan: dict, owner: dict, version: str) -> dict:
    out_dir = it / "ontology" / "modules" / "general"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.ttl"):
        old.unlink()
    sizes = {}
    for m in plan["modules"]:
        g = Graph()
        for prefix, ns in onto.namespaces():
            g.bind(prefix, ns)
        iri = module_iri(m["id"])
        g.add((iri, RDF.type, OWL.Ontology))
        g.add((iri, RDF.type, SXV.OntologyModule))
        g.add((iri, DCTERMS.title, Literal(m["title"], lang="en")))
        g.add((iri, DCTERMS.description, Literal(m["description"], lang="en")))
        g.add((iri, SXV.moduleLevel, SXV.GeneralLevel))
        g.add((iri, DCTERMS.isPartOf, URIRef(PROFILE)))
        g.add((iri, OWL.versionInfo, Literal(version)))
        mine = [t for t, mid in owner.items() if mid == m["id"]]
        for term in mine:
            for p, o in onto.predicate_objects(term):
                g.add((term, p, o))
        if m["id"] == plan.get("header_module"):
            for p, o in onto.predicate_objects(URIRef(PROFILE)):
                g.add((URIRef(PROFILE), p, o))
        g.serialize(out_dir / f"{m['id']}.ttl", format="turtle", encoding="utf-8")
        sizes[m["id"]] = len(mine)
    return sizes


def write_specific(it: Path, api) -> dict:
    """One module per review grid: the dimensions of the collection profile, as concept schemes."""
    out_dir = it / "ontology" / "modules" / "specific"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.ttl"):
        old.unlink()
    grids = {}
    for prof in sorted((it / "mappings" / "collections").glob("*.json")):
        if prof.name.startswith("_"):
            continue
        eff = api.load_profile(prof)
        dims = [d for d in eff["tags"]["dimensions"] if d.get("origin", "grid") == "grid"]
        slug, base = eff["slug"], eff["base"]
        # a grid declared by name patterns (UCC: KE_[A-Z_]+): its dimensions are the schemes
        # the patterns matched in the collection's graph
        patterns = [x["pattern"] for x in eff["tags"].get("dimension_patterns", [])
                    if x.get("origin", "grid") == "grid"]
        data = it / "rdf_data" / f"{slug}.ttl"
        if patterns and data.is_file():
            known = {d["name"] for d in dims}
            schemes = Graph().parse(data).subjects(DCTERMS.type, SXV.GridTags)
            for name in sorted({str(s).rsplit("/coding/", 1)[-1] for s in schemes if "/coding/" in str(s)}):
                if name not in known and any(re.fullmatch(rx, name) for rx in patterns):
                    dims.append({"name": name, "origin": "grid",
                                 "question": "Dimension matched by a name pattern of the collection profile."})
        if not dims:
            continue
        mid = f"{slug}-grid"
        g = Graph()
        for prefix, ns in (("skos", SKOS), ("dcterms", DCTERMS), ("sxv", SXV), ("owl", OWL),
                           ("lpwc", "https://linkedpaperswithcode.com/class/"),
                           ("lpwcp", "https://linkedpaperswithcode.com/property/"),
                           ("coding", base + "coding/")):
            g.bind(prefix, ns)
        iri = module_iri(mid)
        g.add((iri, RDF.type, OWL.Ontology))
        g.add((iri, RDF.type, SXV.OntologyModule))
        g.add((iri, DCTERMS.title, Literal(f"Annotation grid of {eff['title']}", lang="en")))
        g.add((iri, DCTERMS.description, Literal(
            f"Specific module: the {len(dims)} dimensions of the annotation grid of the collection "
            f"'{slug}' ({eff.get('use_case') or 'no use case'}), from its collection profile "
            f"(mappings/collections/{prof.name}). Each dimension is the SKOS concept scheme "
            f"{base}coding/<DIMENSION>; its values are concepts minted from the papers' codes.", lang="en")))
        g.add((iri, SXV.moduleLevel, SXV.SpecificLevel))
        g.add((iri, DCTERMS.isPartOf, URIRef(PROFILE)))
        g.add((iri, DCTERMS.subject, URIRef(base.rstrip("/"))))
        roles = getattr(api, "LPWC_ROLES", {})
        qualified = getattr(api, "LPWC_QUALIFIED", {})
        vtypes = getattr(api, "VALUE_TYPES", {})
        for d in dims:
            scheme = URIRef(f"{base}coding/{d['name']}")
            g.add((scheme, RDF.type, SKOS.ConceptScheme))
            g.add((scheme, SKOS.prefLabel, Literal(d["name"])))
            g.add((scheme, DCTERMS.type, SXV.GridTags))
            g.add((scheme, RDFS.isDefinedBy, iri))
            if d.get("question"):
                g.add((scheme, SKOS.definition, Literal(d["question"], lang="en")))
            if d.get("values"):
                g.add((scheme, SXV.valueType, SXV[vtypes[d["values"]["type"]].split(":")[1]]))
            role = d.get("lpwc")
            if role in roles:
                prop, cls = roles[role]
                g.add((scheme, RDFS.seeAlso, URIRef(f"https://linkedpaperswithcode.com/property/{prop}")))
                g.add((scheme, RDFS.seeAlso, URIRef(f"https://linkedpaperswithcode.com/class/{cls}")))
                if role in qualified:
                    g.add((scheme, RDFS.seeAlso, URIRef(qualified[role].strip("<>"))))
            elif role == "introducedBy":
                g.add((scheme, RDFS.seeAlso, URIRef("https://linkedpaperswithcode.com/property/introducedBy")))
                g.add((scheme, SKOS.related, URIRef(f"{base}coding/{d['target']}")))
        g.serialize(out_dir / f"{mid}.ttl", format="turtle", encoding="utf-8")
        grids[slug] = {"id": mid, "use_case": (eff.get("use_case") or "").lower(), "title": eff["title"],
                       "dimensions": [d["name"] for d in dims], "base": base}
    return grids


def cq_links(it: Path, onto: Graph, owner: dict, grids: dict) -> list[dict]:
    by_iri = {str(t): mid for t, mid in owner.items()}
    by_use_case = {g["use_case"]: slug for slug, g in grids.items() if g["use_case"]}
    out = []
    for rq in sorted((it / "cq").glob("*.rq")):
        text = rq.read_text(encoding="utf-8")
        body = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        prefixes = dict(PREFIX_RE.findall(body))
        used = set()
        for prefix, local in QNAME_RE.findall(PREFIX_RE.sub("", body)):
            if prefix in prefixes:
                used.add(prefixes[prefix] + local)
        for iri in re.findall(r"<([^<>\s]+)>", PREFIX_RE.sub("", body)):
            used.add(iri)
        modules = sorted({by_iri[u] for u in used if u in by_iri})
        unknown = sorted(u for u in used if u not in by_iri and u.startswith(str(SXV)))
        stem = rq.stem
        general = bool(re.match(r"gcq\d", stem))
        entry = {"id": stem, "file": f"cq/{rq.name}", "level": "general" if general else "specific",
                 "question": question(text) or stem,
                 "modules": modules}
        if not general:
            slug = by_use_case.get(stem.split("-", 1)[0])
            if slug:
                entry["grid_module"] = grids[slug]["id"]
                entry["collection"] = slug
                dims = sorted(set(DIM_RE.findall(text)) & set(grids[slug]["dimensions"]))
                if dims:
                    entry["dimensions"] = dims
        if unknown:
            entry["undeclared_terms"] = unknown
        out.append(entry)
    return out


def write_index(it: Path, plan: dict, sizes: dict, grids: dict, links: list[dict], version: str) -> None:
    mod_dir = it / "ontology" / "modules"
    g = Graph()
    for prefix, ns in (("dcterms", DCTERMS), ("sxv", SXV), ("owl", OWL), ("skos", SKOS)):
        g.bind(prefix, ns)
    g.bind("module", f"{PROFILE}/module/")
    g.bind("cq", f"{PROFILE}/cq/")
    profile = URIRef(PROFILE)
    for m in plan["modules"]:
        iri = module_iri(m["id"])
        g.add((profile, DCTERMS.hasPart, iri))
        g.add((iri, RDF.type, SXV.OntologyModule))
        g.add((iri, DCTERMS.title, Literal(m["title"], lang="en")))
        g.add((iri, SXV.moduleLevel, SXV.GeneralLevel))
        g.add((iri, DCTERMS.source, Literal(f"ontology/modules/general/{m['id']}.ttl")))
    for slug, grid in grids.items():
        iri = module_iri(grid["id"])
        g.add((profile, DCTERMS.hasPart, iri))
        g.add((iri, RDF.type, SXV.OntologyModule))
        g.add((iri, DCTERMS.title, Literal(f"Annotation grid of {grid['title']}", lang="en")))
        g.add((iri, SXV.moduleLevel, SXV.SpecificLevel))
        g.add((iri, DCTERMS.source, Literal(f"ontology/modules/specific/{grid['id']}.ttl")))
        for needed in plan.get("grid_requires", []):
            g.add((iri, DCTERMS.requires, module_iri(needed)))
    for c in links:
        iri = URIRef(f"{PROFILE}/cq/{c['id']}")
        g.add((iri, RDF.type, SXV.CompetencyQuestion))
        g.add((iri, DCTERMS.identifier, Literal(c["id"])))
        g.add((iri, DCTERMS.description, Literal(c["question"], lang="en")))
        g.add((iri, SXV.moduleLevel, SXV.GeneralLevel if c["level"] == "general" else SXV.SpecificLevel))
        g.add((iri, DCTERMS.source, Literal(c["file"])))
        for mid in c["modules"]:
            g.add((iri, DCTERMS.requires, module_iri(mid)))
        if c.get("grid_module"):
            g.add((iri, DCTERMS.requires, module_iri(c["grid_module"])))
    g.serialize(mod_dir / "index.ttl", format="turtle", encoding="utf-8")
    (mod_dir / "cq-modules.json").write_text(json.dumps(
        {"profile_version": version,
         "modules": [{"id": m["id"], "level": "general", "title": m["title"], "terms": sizes[m["id"]]}
                     for m in plan["modules"]]
                    + [{"id": grid["id"], "level": "specific", "collection": slug,
                        "dimensions": len(grid["dimensions"])} for slug, grid in grids.items()],
         "cqs": links}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    by_module: dict[str, dict[str, list[str]]] = {}
    for c in links:
        for mid in [*c["modules"], *([c["grid_module"]] if c.get("grid_module") else [])]:
            by_module.setdefault(mid, {"general": [], "specific": []})[c["level"]].append(c["id"])
    L = [f"# Ontology modules of {it.name} (profile {version})", "",
         "Generated by `scripts/ontology_modules.py`; do not edit. The module plan is `modules.json`, "
         "the canonical file stays `../scilex-lpwc-ap.ttl` (the union of the general modules).", "",
         "A CQ needs the modules of the ontology terms its query uses. A specific CQ also needs the grid "
         "module of its review. The same links are in `index.ttl` (`dcterms:requires`) and `cq-modules.json`.", "",
         "## General modules (every SciLEx review)", "",
         "| Module | Terms | General CQs | Specific CQs |", "|---|---:|---|---|"]
    for m in plan["modules"]:
        cq = by_module.get(m["id"], {"general": [], "specific": []})
        L.append(f"| [`{m['id']}`](general/{m['id']}.ttl): {m['title']} | {sizes[m['id']]} | "
                 f"{', '.join(dict.fromkeys(x.split('-')[0] for x in cq['general'])) or '-'} | "
                 f"{', '.join(cq['specific']) or '-'} |")
    L += ["", "## Specific modules (one review grid each)", "",
          "| Module | Collection | Dimensions | Specific CQs |", "|---|---|---:|---|"]
    for slug, grid in grids.items():
        cq = by_module.get(grid["id"], {"general": [], "specific": []})
        L.append(f"| [`{grid['id']}`](specific/{grid['id']}.ttl) | {slug} ({grid['use_case'].upper() or '-'}) | "
                 f"{len(grid['dimensions'])} | {', '.join(cq['specific']) or '-'} |")
    L += ["", "## CQ -> modules", "", "| Level | CQ | General modules | Grid module | Grid dimensions |",
          "|---|---|---|---|---|"]
    for c in links:
        L.append(f"| {c['level']} | `{c['id']}` | {', '.join(c['modules']) or '-'} | "
                 f"{c.get('grid_module', '-')} | {', '.join(c.get('dimensions', [])) or '-'} |")
    (mod_dir / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def question(text: str) -> str:
    """The first comment paragraph of a query file: the question, on one line."""
    lines = []
    for line in text.splitlines():
        if not line.startswith("#"):
            break
        line = line.lstrip("#").strip()
        if not line:
            if lines:
                break
            continue
        lines.append(line)
    return " ".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("iteration", type=Path)
    ap.add_argument("--check", action="store_true", help="check the plan only, write nothing")
    a = ap.parse_args()
    it = a.iteration
    plan = json.loads((it / "ontology" / "modules" / "modules.json").read_text(encoding="utf-8"))
    onto = Graph().parse(it / "ontology" / "scilex-lpwc-ap.ttl")
    for prefix, ns in BOUND.items():  # prefixes the canonical file may leave unnamed (ns1:)
        onto.bind(prefix, ns, override=True)
    version = str(next(onto.objects(URIRef(PROFILE), OWL.versionInfo), ""))
    owner, unassigned, twice = assign(onto, plan)
    for q in unassigned:
        print(f"! no module claims {q}")
    for q, hits in twice:
        print(f"! {q} is claimed by {', '.join(hits)}")
    if unassigned or twice:
        return 1
    api = load_api(it)
    if a.check:
        print(f"{len(owner)} terms in {len(plan['modules'])} general modules: ok")
        return 0
    sizes = write_general(it, onto, plan, owner, version)
    grids = write_specific(it, api)
    links = cq_links(it, onto, owner, grids)
    write_index(it, plan, sizes, grids, links, version)
    merged = Graph()
    for ttl in (it / "ontology" / "modules" / "general").glob("*.ttl"):
        merged.parse(ttl)
    missing = [t for t in onto if t not in merged]
    undeclared = sorted({u for c in links for u in c.get("undeclared_terms", [])})
    print(f"{len(owner)} terms in {len(plan['modules'])} general modules "
          f"({', '.join(f'{k} {v}' for k, v in sizes.items())}); {len(grids)} grid modules; "
          f"{len(links)} CQs linked ({sum(1 for c in links if not c['modules'])} without a module)")
    if undeclared:
        print("! sxv: terms used by CQs but not declared in the ontology:", ", ".join(undeclared))
    if missing:
        print(f"! {len(missing)} triples of the canonical file are in no module")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
