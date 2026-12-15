#!/usr/bin/env python3
"""Offline regression tests for build_lexicon.py (no network, no local/ files)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_lexicon as bl  # noqa: E402

FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILS.append(msg)


TEX = r"""
\ea\label{ex:1}
\gll He pōrekoreko \textbf{te} \textbf{ŋā} {\ꞌ}i Tāhai.\\
\textsc{ntr} born:\textsc{red} \textsc{art} \textsc{pl} at Tahai\\
\glt
‘Children were born in Tahai.’ \textstyleExampleref{[Ley-4-08.10]}
\z

% \gll commented out \\ a \\ \glt ‘no’
\ea
\gll Ko {\ꞌ}ite {\ꞌ}ā kōrua he aha.\\
\textsc{prf} know \textsc{cont} \textsc{2pl} \textsc{pred} {what thing}\\

\medskip\glt ‘Do you know?’
\z
"""


def test_parser() -> None:
    ex = bl.parse_gll_examples(TEX)
    check(len(ex) == 2, f"expected 2 examples, got {len(ex)}")
    e0 = ex[0]
    check(e0["vernacular"] == "He pōrekoreko te ŋā ꞌi Tāhai.", f"vernacular: {e0['vernacular']!r}")
    check(e0["translation"] == "Children were born in Tahai.", f"translation: {e0['translation']!r}")
    pairs = bl.align_example(e0)
    check(len(pairs) == 6, f"alignment pairs {len(pairs)}")
    check(bl.gloss_pos(pairs[0][1]) == "TAM particle", "ntr -> TAM particle")
    check(bl.gloss_pos(pairs[2][1]) == "determiner", "art -> determiner")
    check(bl.gloss_pos(pairs[1][1]) is None, "born:red is lexical")
    check("<<red>>" in pairs[1][1], "RED tag kept in lexical gloss")
    e1 = ex[1]
    check(e1["translation"] == "Do you know?", f"medskip glt: {e1['translation']!r}")
    p1 = bl.align_example(e1)
    check(len(p1) == 6 and p1[5][1] == "what thing", f"braced gloss group: {p1[-1:]}")


def test_glll() -> None:
    tex = "\\glll Te nu{\\ꞌ}u\\\\ [te nuʔu]\\\\ \\textsc{art} people\\\\ \\glt ‘the people’ \\z"
    ex = bl.parse_gll_examples(tex)
    check(len(ex) == 1 and ex[0]["gloss"] == "<<art>> people", f"glll: {ex}")


def test_normalization() -> None:
    check(bl.normalize("Tāʻhai") == "taʔhai", "macron/ʻ")
    check(bl.normalize("ꞌAtua") == "ʔatua", "saltillo -> ʔ")
    check(bl.normalize("ma'u") == "maʔu" and bl.normalize("maʻu") == "maʔu", "glottal unification")
    check(bl.normalize("tanga") == "taŋa" and bl.normalize("Taŋata") == "taŋata", "ng -> ŋ")
    check(bl.syllabify("ꞌaꞌamu") == ["ʔa", "ʔa", "mu"], f"syllabify {bl.syllabify('ꞌaꞌamu')}")
    check(bl.syllabify("hōkio") == ["ho", "ki", "o"], "V-final syllables")
    check(bl.nonnative_letters("silla") and not bl.nonnative_letters("kiakia"), "nonnative letters")


def test_reduplication() -> None:
    check(bl.reduplication(bl.syllabify("kiakia")) == "full", "kiakia full")
    check(bl.reduplication(bl.syllabify("tutu")) == "full", "tutu full")
    check(bl.reduplication(bl.syllabify("ꞌaꞌamu")) == "partial", "ʔaʔamu partial")
    check(bl.reduplication(bl.syllabify("taŋata")) == "", "taŋata not reduplicated")
    check(bl.reduplication(bl.syllabify("hare")) == "", "hare not reduplicated")


def test_abvd_filter() -> None:
    langs = [
        {"ID": "1", "Name": "Rapanui (Easter Island)", "Glottocode": "rapa1244"},
        {"ID": "2", "Name": "Old Rapa (Rapa)", "Glottocode": "rapa1245"},
        {"ID": "3", "Name": "Easter Island variant", "Glottocode": ""},
        {"ID": "4", "Name": "Maori", "Glottocode": "maor1246"},
    ]
    ids = bl.abvd_rapanui_language_ids(langs)
    check(ids == {"1", "3"}, f"ids {ids}")
    forms = [
        {"Language_ID": "1", "Form": "rima"}, {"Language_ID": "2", "Form": "rima"},
        {"Language_ID": "1", "Form": " "}, {"Language_ID": "3", "Form": "mata'u"},
    ]
    check([f["Form"] for f in bl.filter_abvd_forms(forms, ids)] == ["rima", "mata'u"], "filter forms")
    check(bl.split_form("hau (tree), vai") == ["hau", "vai"], "split_form")


def test_lexicon_dedup() -> None:
    lex = bl.Lexicon()
    lex.add("maʻu", "abvd", gloss="to carry")
    lex.add("ma'u", "walworth", gloss="carry")
    lex.add("Ka", "kieviet", gloss="IMP", pos="TAM particle")
    lex.add("ka", "kieviet")
    out = lex.finalize()
    check(len(out) == 2, f"dedup {len(out)}")
    mau = [e for e in out if e["normalized"] == "maʔu"][0]
    check(mau["sources"] == ["abvd", "walworth"] and mau["syllable_count"] == 2, f"merge {mau}")
    check([e for e in out if e["normalized"] == "ka"][0]["word"] == "ka", "prefers lowercase form")


def test_entropy() -> None:
    st = bl.syllable_stats([["ka", "ta"], ["ka", "ta"], ["ta", "ka"]])
    check(st["syllable_types"] == 2 and abs(st["H1_bits"] - 1.0) < 1e-9, f"H1 {st['H1_bits']}")
    check(st["H2_given_1_bits"] < 1e-9, "deterministic bigrams give H2|1 = 0")


def test_glottal_cleanup() -> None:
    forms = ["’a", "'a", "ʔa", "ʼa", "‘a", "ꞌa"]
    cleaned = {bl.clean_headword(f) for f in forms}
    check(cleaned == {"ʻa"}, f"glottal variants unify before validation: {cleaned}")
    check(bl.clean_headword("“ana”") == "ana", "quotes around a word are stripped")
    check(bl.clean_headword("ana’") == "ana", "trailing quote is punctuation, not a glottal")
    lex = bl.Lexicon()
    for f in forms:
        lex.add(f, "test")
    check(len(lex.entries) == 1, f"glottal variants dedupe to one headword: {list(lex.entries)}")


def main() -> int:
    for t in (test_glottal_cleanup, test_parser, test_glll, test_normalization, test_reduplication,
              test_abvd_filter, test_lexicon_dedup, test_entropy):
        try:
            t()
        except Exception as exc:  # noqa: BLE001
            FAILS.append(f"{t.__name__} raised {type(exc).__name__}: {exc}")
    if FAILS:
        print("lexicon checks FAILED:")
        for f in FAILS:
            print(" -", f)
        return 1
    print("lexicon checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
