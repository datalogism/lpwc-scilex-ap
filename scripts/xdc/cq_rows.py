# Runs INSIDE the X-DigCheck container (copied there by scripts/xdc_report.py).
# Same request as pipeline.run_cqs_scoped,
# keeping the result rows. argv: iter_dir project_id iteration_id out.json
import sys, json, httpx
sys.path.insert(0, "/app")
from pathlib import Path
from urllib.parse import urlencode
import pipeline as P
from rq_utils import parse_rq, result_count
it, pid, iid, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
dg = [f"urn:graph:{pid}:{iid}:ontology", f"urn:graph:{pid}:{iid}:data"]
# level: gcq* = general, other top-level CQs = specific; cq/specific/*.rq (iter1 layout,
# not read by X-DigCheck) are run too and flagged as such.
files = [(f, "general" if f.name.startswith("gcq") else "specific") for f in P.find_cq_files(it)]
files += [(f, "specific (not scored by X-DigCheck)") for f in sorted((it / "cq" / "specific").glob("*.rq"))]
res = []
with httpx.Client(timeout=600) as c:
    for f, level in files:
        p = parse_rq(f.read_text(encoding="utf-8"))
        r = c.post(f"{P.FUSEKI_URL}/{P.DATASET_NAME}/sparql", content=urlencode({"query": p["sparql"], "default-graph-uri": dg}, doseq=True),
                   headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/sparql-results+json"},
                   auth=("admin", P.FUSEKI_ADMIN_PASSWORD))
        if r.status_code != 200:
            res.append({"id": f.stem, "level": level, "status": "error", "error": r.text[:500]}); print(f.stem, "error", flush=True); continue
        j = r.json(); n = result_count(j)
        rows = [{k: v["value"] for k, v in b.items()} for b in j.get("results", {}).get("bindings", [])]
        res.append({"id": f.stem, "level": level, "question": p["question"] or p["title"], "status": "ok" if n > 0 else "no_results",
                    "count": n, "vars": j.get("head", {}).get("vars"), "rows": rows})
        print(f.stem, level, n, flush=True)
out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
