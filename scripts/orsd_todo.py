"""Derive orsd/todo.md (progress / to-do list) from the ORSD of an iteration.

Usage: python scripts/orsd_todo.py iterations/iterN

orsd/requirements.md stays the single source of truth:
- requirement texts come from its requirement tables (rows `| ID | text |` before §10);
- statuses come from §10 "Status after iteration N" (rows `| ID | status | iter | note |`);
  a requirement not listed in §10 is `todo`.
"""
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

GROUPS = OrderedDict([
    ("UCR", "Use-case requirements (§4bis)"), ("IR", "Interoperability (§5)"),
    ("LR", "Collection lifecycle (§5bis)"), ("KR", "Keywords (§5ter)"), ("AR", "Annotation (§5ter)"),
    ("VR", "Venues (§5quater)"), ("CR", "Contribution categories (§5quinquies)"),
    ("CFG", "Configuration (§5sexies)"), ("SR", "Survey record (§5septies)"),
    ("NFR", "Non-functional (§6.a)"), ("GCQ", "General CQs (§6.d)"),
])
STATUSES = ["done", "partial", "todo", "deferred"]
ICON = {"done": "[x]", "partial": "[~]", "todo": "[ ]", "deferred": "[-]"}
ROW = re.compile(r"^\|\s*((?:%s)\d+)\s*\|(.*)$" % "|".join(GROUPS))
INLINE = re.compile(r"\*\*((?:%s)\d+)\*\*([^|]*)" % "|".join(GROUPS))
MARK = "## 10. Status after iteration"


def group_of(req_id):
    return re.match(r"[A-Z]+", req_id).group(0)


def main(iter_dir: Path) -> None:
    text = (iter_dir / "orsd" / "requirements.md").read_text(encoding="utf-8")
    if MARK not in text:
        sys.exit(f"no '{MARK} N' section in requirements.md")
    head, status_part = text.split(MARK, 1)
    iteration = status_part.split()[0]

    titles, status = OrderedDict(), {}
    for line in head.splitlines():
        m = ROW.match(line)
        if m and m.group(1) not in titles:
            titles[m.group(1)] = re.sub(r"\*\*|`", "", m.group(2).split("|")[0].strip())
        # requirements defined inline in another table, e.g. "| fact | **UCR14** A query is ... |"
        for m in INLINE.finditer(line):
            if m.group(1) not in titles:
                titles[m.group(1)] = re.sub(r"\*\*|`", "", m.group(2).strip())
    for line in status_part.splitlines():
        m = ROW.match(line)
        if m:
            cells = [c.strip() for c in m.group(2).split("|")] + ["", ""]
            if cells[0] in STATUSES:
                status[m.group(1)] = (cells[0], cells[1], cells[2])
    get = lambda i: status.get(i, ("todo", "", ""))

    out = ["# ORSD progress / to-do list (derived)", "",
           f"Generated from `requirements.md` §10 (status after iteration {iteration}) with "
           f"`python scripts/orsd_todo.py {iter_dir.as_posix()}`. **Do not edit by hand**: "
           "change §10 of the ORSD and regenerate.", "",
           "Legend: [x] done · [~] partial · [ ] to do · [-] deferred", "",
           "## Progress", "", "| Group | done | partial | to do | deferred | total | progress |",
           "|---|---:|---:|---:|---:|---:|---|"]
    all_c = Counter()
    for g, label in GROUPS.items():
        ids = [i for i in titles if group_of(i) == g]
        c = Counter(get(i)[0] for i in ids)
        all_c.update(c)
        score = (c["done"] + 0.5 * c["partial"]) / len(ids) if ids else 0
        out.append(f"| {label} | {c['done']} | {c['partial']} | {c['todo']} | {c['deferred']} | {len(ids)} "
                   f"| {'█' * round(score * 10)}{'░' * (10 - round(score * 10))} {score:.0%} |")
    n = len(titles)
    score = (all_c["done"] + 0.5 * all_c["partial"]) / n
    out.append(f"| **All** | **{all_c['done']}** | **{all_c['partial']}** | **{all_c['todo']}** | "
               f"**{all_c['deferred']}** | **{n}** | {score:.0%} (done + ½ partial) |")
    unknown = [i for i in status if i not in titles]
    if unknown:
        out += ["", f"> Listed in §10 but not defined in the ORSD: {', '.join(unknown)}"]

    out += ["", "## Next: partially met", ""]
    for i in titles:
        s, it, note = get(i)
        if s == "partial":
            out.append(f"- {ICON[s]} **{i}** — {note} _(since iter {it})_")
    for g, label in GROUPS.items():
        out += ["", f"## {label}", ""]
        for i in titles:
            if group_of(i) == g:
                s, it, note = get(i)
                short = titles[i] if len(titles[i]) <= 130 else titles[i][:127] + "…"
                out.append(f"- {ICON[s]} **{i}** {short}" + (f"  \n  ↳ {note}" if note else ""))
    (iter_dir / "orsd" / "todo.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{iter_dir.as_posix()}/orsd/todo.md: {n} requirements; "
          + ", ".join(f"{k} {all_c[k]}" for k in STATUSES))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
