"""Generic BibLaTeX -> JSON converter (stage 1 of the scilex-lpwc-ap mapping pipeline).

Deliberately *domain-agnostic*: it applies only BibLaTeX syntax rules, never
SciLEx- or review-specific logic. All semantic interpretation (coding tags,
citation notes, vocabularies) happens in the RML mappings (stage 2) and the
SPARQL UPDATE refinement (stage 3).

What it does:
  * parses every entry, keeping every field (lower-cased field names);
  * decodes LaTeX to Unicode and drops case-protection braces;
  * splits separated-list fields (keywords) into a flat ``lists`` table;
  * splits name lists (author, editor, bookauthor, ...) on " and " into a flat
    ``creators`` table with 1-based positions (RML cannot number array items);
  * splits name lists with the BibTeX name rules (First von Last / von Last, Jr,
    First) and harmonises the split of one person across the library: the
    explicit "Last, First" form wins (iteration 2);
  * splits multi-valued identifier fields (issn, isbn) into an ``identifiers``
    table (iteration 2);
  * splits the ``zoterocollections`` field (";"-separated collection paths, added by
    SciLEx) into a ``subcorpora`` table (iteration 4);
  * drops field values that are null tokens ("nan", "None", ...) left by
    dataframe-based exports (iteration 2);
  * adds ``ID`` (citation key) and ``ENTRYTYPE``.

Output shape::

    {"source": "...bib", "entries": [{"ID": ..., "ENTRYTYPE": ..., "title": ...}],
     "creators": [{"entry": ID, "role": "author", "position": 1,
                   "family": ..., "given": ..., "suffix": ..., "full": ...}],
     "lists": [{"entry": ID, "field": "keywords", "position": 1, "value": ...}],
     "identifiers": [{"entry": ID, "field": "issn", "position": 1, "value": ...}],
     "subcorpora": [{"entry": ID, "position": 1, "value": "Parent / Child"}]}   (iteration 4)

Usage:  python scripts/bib2json.py INPUT.bib OUTPUT.json
"""

import json
import unicodedata
from collections import Counter
import re
import sys
from pathlib import Path

import bibtexparser
from bibtexparser.bparser import BibTexParser
from bibtexparser.customization import splitname
from bibtexparser.latexenc import latex_to_unicode

NAME_LIST_FIELDS = ("author", "editor", "bookauthor", "translator")
# BibLaTeX "separated list" fields (comma-separated by default).
SEPARATED_LIST_FIELDS = ("keywords",)
# Identifier fields that real exports fill with several values ("print, online" ISSN,
# several ISBNs); split into the ``identifiers`` table, one row per value.
MULTI_IDENTIFIER_FIELDS = ("issn", "isbn")
# iter4: Zotero collections (sub-corpora) of an entry, as "Parent / Child" paths separated
# by ";". Not a Zotero export field: SciLEx adds it for a review loaded from several
# collections (ORSD UCR15, IR5). Split into the ``subcorpora`` table, one row per path.
SUBCORPUS_FIELDS = ("zoterocollections",)
# Field values that mean "no value" (dataframe-based exports write NaN as text).
NULL_TOKENS = {"nan", "none", "null", "n/a"}

# LaTeX text commands bibtexparser's decoder leaves untouched.
_TEXT_COMMANDS = {
    r"\textasciicircum": "^",
    r"\textless": "<",
    r"\textgreater": ">",
    r"\textasciitilde": "~",
    r"\textbackslash": "\\",
}


def clean(value: str) -> str:
    """Decode LaTeX escapes and remove BibTeX case-protection braces."""
    for cmd, char in _TEXT_COMMANDS.items():
        value = value.replace(cmd, char)
    # Protect escaped specials (\{ \} \_ ...) before decoding, otherwise the
    # decoder reads e.g. "\{'c" as an accent command.
    escaped = {}

    def _protect(m: re.Match) -> str:
        # one Unicode private-use character per protected char: no key can
        # occur inside another (numbered "\x00N\x00" keys collided when adjacent)
        key = chr(0xF0000 + len(escaped))
        escaped[key] = m.group(1)
        return key

    value = re.sub(r"\\([_&%$#{}])", _protect, value)
    # A quote not preceded by a backslash is a plain apostrophe / quote. Protect it:
    # with braces elsewhere in the value, the decoder otherwise reads "'n" as an
    # accent (e.g. "'nb_cited'" -> "ŉb_cited'", iteration 3).
    value = re.sub(r"(?<!\\)(')", _protect, value)
    value = latex_to_unicode(value)
    value = value.replace("{", "").replace("}", "")
    for key, char in escaped.items():
        value = value.replace(key, char)
    return re.sub(r"\s+", " ", value).strip()


def split_name(name: str) -> dict:
    """Split one BibTeX/BibLaTeX name with the BibTeX rules.

    Handles "First von Last", "von Last, First" and "von Last, Jr, First"
    (bibtexparser's splitname). family = von + Last; ``explicit`` records whether
    the name was written in the comma form, which states the family/given split
    explicitly (used by :func:`harmonise_names`).
    """
    raw = name.strip()
    # ", Given Family": empty family part, whole name in the given part. Not valid
    # BibTeX; produced by SciLEx/Zotero exports that put the whole name in
    # firstName (ORSD D4). Re-split the given part as an uncomma'd name.
    lossy = re.match(r"^,\s*([^,]+)$", raw)
    if lossy:
        raw = lossy.group(1).strip()
    # ", Given, Family": second lossy form (iteration 3, e.g. ", Rufino, Varea"),
    # empty family slot, then given and family. Rewritten as "Family, Given".
    lossy2 = re.match(r"^,\s*([^,]+),\s*([^,]+)$", name.strip())
    if lossy2:
        raw = f"{lossy2.group(2).strip()}, {lossy2.group(1).strip()}"
        lossy = lossy2
    try:
        parts = splitname(raw, strict_mode=False)
    except Exception:  # unbalanced braces etc.: keep the whole name as family name
        parts = {"first": [], "von": [], "last": [raw], "jr": []}
    given = clean(" ".join(parts["first"]))
    family = clean(" ".join(parts["von"] + parts["last"]))
    suffix = clean(" ".join(parts["jr"]))
    full = " ".join(x for x in (given, family, suffix) if x)
    return {"family": family, "given": given, "suffix": suffix, "full": full,
            "explicit": "," in re.sub(r"{[^{}]*}", "", raw), "repaired": bool(lossy)}


def harmonise_names(creators: list[dict]) -> int:
    """Give every occurrence of one person the same family/given split.

    "Axel-Cyrille Ngonga Ngomo" (no comma) splits as given "Axel-Cyrille Ngonga",
    family "Ngomo"; "Ngonga Ngomo, Axel-Cyrille" states the split explicitly. When
    a library contains both, the explicit (comma) form wins for all occurrences
    of that full name. Returns the number of occurrences changed.
    """
    # iteration 3: variants that differ only in punctuation, case or accents
    # ("James A." / "James A", "Jose-Emilio" / "Jose Emilio") are one person too;
    # the split kept is the explicit one, else the most frequent, else the longest.
    key = lambda c: name_key(c["full"])
    variants = {}
    for c in creators:
        v = variants.setdefault(key(c), Counter())
        v[(c["family"], c["given"], c["full"])] += 1 + 1000 * c["explicit"]
    changed = 0
    for c in creators:
        v = variants[key(c)]
        ref = max(v, key=lambda x: (v[x], len(x[2])))
        if (c["family"], c["given"], c["full"]) != ref:
            c["family"], c["given"], c["full"] = ref
            changed += 1
    return changed


def name_key(text: str) -> str:
    """Accent-, case- and punctuation-insensitive key of a name (any script)."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " ".join(re.findall(r"\w+", text.casefold()))


def split_separated_list(value: str) -> list[str]:
    """Split a BibLaTeX separated list on commas at bracket depth 0."""
    items, depth, buf = [], 0, ""
    for ch in value:
        if ch in "([<":
            depth += 1
        elif ch in ")]>" and depth:
            depth -= 1
        if ch == "," and depth == 0:
            items.append(buf)
            buf = ""
        else:
            buf += ch
    items.append(buf)
    return [i.strip() for i in items if i.strip()]


def convert(bib_path: Path) -> dict:
    parser = BibTexParser(common_strings=True, ignore_nonstandard_types=False)
    with bib_path.open(encoding="utf-8") as fh:
        db = bibtexparser.load(fh, parser=parser)

    entries, creators, lists, identifiers, subcorpora = [], [], [], [], []
    for raw in db.entries:
        entry = {}
        for field, value in raw.items():
            if field not in ("ID", "ENTRYTYPE") and clean(value).casefold() in NULL_TOKENS:
                continue  # "nan" etc.: no value
            if field in MULTI_IDENTIFIER_FIELDS:
                entry[field] = clean(value)
                # separators seen in exports: ", " "; " " and " or a plain space
                values = [v for v in re.split(r"[,;\s]+(?:and\s+)?", entry[field])
                          if len(re.sub(r"[^0-9Xx]", "", v)) >= 8]
                if field == "issn":  # canonical NNNN-NNNC form
                    values = [re.sub(r"^(\d{4})-?(\d{3}[\dXx])$", lambda m: f"{m[1]}-{m[2].upper()}", v)
                              for v in values]
                for pos, item in enumerate(values):
                    identifiers.append({"entry": raw["ID"], "field": field, "position": pos + 1,
                                        "value": item.strip()})
            elif field in NAME_LIST_FIELDS:
                # Split on the *raw* value: " and " inside braces is a literal.
                names = re.split(r"\s+and\s+(?![^{]*})", value)
                for pos, name in enumerate(n for n in names if n.strip()):
                    creators.append(
                        {"entry": raw["ID"], "role": field, "position": pos + 1, **split_name(name)}
                    )
                entry[field] = clean(value)
            elif field in SEPARATED_LIST_FIELDS:
                entry[field] = clean(value)
                for pos, item in enumerate(split_separated_list(entry[field])):
                    lists.append({"entry": raw["ID"], "field": field, "position": pos + 1, "value": item})
            elif field in SUBCORPUS_FIELDS:
                entry[field] = clean(value)
                paths = [v.strip() for v in entry[field].split(";") if v.strip()]
                for pos, item in enumerate(dict.fromkeys(paths)):
                    subcorpora.append({"entry": raw["ID"], "position": pos + 1, "value": item})
            elif field in ("ID", "ENTRYTYPE"):
                entry[field] = value
            else:
                entry[field] = clean(value)
        entries.append(entry)
    harmonise_names(creators)
    for c in creators:
        del c["explicit"]
    repaired = sum(c.pop("repaired") for c in creators)
    if repaired:
        print(f"  {repaired} names in the lossy ', Given Family' form re-split", file=sys.stderr)
    return {"source": bib_path.name, "entries": entries, "creators": creators, "lists": lists,
            "identifiers": identifiers, "subcorpora": subcorpora}


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    data = convert(src)
    dst.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{src.name}: {len(data['entries'])} entries, {len(data['creators'])} creators, "
          f"{len(data['lists'])} list items, {len(data['identifiers'])} identifiers -> {dst}")


if __name__ == "__main__":
    main()
