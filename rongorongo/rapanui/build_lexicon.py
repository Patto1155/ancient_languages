#!/usr/bin/env python3
"""Build the expanded Rapa Nui lexical / grammatical target corpus (Track C).

Inputs (all in local/, fetched by fetch.py):
  abvd_forms.csv / abvd_languages.csv / abvd_parameters.csv  (lexibank/abvd, CC BY 4.0)
  walworth_forms.csv                                         (lexibank/walworthpolynesian)
  kieviet/*.tex                                              (Kieviet 2017, CC BY 4.0)
  rapanui_chants.txt, rongopy_rapanui/*.txt                  (chant corpus via typology/analyze.py)

Outputs:
  local/rapanui_lexicon.json   (gitignored; full lexicon + parsed examples)
  lexicon_summary.json         (tracked; counts and tables only)

Conventions (reused from rongorongo/typology/analyze.py, not re-invented):
  * normalization: lowercase, NFD with all combining marks (macrons, accents) dropped, so
    long vowels collapse to short ones; every glottal-stop symbol -> 'ʔ'; 'ng'/'g' -> 'ŋ';
    anything outside the 10 consonants p t k m n ŋ v h r ʔ + 5 vowels is dropped.
  * syllabification: open (C)V syllables from analyze.syllabify_rapanui_word.
  Extra step here: Kieviet's saltillo U+A78B/U+A78C (and ASCII/curly apostrophes) are mapped to
  'ʻ' before calling analyze, because analyze.normalize only knows ' ’ ʻ ` ʔ.

Reduplication heuristic (on the CV syllable list s, n = len(s)):
  full    : n >= 2, n even and s[:n/2] == s[n/2:]            (e.g. kiakia)
  partial : n >= 3, not full, and s[0] == s[1]                (initial-syllable reduplication, e.g. ʔaʔamu)
  Purely formal; chance matches exist (e.g. mama). Kieviet's RED gloss tag is recorded
  separately as red_gloss for attested reduplication.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOCAL_DIR = BASE_DIR / "local"
sys.path.insert(0, str(BASE_DIR.parent / "typology"))
import analyze  # noqa: E402  (importing is side-effect free; main is guarded)

GLOTTAL_RE = re.compile("[ꞌꞋ'’ʻʼ`ʔ‘]")

PARTICLES = [
    "te", "he", "e", "i", "ki", "o", "a", "ko", "mai", "atu", "ka", "ku",
    "ʔi", "ʔo", "ʔa", "mo", "me", "ena", "ana", "era", "nei", "ai", "hai",
    "pe", "ʔe", "ra", "ia", "ʔana", "na", "ro",
]

# first-tag -> pos_hint, from Kieviet's gloss abbreviations (abbreviations.tex)
TAG_POS = {
    "art": "determiner", "prop": "determiner (proper article)",
    "dem": "demonstrative", "dist": "demonstrative/deictic", "prox": "demonstrative/deictic",
    "med": "demonstrative/deictic", "ana": "demonstrative/deictic",
    "ntr": "TAM particle", "ipfv": "TAM particle", "pfv": "TAM particle", "prf": "TAM particle",
    "cont": "TAM particle", "fut": "TAM particle", "past": "TAM particle", "irr": "TAM particle",
    "imm": "TAM particle", "imp": "TAM particle", "hort": "TAM particle", "cntg": "TAM particle",
    "pred": "predicate particle", "neg": "negator", "conneg": "negator",
    "acc": "preposition/case", "ag": "preposition/case", "ins": "preposition/case",
    "com": "preposition/case", "subs": "preposition/case", "ben": "preposition/case",
    "pl": "number marker", "num": "number marker", "coll": "number marker",
    "emph": "particle", "voc": "particle", "cq": "particle", "pq": "particle",
    "pvp": "particle", "exh": "particle", "intens": "particle", "dub": "particle",
    "ident": "particle", "prom": "particle",
}
NONNATIVE = set("bcdfjlqswxyz")
WORD_OK_RE = re.compile(r"^[A-Za-zÀ-ÿĀ-ſŋꞌꞋʻ’'-]+$")
GROUP_SPACE = "\u2040"  # temporary joiner for braced multi-word gloss groups
PRONOUN_RE = re.compile(r"^[123](sg|pl|du)")


# ----------------------------------------------------------------------------- normalization

def normalize(word: str) -> str:
    """analyze.normalize_rapanui_word after unifying every glottal symbol."""
    return analyze.normalize_rapanui_word(GLOTTAL_RE.sub("ʻ", word))


def syllabify(word: str) -> list[str]:
    return analyze.syllabify_rapanui_word(GLOTTAL_RE.sub("ʻ", word))


def nonnative_letters(word: str) -> bool:
    """True if the orthographic word has letters outside the Rapa Nui inventory (b c d f j l q s w x y z),
    i.e. a Spanish/Tahitian/English loan spelling whose CV syllabification silently drops those letters."""
    s = analyze.unicodedata.normalize("NFD", word.lower())
    return any(c in NONNATIVE for c in s)


def reduplication(sylls: list[str]) -> str:
    """'full', 'partial' or '' (see module docstring)."""
    n = len(sylls)
    if n >= 2 and n % 2 == 0 and sylls[: n // 2] == sylls[n // 2:]:
        return "full"
    if n >= 3 and sylls[0] == sylls[1]:
        return "partial"
    return ""


# ----------------------------------------------------------------------------- ABVD / Walworth

def abvd_rapanui_language_ids(languages: list[dict]) -> set[str]:
    """Language IDs of Rapa Nui (Glottocode rapa1244 / name Rapa Nui, Rapanui, Easter Island).

    Old Rapa / Rapa (rapa1245) are different languages and are excluded.
    """
    ids = set()
    for r in languages:
        name = (r.get("Name") or "").lower()
        if r.get("Glottocode") == "rapa1244" or re.search(r"rapa ?nui|easter island", name):
            ids.add(r["ID"])
    return ids


def filter_abvd_forms(forms: list[dict], lang_ids: set[str]) -> list[dict]:
    return [f for f in forms if f.get("Language_ID") in lang_ids and (f.get("Form") or "").strip()]


def split_form(form: str) -> list[str]:
    """Split an orthographic form into single words (spaces, commas, slashes, parentheses removed)."""
    form = re.sub(r"\([^)]*\)", " ", form)
    parts = re.split(r"[\s,;/]+", form)
    return [p for p in parts if re.search(r"[A-Za-zÀ-ÿŋʔꞌ]", p)]


def param_gloss(pid: str, names: dict[str, str]) -> str:
    return names.get(pid) or re.sub(r"^\d+_", "", pid or "")


# ----------------------------------------------------------------------------- Kieviet LaTeX

GLL_RE = re.compile(
    r"\\gll(?P<l3>l)?\s*(?P<v>.*?)\\\\\s*(?P<g>.*?)\\\\\s*(?(l3)(?P<g3>.*?)\\\\\s*)"
    r"(?:(?:\\(?:medskip|bigskip|smallskip)\s*)?\\glt\s*(?P<t>.*?))?"
    r"(?=\\z\b|\\ex\b|\\ea\b|\\xe\b|\\end\{|\\gll|\\newpage|\n\s*\n|\\section|\\subsection|\Z)",
    re.S,
)


def _strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%[^\n]*", "", tex)


def _braced(cmd: str, s: str, repl: str = r"\1") -> str:
    """Replace \\cmd{...} (one nesting level tolerated) with repl."""
    return re.sub(r"\\" + cmd + r"\s*\{((?:[^{}]|\{[^{}]*\})*)\}", repl, s)


def clean_latex(s: str, gloss: bool = False) -> str:
    s = s.replace("{\\ꞌ}", "ꞌ").replace("\\ꞌ", "ꞌ")
    spacing = "{\\ob}" in s
    s = s.replace("\\_", "_")
    if gloss:  # {multi word gloss} groups stay one alignment unit
        s = re.sub(r"\{([^{}\\]*\s[^{}\\]*)\}", lambda m: re.sub(r"\s+", GROUP_SPACE, m.group(1).strip()), s)
    s = s.replace("{\\ob}", " ").replace("{\\cb}", " ")
    for _ in range(3):
        s = _braced("textsc", s, r"<<\1>>") if gloss else _braced("textsc", s)
        for cmd in ("textbf", "textit", "emph", "textsuperscript", "textsubscript", "textup", "mbox", "hbox"):
            s = _braced(cmd, s)
    s = re.sub(r"\\(?:,|;|!|quad|qquad|ldots|dots)\b|\\[,;!]", " ", s)
    s = re.sub(r"\\[A-Za-z]+\*?", " ", s)          # drop remaining commands
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"~+", " " if spacing else "", s)
    return re.sub(r"\s+", " ", s).strip()


def clean_translation(t: str) -> str:
    t = re.sub(r"\\textstyleExampleref\s*\{[^}]*\}", " ", t)
    t = clean_latex(t)
    m = re.search(r"‘(.*)’", t)
    return (m.group(1) if m else t).strip()


def parse_gll_examples(tex: str) -> list[dict]:
    """Parse interlinear examples: \\gll vernacular \\\\ gloss \\\\ \\glt translation.

    Handles \\gll and \\glll (3-line variants are read as vernacular/gloss/translation too),
    optional \\medskip/\\bigskip before \\glt, {\\ꞌ} saltillo macros, \\textsc{} gloss tags.
    """
    out = []
    for m in GLL_RE.finditer(_strip_comments(tex)):
        v = clean_latex(m.group("v"))
        # \glll: line 2 is a phonetic/IPA line; the gloss is line 3
        g = clean_latex(m.group("g3") if m.group("l3") else m.group("g"), gloss=True)
        t = clean_translation(m.group("t") or "")
        if v and g:
            out.append({"vernacular": v, "gloss": g, "translation": t})
    return out


def gloss_pos(gloss_tok: str) -> str | None:
    """pos_hint from a gloss token: purely-grammatical (<<tag>>-only) tokens only."""
    if "<<" not in gloss_tok:
        return None
    if re.search(r"[A-Za-z]", re.sub(r"<<[^>]*>>", "", gloss_tok)):
        return None  # lexical gloss with a tag (e.g. born:<<red>>)
    tag = re.search(r"<<([^>]*)>>", gloss_tok).group(1).lower()
    first = re.split(r"[.]", tag)[0]
    if PRONOUN_RE.match(first):
        return "pronoun"
    if first == "poss":
        return "possessive"
    if first == "ben":
        return "preposition/case"
    return TAG_POS.get(first)


def align_example(ex: dict) -> list[tuple[str, str]]:
    """Word-by-word (vernacular token, gloss token) pairs; [] when token counts differ."""
    v, g = ex["vernacular"].split(), ex["gloss"].split()
    return [(a, b.replace(GROUP_SPACE, " ")) for a, b in zip(v, g)] if len(v) == len(g) else []


def read_kieviet(kdir: Path) -> tuple[list[dict], dict]:
    examples, per_file, raw_gll = [], {}, 0
    for p in sorted(kdir.glob("*.tex")):
        tex = p.read_text(encoding="utf-8", errors="replace")
        raw_gll += len(re.findall(r"\\gll", _strip_comments(tex)))
        exs = parse_gll_examples(tex)
        per_file[p.name] = len(exs)
        for e in exs:
            e["file"] = p.name
        examples.extend(exs)
    return examples, {"per_file": per_file, "gll_commands": raw_gll}


# ----------------------------------------------------------------------------- lexicon assembly

def clean_headword(tok: str) -> str:
    tok = tok.strip(".,;:!?¿¡…\"“”()[]-–—")
    # Rapa Nui syllables are open, so a trailing quote-like mark is punctuation, never a glottal.
    tok = tok.rstrip("‘’'`ʼ")
    # Unify every supported glottal spelling before validation, so "’a", "'a", "ʔa", "ʼa" agree.
    tok = GLOTTAL_RE.sub("ʻ", tok).strip("-–—")
    return tok if WORD_OK_RE.match(tok) else ""   # drops IPA, digits, underscores, mixed junk


class Lexicon:
    def __init__(self) -> None:
        self.entries: dict[str, dict] = {}
        self.raw_counts: Counter = Counter()

    def add(self, word: str, source: str, gloss: str | None = None, pos: str | None = None,
            red_gloss: bool = False) -> None:
        word = clean_headword(word)
        if not word or re.search(r"\d", word):
            return
        norm = normalize(word)
        sylls = syllabify(word)
        if not norm or not sylls:
            return
        self.raw_counts[source] += 1
        e = self.entries.get(norm)
        if e is not None and e["word"][:1].isupper() and not word[:1].isupper():
            e["word"] = word
        if e is None:
            e = self.entries[norm] = {
                "word": word, "normalized": norm, "cv_syllables": sylls,
                "syllable_count": len(sylls), "reduplicated": reduplication(sylls),
                "nonnative_letters": nonnative_letters(word),
                "gloss": [], "pos_hint": None, "sources": [], "red_gloss": False,
            }
        if source not in e["sources"]:
            e["sources"].append(source)
        if gloss and gloss not in e["gloss"] and len(e["gloss"]) < 6:
            e["gloss"].append(gloss)
        if pos and not e["pos_hint"]:
            e["pos_hint"] = pos
        e["red_gloss"] = e["red_gloss"] or red_gloss

    def finalize(self) -> list[dict]:
        out = []
        for e in sorted(self.entries.values(), key=lambda x: x["normalized"]):
            e = dict(e)
            e["gloss"] = "; ".join(e["gloss"])
            e["sources"] = sorted(e["sources"])
            out.append(e)
        return out


def kieviet_headwords(examples: list[dict], lex: Lexicon) -> dict:
    stats = {"aligned_examples": 0, "unaligned_examples": 0, "tokens": 0}
    for ex in examples:
        pairs = align_example(ex)
        if not pairs:
            stats["unaligned_examples"] += 1
            continue
        stats["aligned_examples"] += 1
        for vtok, gtok in pairs:
            stats["tokens"] += 1
            pos = gloss_pos(gtok)
            lexical = re.sub(r"<<[^>]*>>", "", gtok).strip(".:-")
            gl = re.sub(r"<<([^>]*)>>", lambda m: m.group(1).upper(), gtok)
            if not pos and lexical and lexical[0].isupper() and vtok[:1].isupper():
                pos = "proper name?"
            lex.add(vtok, "kieviet", gloss=gl, pos=pos, red_gloss="<<red>>" in gtok)
    return stats


# ----------------------------------------------------------------------------- statistics

def entropy(counter: Counter) -> float:
    n = sum(counter.values())
    return -sum(c / n * math.log2(c / n) for c in counter.values()) if n else 0.0


def syllable_stats(words: list[list[str]], cross_word_lines: list[list[str]] | None = None) -> dict:
    """Inventory + H1 + H(2|1). Bigrams are within-word unless cross_word_lines is given."""
    seqs = cross_word_lines if cross_word_lines is not None else words
    uni = Counter(s for w in words for s in w)
    big = Counter()
    first = Counter()
    for seq in seqs:
        for a, b in zip(seq, seq[1:]):
            big[(a, b)] += 1
            first[a] += 1
    h1 = entropy(uni)
    h2c = entropy(big) - entropy(first) if big else 0.0
    return {
        "syllable_tokens": sum(uni.values()),
        "syllable_types": len(uni),
        "bigram_tokens": sum(big.values()),
        "bigram_types": len(big),
        "H1_bits": round(h1, 4),
        "H2_given_1_bits": round(h2c, 4),
        "top20": [[s, c] for s, c in uni.most_common(20)],
    }


def particle_table(chant_words: list[list[str]], kieviet_tokens: list[str]) -> list[dict]:
    chants = Counter(w for line in chant_words for w in line)
    kiev = Counter(kieviet_tokens)
    rows = []
    for p in PARTICLES:
        rows.append({"particle": p, "chants": chants[p], "kieviet": kiev[p],
                     "combined": chants[p] + kiev[p]})
    return rows


def glottal_collapsed(chant_words: list[list[str]], kieviet_tokens: list[str], items: list[str]) -> dict:
    """Chant orthography has no glottal marks, so collapse ʔ before counting (e.g. i + ʔi)."""
    c = Counter(w.replace("ʔ", "") for line in chant_words for w in line)
    c.update(t.replace("ʔ", "") for t in kieviet_tokens)
    return {i: c[i] for i in items}


# ----------------------------------------------------------------------------- main

def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> int:
    needed = ["abvd_forms.csv", "abvd_languages.csv", "abvd_parameters.csv", "walworth_forms.csv",
              "rapanui_chants.txt"]
    missing = [n for n in needed if not (LOCAL_DIR / n).exists()] + (
        [] if list((LOCAL_DIR / "kieviet").glob("*.tex")) else ["kieviet/*.tex"])
    if missing:
        print(f"ERROR: missing {missing}; run fetch.py first", file=sys.stderr)
        return 1

    lex = Lexicon()
    # ABVD
    langs = read_csv(LOCAL_DIR / "abvd_languages.csv")
    lang_ids = abvd_rapanui_language_ids(langs)
    names = {r["ID"]: r["Name"] for r in read_csv(LOCAL_DIR / "abvd_parameters.csv")}
    abvd = filter_abvd_forms(read_csv(LOCAL_DIR / "abvd_forms.csv"), lang_ids)
    abvd_words = 0
    for f in abvd:
        for w in split_form(f["Form"]):
            abvd_words += 1
            lex.add(w, "abvd", gloss=param_gloss(f["Parameter_ID"], names))
    # Walworth
    walw = [r for r in read_csv(LOCAL_DIR / "walworth_forms.csv")
            if r.get("Language_ID") == "Rapanui" and (r.get("Form") or "").strip()]
    for r in walw:
        for w in split_form(r["Form"]):
            lex.add(w, "walworth", gloss=param_gloss(r["Parameter_ID"], names) or r["Parameter_ID"])
    # Kieviet
    examples, kmeta = read_kieviet(LOCAL_DIR / "kieviet")
    kstats = kieviet_headwords(examples, lex)
    entries = lex.finalize()

    # per-source distinct normalized headword counts
    by_src = Counter(s for e in entries for s in e["sources"])
    combo = Counter("+".join(e["sources"]) for e in entries)

    # corpora
    chant_words, chant_cv, chant_meta = analyze.load_rapanui_texts()
    kiev_tokens = []
    for ex in examples:
        kiev_tokens.extend(t for t in (normalize(clean_headword(w)) for w in ex["vernacular"].split()) if t)

    lex_words = [e["cv_syllables"] for e in entries if not e["nonnative_letters"]]
    lex_collapsed = syllable_stats([[x.replace("ʔ", "") for x in w] for w in lex_words])
    chant_syl_words = [analyze.syllabify_rapanui_word(w) for line in chant_words for w in line]
    lex_stats = syllable_stats(lex_words)
    chant_within = syllable_stats(chant_syl_words)
    chant_line = syllable_stats(chant_syl_words, cross_word_lines=chant_cv)
    ls, cs = set(s for w in lex_words for s in w), set(s for w in chant_syl_words for s in w)
    overlap = {
        "lexicon_types": len(ls), "chant_types": len(cs), "shared": len(ls & cs),
        "lexicon_only": sorted(ls - cs), "chant_only": sorted(cs - ls),
        "jaccard": round(len(ls & cs) / len(ls | cs), 4) if ls | cs else 0.0,
    }

    ptable = particle_table(chant_words, kiev_tokens)
    top10 = sorted(ptable, key=lambda r: -r["combined"])[:10]

    pos_counts = Counter(e["pos_hint"] for e in entries if e["pos_hint"])
    red = Counter(e["reduplicated"] or "none" for e in entries)

    summary = {
        "counts": {
            "abvd_rapanui_language_ids": sorted(lang_ids),
            "abvd_rapanui_form_rows": len(abvd),
            "abvd_rapanui_word_tokens_after_splitting": abvd_words,
            "walworth_rapanui_form_rows": len(walw),
            "kieviet_gll_commands": kmeta["gll_commands"],
            "kieviet_examples_parsed": len(examples),
            "kieviet_examples_per_file": kmeta["per_file"],
            "kieviet_alignment": kstats,
            "distinct_headwords_by_source": dict(by_src),
            "distinct_headwords_by_source_combination": dict(combo),
            "deduplicated_headwords_total": len(entries),
            "headwords_with_nonnative_letters": sum(1 for e in entries if e["nonnative_letters"]),
            "entries_with_pos_hint": sum(pos_counts.values()),
            "pos_hint_counts": dict(pos_counts),
            "reduplication": dict(red),
            "kieviet_red_gloss_entries": sum(1 for e in entries if e["red_gloss"]),
            "syllable_count_distribution": dict(sorted(Counter(e["syllable_count"] for e in entries).items())),
        },
        "chant_corpus": {"deduplicated_lines": chant_meta["deduplicated_lines"],
                         "cv_tokens": sum(len(x) for x in chant_cv)},
        "particles": {
            "list": PARTICLES,
            "note": ("Counts of whole normalized word tokens (analyze.py normalization: macrons dropped, "
                     "glottal = ʔ). Chants are written without glottal marks, so ʔ-items (ʔi, ʔo, ʔa, ʔe, "
                     "ʔana) only occur in Kieviet; see collapsed_ignoring_glottal for merged counts. "
                     "Kieviet counts are over example vernacular lines only (not running grammar prose)."),
            "table": ptable,
            "top10_by_combined": [[r["particle"], r["combined"]] for r in top10],
            "collapsed_ignoring_glottal": glottal_collapsed(
                chant_words, kiev_tokens, ["te", "he", "e", "i", "ki", "o", "a", "ko", "mai", "atu", "ka",
                                           "ku", "mo", "me", "ena", "ana", "era", "nei", "ai", "hai", "pe"]),
        },
        "syllables": {
            "lexicon_within_word": lex_stats,
            "lexicon_within_word_glottal_collapsed": lex_collapsed,
            "chants_within_word": chant_within,
            "chants_line_continuous_as_in_analyze": chant_line,
            "inventory_overlap": overlap,
            "note": ("Chant orthography has no glottal marks, so lexicon_within_word_glottal_collapsed (ʔ removed) is the fairer comparison. Lexicon stats exclude headwords with non-native letters (loan spellings). Lexicon bigrams are within headwords. chants_within_word is the comparable figure; "
                     "chants_line_continuous crosses word boundaries as typology/analyze.py does. "
                     "Lexicon is type-level (each headword once); chants are token-level."),
        },
    }
    (LOCAL_DIR / "rapanui_lexicon.json").write_text(
        json.dumps({"entries": entries, "kieviet_examples": examples}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    out = BASE_DIR / "lexicon_summary.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary["counts"], ensure_ascii=False, indent=1)[:3000])
    print(f"wrote {out.name} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
