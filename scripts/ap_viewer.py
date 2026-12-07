"""Generate the data of the AP viewer: a dynamic Graffoo view of an iteration, by module.

    python scripts/ap_viewer.py [iterations/iterN] [--out ap-viewer] [--repo-url URL] [--branch main]

Without an iteration, the last one (highest iterN) is taken. The viewer itself is the static page
ap-viewer/index.html (+ viewer.css, viewer.js, no dependency, no network call); this script only
writes what the page reads:

  ap-viewer/data.js     window.AP_DATA = {...}   (loaded by index.html, also works from file://)
  ap-viewer/data.json   the same object, for reuse

The folder ap-viewer/ is self-contained and can be served as is (Codeberg Pages: see
ap-viewer/README.md).

Reads
  ontology/scilex-lpwc-ap.ttl             terms, labels, definitions, axioms
  ontology/modules/modules.json           the module plan (term -> general module)
  ontology/modules/cq-modules.json        CQ -> modules links (scripts/ontology_modules.py)
  ontology/modules/specific/*.ttl         the grid of each review (dimensions)
  cq/*.rq                                 the queries: which terms each CQ uses
  rdf_data/*.ttl                          how each collection uses the profile (counts)
  shapes/**/*.shapes.ttl                  the SHACL node shapes: targets, constraints, messages

Vocabularies (the viewer's fourth tab) are the SKOS concept schemes only: those of the profile, with
the properties that take their concepts as values in the data and the shapes that constrain them;
those of each collection (its grid dimensions and its other tags), with their most used values.

What is drawn (Graffoo notation): classes = yellow boxes, individuals = pink, object properties =
blue arrows, data properties = green, subClassOf = black hollow arrow. The ontology declares few
domains and ranges, so an arrow class -> property -> class is drawn where the data uses it (with
counts per collection), plus the declared domain / range pairs. A resource with several types is
anchored, for a given property, on: the declared domain (or range) if it has it, else its type in
the property's module, else its most specific and most used type (a declared superclass, or a
type of another module that contains all the instances of another of its types, is dropped).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ontology_modules import BOUND, PREFIX_RE, PROFILE, QNAME_RE, SXV, assign, qname  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SH = Namespace("http://www.w3.org/ns/shacl#")
MAX_VALUES = 30  # values kept per concept scheme of a collection (the most used ones)
EXTRA_PREFIXES = {"rdf": str(RDF), "rdfs": str(RDFS), "xsd": str(XSD), "owl": str(OWL)}


def last_iteration() -> Path:
    its = [p for p in (ROOT / "iterations").glob("iter*") if re.fullmatch(r"iter\d+", p.name)]
    if not its:
        sys.exit("no iterations/iterN folder")
    return max(its, key=lambda p: int(p.name[4:]))


def text_of(g: Graph, s, *preds) -> str:
    for p in preds:
        values = sorted(g.objects(s, p), key=lambda o: (getattr(o, "language", None) not in (None, "en"), str(o)))
        if values:
            return " ".join(str(values[0]).split())
    return ""


def kind_of(g: Graph, term) -> str:
    types = set(g.objects(term, RDF.type))
    if OWL.Class in types or RDFS.Class in types:
        return "class"
    if OWL.ObjectProperty in types:
        return "object"
    if OWL.DatatypeProperty in types:
        return "data"
    if OWL.AnnotationProperty in types:
        return "annotation"
    if RDF.Property in types:
        return "property"
    return "individual"


def closure(g: Graph, pred) -> dict:
    """term -> itself and everything it is (transitively) a `pred` of."""
    up = collections.defaultdict(set)
    for s, o in g.subject_objects(pred):
        if isinstance(s, URIRef) and isinstance(o, URIRef):
            up[s].add(o)
    out = {}

    def walk(t, seen):
        for parent in up.get(t, ()):
            if parent not in seen:
                seen.add(parent)
                walk(parent, seen)
        return seen

    for t in set(up) | {o for os_ in up.values() for o in os_}:
        out[t] = walk(t, {t})
    return out


class Usage:
    """How the instance data uses the profile, per collection."""

    def __init__(self, onto: Graph, owner: dict, kinds: dict):
        self.onto, self.owner, self.kinds = onto, owner, kinds
        self.supers = closure(onto, RDFS.subClassOf)
        self.domain = {p: set(onto.objects(p, RDFS.domain)) for p in onto.subjects(RDFS.domain, None)}
        self.range = {p: set(onto.objects(p, RDFS.range)) for p in onto.subjects(RDFS.range, None)}
        self.edges = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        self.dataprops = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
        self.term_count = collections.defaultdict(collections.Counter)  # term -> {slug: n}
        self.cotypes = collections.defaultdict(collections.Counter)
        self.triples = {}
        self.schemes = {}  # slug -> {scheme IRI: {"label", "origin", "values": [(label, uses)]}}

    def add(self, slug: str, path: Path) -> None:
        data = Graph().parse(path)
        self.triples[slug] = len(data)
        types = collections.defaultdict(set)
        for s, o in data.subject_objects(RDF.type):
            if isinstance(o, URIRef):
                types[s].add(o)
        freq = collections.Counter(t for ts in types.values() for t in ts)
        for t, n in freq.items():
            self.term_count[t][slug] += n
        both = collections.Counter()
        for ts in types.values():
            for a in ts:
                for b in ts:
                    if a != b:
                        self.cotypes[a][b] += 1
                        both[(a, b)] += 1
        memo = {}

        def generic(t, cands):
            """t is a declared superclass of another candidate, or a type of another module that
            every instance of another candidate also has (prov:Entity on an lpwc:evaluation)."""
            for u in cands:
                if u == t:
                    continue
                if t in self.supers.get(u, ()):
                    return True
                if (self.owner.get(t) != self.owner.get(u) and both[(u, t)] == freq[u] and freq[t] > freq[u]):
                    return True
            return False

        def anchor(resource, p, declared):
            ts = types.get(resource)
            if not ts:
                return None
            key = (frozenset(ts), p, id(declared))
            if key not in memo:
                cands = set(ts)
                wanted = declared.get(p, ())
                hit = {t for t in cands if self.supers.get(t, {t}) & set(wanted)}
                if hit:
                    cands = hit
                else:
                    same = {t for t in cands if self.owner.get(t) and self.owner.get(t) == self.owner.get(p)}
                    cands = same or cands
                specific = {t for t in cands if not generic(t, cands)}
                memo[key] = max(specific or cands, key=lambda t: (freq[t], str(t)))
            return memo[key]

        concepts = set(data.subjects(SKOS.inScheme, None))
        used = collections.Counter()  # concept -> triples that point to it from outside the schemes
        for s, p, o in data:
            if p == RDF.type:
                continue
            if o in concepts and s not in concepts:
                used[o] += 1
            self.term_count[p][slug] += 1
            source = anchor(s, p, self.domain)
            if source is None:
                continue
            if isinstance(o, Literal):
                dt = o.datatype or (RDF.langString if o.language else XSD.string)
                self.dataprops[(source, p, dt)][slug][0] += 1
            elif self.kinds.get(o) == "individual":
                self.edges[(source, o)][p][slug] += 1
            else:
                target = None if isinstance(o, BNode) and o not in types else anchor(o, p, self.range)
                if target is not None:
                    self.edges[(source, target)][p][slug] += 1
                else:
                    self.dataprops[(source, p, "IRI")][slug][0] += 1

        schemes = {}
        for c, scheme in data.subject_objects(SKOS.inScheme):
            if not isinstance(scheme, URIRef):
                continue
            info = schemes.get(str(scheme))
            if info is None:
                info = schemes[str(scheme)] = {
                    "label": text_of(data, scheme, SKOS.prefLabel) or str(scheme).rstrip("/").rsplit("/", 1)[-1],
                    "origin": next((o for o in data.objects(scheme, DCTERMS.type) if isinstance(o, URIRef)), None),
                    "values": []}
            info["values"].append((text_of(data, c, SKOS.prefLabel) or str(c).rstrip("/").rsplit("/", 1)[-1], used[c]))
        self.schemes[slug] = schemes


def cq_terms(text: str, known: set) -> list:
    body = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
    prefixes = dict(PREFIX_RE.findall(body))
    rest = PREFIX_RE.sub("", body)
    used = {prefixes[pfx] + local for pfx, local in QNAME_RE.findall(rest) if pfx in prefixes}
    used |= set(re.findall(r"<([^<>\s]+)>", rest))
    return sorted(u for u in used if u in known)


def query_body(text: str) -> str:
    lines = [ln for ln in text.splitlines() if not re.match(r"\s*PREFIX\s", ln, re.I)]
    while lines and (not lines[0].strip() or lines[0].lstrip().startswith("#")):
        lines.pop(0)
    return "\n".join(lines).strip()


def shape_path(g: Graph, node, name) -> str:
    if isinstance(node, URIRef):
        return name(node)
    for pred, fmt in ((SH.inversePath, "^{}"), (SH.zeroOrMorePath, "{}*"), (SH.oneOrMorePath, "{}+"), (SH.zeroOrOnePath, "{}?")):
        inner = next(g.objects(node, pred), None)
        if inner is not None:
            return fmt.format(shape_path(g, inner, name))
    alt = next(g.objects(node, SH.alternativePath), None)
    if alt is not None:
        return "|".join(shape_path(g, x, name) for x in Collection(g, alt))
    if (node, RDF.first, None) in g:
        return "/".join(shape_path(g, x, name) for x in Collection(g, node))
    return "(path)"


def shape_facets(g: Graph, node, name, seen: set, nested: bool = True) -> list:
    """The constraints of a shape node, as short readable lines."""
    def show(o) -> str:
        if isinstance(o, Literal):
            return str(o) if o.datatype not in (None, XSD.string) else json.dumps(str(o), ensure_ascii=False)
        seen.add(o)
        return name(o)

    def one(pred):
        return next(g.objects(node, pred), None)

    def many(lo, hi) -> str:
        if lo is not None and hi is not None:
            return f"exactly {lo}" if str(lo) == str(hi) else f"{lo} to {hi}"
        return f"at least {lo}" if lo is not None else f"at most {hi}" if hi is not None else ""

    def inner(n) -> str:
        return ", ".join(shape_facets(g, n, name, seen)) or "anything"

    out = []
    n = many(one(SH.minCount), one(SH.maxCount))
    if n:
        out.append(f"{n} value{'' if n.endswith(' 1') else 's'}")
    for qvs in g.objects(node, SH.qualifiedValueShape):
        n = many(one(SH.qualifiedMinCount), one(SH.qualifiedMaxCount)) or "some"
        out.append(f"{n} value{'' if n.endswith(' 1') else 's'} with: {inner(qvs)}")
    for pred, label in ((SH.datatype, "datatype"), (SH["class"], "class"), (SH.node, "conforms to"),
                        (SH.hasValue, "has value"), (SH.pattern, "pattern"), (SH.minInclusive, "≥"),
                        (SH.maxInclusive, "≤"), (SH.minExclusive, ">"), (SH.maxExclusive, "<"),
                        (SH.minLength, "min length"), (SH.maxLength, "max length"),
                        (SH.lessThan, "less than"), (SH.equals, "equals"), (SH.disjoint, "disjoint with")):
        for o in sorted(g.objects(node, pred), key=str):
            out.append(f"{label} {show(o)}")
    for o in g.objects(node, SH.nodeKind):
        out.append(f"node kind {str(o).rsplit('#', 1)[-1]}")
    for o in g.objects(node, SH["in"]):
        out.append("one of: " + ", ".join(show(x) for x in Collection(g, o)))
    for o in g.objects(node, SH.languageIn):
        out.append("language in: " + ", ".join(str(x) for x in Collection(g, o)))
    if one(SH.uniqueLang) is not None:
        out.append("one value per language")
    for pred, word in ((SH["or"], " or "), (SH["and"], " and "), (SH.xone, " xor ")):
        for o in g.objects(node, pred):
            out.append(word.join(f"({inner(x)})" for x in Collection(g, o)))
    for o in g.objects(node, SH["not"]):
        out.append(f"not ({inner(o)})")
    if one(SH.closed) is not None and str(one(SH.closed)) == "true":
        out.append("closed")
    if nested:
        for o in g.objects(node, SH.property):
            path = next(g.objects(o, SH.path), None)
            if isinstance(path, URIRef):
                seen.add(path)
            out.append(f"{shape_path(g, path, name)}: {', '.join(shape_facets(g, o, name, seen)) or 'any value'}")
    return out


def shape_values(g: Graph, node, name) -> tuple:
    """The IRIs a property shape allows as values (sh:in, sh:hasValue) and the classes it asks for
    (sh:class), nested shapes included: what links a property to a value list."""
    values, classes, todo, done = set(), set(), [node], set()
    while todo:
        n = todo.pop()
        if n in done:
            continue
        done.add(n)
        for lst in g.objects(n, SH["in"]):
            values.update(x for x in Collection(g, lst) if isinstance(x, URIRef))
        values.update(o for o in g.objects(n, SH.hasValue) if isinstance(o, URIRef))
        classes.update(o for o in g.objects(n, SH["class"]) if isinstance(o, URIRef))
        for pred in (SH.qualifiedValueShape, SH.node):
            todo += [o for o in g.objects(n, pred) if isinstance(o, BNode)]
        for pred in (SH["or"], SH["and"], SH.xone):
            for lst in g.objects(n, pred):
                todo += [x for x in Collection(g, lst) if isinstance(x, BNode)]
    return sorted(name(v) for v in values), sorted(name(c) for c in classes)


def value_lists(onto: Graph, owner: dict, kinds: dict, q, usage: Usage, shapes: list) -> list:
    """The SKOS concept schemes of the profile: their concepts, with where the data and the shapes
    use them. Named individuals that are in no scheme (enumerations of a class) are not vocabularies."""
    groups = {}
    for t in sorted(owner, key=str):
        if kinds[t] == "individual":
            for key in onto.objects(t, SKOS.inScheme):
                if isinstance(key, URIRef):
                    groups.setdefault(key, []).append(t)
    out = []
    for key, members in sorted(groups.items(), key=lambda kv: str(kv[0])):
        names = [q(m) for m in members]
        uses = collections.defaultdict(collections.Counter)      # (class, property) -> {slug: n}
        member_use = collections.defaultdict(collections.Counter)
        for (source, o), props in usage.edges.items():
            if o in members and source in owner:
                for p, by in props.items():
                    uses[(q(source), q(p))].update(by)
                    member_use[q(o)].update(by)
        constrained = []
        for sh in shapes:
            for row in sh["props"]:
                if set(row.get("in", ())) & set(names) or q(key) in row.get("cls", ()):
                    constrained.append({"shape": sh["id"], "path": row["path"],
                                        "extra": [v for v in row.get("in", ()) if v not in names]})
        out.append({
            "id": q(key), "iri": str(key), "module": owner.get(key) or owner[members[0]],
            "label": text_of(onto, key, SKOS.prefLabel, RDFS.label, DCTERMS.title),
            "def": text_of(onto, key, SKOS.definition, RDFS.comment, DCTERMS.description),
            "members": names,
            "uses": [{"s": s, "p": p, "n": sum(by.values()), "by": dict(sorted(by.items()))}
                     for (s, p), by in sorted(uses.items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))],
            "member_use": {m: {"n": sum(by.values()), "by": dict(sorted(by.items()))} for m, by in sorted(member_use.items())},
            "shapes": constrained})
    return out


def read_shapes(it: Path, known: dict) -> list:
    """The SHACL node shapes of the iteration (shapes/**/*.ttl), general ones first."""
    shapes = []
    root = it / "shapes"
    for ttl in sorted(root.rglob("*.ttl"), key=lambda f: ("specific" in f.parts, f.name)):
        raw = ttl.read_text(encoding="utf-8")
        g = Graph().parse(data=raw, format="turtle")

        def name(term, g=g) -> str:
            return known.get(str(term)) or qname(g, term)

        lines = raw.splitlines()
        note = []
        while lines and (not lines[0].strip() or lines[0].lstrip().startswith("#")):
            note.append(lines.pop(0).lstrip().lstrip("#").strip())
        body = "\n".join(ln for ln in lines if not re.match(r"\s*@prefix\s", ln)).strip()
        rel = ttl.relative_to(it).as_posix()
        for shape in sorted((s for s in g.subjects(RDF.type, SH.NodeShape) if isinstance(s, URIRef)), key=str):
            seen = set()

            def sev(node, g=g):
                o = next(g.objects(node, SH.severity), None)
                return str(o).rsplit("#", 1)[-1] if o is not None else "Violation"

            targets = sorted(g.objects(shape, SH.targetClass), key=str)
            seen.update(targets)
            props = []
            for ps in g.objects(shape, SH.property):
                path = next(g.objects(ps, SH.path), None)
                if isinstance(path, URIRef):
                    seen.add(path)
                row = {"path": shape_path(g, path, name), "facets": shape_facets(g, ps, name, seen), "severity": sev(ps)}
                msg = text_of(g, ps, SH.message)
                if msg:
                    row["message"] = msg
                allowed, classes = shape_values(g, ps, name)
                if allowed:
                    row["in"] = allowed
                if classes:
                    row["cls"] = classes
                props.append(row)
            # the order of the file: by the position of the property shape's first path mention
            order = {r["path"]: i for i, r in reversed(list(enumerate(
                sorted(props, key=lambda r: body.find("sh:path " + r["path"]) if ("sh:path " + r["path"]) in body else 1 << 30))))}
            props.sort(key=lambda r: (order[r["path"]], r["severity"] != "Violation"))
            sparql = []
            for c in g.objects(shape, SH.sparql):
                select = str(next(g.objects(c, SH.select), ""))
                seen.update(URIRef(u) for u in cq_terms(
                    "\n".join(f"PREFIX {p}: <{ns}>" for p, ns in g.namespaces()) + "\n" + select, set(known)))
                sparql.append({"message": text_of(g, c, SH.message),
                               "select": "\n".join(ln.rstrip() for ln in textwrap.dedent(select).strip("\n").splitlines())})
            shapes.append({
                "id": name(shape), "iri": str(shape), "level": "specific" if "specific" in ttl.parts else "general",
                "file": rel, "label": text_of(g, shape, RDFS.label, SH.name), "note": " ".join(x for x in note if x),
                "targets": [name(t) for t in targets], "severity": sev(shape), "message": text_of(g, shape, SH.message),
                "props": props, "node": shape_facets(g, shape, name, seen, nested=False), "sparql": sparql,
                "terms": sorted({known[str(t)] for t in seen if str(t) in known}), "turtle": body})
    return shapes


def repo_url() -> str:
    try:
        url = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"], capture_output=True,
                             text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""
    url = re.sub(r"^git@([^:]+):", r"https://\1/", url)
    return re.sub(r"\.git$", "", url)


def build(it: Path, repo: str, branch: str) -> dict:
    mod_dir = it / "ontology" / "modules"
    for needed in (mod_dir / "modules.json", mod_dir / "cq-modules.json"):
        if not needed.is_file():
            sys.exit(f"{needed} is missing: run  python scripts/ontology_modules.py {it}")
    plan = json.loads((mod_dir / "modules.json").read_text(encoding="utf-8"))
    links = json.loads((mod_dir / "cq-modules.json").read_text(encoding="utf-8"))
    onto = Graph().parse(it / "ontology" / "scilex-lpwc-ap.ttl")
    for prefix, ns in {**EXTRA_PREFIXES, **BOUND}.items():
        onto.bind(prefix, ns, override=True)
    owner, unassigned, twice = assign(onto, plan)
    if unassigned or twice:
        sys.exit(f"module plan is not a partition (unclaimed: {unassigned}; claimed twice: {twice}): "
                 f"run  python scripts/ontology_modules.py {it} --check")

    def q(term) -> str:
        return term if isinstance(term, str) and not isinstance(term, URIRef) else qname(onto, term)

    kinds = {t: kind_of(onto, t) for t in owner}
    terms = {}
    for t in sorted(owner, key=str):
        info = {"iri": str(t), "kind": kinds[t], "module": owner[t],
                "label": text_of(onto, t, RDFS.label, SKOS.prefLabel),
                "def": text_of(onto, t, SKOS.definition, RDFS.comment)}
        defined = next(onto.objects(t, RDFS.isDefinedBy), None)
        if defined is not None:
            info["definedBy"] = str(defined)
        if (t, SXV.declarationInferred, Literal(True)) in onto:
            info["inferred"] = True
        for key, pred in (("subClassOf", RDFS.subClassOf), ("subPropertyOf", RDFS.subPropertyOf),
                          ("domain", RDFS.domain), ("range", RDFS.range), ("inScheme", SKOS.inScheme)):
            values = sorted(q(o) for o in onto.objects(t, pred) if isinstance(o, URIRef))
            if values:
                info[key] = values
        if kinds[t] == "individual":
            info["types"] = sorted(q(o) for o in onto.objects(t, RDF.type)
                                   if o not in (OWL.NamedIndividual, SKOS.Concept))
        flags = [name for name, cls in (("functional", OWL.FunctionalProperty), ("transitive", OWL.TransitiveProperty))
                 if (t, RDF.type, cls) in onto]
        if flags:
            info["flags"] = flags
        terms[q(t)] = info

    usage = Usage(onto, owner, kinds)
    collections_ = []
    for path in sorted((it / "rdf_data").glob("*.ttl")):
        print(f"  reading {path.name} ...", flush=True)
        usage.add(path.stem, path)
        collections_.append({"slug": path.stem, "triples": usage.triples[path.stem]})

    # declared domain / range pairs are drawn even when no data uses them yet
    for p in set(usage.domain) & set(owner):
        for d in usage.domain[p]:
            if kinds.get(d) != "class":
                continue
            ranges = usage.range.get(p) or ()
            for r in ranges:
                if kinds.get(r) == "class" and kinds[p] != "data":
                    usage.edges[(d, r)][p]  # noqa: B018 -- creates the empty entry
                elif not any(k[0] == d and k[1] == p for k in usage.dataprops):
                    usage.dataprops[(d, p, r)]  # noqa: B018

    edges = []
    for (s, o), props in sorted(usage.edges.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
        if s not in owner or o not in owner:
            continue
        plist = [{"p": q(p), "n": sum(by.values()), "by": dict(sorted(by.items()))}
                 for p, by in sorted(props.items(), key=lambda kv: (-sum(kv[1].values()), str(kv[0])))]
        edges.append({"s": q(s), "o": q(o), "kind": "object", "props": plist})
    for s, o in sorted(onto.subject_objects(RDFS.subClassOf), key=lambda so: (str(so[0]), str(so[1]))):
        if s in owner and o in owner:
            edges.append({"s": q(s), "o": q(o), "kind": "subclass", "props": []})
    for t in sorted(owner, key=str):
        if kinds[t] != "individual":
            continue
        for o in sorted(onto.objects(t, SKOS.inScheme), key=str):
            if o in owner:
                edges.append({"s": q(t), "o": q(o), "kind": "member", "props": [{"p": "skos:inScheme", "n": 0, "by": {}}]})
        for o in sorted(onto.objects(t, RDF.type), key=str):
            if o in owner and o not in (SKOS.Concept, OWL.NamedIndividual):
                edges.append({"s": q(t), "o": q(o), "kind": "member", "props": [{"p": "rdf:type", "n": 0, "by": {}}]})

    dataprops = collections.defaultdict(list)
    for (s, p, dt), by in sorted(usage.dataprops.items(), key=lambda kv: tuple(map(str, kv[0]))):
        if s not in owner:
            continue
        counts = {slug: c[0] for slug, c in sorted(by.items())}
        dataprops[q(s)].append({"p": q(p), "dt": q(dt), "n": sum(counts.values()), "by": counts})
    for rows in dataprops.values():
        rows.sort(key=lambda r: (-r["n"], r["p"]))

    for t, by in usage.term_count.items():
        if q(t) in terms:
            terms[q(t)]["n"] = sum(by.values())
            terms[q(t)]["by"] = dict(sorted(by.items()))
    for t, others in usage.cotypes.items():
        if q(t) in terms:
            terms[q(t)]["cotypes"] = [[q(o), n] for o, n in others.most_common(8)]

    src = f"{repo}/src/branch/{branch}/{it.relative_to(ROOT).as_posix()}" if repo else ""
    by_module = collections.defaultdict(lambda: {"general": [], "specific": []})
    for c in links["cqs"]:
        for mid in [*c["modules"], *([c["grid_module"]] if c.get("grid_module") else [])]:
            by_module[mid][c["level"]].append(c["id"])

    modules = [{"id": m["id"], "title": m["title"], "description": m["description"],
                "file": f"ontology/modules/general/{m['id']}.ttl",
                "terms": sorted(q(t) for t, mid in owner.items() if mid == m["id"]),
                "cqs": by_module[m["id"]]} for m in plan["modules"]]

    def scheme_values(info) -> dict:
        if not info or not info["values"]:
            return {}
        values = sorted(info["values"], key=lambda v: (-v[1], v[0].lower()))
        return {"nvalues": len(values), "uses": sum(n for _, n in values), "values": [list(v) for v in values[:MAX_VALUES]]}

    grids, in_grid = [], set()
    for ttl in sorted((mod_dir / "specific").glob("*.ttl")):
        g = Graph().parse(ttl)
        iri = next(g.subjects(RDF.type, SXV.OntologyModule), None)
        if iri is None:
            continue
        mid = str(iri).rsplit("/", 1)[-1]
        subject = next(g.objects(iri, DCTERMS.subject), None)
        slug = str(subject).rsplit("/", 1)[-1] if subject is not None else mid.removesuffix("-grid")
        dims = []
        for scheme in sorted(g.subjects(RDFS.isDefinedBy, iri), key=str):
            dim = {"name": text_of(g, scheme, SKOS.prefLabel) or str(scheme).rsplit("/", 1)[-1],
                   "question": text_of(g, scheme, SKOS.definition), "iri": str(scheme),
                   **scheme_values(usage.schemes.get(slug, {}).get(str(scheme)))}
            in_grid.add((slug, str(scheme)))
            vt = next(g.objects(scheme, SXV.valueType), None)
            if vt is not None:
                dim["valueType"] = q(vt)
            see = sorted(q(o) for o in g.objects(scheme, RDFS.seeAlso) if q(o) in terms)
            if see:
                dim["seeAlso"] = see
            related = sorted(str(o).rsplit("/", 1)[-1] for o in g.objects(scheme, SKOS.related))
            if related:
                dim["related"] = related
            dims.append(dim)
        grids.append({"id": mid, "collection": slug, "title": text_of(g, iri, DCTERMS.title),
                      "description": text_of(g, iri, DCTERMS.description),
                      "file": f"ontology/modules/specific/{ttl.name}",
                      "requires": plan.get("grid_requires", []), "dimensions": dims,
                      "cqs": by_module[mid]})
    grid_of = {g["collection"]: g["id"] for g in grids}
    for c in collections_:
        prof = it / "mappings" / "collections" / f"{c['slug']}.json"
        meta = json.loads(prof.read_text(encoding="utf-8")) if prof.is_file() else {}
        c["title"] = meta.get("title") or c["slug"]
        c["use_case"] = meta.get("use_case") or ""
        if c["slug"] in grid_of:
            c["grid"] = grid_of[c["slug"]]
        # the concept schemes of its data that are not grid dimensions (SciLEx, workflow, enrichment tags)
        other = [{"name": info["label"], "iri": iri, **({"origin": q(info["origin"])} if info["origin"] is not None else {}),
                  **scheme_values(info)}
                 for iri, info in sorted(usage.schemes.get(c["slug"], {}).items()) if (c["slug"], iri) not in in_grid]
        if other:
            c["schemes"] = other

    known = {t["iri"]: name for name, t in terms.items()}
    cqs = []
    for c in links["cqs"]:
        text = (it / c["file"]).read_text(encoding="utf-8")
        cqs.append({**{k: c[k] for k in ("id", "level", "question", "file", "modules")},
                    **{k: c[k] for k in ("grid_module", "collection", "dimensions") if k in c},
                    "terms": [known[u] for u in cq_terms(text, set(known))], "query": query_body(text)})

    shapes = read_shapes(it, known)
    vocabularies = value_lists(onto, owner, kinds, q, usage, shapes)
    profile = URIRef(PROFILE)
    count = collections.Counter(t["kind"] for t in terms.values())
    return {
        "meta": {"iteration": it.name, "version": links.get("profile_version") or text_of(onto, profile, OWL.versionInfo),
                 "title": text_of(onto, profile, DCTERMS.title) or "SciLEx LPWC application profile",
                 "description": text_of(onto, profile, DCTERMS.description),
                 "iri": PROFILE, "generated": datetime.date.today().isoformat(), "repo": repo, "source": src,
                 "counts": {"terms": len(terms), **count, "modules": len(modules), "grids": len(grids),
                            "cqs": len(cqs), "shapes": len(shapes), "vocabularies": len(vocabularies), "triples": sum(usage.triples.values())}},
        "prefixes": {p: str(ns) for p, ns in sorted(onto.namespaces()) if any(t["iri"].startswith(str(ns)) for t in terms.values())},
        "collections": collections_, "modules": modules, "grids": grids, "terms": terms,
        "edges": edges, "dataprops": dataprops, "cqs": cqs, "shapes": shapes, "vocabularies": vocabularies,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("iteration", type=Path, nargs="?", help="default: the last iterations/iterN")
    ap.add_argument("--out", type=Path, default=ROOT / "ap-viewer")
    ap.add_argument("--repo-url", default=None, help="web URL of the repository, for the links to the sources "
                                                     "(default: the origin remote)")
    ap.add_argument("--branch", default="main")
    a = ap.parse_args()
    it = (a.iteration or last_iteration()).resolve()
    if not (it / "ontology").is_dir():
        sys.exit(f"{it} is not an iteration folder")
    print(f"AP viewer data from {it.relative_to(ROOT).as_posix()}")
    data = build(it, a.repo_url if a.repo_url is not None else repo_url(), a.branch)
    a.out.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (a.out / "data.json").write_text(payload + "\n", encoding="utf-8")
    (a.out / "data.js").write_text("window.AP_DATA = " + payload.replace("</", "<\\/") + ";\n", encoding="utf-8")
    c = data["meta"]["counts"]
    print(f"{a.out.name}/data.js: {c['terms']} terms ({c.get('class', 0)} classes, {c.get('individual', 0)} individuals), "
          f"{len(data['edges'])} arrows, {c['modules']} general + {c['grids']} grid modules, {c['cqs']} CQs, {c['shapes']} SHACL shapes, "
          f"{c['triples']} data triples in {len(data['collections'])} collections")
    if not (a.out / "index.html").is_file():
        print(f"! {a.out}/index.html is missing: the viewer page is not generated by this script")
    return 0


if __name__ == "__main__":
    sys.exit(main())
