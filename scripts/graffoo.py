"""Generate readable Graffoo diagrams of an iteration (rdflib only, no other dependency).

Usage:  python scripts/graffoo.py iterations/iterN [--min-count 1]

Writes into iterations/iterN/ontology/graffoo/, for two views:
  * <name>-profile : the application profile as actually used by the iteration's data
                     (rdf_data/*.ttl): class -> property -> class / datatype, with usage counts,
                     plus the subClassOf / equivalentClass axioms of the ontology;
  * <name>-axioms  : the ontology's own axioms (subClassOf, equivalentClass, domain / range)
                     between the terms that take part in them.
For each view:
  * .graphml : yEd file in Graffoo notation (the editable Graffoo format; open in yEd and apply
               Layout > Hierarchic to rearrange);
  * .dot     : Graphviz source in Graffoo notation;
  * .png / .svg : rendered with Graphviz `dot` when it is installed (PATH, GRAPHVIZ_DOT, or the
                  default Windows install folder); otherwise skipped with a message.

Graffoo conventions used (https://essepuntato.it/graffoo/): classes = yellow rectangles,
datatypes = green rounded rectangles, individuals = pink ellipses, object properties = blue
arrows, data properties = green arrows, subClassOf = black arrow with empty head,
equivalentClass = black dashed double arrow, domain / range = dotted arrows.
Readability choices: co-occurring types of a resource are merged into one box named after the
most used type (the others listed as "also ..."); parallel properties share one edge whose label
lists them with their counts; each class has one datatype node per datatype it uses.
"""

import argparse
import collections
import html
import os
import shutil
import subprocess
import sys
from pathlib import Path

from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, URIRef

CLASS_FILL, DATATYPE_FILL, INDIVIDUAL_FILL = "#FFFF99", "#CCFFCC", "#FFCCFF"
OBJECT_COLOR, DATA_COLOR, AXIOM_COLOR = "#3366CC", "#339933", "#000000"
MAX_INDIVIDUALS = 6  # untyped object values shown as individuals when there are at most this many


def short(graph: Graph, term) -> str:
    try:
        return graph.namespace_manager.normalizeUri(term) if isinstance(term, URIRef) else str(term)
    except Exception:
        return str(term)


def load(paths) -> Graph:
    graph = Graph()
    for path in paths:
        graph.parse(path)
    return graph


class Diagram:
    """Nodes and edges in Graffoo terms, serialisable to DOT and yEd GraphML."""

    def __init__(self, title: str):
        self.title = title
        self.nodes = {}  # id -> (kind, label)
        self.edges = []  # (source, target, kind, label)

    def node(self, node_id: str, kind: str, label: str) -> str:
        self.nodes.setdefault(node_id, (kind, label))
        return node_id

    def edge(self, source: str, target: str, kind: str, label: str = "") -> None:
        self.edges.append((source, target, kind, label))

    # ---------- Graphviz ----------
    def to_dot(self) -> str:
        style = {
            "class": f'shape=box, style=filled, fillcolor="{CLASS_FILL}"',
            "datatype": f'shape=box, style="filled,rounded", fillcolor="{DATATYPE_FILL}"',
            "individual": f'shape=ellipse, style=filled, fillcolor="{INDIVIDUAL_FILL}"',
        }
        edge_style = {
            "object": f'color="{OBJECT_COLOR}", fontcolor="{OBJECT_COLOR}", arrowhead=normal',
            "data": f'color="{DATA_COLOR}", fontcolor="{DATA_COLOR}", arrowhead=normal',
            "subclass": f'color="{AXIOM_COLOR}", arrowhead=empty, penwidth=1.5',
            "equivalent": f'color="{AXIOM_COLOR}", style=dashed, dir=both, arrowhead=empty, arrowtail=empty',
            "domain": f'color="{OBJECT_COLOR}", style=dotted, arrowhead=odot, fontcolor="{OBJECT_COLOR}"',
            "range": f'color="{OBJECT_COLOR}", style=dotted, arrowhead=normal, fontcolor="{OBJECT_COLOR}"',
        }

        def q(text: str) -> str:
            return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'

        lines = [
            f"digraph {q(self.title)} {{",
            '  graph [rankdir=LR, splines=true, overlap=false, nodesep=0.35, ranksep=0.9, '
            f'fontname="Helvetica", labelloc=t, fontsize=18, label={q(self.title)}];',
            '  node [fontname="Helvetica", fontsize=11, margin="0.15,0.08"];',
            '  edge [fontname="Helvetica", fontsize=9];',
        ]
        for node_id, (kind, label) in self.nodes.items():
            lines.append(f"  {q(node_id)} [label={q(label)}, {style[kind]}];")
        for source, target, kind, label in self.edges:
            lab = f", label={q(label)}" if label else ""
            lines.append(f"  {q(source)} -> {q(target)} [{edge_style[kind]}{lab}];")
        lines.append("}")
        return "\n".join(lines) + "\n"

    # ---------- yEd GraphML ----------
    def to_graphml(self) -> str:
        shape = {"class": ("rectangle", CLASS_FILL), "datatype": ("roundrectangle", DATATYPE_FILL),
                 "individual": ("ellipse", INDIVIDUAL_FILL)}
        edge_look = {  # line type, colour, source arrow, target arrow
            "object": ("line", OBJECT_COLOR, "none", "standard"),
            "data": ("line", DATA_COLOR, "none", "standard"),
            "subclass": ("line", AXIOM_COLOR, "none", "white_delta"),
            "equivalent": ("dashed", AXIOM_COLOR, "white_delta", "white_delta"),
            "domain": ("dotted", OBJECT_COLOR, "none", "transparent_circle"),
            "range": ("dotted", OBJECT_COLOR, "none", "standard"),
        }
        ids = {node_id: f"n{i}" for i, node_id in enumerate(self.nodes)}
        out = [
            '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
            '<graphml xmlns="http://graphml.graphdrawing.org/xmlns" '
            'xmlns:y="http://www.yworks.com/xml/graphml" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:schemaLocation="http://graphml.graphdrawing.org/xmlns '
            'http://www.yworks.com/xml/schema/graphml/1.1/ygraphml.xsd">',
            '  <key for="node" id="d0" yfiles.type="nodegraphics"/>',
            '  <key for="edge" id="d1" yfiles.type="edgegraphics"/>',
            '  <graph edgedefault="directed" id="G">',
        ]
        columns = max(1, int(len(self.nodes) ** 0.5))
        for i, (node_id, (kind, label)) in enumerate(self.nodes.items()):
            form, fill = shape[kind]
            lines_ = label.split("\n")
            width = max(90, 7 * max(len(line) for line in lines_) + 20)
            height = 18 * len(lines_) + 14
            x, y = (i % columns) * 280, (i // columns) * 140
            out += [
                f'    <node id="{ids[node_id]}"><data key="d0"><y:ShapeNode>',
                f'      <y:Geometry height="{height}" width="{width}" x="{x}" y="{y}"/>',
                f'      <y:Fill color="{fill}" transparent="false"/>',
                '      <y:BorderStyle color="#000000" type="line" width="1.0"/>',
                f'      <y:NodeLabel fontFamily="Dialog" fontSize="12">{html.escape(label)}</y:NodeLabel>',
                f'      <y:Shape type="{form}"/>',
                "    </y:ShapeNode></data></node>",
            ]
        for i, (source, target, kind, label) in enumerate(self.edges):
            line_type, color, source_arrow, target_arrow = edge_look[kind]
            label_xml = (f'<y:EdgeLabel fontFamily="Dialog" fontSize="10" textColor="{color}">'
                         f"{html.escape(label)}</y:EdgeLabel>") if label else ""
            out += [
                f'    <edge id="e{i}" source="{ids[source]}" target="{ids[target]}"><data key="d1">',
                f'      <y:PolyLineEdge><y:LineStyle color="{color}" type="{line_type}" width="1.0"/>',
                f'      <y:Arrows source="{source_arrow}" target="{target_arrow}"/>{label_xml}',
                "      </y:PolyLineEdge></data></edge>",
            ]
        out += ["  </graph>", "</graphml>"]
        return "\n".join(out) + "\n"


def profile_view(data: Graph, onto: Graph, title: str, min_count: int) -> Diagram:
    """Classes and properties as used by the instance data."""
    types = collections.defaultdict(set)
    for s, o in data.subject_objects(RDF.type):
        if isinstance(o, URIRef):
            types[s].add(o)
    frequency = collections.Counter(t for ts in types.values() for t in ts)

    # Types that co-occur on a resource (or are linked by subClassOf in the ontology) are merged
    # into one box, named after the most used type, so that a kind of resource is drawn once.
    parent = {t: t for t in frequency}

    def find(t):
        while parent[t] != t:
            parent[t] = parent[parent[t]]
            t = parent[t]
        return t

    def union(a, b):
        if a in parent and b in parent:
            parent[find(a)] = find(b)

    for ts in types.values():
        first, *rest = sorted(ts)
        for t in rest:
            union(first, t)
    for s, o in onto.subject_objects(RDFS.subClassOf):
        union(s, o)
    members = collections.defaultdict(list)
    for t in frequency:
        members[find(t)].append(t)
    main_of, cooccur = {}, collections.defaultdict(collections.Counter)
    for group in members.values():
        main = max(sorted(group), key=lambda t: frequency[t])
        for t in group:
            main_of[t] = main
            if t != main:
                cooccur[main][t] = frequency[t]

    def anchor(resource):
        ts = types.get(resource)
        return main_of[next(iter(ts))] if ts else None

    links = collections.defaultdict(collections.Counter)  # (src, tgt-key) -> {property: n}
    untyped_values = collections.defaultdict(collections.Counter)  # (src, property) -> {value: n}
    for s, p, o in data:
        if p == RDF.type or isinstance(s, BNode) and s not in types:
            continue
        source = anchor(s)
        if source is None:
            continue
        if isinstance(o, Literal):
            links[(source, ("datatype", o.datatype or XSD.string))][p] += 1
        elif anchor(o) is not None:
            links[(source, ("class", anchor(o)))][p] += 1
        else:
            untyped_values[(source, p)][o] += 1

    diagram = Diagram(title)
    nm_graph = data

    def class_node(cls):
        also = [short(nm_graph, t) for t, _ in cooccur[cls].most_common(4)]
        extra = len(cooccur[cls]) - len(also)
        label = short(nm_graph, cls)
        if also:
            label += "\nalso " + ", ".join(also) + (f" (+{extra})" if extra > 0 else "")
        return diagram.node(str(cls), "class", label)

    for (source, (kind, target)), props in sorted(links.items(), key=lambda kv: str(kv[0])):
        kept = {p: n for p, n in props.items() if n >= min_count}
        if not kept:
            continue
        label = "\n".join(f"{short(nm_graph, p)} ({n})" for p, n in sorted(kept.items(), key=lambda kv: -kv[1]))
        src = class_node(source)
        if kind == "datatype":
            tgt = diagram.node(f"{source}|{target}", "datatype", short(nm_graph, target))
            diagram.edge(src, tgt, "data", label)
        else:
            diagram.edge(src, class_node(target), "object", label)

    for (source, p), values in sorted(untyped_values.items(), key=lambda kv: str(kv[0])):
        total = sum(values.values())
        if total < min_count:
            continue
        src = class_node(source)
        if len(values) <= MAX_INDIVIDUALS:
            for value, n in values.most_common():
                tgt = diagram.node(f"ind|{value}", "individual", short(nm_graph, value))
                diagram.edge(src, tgt, "object", f"{short(nm_graph, p)} ({n})")
        else:
            tgt = diagram.node(f"{source}|{p}|iri", "datatype", f"IRI ({len(values)} distinct)")
            diagram.edge(src, tgt, "object", f"{short(nm_graph, p)} ({total})")

    add_axioms(diagram, onto, nm_graph, only_existing=True)
    return diagram


def add_axioms(diagram: Diagram, onto: Graph, nm_graph: Graph, only_existing: bool) -> None:
    for predicate, kind in ((RDFS.subClassOf, "subclass"), (OWL.equivalentClass, "equivalent")):
        for s, o in onto.subject_objects(predicate):
            if not (isinstance(s, URIRef) and isinstance(o, URIRef)):
                continue
            if only_existing and (str(s) not in diagram.nodes or str(o) not in diagram.nodes):
                continue
            diagram.node(str(s), "class", short(nm_graph, s))
            diagram.node(str(o), "class", short(nm_graph, o))
            diagram.edge(str(s), str(o), kind)


def axioms_view(onto: Graph, title: str) -> Diagram:
    """The ontology's own structural axioms."""
    diagram = Diagram(title)
    add_axioms(diagram, onto, onto, only_existing=False)
    for prop in set(onto.subjects(RDFS.domain, None)) | set(onto.subjects(RDFS.range, None)):
        is_data = (prop, RDF.type, OWL.DatatypeProperty) in onto
        label = short(onto, prop)
        for domain in onto.objects(prop, RDFS.domain):
            for rng in list(onto.objects(prop, RDFS.range)) or [None]:
                src = diagram.node(str(domain), "class", short(onto, domain))
                if rng is None:
                    tgt = diagram.node(f"{prop}|range", "datatype" if is_data else "class", "(any)")
                elif is_data or str(rng).startswith(str(XSD)) or rng == RDFS.Literal:
                    tgt = diagram.node(f"{domain}|{rng}", "datatype", short(onto, rng))
                else:
                    tgt = diagram.node(str(rng), "class", short(onto, rng))
                diagram.edge(src, tgt, "data" if is_data else "object", label)
    return diagram


def find_dot():
    candidates = [os.environ.get("GRAPHVIZ_DOT"), shutil.which("dot"),
                  r"C:\Program Files\Graphviz\bin\dot.exe", r"C:\Program Files (x86)\Graphviz\bin\dot.exe"]
    return next((c for c in candidates if c and Path(c).exists()), None)


def write(diagram: Diagram, base: Path, dot_exe) -> None:
    base.with_suffix(".graphml").write_text(diagram.to_graphml(), encoding="utf-8")
    dot_file = base.with_suffix(".dot")
    dot_file.write_text(diagram.to_dot(), encoding="utf-8")
    written = [".graphml", ".dot"]
    if dot_exe:
        for fmt in ("png", "svg"):
            extra = ["-Gdpi=150"] if fmt == "png" else []
            subprocess.run([dot_exe, f"-T{fmt}", *extra, str(dot_file), "-o", str(base.with_suffix(f".{fmt}"))],
                           check=True)
            written.append(f".{fmt}")
    print(f"{base.name}: {len(diagram.nodes)} nodes, {len(diagram.edges)} edges -> {', '.join(written)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("iteration")
    parser.add_argument("--min-count", type=int, default=1, help="hide properties used fewer times")
    args = parser.parse_args()

    iteration = Path(args.iteration)
    onto_dir = iteration / "ontology"
    canonical = sorted(onto_dir.glob("*.ttl"))
    if not canonical:
        sys.exit(f"No canonical ontology in {onto_dir}")
    name = canonical[0].stem
    onto = load(canonical)
    out = onto_dir / "graffoo"
    out.mkdir(exist_ok=True)
    dot_exe = find_dot()

    write(axioms_view(onto, f"{name}: ontology axioms"), out / f"{name}-axioms", dot_exe)
    data_files = sorted((iteration / "rdf_data").glob("*.ttl"))
    if data_files:
        data = load(data_files)
        for prefix, namespace in onto.namespaces():
            data.bind(prefix, namespace, override=False)
        write(profile_view(data, onto, f"{name}: profile as used by the data", args.min_count),
              out / f"{name}-profile", dot_exe)
    if not dot_exe:
        print("Graphviz `dot` not found: PNG/SVG skipped (install Graphviz, or open the .graphml in yEd).")


if __name__ == "__main__":
    main()
