# Runs INSIDE the X-DigCheck container (copied there by scripts/xdc_report.py).
# Same functions as its pipeline.compute_shacl,
# but keeps the full pyshacl report per (shape, target class).
import sys, json, collections
sys.path.insert(0, "/app")
from pathlib import Path
from rdflib import Graph, RDF, URIRef
from rdflib.util import guess_format
import pipeline as P
it = Path(sys.argv[1]); out = Path(sys.argv[2])
graphs = P.load_iteration_graphs(it); data = graphs["data"]
res = []
for f in P.find_shape_files(it):
    sg = Graph(); sg.parse(str(f), format=guess_format(str(f)) or "turtle")
    for ns, tc in P.iter_node_shapes(sg):
        inst = sorted(set(data.subjects(RDF.type, tc)))
        if not inst: res.append({"file": f.name, "shape": str(ns), "target_class": str(tc), "status": "no_data"}); continue
        sub = P.cbd_subgraph(data, inst)
        conforms, rg, txt = P.shacl_validate(data_graph=sub, shacl_graph=sg, inference="rdfs", meta_shacl=False, advanced=True)
        SH = "http://www.w3.org/ns/shacl#"
        if not hasattr(rg, "subjects"):  # pyshacl ValidationFailure: the shape itself failed to run
            res.append({"file": f.name, "shape": str(ns), "target_class": str(tc), "status": "fail" if not conforms else "pass",
                        "instances": len(inst), "violations_counted_by_xdc": str(txt).count("Constraint Violation"),
                        "validation_failure": str(rg)[:2000], "results": []})
            print(f.name, ns, "VALIDATION FAILURE:", str(rg)[:300], flush=True)
            continue
        agg = collections.Counter()
        for r in rg.subjects(RDF.type, URIRef(SH+"ValidationResult")):
            g = lambda p: rg.value(r, URIRef(SH+p))
            agg[(str(g("sourceShape")) if not isinstance(g("sourceShape"), URIRef) else str(g("sourceShape")), str(g("resultPath")), str(g("resultSeverity")).split("#")[-1], str(g("sourceConstraintComponent")).split("#")[-1], str(g("resultMessage"))[:160])] += 1
        res.append({"file": f.name, "shape": str(ns), "target_class": str(tc), "status": "pass" if conforms else "fail",
                    "instances": len(inst), "violations_counted_by_xdc": txt.count("Constraint Violation"),
                    "results": [dict(zip(["source_shape","path","severity","component","message"], k), count=v) for k, v in agg.most_common()]})
        print(f.name, ns, tc, len(inst), sum(agg.values()), flush=True)
out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
