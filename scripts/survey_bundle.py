"""Write a survey bundle (survey.json) from a SciLEx collection folder (ORSD iter5 SR1, SR2).

Reference writer of the profile side. SciLEx will write the bundle itself (SciLEx
docs/ontology-dev, SX-1); this script reads the files a SciLEx *collection folder*
(output/<name>/) holds, so that the profile can be built and tested on a real review
before SciLEx does. What a collection folder does not hold (criteria, screening, team,
journal...) is listed in the manifest as `absent` -- never invented.

    python scripts/survey_bundle.py <SciLEx output/<name>> iterations/iter5/raw_data/<lib>.json \
        --out iterations/iter5/raw_data/<lib>.survey.json

The second argument is the bib2json output of the review's Zotero export: the bundle joins
SciLEx's records to its citation keys (by DOI, else normalised title), which are the paper
IRIs of the profile (br/<key>). Every string goes through `scrub` (no local path, no key).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

import yaml

SCHEMA_VERSION = 1
GENERATOR = "scilex-lpwc-ap scripts/survey_bundle.py (reference bundle writer)"
# parts of a SciLEx review (ORSD §5septies.a) and the file(s) each comes from
PARTS = {
    "bibliography": "Zotero BibLaTeX export",
    "config": "scilex.yml / config_used*.yml",
    "queries": "<API>/<query>/page_* (raw answers)",
    "sources": "raw answers matched to the corpus",
    "aggregation": "aggregation_stats.csv",
    "scores": "aggregated_results.csv (relevance_score, quality_score)",
    "venues": "aggregated_results.csv (journalAbbreviation, serie, conferenceName)",
    "criteria": "criteria.yml",
    "screening": "screening.csv",
    "subcorpora_roles": "collection_roles.yml",
    "grid": "annotation_grid.csv",
    "members": "members.yml",
    "agreement": "annotations/agreement/*.json",
    "journal": "workflow.jsonl",
    "annotation_history": "annotation_history.jsonl",
    "paper_log": "paper_log.json",
    "snowball": "snowball.yml",
    "metrics": "aggregated_results.csv (metric_*)",
    "enrichment": "aggregated_results.csv (lpwc_*, orkg_*, crossref_*, zenodo_*)",
}
# never exported: local paths and anything key-like (ORSD SR18, CFG7)
WITHHELD_KEYS = re.compile(r"(output_dir|api_?key|token|password|secret|e?mail|vpn)", re.I)
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'<>]+", re.I)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def norm_doi(value: str | None) -> str | None:
    if not value:
        return None
    m = DOI_RE.search(str(value))
    return m.group(0).rstrip(".,;)").lower() if m else None


def norm_title(value) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(value or "").lower()).strip()


def scrub(value):
    """Drop local paths and key-like values from any structure."""
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items() if not WITHHELD_KEYS.search(str(k))}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, str) and re.match(r"^[A-Za-z]:\\|^/(home|Users)/", value):
        return "<local path withheld>"
    return value


def flatten(value, path=""):
    """Configuration leaves as (key path, value) rows: keywords.1.0 = 'digital object lifecycle'."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield from flatten(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from flatten(v, f"{path}.{i}")
    else:
        yield path, value


def datatype(v) -> str:
    return "boolean" if isinstance(v, bool) else "integer" if isinstance(v, int) else \
        "decimal" if isinstance(v, float) else "string"


def config_versions(folder: Path) -> list[dict]:
    files = [f for f in (folder / "config_used_init.yml", folder / "config_used.yml") if f.is_file()]
    versions, seen = [], set()
    for f in files:
        h = sha256(f)
        if h in seen:
            continue
        seen.add(h)
        values = scrub(yaml.safe_load(f.read_text(encoding="utf-8")) or {})
        versions.append({
            "key": h[:12], "sha256": h, "file": f.name, "version": len(versions) + 1,
            "previous": versions[-1]["key"] if versions else None,
            # rows carry their configuration's key: RML (JSONPath) cannot read a parent field
            "keyword_groups": [{"config": h[:12], "index": i + 1, "terms": g}
                               for i, g in enumerate(values.get("keywords", []))],
            "parameters": [{"config": h[:12], "path": p, "value": str(v), "datatype": datatype(v)}
                           for p, v in flatten(values) if not p.startswith("keywords.")],
            "_values": values,
        })
    return versions


def query_index(cfg: dict) -> dict[str, list[dict]]:
    """Same order as SciLEx collect (scilex/collect_status.py _build_query_index)."""
    groups, years, apis = cfg.get("keywords", []), cfg.get("years", []), cfg.get("apis", [])
    if len(groups) == 2 and groups[0] and groups[1]:
        combos = [list(p) for p in product(groups[0], groups[1])]
    elif groups and groups[0]:
        combos = [[k] for k in groups[0]]
    else:
        combos = []
    out = {api: [] for api in apis}
    for combo, year, api in product(combos, years, apis):
        out[api].append({"terms": combo, "year": year})
    return out


def record_id(x: dict) -> str | None:
    info = x.get("info") if isinstance(x.get("info"), dict) else {}
    for v in (x.get("id"), x.get("paperId"), info.get("key"), x.get("@id"), x.get("url")):
        if v:
            return str(v)
    return None


def record_title(x: dict) -> str:
    info = x.get("info") if isinstance(x.get("info"), dict) else {}
    return norm_title(x.get("title") or x.get("display_name") or info.get("title"))


def queries_and_sources(folder: Path, cfg: dict, by_doi: dict, by_title: dict):
    queries, sources = [], {}
    for api, plan in query_index(cfg).items():
        api_dir = folder / api
        if not api_dir.is_dir():
            continue
        for idx, q in enumerate(plan):
            qdir = api_dir / str(idx)
            if not qdir.is_dir():
                continue
            pages = sorted(qdir.glob("page_*"))
            dates, n = set(), 0
            for page in pages:
                try:
                    data = json.loads(page.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if data.get("date_search"):
                    dates.add(data["date_search"])
                for x in data.get("results") or []:
                    if not isinstance(x, dict):
                        continue
                    n += 1
                    key = by_doi.get(norm_doi(json.dumps(x))) or by_title.get(record_title(x))
                    rid = record_id(x)
                    if key and rid:
                        skey = f"{api}-{hashlib.sha1(rid.encode()).hexdigest()[:16]}"
                        s = sources.setdefault(skey, {"key": skey, "paper": key, "api": api,
                                                      "id": scrub(rid), "queries": []})
                        if f"{api}-{idx}" not in s["queries"]:
                            s["queries"].append(f"{api}-{idx}")
            queries.append({"key": f"{api}-{idx}", "api": api, "index": idx, "terms": q["terms"],
                            "year": q["year"], "date": min(dates) if dates else None,
                            "records": n, "state": "done" if (qdir / "_complete").exists() else
                            ("partial" if pages else "not-started")})
    return queries, list(sources.values())


def aggregation(folder: Path) -> list[dict]:
    path = folder / "aggregation_stats.csv"
    if not path.is_file():
        return []
    rows = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if re.fullmatch(r"\d+", r["value"] or ""):
                rows.append({"stage": r["stat"], "count": int(r["value"])})
            elif r["stat"] == "run_date":
                rows.append({"stage": "run_date", "at": r["value"].replace(" ", "T")})
    return rows


def scores(folder: Path, by_doi: dict, by_title: dict) -> list[dict]:
    path = folder / "aggregated_results.csv"
    if not path.is_file():
        return []
    import pandas as pd

    df = pd.read_csv(path, sep=None, engine="python")
    out = []
    for _, r in df.iterrows():
        key = by_doi.get(norm_doi(r.get("DOI"))) or by_title.get(norm_title(r.get("title")))
        if not key:
            continue
        row = {"paper": key}
        for col, name in (("relevance_score", "relevance"), ("quality_score", "quality")):
            v = r.get(col)
            if v == v and v is not None:  # not NaN
                row[name] = float(v)
        if len(row) > 1:
            out.append(row)
    return out


ISSN_RE = re.compile(r"^\d{4}-?\d{3}[\dXx]$")


def venues(folder: Path, by_doi: dict, by_title: dict) -> list[dict]:
    """iter7 (ORSD VR2, VR8): the venue SciLEx collected for each paper. SciLEx's Zotero push
    writes the ISSN into `series` and drops the venue name, so the bibliography alone gives
    journals known only by their ISSN. `journalAbbreviation` holds the full name the API
    returned (OpenAlex host venue, Semantic Scholar venue...), `serie` the ISSN."""
    path = folder / "aggregated_results.csv"
    if not path.is_file():
        return []
    import pandas as pd

    df = pd.read_csv(path, sep=None, engine="python")
    out = []
    for _, r in df.iterrows():
        key = by_doi.get(norm_doi(r.get("DOI"))) or by_title.get(norm_title(r.get("title")))
        if not key:
            continue
        row = {"paper": key}
        name, serie, conf = (r.get(c) for c in ("journalAbbreviation", "serie", "conferenceName"))
        if isinstance(name, str) and name.strip() and name.strip().upper() != "NA":
            row["journal"] = scrub(name.strip())
        if isinstance(serie, str) and ISSN_RE.match(serie.strip()):
            s = serie.strip().upper().replace("-", "")
            row["issn"] = f"{s[:4]}-{s[4:]}"
        if isinstance(conf, str) and conf.strip() and conf.strip().upper() != "NA":
            row["conference"] = scrub(conf.strip())
        if len(row) > 1:
            out.append(row)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("collection", type=Path, help="SciLEx output/<name> folder")
    ap.add_argument("bibjson", type=Path, help="bib2json output of the review's Zotero export")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--disclosure", default="public", choices=("public", "team", "full"))
    a = ap.parse_args()

    lib = json.loads(a.bibjson.read_text(encoding="utf-8"))
    by_doi = {norm_doi(e.get("doi")): e["ID"] for e in lib["entries"] if norm_doi(e.get("doi"))}
    by_title = {norm_title(e.get("title")): e["ID"] for e in lib["entries"] if e.get("title")}
    bib = a.bibjson.with_suffix(".bib")

    versions = config_versions(a.collection)
    collect_cfg = versions[0]["_values"] if versions else {}  # the collect ran with the first version
    queries, sources = queries_and_sources(a.collection, collect_cfg, by_doi, by_title)
    agg = aggregation(a.collection)
    sc = scores(a.collection, by_doi, by_title)
    vn = venues(a.collection, by_doi, by_title)
    for v in versions:
        v.pop("_values")

    present = {
        "bibliography": (bib.name, sha256(bib) if bib.is_file() else None, len(lib["entries"])),
        "config": (", ".join(v["file"] for v in versions), versions[-1]["sha256"] if versions else None, len(versions)),
        "queries": (None, None, len(queries)),
        "sources": (None, None, len(sources)),
        "aggregation": ("aggregation_stats.csv", sha256(a.collection / "aggregation_stats.csv")
                        if (a.collection / "aggregation_stats.csv").is_file() else None, len(agg)),
        "scores": ("aggregated_results.csv", None, len(sc)),
        "venues": ("aggregated_results.csv", None, len(vn)),
    }
    parts = []
    for name, label in PARTS.items():
        if name in present:
            f, h, n = present[name]
            parts.append({"name": name, "status": "present" if n else "empty", "file": f or label,
                          "sha256": h, "rows": n})
        else:
            parts.append({"name": name, "status": "absent", "file": label})

    bundle = {
        "schemaVersion": SCHEMA_VERSION,
        "review": {"name": collect_cfg.get("collect_name", a.collection.name), "disclosure": a.disclosure},
        "generator": {"name": GENERATOR, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
        "parts": parts,
        "config": {"versions": versions},
        "collect": {"config": versions[0]["key"] if versions else None,
                    "apis": collect_cfg.get("apis", []), "queries": queries},
        "sources": sources,
        "aggregation": {"counts": [r for r in agg if "count" in r],
                        "at": next((r["at"] for r in agg if r["stage"] == "run_date"), None)},
        "scores": sc,
        "venues": vn,
    }
    a.out.write_text(json.dumps(bundle, ensure_ascii=False, indent=1), encoding="utf-8")
    matched = len({s["paper"] for s in sources})
    print(f"{a.out}: {len(versions)} config versions, {len(queries)} queries, {len(sources)} source records "
          f"({matched}/{len(lib['entries'])} papers matched), {len(agg)} aggregation rows, {len(sc)} scored papers, {len(vn)} venues; "
          f"absent parts: {', '.join(p['name'] for p in parts if p['status'] == 'absent')}")


if __name__ == "__main__":
    sys.exit(main())
