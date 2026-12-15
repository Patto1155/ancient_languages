# Rapa Nui Corpora & Échancrée 3D Collation

Zero-heavy-dependency (Python 3 stdlib) fetcher and collation tools for Rapa Nui linguistic reference corpora and the INSCRIBE 3D re-reading of tablet **D** (*Échancrée*).

## Provenance & Licensing

All third-party datasets are downloaded into `local/` (git-ignored) and SHA-256-verified in `local/sources.json`:

1. **Walworth Polynesian CLDF (`walworth_forms.csv`)**
   - Source: `lexibank/walworthpolynesian` (`cldf/forms.csv`)
   - License: CC BY 4.0 (Lexibank / CLDF)
2. **Horley allograph map (`horley_map.json`)**
   - Source: `john-agentic-ai-tools/rongorongo-lab` (`data/horley_map.json`)
   - Purpose: Barthel-to-Horley sign/allograph reduction mapping
3. **Échancrée 3D transcription (`tablets_echancree.json`)**
   - Source: `john-agentic-ai-tools/rongorongo-lab` (`data/tablets_echancree.json`)
   - Citation: Lastilla, L., Ravanelli, R., Valerio, M. & Ferrara, S. (2022), *Digital Scholarship in the Humanities* 37(2): 497–518 (`doi:10.1093/llc/fqab070`), CC BY-NC. Textual catalogue of readings only; no figures or 3D meshes are reproduced.
4. **Rapa Nui chants (`rapanui_chants.txt`)**
   - Source: `john-agentic-ai-tools/rongorongo-lab` (`data/rapanui_chants.txt`)
5. **Rongopy Rapa Nui texts (`rongopy_rapanui/`)**
   - Source: `jgregoriods/rongopy` (`rapa_nui_texts/`: `barthel.txt`, `blixen.txt`, `fischer.txt`)

## Reproduction

```bash
python3 rongorongo/rapanui/fetch.py
python3 rongorongo/rapanui/collate_echancree.py
```

Outputs are written to `rongorongo/rapanui/local/`:
- `local/sources.json` (URL, relative path, SHA-256, byte count for all 7 fetched files)
- `local/echancree_collation.json` and `local/echancree_collation.txt`

## Échancrée (Tablet D) Collation Summary

Comparing INSCRIBE 3D (`local/tablets_echancree.json`) against CEIPP (`item='D', edition='ceipp'`) in `rongorongo/atlas/local/atlas.sqlite` (read-only) across all 14 lines (`Da1–Da8`, `Db1–Db6`):

| Metric | Value |
|---|---:|
| Lines compared | 14 (`Da1–Da8`, `Db1–Db6`) |
| CEIPP units | 202 |
| INSCRIBE units | 209 |
| Aligned unit pairs | 197 |
| Exact Barthel code match | 116 (58.9%) |
| Alternative / stacking-order match | 24 |
| Both uncertain (`000!` vs `*` / `[...]`) | 9 |
| Compatible total | 149 (75.6%) |
| Substantive discrepancies | 48 |
| CEIPP-only units | 5 |
| INSCRIBE-only units | 12 |

### `NEXT.md` Spot-Check Positions

| Position | CEIPP (`atlas.sqlite`) | INSCRIBE 3D | Status & Note |
|---|---|---|---|
| `Da1.7` | `007` | `7` (pos 10) | `exact_match` (offset by 3 extra leading lost/damaged `*` tokens in INSCRIBE `Da1`; immediately followed by `Da1.8`: CEIPP `000!` vs INSCRIBE `94`) |
| `Da3.2` | `200:042.041` | `42:200.41/11` (pos 2) | `alt_or_order_match` (reversed stacking order `42:200` vs `200:042`, plus `41/11` alternative) |
| `Db6.14` | `041` | `22f` (pos 14) | `discrepancy` (substantive re-reading on 3D surface; preceded by `Db6.13` stacking swap `009:042` vs `42:9`) |

## Expanded Lexical & Grammatical Target Corpus (Track C)

Additional sources fetched by `fetch.py` (pinned commits, SHA-256 verified; a mismatch aborts the fetch):

6. **ABVD (Austronesian Basic Vocabulary Database) via `lexibank/abvd`** at commit `007d0c41ef4232cca80151a0a303d6255d952ad9`
   (`cldf/forms.csv`, `languages.csv`, `parameters.csv` -> `local/abvd_*.csv`). License: CC BY 4.0 (Greenhill, Blust & Gray 2008; Lexibank).
7. **Kieviet, Paulus (2017). *A Grammar of Rapa Nui*. Berlin: Language Science Press** (`langsci/124`, commit
   `7d05faa68001438a90d1dcbba525eeea3cc89476`; chapters 2-11 and Appendix A as LaTeX in `local/kieviet/`). License: CC BY 4.0.
   Only counts and derived statistics are tracked in git, never the text itself.
8. Walworth (`walworth_forms.csv`, above) supplies the Walworth headwords: Walworth, M. Polynesian Lexicon (Lexibank CLDF), CC BY 4.0.

### Build & check

```bash
python3 rongorongo/rapanui/fetch.py            # network; also fetches the sources above
python3 rongorongo/rapanui/build_lexicon.py    # -> local/rapanui_lexicon.json (untracked) + lexicon_summary.json (tracked)
python3 rongorongo/rapanui/check_lexicon.py    # offline tests; prints "lexicon checks passed"
```

Normalization and CV syllabification are imported from `rongorongo/typology/analyze.py` (lowercase, macrons dropped so long
vowels collapse to short, all glottal marks -> `ʔ`, `ng`/`g` -> `ŋ`, non-Rapa-Nui letters dropped, open (C)V syllables);
Kieviet's saltillo (U+A78C) is mapped to the glottal first. Reduplication heuristic: *full* = even syllable count with identical
halves; *partial* = 3+ syllables with identical first two syllables (formal only; chance matches occur).

### Counts (from `lexicon_summary.json`)

| Source | Raw rows / examples | Distinct normalized headwords |
|---|---:|---:|
| ABVD Rapa Nui (language ID 264, `rapa1244`) | 445 form rows (450 words after splitting) | 336 |
| Walworth `Rapanui` | 252 form rows | 229 |
| Kieviet glossed examples | 1889 parsed of 1891 `\gll`/`\glll` commands (1713 word-aligned, 176 not) | 1156 |
| **Deduplicated total** | | **1320** |

Headwords by source combination: {"kieviet": 982, "abvd": 84, "abvd+walworth": 79, "abvd+kieviet+walworth": 148, "walworth": 1, "kieviet+walworth": 1, "abvd+kieviet": 25}.
72 headwords contain non-native letters (loan spellings; excluded from syllable statistics).
Reduplication: 127 full, 90 partial, 1103 none
(67 headwords carry Kieviet's RED gloss). `pos_hint` is set for 314 entries
(grammatical-gloss tokens only; 242 of these are the weak "proper name?" guess from capitalization).

Particle/marker frequencies (list in `lexicon_summary.json`, `particles.list`) over chants + Kieviet example lines; top 10 by combined count:
te 2468, e 1441, he 1416, i 1166, a 866, ki 771, era 739, ko 730, o 695, mai 579.

Syllable statistics (bits; lexicon is type-level, chants token-level; bigrams within words):

| Corpus | CV types | Tokens | H1 | H(2\|1) |
|---|---:|---:|---:|---:|
| Lexicon (ʔ kept) | 55 | 3570 | 5.4328 | 4.2489 |
| Lexicon (ʔ collapsed) | 50 | 3570 | 5.1817 | 4.1704 |
| Chants (within word) | 49 | 13336 | 5.0119 | 3.633 |
| Chants (line-continuous, as `analyze.py`) | 49 | 13336 | 5.0119 | 4.3762 |

### Caveats

- ABVD orthography is inconsistent (`'`, `ʻ`, `b`/`v`, varied vowel length marking); forms are normalized, not corrected. ABVD holds
  one lexical-item list (Swadesh-like), so most ABVD items are also in Walworth.
- Kieviet examples include Spanish and Tahitian loans, Biblical names, IPA phonology examples (skipped when not Latin script), and
  some English-only glosses; glosses per headword are collected from alignment and can be noisy where example lines misalign
  (unaligned examples are parsed but contribute no headwords). Particle counts cover example lines only, not running grammar prose.
- Chant text carries no glottal stops or macrons, so `ʔ`-initial particles appear only in Kieviet; compare using the collapsed rows.
