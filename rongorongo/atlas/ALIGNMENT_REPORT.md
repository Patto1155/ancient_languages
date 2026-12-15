# Tiered per-line edition alignment (`align_editions.py`)

The strict `anchors` table from `build.py` is unchanged: 46,878 rows, and `audit_counts.py` still matches. `align_editions.py` adds two new things to `local/atlas.sqlite`:

- the table `tiered_anchors(ceipp, target, edition, tier, score)`;
- the view `discrepancy_queue`.

Query the queue with `python3 rongorongo/atlas/cli.py discrepancies [--item X] [--kind disputed|unmatched] [--edition E] [--limit N]`. Machine-readable metrics are in [`alignment_metrics.json`](alignment_metrics.json).

## Method

**Line pairing**, within each object and edition. Up to three candidates are compared and the one with the highest identity wins:

- the same label (rongopy `Aa1` is read as `Aa01`);
- for the Staff (I), the [`staff-lines.csv`](staff-lines.csv) crosswalk;
- the target line holding most of the CEIPP line's existing strict anchors.

Pairings must be reciprocal: if two CEIPP lines claim one target line, only the higher-identity pairing survives.

**Alignment.** Each pair is aligned with semi-global Needleman–Wunsch: leading and trailing gaps are free. Scores are:

| Case | Score |
|---|---:|
| equal base codes | +3 |
| different numeric codes | −1 |
| either mark not `numbered` (flagged, unknown, gap, divider) | 0 |
| gap | −2 |

Identity is the number of equal codes divided by the number of aligned positions where both marks are comparable.

**Tiers**

| Tier | Meaning |
|---|---|
| `exact_5gram` | a copy of `anchors` |
| `dp_high_conf` | same base code inside a reciprocal line alignment with identity ≥ 0.75; skipped if the CEIPP mark or the target mark already holds a strict anchor in that edition, so 1-to-1 is kept |
| `disputed` | different numeric codes at an aligned position inside such an alignment |

## Validation

Inside the accepted line alignments, the DP pairs a CEIPP mark with the same target as its strict anchor in:

| Edition | Agrees | Disagrees |
|---|---:|---:|
| Barthel | 12,106 (99.88%) | 15 |
| Fischer | 12,039 (99.88%) | 15 |
| rrtop | 11,990 (99.53%) | 56 |
| rongopy | 10,604 | 1 |

| Edition | Lines paired | Reciprocal, identity ≥ 0.75 |
|---|---:|---:|
| Barthel | 289 | 275 |
| Fischer | 299 | 274 |
| rrtop | 272 | 261 |
| rongopy | 230 | 228 |

## Recovery of the 1,532 unflagged CEIPP marks without a vector witness

The baseline is CEIPP marks with status `numbered` and code not 0 or 999 (13,662), minus those with a strict Barthel or Fischer anchor. That leaves 1,532, matching NEXT.md.

| Outcome | Marks |
|---|---:|
| gain a `dp_high_conf` Barthel witness | **1,240** |
| gain a `dp_high_conf` Fischer witness | **1,230** |
| gain either | **1,245 (81.3%)** |
| still without a vector witness | **287** |
| … of which `disputed` (editions read a different code) | 58 |

The 287 remaining marks by object are I 49, A 39, B 33, O 30, P 26, H 23, S 23, K 11, Q 11, G 10, D 7, C 6, R 5, E 4, L/N/U/V 2 each, and M/X 1 each. The rest sit in low-identity, non-reciprocal or gapped regions.

| Tier | Barthel | Fischer | rrtop | rongopy |
|---|---:|---:|---:|---:|
| exact_5gram | 12,121 | 12,059 | 12,093 | 10,605 |
| dp_high_conf | 1,248 | 1,288 | 970 | 452 |
| disputed | 58 | 60 | 65 | 4 |

## Top recurring cross-edition disagreements

These are counted over all 187 disputed rows; each pair is CEIPP code vs target code, in either order.

| Codes | Count | | Codes | Count |
|---|---:|---|---|---:|
| 2 / 114 | 12 | | 300 / 330 | 6 |
| 1 / 11 | 12 | | 61 / 63 | 5 |
| 61 / 64 | 6 | | 600 / 614 | 4 |
| 255 / 760 | 6 | | 6 / 10 | 4 |
| 200 / 600 | 6 | | 45 / 46, 4 / 84, 84 / 730, 280 / 290, 3 / 32 … | 3 each |
| 344 / 346 | 6 | | | |

Several of these pairs also appear among the parallel-passage substitutions (`1/11`, `45/46`, `280/290`, `300/330`, `42/48`), so the editors are disagreeing on the same fine distinctions the scribes vary.

Even so, **only 12 of the 187 disputed rows collapse under the Tier-1 Horley map** (see the [taxonomy report](../taxonomy/REPORT.md)). Most editorial disagreements are not settled by published allograph merges and need photographic collation. `2 / 114` (12 rows, objects A and others) looks systematic and is the first pair to check.

## Caveats

- Identity ≥ 0.75 is a line-level threshold. A `dp_high_conf` match in a locally messy stretch rests on the line-level agreement and is not independently confirmed.
- The editions share editorial ancestry, so a match is a witness that the editions agree, not independent physical evidence.
- No row of `marks`, `lines` or `anchors` is changed; the script checks that `anchors` is unchanged before and after it writes.

## Reproduction

```bash
python3 rongorongo/atlas/build.py
python3 rongorongo/atlas/align_editions.py
python3 rongorongo/atlas/cli.py discrepancies --item I --limit 20
```

Offline regressions cover the aligner, the tiers and the queue view on an in-memory fixture, in `check_registry.py`.
