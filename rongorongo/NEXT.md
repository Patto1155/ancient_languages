# Rongorongo research leads

| Lead | Evidence and next decision |
|---|---|
| [Character transformations](composition/TRANSFORMATIONS.md) | 56 frequent codes show strong Barthel/Fischer aspect-shift concordance (`r=0.893`); codes 400, 48, 63, 49, 76 widen when joined while 22 narrows (`8/11` objects). Extend to multi-component decomposition and held-out compound prediction. |
| [Composition & pixel experiments](composition/REPORT.md) · [Pixel suite](pixel_experiments/REPORT.md) | Ligature detection hits 98.7%/98.5% editorial agreement; skeleton features lift held-out recognition to 59.2% (B) / 54.8% (F), concentrated on Mamari. Simple sequence-prior blending hurt recognition; test longer constructions instead. |
| [Parallel alignment](parallels/REPORT.md) | Smith–Waterman aligned 107 cross-object line pairs (195 flanked 1-to-1 substitutions). Most top pairs are high-cosine visual allographs (`1↔11` 0.982, `400↔600` 0.944); 3 low-cosine outliers (`44↔739`, `600↔606`, `10↔540`) need surface review. Use `parallel_families` (`{A,B,E,G,H,K,P,Q,R}` cluster) for leak-free splits. |
| [Rapa Nui & typology](typology/REPORT.md) · [Rapa Nui sources](rapanui/README.md) | CEIPP `H2/H1=0.669` and Heaps `β=0.692` sit between Rapa Nui CV syllables (`0.873`, `0.391`) and words (`0.451`, `0.813`); `ABAB=1.47%` vs `0.01%` shuffled control. |
| [Échancrée 3D collation](rapanui/README.md) | Collated 14 lines (197 aligned pairs): 75.6% compatible, 48 discrepancies. `Da1.7` exact (`Da1.8` resolves `000!→94`), `Da3.2` stacking swap, `Db6.14` discrepancy (`041` vs `22f`). |
| [Gv06 and Staff](synthesis/README.md) | Test the 76 grouping and sign-order rules against [direct pixel masks](atlas/pixels/README.md). Keep Gv06/8 unknown. |
| [Tahua](tahua/README.md) | Check the proposed losses against an earlier transcription. Only four of twelve coincide with surviving whitespace. |
| [Mamari](mamari/README.md) | Ca8 explains three of four discrepant 40s. Collate the remaining difference against photographs before assigning night names. |
| [Seven witnesses](../followup/LEADS.md) | Align joins and 400/600 alternatives by edition. Hold the whole passage out together. Keep Nb3 tentative. |
| [Staff and Honolulu](../followup/staff/README.md) | Check the three 28.76 continuations on original surfaces. Retain both boundaries and report results excluding 76. |
| [Raŋitoki](atlas/README.md) | Verify 46.76 against the original. The Staff continuation differs. Keep separate from training. |
| [200](../followup/LEADS.md) | Reordering does not rescue the test. Reopen only with new evidence. |

## Agent quick-start CLI & enriched atlas

Rebuild the atlas (`python3 rongorongo/atlas/build.py`) to populate `glyph_catalog` (632 entries, 24 sourced pictographic meanings), `rendering_catalog` (822), `ligature_catalog` (2,428), `parallel_families` (`cluster_01` = `{A,B,E,G,H,K,P,Q,R}` vs. 17 isolated objects), and read-only views `rrtop_shifted_edges` and `edition_consensus`. Query with `python3 rongorongo/atlas/cli.py {stats|families|concordance|editions|taxonomy|line}`.

## Catalogue expansion

The next session is for collecting evidence. The A–Z baseline and supplementary objects remain separate. Start with [coverage](atlas/coverage.csv), the [candidate register](atlas/candidates.json), [source manifest](atlas/sources.json) and [independent recount](atlas/audit_counts.json).

1. Check the Kell Hand, Topaze stick fragment and Boucher pendant first. They have published leads but no verified character sequences in this repository. Also search for additional objects and new photographs or editions of existing objects. Record unsuccessful searches.
2. Check museum accession numbers, aliases and provenance before assigning an object ID. Distinguish a new object from a second photograph, tracing, cast, renamed fragment or proposed join. Record source URL, date, rights, image or page locator and a digest for each available file. Keep restricted material local.
3. Record every visible occurrence, including repeated signs and unclear marks. Preserve orientation, surface, local position, uncertainty, original labels, compounds and competing interpretations. An estimated gap is one interval, not a series of invented signs. Separate observed features from proposed readings.
4. Keep provisional material out of training. Recount each source independently and review uncertain matches before promotion. Preserve existing addresses. Even the Staff's line numbers differ by edition, as the [crosswalk](atlas/staff-lines.csv) shows.

## Baseline before acquisition

The five layers contain 73,261 stored slots including two empty fields, and 31,270 vector paths. These are overlapping editorial records. There are 1,532 unflagged CEIPP entries without a proposed vector match. The [Staff report](../followup/staff/README.md) documents why a separate 76 should not automatically merge into the preceding glyph.

Run the [offline checks](../README.md) and the [atlas audit](atlas/README.md). Report counts by object and edition before and after, including exclusions, unresolved positions and duplicate witnesses. Leave the original snapshots intact.
