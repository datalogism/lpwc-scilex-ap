# Competency questions: iteration 2

CQs come at two levels, as in the ORSD (§6.d). The level is given by the **file-name prefix**, so that
X-DigCheck, which only reads top-level `cq/*.rq`, evaluates both levels.

| Prefix | Level | Numbering |
|---|---|---|
| `gcq<NN>-*.rq` | **general**: valid for any SciLEx collection | ORSD GCQ1–65 |
| `ucd-*.rq` | **specific**: use case UCD (relation-extraction review) | SCQ numbers of [`specific/ucd_re_review_scq.md`](specific/ucd_re_review_scq.md) |

iter1 kept the specific CQs in `cq/specific/`, which X-DigCheck does not read. iter2 moved them to
the top level, and `specific/` now holds only the source list of UCD questions.

New in iter2: GCQ6 (co-authors), GCQ8 (venues), GCQ18 (methods / models), GCQ52 (uninterpretable
tags) and GCQ62 (members vs. cited-only).
