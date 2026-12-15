# Mamari Ca6–8 — which five crescents?

**The Ca8 prefix restores a divider as well as three crescents.** This matters because two different runs of five occur after 152. Only the earlier one fills an entire interval between repeated dividers. The later one follows 600 inside its interval. This reproduces a published structural comparison and explains why a search of the original snapshot can appear to succeed for the wrong reason.

## Collation

The [upstream file](https://github.com/jgregoriods/rongopy/blob/f7f6e80de273d756f68215b351c05df986e1fa70/ga_lstm/tablets/tablets.json) matches the pinned SHA-256. Its Ca8 begins at 378y. The [CEIPP transcription](https://kohaumotu.org/rongorongo_org/translit/mamari.html) starts with an additional `040-040-040-390.041`. The difference predates our import. Its cause is unknown. No source was overwritten.

| Numeric components in Ca6–8 | 40 | 41 | Ca8 length |
|---|---:|---:|---:|
| rongopy | 23 | 15 | 35 |
| CEIPP, Barthel vectors, Fischer vectors, Rongorongo.top, each | 26 | 16 | 40 |

Ca6 and Ca7 match exactly between rongopy and CEIPP at base-number level. Adding the five components in memory reproduces all three CEIPP lines. All four longer Ca8 streams agree at this level. These editions overlap. Joins, placeholders, modifiers and the order of 600 and 390 near 152 vary elsewhere. Only CEIPP and rongopy are used to segment the text. The numeric comparison includes flagged labels and makes no claim about their legibility.

## Repeated sections

Following the passage structure discussed by [Guy (1990)](https://www.persee.fr/doc/jso_0300-953x_1990_num_91_2_2882) and [Valério (2024), pp. 194–195 and Fig. 10.4](https://academic.oup.com/book/58672/chapter/485388496), locate 390–41, then 315/375/378 and 41. Include 670–8–78–711 when present. One head ends at the Ca6 edge without this tail. The rule uses catalogue numbers in this edition. It does not reconstruct the faint edge. Count components between successive dividers, allowing continuity over the two specified line breaks only.

| CEIPP interval | I | II | III | IV | V | VI | VII |
|---|---:|---:|---:|---:|---:|---:|---:|
| Number of 40s | 2 | 6 | 3 | 2 | 5 | 3 | 5 |
| Only 40s | no | yes | no | no | yes | no | no |

V spans Ca07 components 42–43 and Ca08 components 1–3 (one-based). VII contains 600 then Ca08 components 25–29. In the snapshot the missing 390.041 head leaves seven dividers and merges V and VI. Only II is pure. A within-line scan finds six and five in **both** editions because it picks VII. Across all 301 CEIPP lines only Ca07 and Ca08 contain unflagged runs of at least five 40s within a line. No other line boundaries were joined for this control.

**The 27th remains unresolved.** Guy distinguishes 25 ordinary crescents and a variant 40B, plus separate glyphs 143 and 152. His variant between ordinary occurrences ten and eleven is consistent with an already counted 40 after 59f. Valério reports 27 including a variant. Counting 143 as another 40 or extending to Ca9 would change the question. The next check is a position-by-position collation of the published drawing against photographs, especially around 59f and 143. There is no proposed new reading here.

## Oral comparison and limits

[kore.json](kore.json) derives from Valério, Tamburini and Corazza, [POLYLUNAR](https://zenodo.org/records/20702913), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [study](https://doi.org/10.1371/journal.pone.0353287). Each column becomes a binary mask of literal `kore` occurrences in the normalized night names. Remove trailing padding, preserve order, do not rotate or wrap. No other names are mapped. Exactly RPN1, RPN2 and RPN3 have maximal runs [6, 5]. RPN4 gives [7]. None of 44 other lists gives [6, 5].

This is retrospective. The published comparison informed the rule, related lists share history, and literal spelling can miss cognates. Selecting pure sections excludes mixed groups by construction. The agreement cannot assign names to individual signs, establish a month length or serve as an independent significance test.

## Reproduce

Run `python3 rongorongo/mamari/compare.py` from the repository root for the offline projection and list checks. After [rebuilding the atlas](../atlas/README.md), add `--atlas` for the five-edition verification and control scan. Add `--archive /path/to/POLYLUNAR.zip` to check the masks against the pinned original download. Only the derived masks and a short prefix are required by CI.
