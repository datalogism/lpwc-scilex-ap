"""Export the X-DigCheck report of one iteration into iterations/iterN/validation/.

Usage:  python scripts/xdc_report.py iterations/iterN [--project ID] [--skip-detail]

Evaluation is done by X-DigCheck only: this script reads its dashboard
(GET /api/repositories/<project>/dashboard) and runs X-DigCheck's *own* code inside its
container to keep what the dashboard only counts:
  * scripts/xdc/shacl_detail.py  -> the same compute_shacl, keeping each pyshacl report;
  * scripts/xdc/cq_rows.py       -> the same scoped CQ request, keeping the result rows
                                    (also for CQs X-DigCheck does not score).
Writes:
  validation/xdigcheck_dashboard.json            (this iteration's slice of the dashboard)
  validation/cq_results/{xdigcheck_cq_results.json,README.md}
  validation/shacl_validation_results/{xdigcheck_shacl_detail.json,summary.md}
  validation/ontology_gap_analysis/README.md
The interpretation (validation/README.md, shacl_validation_results/README.md) is written by hand.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

# X-DigCheck API: the web container proxies /api (docker compose PORT, 8090 here); the API
# container itself listens on 5000 when its port is published. Override with XDC_API.
API = os.environ.get("XDC_API", "http://localhost:8090")
CONTAINER = "kg-endpoint-validator-api-1"
REPO_IN_CONTAINER = "/repos-data/{project}/iterations/{iteration}"
HERE = Path(__file__).parent


def get(url):
    with urllib.request.urlopen(url) as r:
        return json.load(r)


def docker(*args, capture=False):
    env = dict(os.environ, MSYS_NO_PATHCONV="1")  # Git Bash: keep container paths as is
    return subprocess.run(["docker", *args], check=True, env=env, text=True,
                          capture_output=capture, encoding="utf-8")


def short(iri: str) -> str:
    return re.sub(r"^.*[#/](?=[^#/]+$)", "", iri)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("iteration_dir", type=Path)
    ap.add_argument("--project", default=os.environ.get("XDC_PROJECT", "scilex-lpwc-ap-local-mirror-262504"),
                    help="X-DigCheck project id (default: XDC_PROJECT, else the first mirror id)")
    ap.add_argument("--skip-detail", action="store_true", help="dashboard only (no container runs)")
    a = ap.parse_args()
    it_dir, name = a.iteration_dir, a.iteration_dir.name
    val = it_dir / "validation"
    for sub in ("cq_results", "shacl_validation_results", "ontology_gap_analysis"):
        (val / sub).mkdir(parents=True, exist_ok=True)

    dash = get(f"{API}/api/repositories/{a.project}/dashboard")
    it = next(i for i in dash["iterations"] if i["name"] == name)
    iid, m = it["id"], dash["metrics_by_iteration"][it["id"]]
    mine = {
        "project": a.project, "iteration": it, "metrics": m,
        "shapes": [{"key": s["key"], **s[name]} for s in dash["shapes_matrix"] if s.get(name)],
        "cqs": [{"id": c["id"], "question": c["question"], **(c.get(name) or {})}
                for c in dash["cq_matrix"] if c.get(name)],
        "classes": [{"class": c["key"], "uri": c["uri"], "instances": c.get(name)}
                    for c in dash["classes_matrix"] if c.get(name) is not None],
    }
    (val / "xdigcheck_dashboard.json").write_text(json.dumps(mine, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{name}: CQ {m['nb_valid_cq']}/{m['nb_cq']}, shapes {m['nb_validated_shapes']}/{m['nb_shapes']} "
          f"({m['shape_pass_rate_pct']} %), computed {m['computed_at']}")

    # ontology coverage
    L = [f"# {name}: ontology coverage / gap analysis (X-DigCheck)", "",
         f"Computed by X-DigCheck at {m['computed_at']} (project `{a.project}`, iteration `{name}`). "
         "Raw slice of the dashboard: `../xdigcheck_dashboard.json`.", "", "| Metric | Value |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in m.items() if k != "computed_at"]
    L += ["", "## Instances per class (KG)", "", "| Class | Instances |", "|---|---:|"]
    L += [f"| `{c['class']}` | {c['instances']} |" for c in mine["classes"]]
    (val / "ontology_gap_analysis" / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    if a.skip_detail:
        return
    remote = REPO_IN_CONTAINER.format(project=a.project, iteration=name)
    for f in ("shacl_detail.py", "cq_rows.py"):
        docker("cp", str(HERE / "xdc" / f), f"{CONTAINER}:/tmp/{f}")

    # CQ rows
    docker("exec", "-w", "/app", CONTAINER, "python", "/tmp/cq_rows.py", remote, a.project, iid, f"/tmp/{name}_cq.json")
    docker("cp", f"{CONTAINER}:/tmp/{name}_cq.json", str(val / "cq_results" / "xdigcheck_cq_results.json"))
    cqs = json.loads((val / "cq_results" / "xdigcheck_cq_results.json").read_text(encoding="utf-8"))
    L = [f"# {name}: CQ results (X-DigCheck)", "",
         "Run on X-DigCheck's Fuseki, scoped to this iteration's ontology + data graphs (`default-graph-uri`), "
         "exactly as X-DigCheck runs them. X-DigCheck scores the top-level `cq/*.rq`; "
         "the level comes from the file name (`gcq*` general, `ucd-*` etc. specific).", "",
         f"X-DigCheck score: **{m['nb_valid_cq']} / {m['nb_cq']}** ({m['cq_pass_rate_pct']} %). "
         "Raw rows: `xdigcheck_cq_results.json`.", "",
         "| Level | CQ | Rows | Status | First rows |", "|---|---|---:|---|---|"]
    for c in cqs:
        rows = "; ".join(" · ".join(short(v)[:40] for v in r.values()) for r in c.get("rows", [])[:3])
        L.append(f"| {c['level']} | `{c['id']}` | {c.get('count')} | {c['status']} | {rows.replace('|', '/')} |")
    (val / "cq_results" / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # SHACL detail
    print("SHACL detail (X-DigCheck compute_shacl, a few minutes)...")
    docker("exec", "-w", "/app", CONTAINER, "python", "/tmp/shacl_detail.py", remote, f"/tmp/{name}_shacl.json")
    out = val / "shacl_validation_results" / "xdigcheck_shacl_detail.json"
    docker("cp", f"{CONTAINER}:/tmp/{name}_shacl.json", str(out))
    det = json.loads(out.read_text(encoding="utf-8"))
    L = [f"# {name}: SHACL results (X-DigCheck), generated summary", "",
         f"X-DigCheck score: **{m['nb_validated_shapes']} / {m['nb_shapes']}** (shape, target class) pairs pass "
         f"({m['shape_pass_rate_pct']} %). Full results: `xdigcheck_shacl_detail.json`.", "",
         "| Shape | Target class | Instances | Status | Results (severity × constraint) |", "|---|---|---:|---|---|"]
    for s in det:
        agg = collections.Counter()
        for r in s.get("results", []):
            msg = re.sub(r"<[^>]*>", "<…>", r["message"])[:90]
            agg[f"{r['severity']}: {short(r['path']) if r['path'] != 'None' else ''} {msg}".strip()] += r["count"]
        res = "<br>".join(f"{n} × {k}" for k, n in agg.most_common(6)).replace("|", "/")
        L.append(f"| `{short(s['shape'])}` ({s['file']}) | `{short(s['target_class'])}` | {s.get('instances', 0)} "
                 f"| {s['status']} | {res} |")
    (val / "shacl_validation_results" / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("->", val)


if __name__ == "__main__":
    sys.exit(main())
