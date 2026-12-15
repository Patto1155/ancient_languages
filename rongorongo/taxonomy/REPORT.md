# Verified allograph-reduction table (`grapheme_map.json`)

`build_graphemes.py` writes [`grapheme_map.json`](grapheme_map.json) (v1.0.0, 145 KB): an additive grapheme layer keyed by the integer Barthel base code (`marks.code`). It never changes raw codes. `atlas/enrich.py` loads it into the SQLite table `grapheme_map`, and `python3 rongorongo/atlas/cli.py taxonomy <code>` prints the rules for a code. Labels: `h<N>` is a Horley grapheme and `b<N>` is a Barthel code left unreduced.

## Tiers and provenance

Every rule carries a `provenance` string, and every Tier-2 rule also records its count and object pairs.

**Tier 1 `published_horley`.** This tier comes from rongopy's `horley_encoding.py` (638 keys, GPL-3.0, sha256 `5177418f…` recorded in the JSON). The file is identical to the tracked `snapshot/horley_encoding.py`. It is parsed with `ast.literal_eval` and never executed.

| Op | Rule | Keys | CEIPP codes | CEIPP tokens |
|---|---|---:|---:|---:|
| identity | key maps to itself | 115 | 115 | 9,636 |
| merge | single different value (allograph merge) | 136 | 135 | 2,232 |
| split | several resolved values (compound decomposed into components) | 322 | 321 | 1,669 |
| unresolved | value contains `?` or is empty; code kept | 58 | 57 | 124 |
| unlisted | CEIPP code absent from the encoding (`677`); code kept | – | 1 | 1 |

Seven keys carry suffixes (`1v 2a 10f 22f 30a 95f 400v`). They cannot be addressed from `marks.code`, so they are listed but not applied. CEIPP's own suffixes (`a b c f x y V`…) follow a different convention and are not mapped to Horley's.

The largest merge classes are:

| Horley grapheme | Barthel codes merged |
|---|---|
| `h256` | 240 244 246 254 340 344 346 354 356 544 694 |
| `h381` | 380 432 433 480 481 725 740 741 |
| `h226` | 191 220 224 320 324 326 |
| `h430` | 420 421 630 631 639 |
| `h670` | 453 470 498 665 667 |
| `h600` | 400 546 600 |

**Tier 2 `empirical_parallel`.** These rules are flanked 1-to-1 substitutions (`M [X/Y] M`) from `parallels/align.py`, which now also writes `all_substitutions` (128 pairs, 195 events). A rule needs `count ≥ 2` and `≥ 2` distinct object pairs, which 26 pairs meet. It is applied after Tier 1 by union-find, and the representative of each merged group is the more frequent grapheme.

| Status | Rules |
|---|---:|
| already merged by Tier 1 (independent agreement, e.g. `400↔600`, `48↔49`, `220↔320`, `6↔64`) | 11 (4 cross-family + 7 HPQ-only) |
| applied, cross-family | **1** (`44↔739`, objects B–G and B–S) |
| applied, but confined to `{H,P,Q}` (`hpq_only`; excluded from the default Tier 1+2) | 10 |
| skipped: one side is a Tier-1 split | 4 (all HPQ-only) |

Caveats:

- The only cross-family Tier-2 merge, `44↔739`, is the pair the [parallels report](../parallels/REPORT.md) flagged as low visual similarity (cosine 0.617). Treat it as a hypothesis to check on the surfaces, not as an allograph.
- Visual cosines are `null` in this build because `atlas/local/pixels/features.npy` was not regenerated.
- In 11 of 26 cases the empirical parallels independently agree with a published Horley merge. That is a consistency check, not independent proof: both draw on the same parallel passages.

## Inventory reduction (CEIPP unflagged numbered, code ≠ 0)

| Stream | Tokens | Types | Top-52 coverage |
|---|---:|---:|---:|
| Raw Barthel | 13,662 | **629** | 65.4% |
| Tier 1 merge-only (splits not applied) | 13,662 | 499 | 75.0% |
| Tier 1 (merges + splits) | 15,512 | **181** | 86.0% |
| Tier 1+2 (HPQ-only excluded) | 15,512 | 180 | 86.4% |
| Tier 1+2 including HPQ-only | 15,512 | 170 | 90.2% |

The headline `629 → 181` comes mostly from **compound decomposition**: 321 codes are split, which adds 1,850 tokens. Allograph merging alone gives `629 → 499`. Downstream models should say which variant they use.

## Typology shift ([typology report](../typology/REPORT.md))

| Stream | H1 | H2\|1 | H2/H1 | Zipf α | Heaps β | Redup | ABAB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Raw CEIPP | 7.230 | 4.840 | 0.669 | 1.517 | 0.692 | 3.51% | 1.47% |
| Tier 1 merge-only | 6.748 | 4.956 | 0.734 | 1.637 | 0.656 | 3.78% | 1.59% |
| Tier 1 | 5.984 | 4.982 | 0.832 | 1.928 | 0.502 | 4.18% | 1.59% |
| Tier 1+2 | 5.975 | 4.982 | 0.834 | 1.936 | 0.501 | 4.19% | 1.59% |
| Shuffled Tier 1 (20×) | 5.984 | 5.455 | 0.912 | 1.928 | 0.455 | 2.42% | 0.06% |
| Rapa Nui CV syllables | 5.012 | 4.376 | 0.873 | 1.156 | 0.391 | 3.72% | 3.23% |
| Rapa Nui words | 7.791 | 3.512 | 0.451 | 1.042 | 0.813 | 1.51% | 0.71% |

Under Tier 1:

- **The profile moves toward the Rapa Nui syllable stream.** H2/H1 goes from 0.669 to 0.832 (syllables 0.873), Heaps β from 0.692 to 0.502 (syllables 0.391) and the type count from 629 to 181 (syllables 49). This is consistent with the over-split-catalogue hypothesis.
- **Sequential structure survives the reduction.** Against its own shuffled control, Tier 1 still shows lower H2|1 (4.982 vs 5.455 bits) and about 27× more `ABAB` (1.59% vs 0.06%).

What this does not show:

- The shift is largely mechanical. Splitting compounds raises H2/H1 by itself, because components of one compound are predictable pairs, and removing types flattens Heaps β.
- 181 graphemes is still far above a pure CV syllabary (49–55 types). The result therefore does not by itself favour a syllabic reading.
- No phonetic values are implied.

## Reproduction

```bash
python3 rongorongo/rapanui/fetch.py           # pins horley_encoding.py into rapanui/local/
python3 rongorongo/parallels/align.py         # writes parallels/local/alignments.json (all_substitutions)
python3 rongorongo/taxonomy/build_graphemes.py
python3 rongorongo/atlas/build.py             # installs grapheme_map table
python3 rongorongo/typology/analyze.py
```

Offline regressions: `rongorongo/atlas/check_registry.py`, which `verify_research.py` runs, covers parsing, tiering, union-find, the merge-only variant and table loading.
