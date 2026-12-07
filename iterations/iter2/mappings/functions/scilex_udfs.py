# FnO user-defined functions for the scilex-lpwc-ap RML mappings (morph-kgc UDFs).
#
# Loaded by morph-kgc through the `udfs` config key; morph-kgc prepends the `udf`
# decorator itself, so this file must NOT import it. Function IRIs live in
# https://w3id.org/scilex/fn# (prefix `sxfn:` in the mapping files); every
# parameter is passed through `sxfn:value` / `sxfn:value2`.
#
# Rule of thumb: everything that *interprets* a SciLEx- or review-specific
# micro-format (coding tags, citation notes, entry types) lives here, so the
# RML stays a readable declaration of *what* maps to *what*.

import ast
import re
from urllib.parse import quote

FN = "https://w3id.org/scilex/fn#"
P1 = FN + "value"
P2 = FN + "value2"

# Base IRI of the dataset produced from this collection. Keep in sync with
# @base in mappings/rml/*.rml.ttl.
BASE = "https://w3id.org/scilex/data/re-slr/"

FABIO = "http://purl.org/spar/fabio/"


def _iri_part(text):
    return quote(text.strip(), safe="")


def _doi_part(doi):
    # Keep DOI punctuation readable in the IRI so sparql/03 can recover the DOI
    # with STRAFTER (+ a handful of REPLACEs) -- SPARQL has no percent-decode.
    return quote(doi, safe="/():;")


# --------------------------------------------------------------------------
# Entry types (OCDM JSON-LD context mapping, BibLaTeX flavoured)
# --------------------------------------------------------------------------

ENTRYTYPE_TO_FABIO = {
    "article": "JournalArticle",
    "inproceedings": "ProceedingsPaper",
    "conference": "ProceedingsPaper",
    "inbook": "BookChapter",
    "incollection": "BookChapter",
    "book": "Book",
    "proceedings": "AcademicProceedings",
    "thesis": "Thesis",
    "phdthesis": "Thesis",
    "mastersthesis": "Thesis",
    "report": "ReportDocument",
    "techreport": "ReportDocument",
    "dataset": "DataFile",
    "software": "ComputerProgram",
    "online": "WebContent",
    "misc": "Expression",
}

# Class of the resource named by `booktitle`, per entry type.
BOOKTITLE_CONTAINER = {
    "inproceedings": "AcademicProceedings",
    "conference": "AcademicProceedings",
    "inbook": "Book",
    "incollection": "Book",
}


@udf(fun_id=FN + "fabioType", value=P1)
def fabio_type(value):
    return FABIO + ENTRYTYPE_TO_FABIO.get(value.strip().lower(), "Expression")


@udf(fun_id=FN + "booktitleContainerType", value=P1)
def booktitle_container_type(value):
    return FABIO + BOOKTITLE_CONTAINER.get(value.strip().lower(), "Expression")


def slug(text):
    text = re.sub(r"[^0-9a-z]+", "-", text.lower()).strip("-")
    return text or "unnamed"


@udf(fun_id=FN + "entityIri", value=P1, value2=P2)
def entity_iri(value, value2):
    """IRI of a named entity: value = path (e.g. "br/venue/journal"), value2 = name -> slug."""
    return f"{BASE}{value}/{slug(value2)}"


# --------------------------------------------------------------------------
# Agent roles (BibLaTeX name-list field -> PRO role)
# --------------------------------------------------------------------------

PRO = "http://purl.org/spar/pro/"
NAME_FIELD_TO_ROLE = {"author": "author", "bookauthor": "author", "editor": "editor",
                      "translator": "translator"}


@udf(fun_id=FN + "proRole", value=P1)
def pro_role(value):
    return PRO + NAME_FIELD_TO_ROLE.get(value.strip().lower(), "author")


# --------------------------------------------------------------------------
# URLs: only well-formed http(s) URLs become IRIs
# --------------------------------------------------------------------------

_URL = re.compile(r"^https?://[^\s<>\"{}|\^`]+$")


@udf(fun_id=FN + "urlIri", value=P1)
def url_iri(value):
    value = value.strip()
    return value if _URL.match(value) else None


# --------------------------------------------------------------------------
# Identifiers
# --------------------------------------------------------------------------

def norm_doi(doi):
    doi = doi.strip().lower()
    doi = re.sub(r"^(https?://)?(dx\.)?doi\.org/", "", doi)
    return doi.removeprefix("doi:").strip()


@udf(fun_id=FN + "normDoi", value=P1)
def norm_doi_udf(value):
    doi = norm_doi(value)
    return doi if doi.startswith("10.") else None


@udf(fun_id=FN + "doiIdentifierIri", value=P1)
def doi_identifier_iri(value):
    doi = norm_doi(value)
    return f"{BASE}id/doi/{_doi_part(doi)}" if doi.startswith("10.") else None


# --------------------------------------------------------------------------
# SciLEx citation note: "{'citing': [doi, ...], 'cited': [doi, ...]}"
#   citing = works that cite this entry   (incoming)
#   cited  = works this entry cites       (outgoing)
# Returns a list -> morph-kgc explodes it into one term per DOI.
# --------------------------------------------------------------------------

@udf(fun_id=FN + "noteCitationTargets", value=P1, value2=P2)
def note_citation_targets(value, value2):
    try:
        note = ast.literal_eval(value.strip())
    except (ValueError, SyntaxError):
        return None
    if not isinstance(note, dict):
        return None
    dois = [norm_doi(d) for d in note.get(value2, []) if isinstance(d, str)]
    iris = [f"{BASE}br/doi/{_doi_part(d)}" for d in dois if d.startswith("10.")]
    return iris or None


# --------------------------------------------------------------------------
# Pages: "8472--8487" -> 8472 / 8487 ; "102563" (article number) -> start only
# --------------------------------------------------------------------------

def _pages(value):
    parts = [p.strip() for p in re.split(r"-+|–", value) if p.strip()]
    return parts if parts and parts[0].upper() != "NA" else []


@udf(fun_id=FN + "startPage", value=P1)
def start_page(value):
    parts = _pages(value)
    return parts[0] if parts else None


@udf(fun_id=FN + "endPage", value=P1)
def end_page(value):
    parts = _pages(value)
    return parts[1] if len(parts) > 1 else None


# --------------------------------------------------------------------------
# Review coding tags  ("TASK:NER", "NBTRIPLES:10⁵", "DONE", ...)
#
# A tag is "DIMENSION:value". Dimensions are upper-cased and de-typo'd; values
# get a normalised key so that spelling/case variants of the same code
# ("NER" / "Ner", "10¹" / "10^1", "NSP" / "Nsp") collapse onto one concept.
# Raw spellings survive as skos:altLabel / skos:notation.
# --------------------------------------------------------------------------

DIMENSIONS = {
    "TASK", "DATASET", "DATASET_CREATED", "PTM", "MODEL", "ARCHI", "LANG", "GRANULARITY",
    "SOURCE", "DOMAIN", "INPUT", "LEARNINGMETHOD", "DATASETSPLIT", "DATATYPEPROP",
    "NBTYPEREL", "NBTYPEENTITY", "NBDATASET", "NBENTITY", "NBTRIPLES", "NBDOC", "NBSENT",
    "NBMODEL", "MANUALANNOTATION", "USE_NER", "BENCHMARKTYPE", "SELECTIONMETHOD",
    "SYNTHGENERATION_BIN", "OBJECTPROPERTIES_BIN", "USENEGATIVEEXAMPLE_BIN", "COSTEVAL_BIN",
    "DECODINGMETHOD_BIN", "LINEARIZEDGRAPH_BIN", "LOSSUPDATE_BIN", "SURVEY_METHODO_BIN",
}
DIMENSION_TYPOS = {"TASL": "TASK", "DATSET": "DATASET", "DARASET": "DATASET"}
WORKFLOW_TAGS = {"DONE", "TO_EXCLUDE?", "EXAMPLE", "STAR", "TOCKECH", "FILTER_STEP", "2026",
                 "⚠️ INVALID DOI"}

SUPERSCRIPTS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹°", "01234567890")


def parse_tag(tag):
    """-> (dimension, raw value, normalised value key)."""
    tag = tag.strip()
    if ":" in tag:
        dim, val = tag.split(":", 1)
    elif re.match(r"^[A-Za-z_]+/.+", tag) and tag.split("/", 1)[0].upper() in DIMENSIONS:
        dim, val = tag.split("/", 1)  # "SOURCE/WIKIpedia"
    else:
        dim = "WORKFLOW" if tag.upper() in WORKFLOW_TAGS else "TOPIC"
        val = tag
    dim = dim.strip().upper()
    dim = DIMENSION_TYPOS.get(dim, dim)
    if dim not in DIMENSIONS | {"WORKFLOW", "TOPIC"}:
        dim, val = "UNPARSED", tag  # e.g. fragments of values that contained commas
    return dim, val.strip(), value_key(dim, val.strip())


def value_key(dim, val):
    upper = val.upper()
    if val in ("", "?"):
        return "unknown"
    if upper in ("NSP", "NS"):
        return "not-specified"
    if upper == "NONE":
        return "none"
    if dim.startswith("NB"):
        m = re.fullmatch(r"10\s*\^?\s*([0-9⁰¹²³⁴⁵⁶⁷⁸⁹°]+)", val)
        if m:
            return "1e" + m.group(1).translate(SUPERSCRIPTS)
        if val.isdigit():
            return val
    key = re.sub(r"[^0-9a-z.]+", "", val.lower())
    return key or _iri_part(val.lower())


@udf(fun_id=FN + "codingConcept", value=P1)
def coding_concept(value):
    dim, _, key = parse_tag(value)
    return f"{BASE}coding/{dim}/{_iri_part(key)}"


@udf(fun_id=FN + "codingScheme", value=P1)
def coding_scheme(value):
    return f"{BASE}coding/{parse_tag(value)[0]}"


@udf(fun_id=FN + "codingValue", value=P1)
def coding_value(value):
    return parse_tag(value)[1] or None
