# Rongorongo research leads

| Lead | Evidence and next decision |
|---|---|
| [Core-49 vs Rapa Nui CV control](discovery/LOGOSYLLABIC_CONTROL.md) | **Clean negative result:** Simulated-annealing bigram QAP recovers **95.9% (47/49)** of syllables on a known-answer Rapa Nui CV cipher (`+1.641` nats/bigram), but on Rongorongo Core-49 holdout (`+0.435`) is indistinguishable from shuffled Rongorongo (`+0.432`), loses to frequency-rank (`−0.311`), and has lower restart consensus (`9.9%` vs `11.9%`). Rules out a clean 1-to-1 Core-49 → Rapa Nui CV syllabary under Tier-1 Horley segmentation. |
| [Discovery round: Core vs Tail, Segmentation & Disputes](discovery/REPORT.md) | All 4 tests reject an over-split pure 52-sign syllabary: the 129 Tail signs are 2× more object-localized (`p=0.0034`), 2× more standalone (`p=1.8e-50`), visually further from Core (`p=1.0e-8`), +18% larger (`p=0.008`), and lower in Core bigram similarity (`p=0.0046`), favoring a mixed logosyllabic/morphosyllabic system. Blind `-H_left(b)` predicts holdout ligatures (`AUC=0.629` vs `0.489` shuffled); top-30 directional asymmetries replicate across independent splits (`r=0.712`, `p=1.0e-5` excl. Staff `I`). Blind LOO pixels (`92.2%` control) expose `2/114` as a 3-slot CEIPP-only coding anomaly on `Aa01`. |
| [Character transformations](composition/TRANSFORMATIONS.md) | 56 frequent codes show strong Barthel/Fischer aspect-shift concordance (`r=0.893`); codes 400, 48, 63, 49, 76 widen when joined while 22 narrows (`8/11` objects). Extend to multi-component decomposition and held-out compound prediction. |
| [Composition & pixel experiments](composition/REPORT.md) · [Pixel suite](pixel_experiments/REPORT.md) | Ligature detection hits 98.7%/98.5% editorial agreement; skeleton features lift held-out recognition to 59.2% (B) / 54.8% (F), concentrated on Mamari. Simple sequence-prior blending hurt recognition; test longer constructions instead. |
| [Parallel alignment](parallels/REPORT.md) | Smith–Waterman aligned 107 cross-object line pairs (195 flanked 1-to-1 substitutions). Most top pairs are high-cosine visual allographs (`1↔11` 0.982, `400↔600` 0.944); 3 low-cosine outliers (`44↔739`, `600↔606`, `10↔540`) need surface review. Use `parallel_families` (`{A,B,E,G,H,K,P,Q,R}` cluster) for leak-free splits. |
| [Rapa Nui & typology](typology/REPORT.md) · [Rapa Nui sources](rapanui/README.md) | CEIPP `H2/H1=0.669` and Heaps `β=0.692` sit between Rapa Nui CV syllables (`0.873`, `0.391`) and words (`0.451`, `0.813`); `ABAB=1.47%` vs `0.01%` shuffled control. |
| [Allograph reduction](taxonomy/REPORT.md) | Audited `grapheme_map.json` v1.0.0: Horley Tier 1 takes CEIPP from 629 to 181 types (top-52 65.4%→86.0%), or 629 to 499 merge-only. Tier 2 adds 1 cross-family merge (`44↔739`, low visual cosine, so review it) and 10 HPQ-only merges. Next: verify the 57 `unresolved` and 321 `split` rules on plates before training on Tier 1. |
| [Tiered edition alignment](atlas/ALIGNMENT_REPORT.md) | Per-line NW recovers `dp_high_conf` Barthel/Fischer witnesses for 1,245 of the 1,532 unwitnessed CEIPP marks; 287 remain, 58 of them disputed. It reproduces 99.88% of strict anchors. Only 12 of 187 disputes collapse under Tier 1. Next: photo-collate `2/114` (12 rows) and the Staff queue (`cli.py discrepancies --item I`). |
| [Rapa Nui lexicon](rapanui/README.md) | 1,322 deduplicated headwords (ABVD 336, Walworth 229, Kieviet 1,158) and 1,889 glossed Kieviet examples. Particle table: te 2,467, e 1,441, he 1,414. Lexicon H1 5.434 / H2\|1 4.248 vs chants 5.012 / 4.376. Next: a lexicon-constrained alignment target. |
| [Échancrée 3D collation](rapanui/README.md) | Collated 14 lines (197 aligned pairs): 75.6% compatible, 48 discrepancies. `Da1.7` exact (`Da1.8` resolves `000!→94`), `Da3.2` stacking swap, `Db6.14` discrepancy (`041` vs `22f`). |
| [Gv06 and Staff](synthesis/README.md) | Test the 76 grouping and sign-order rules against [direct pixel masks](atlas/pixels/README.md). Keep Gv06/8 unknown. |
| [Tahua](tahua/README.md) | Check the proposed losses against an earlier transcription. Only four of twelve coincide with surviving whitespace. |
| [Mamari](mamari/README.md) | Ca8 explains three of four discrepant 40s. Collate the remaining difference against photographs before assigning night names. |
| [Seven witnesses](../followup/LEADS.md) | Align joins and 400/600 alternatives by edition. Hold the whole passage out together. Keep Nb3 tentative. |
| [Staff and Honolulu](../followup/staff/README.md) | Check the three 28.76 continuations on original surfaces. Retain both boundaries and report results excluding 76. |
| [Raŋitoki](atlas/README.md) | Verify 46.76 against the original. The Staff continuation differs. Keep separate from training. |
| [200](../followup/LEADS.md) | Reordering does not rescue the test. Reopen only with new evidence. |

## Agent quick-start CLI & enriched atlas

Rebuild the atlas (`python3 rongorongo/atlas/build.py`) to populate `glyph_catalog` (632 entries, 24 sourced pictographic meanings), `rendering_catalog` (822), `ligature_catalog` (2,428), `parallel_families` (`cluster_01` = `{A,B,E,G,H,K,P,Q,R}` vs. 17 isolated objects), and read-only views `rrtop_shifted_edges` and `edition_consensus`. Query with `python3 rongorongo/atlas/cli.py {stats|families|concordance|editions|taxonomy|discrepancies|line}`. `align_editions.py` adds `tiered_anchors` and `discrepancy_queue`. `taxonomy <code>` now also shows `grapheme_map` rules. If rongorongo.top is down, run `atlas/rebuild_rrtop.py` before `fetch.py`.

## Catalogue expansion

The next session is for collecting evidence. The A–Z baseline and supplementary objects remain separate. Start with [coverage](atlas/coverage.csv), the [candidate register](atlas/candidates.json), [source manifest](atlas/sources.json) and [independent recount](atlas/audit_counts.json).

1. Check the Kell Hand, Topaze stick fragment and Boucher pendant first. They have published leads but no verified character sequences in this repository. Also search for additional objects and new photographs or editions of existing objects. Record unsuccessful searches.
2. Check museum accession numbers, aliases and provenance before assigning an object ID. Distinguish a new object from a second photograph, tracing, cast, renamed fragment or proposed join. Record source URL, date, rights, image or page locator and a digest for each available file. Keep restricted material local.
3. Record every visible occurrence, including repeated signs and unclear marks. Preserve orientation, surface, local position, uncertainty, original labels, compounds and competing interpretations. An estimated gap is one interval, not a series of invented signs. Separate observed features from proposed readings.
4. Keep provisional material out of training. Recount each source independently and review uncertain matches before promotion. Preserve existing addresses. Even the Staff's line numbers differ by edition, as the [crosswalk](atlas/staff-lines.csv) shows.

## Baseline before acquisition

The five layers contain 73,261 stored slots including two empty fields, and 31,270 vector paths. These are overlapping editorial records. There are 1,532 unflagged CEIPP entries without a strict (5-gram) vector match. The tiered aligner proposes `dp_high_conf` witnesses for 1,245 of them, leaving 287 (58 disputed) in `discrepancy_queue`. The [Staff report](../followup/staff/README.md) documents why a separate 76 should not automatically merge into the preceding glyph.

Run the [offline checks](../README.md) and the [atlas audit](atlas/README.md). Report counts by object and edition before and after, including exclusions, unresolved positions and duplicate witnesses. Leave the original snapshots intact.
