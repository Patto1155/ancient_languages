# Cross-object parallel-passage alignment and empirical substitutions

`align.py` runs an all-vs-all cross-object Smith–Waterman local alignment over CEIPP unflagged numbered sequences (`match=+3`, `mismatch=-2`, `gap=-3`, keeping alignments with `score>=15`, `length>=6`, `identity>=0.65`) and extracts strictly flanked 1-to-1 substitutions (`M [X/Y] M`) and single-sign indels (`M [X/-] M`).

To separate **graphic allographs** from **visually distinct substitutions**, each substitution pair is scored by the cosine similarity between its mean L2-normalized Barthel pixel prototypes (`rongorongo/atlas/local/pixels/features.npy`). Visual features are never used during alignment.

## Summary

- **107** cross-object line alignments meet the threshold.
- **195** flanked 1-to-1 substitutions occur across **128** distinct code pairs.
- Most high-frequency substitutions are **high-cosine visual allographs** (`0.79–0.98`), independently recovering known equivalences such as `400 ↔ 600` (`0.944`, across `B-K, G-K, K-R, P-Q`) and `1 ↔ 11` (`0.982`).
- Three recurring substitutions have **lower visual similarity (`0.617–0.638`)** (`44 ↔ 739`, `600 ↔ 606`, `10 ↔ 540`), flagging candidate non-allographic variants, compound-resegmentation differences, or scribal substitutions for manual/photographic review.

## Top 15 empirical substitutions

| Code A | Code B | Count | Barthel visual cosine | Object pairs | Interpretation |
|---:|---:|---:|---:|---|---|
| 2 | 21 | 10 | 0.850 | `H-P, H-Q, P-Q` | Visual/allographic (`H/P/Q` family) |
| 45 | 46 | 7 | 0.839 | `H-P, H-Q` | Visual/allographic (`H/P/Q` family) |
| 50 | 132 | 7 | 0.793 | `H-Q, P-Q` | Visual/allographic (`H/P/Q` family) |
| 400 | 600 | 6 | 0.944 | `B-K, G-K, K-R, P-Q` | Cross-family allograph (Horley equivalence) |
| 93 | 95 | 4 | 0.872 | `H-P, H-Q, P-Q` | Visual/allographic |
| 280 | 290 | 4 | 0.924 | `H-P, P-Q` | Visual/allographic |
| 44 | 739 | 3 | 0.617 | `B-G, B-S` | Low visual similarity — inspect surface/segmentation |
| 48 | 49 | 3 | 0.915 | `B-E, H-P, P-Q` | Cross-family visual allograph |
| 254 | 256 | 3 | 0.946 | `H-P` | Visual/allographic |
| 72 | 117 | 3 | 0.849 | `H-P, P-Q` | Visual/allographic |
| 600 | 606 | 3 | 0.621 | `H-P, P-Q` | Low visual similarity (600 variant/compound) |
| 1 | 11 | 3 | 0.982 | `H-P, H-Q, P-Q` | Near-identical visual allograph |
| 220 | 320 | 2 | 0.862 | `A-Q, B-H` | Cross-family visual allograph |
| 10 | 540 | 2 | 0.638 | `B-S` | Low visual similarity — inspect surface |
| 380 | 520 | 2 | 0.786 | `B-E` | Visual/allographic |

## Top 10 flanked optional signs (`M [X/-] M`)

| Code | Count | Object pairs |
|---:|---:|---|
| 3 | 8 | `E-G, G-K, H-Q, P-Q` |
| 600 | 6 | `H-P, H-Q, P-Q` |
| 1 | 5 | `G-K, H-P, H-Q` |
| 15 | 4 | `A-H, A-P` |
| 22 | 4 | `H-P, H-Q, P-Q` |
| 4 | 3 | `A-C, P-Q` |
| 755 | 3 | `B-H, B-Q, P-Q` |
| 6 | 3 | `B-H, H-P` |
| 320 | 3 | `B-G, B-K, B-R` |
| 37 | 3 | `C-P, E-P, H-P` |

## Limitations

- `H`, `P`, and `Q` are closely related parallel witnesses; pairs seen only within `{H, P, Q}` count as one historical witness family, not independent replications.
- Visual cosine uses 24×24 Barthel tracing averages and does not distinguish independent physical carvings from shared editorial drawings.
- No phonetic or lexical values are implied.

## Reproduction

```bash
python3 rongorongo/parallels/align.py
```
