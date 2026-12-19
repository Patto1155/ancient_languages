# One recurring position in the H/P/Q series

**Between two consecutive 15 22 pairs, exactly one position carries a number from {8, 81, 82, 551, 553}.** This is the unique smallest set with that property even when the search has no access to the decomposition table. All five numbers contain h8 in the Tier 1 map. The result supports a local graphic class. A repeated list with a conventional emblem would also fit. Nothing here determines a sound, word, grammatical category, reading direction or translation.

## How we arrived here

[Design and amendments](DESIGN.md) record successive decisions. This is exploratory. The series, editorial labels and previous alignments were already exposed. See the [published H/P/Q alignment](https://kohaumotu.org/Rongorongo/Paralleltexts/PHQ05.html) and the [earlier 551 alternatives](../../generalization/REPORT.md). The new test asks what survives across the *entire* series, including places with no 551.

[Masked comparison](windows.json) uses numbered positions, ignoring suffixes. For two matching exterior numbers per side and unique locations per object and gap width, CEIPP has eight directed comparisons of one two-part code against two single-part codes. Six miss, including the only cross-family comparison. Both hits persist in Barthel and Fischer (two hits in seven). One-to-one CEIPP comparisons retain the first part four times and the last four times in 14 opportunities. No general deletion direction follows.

- Hv04/8 **560** corresponds to Pv06/5–6 **600 069h** within a single P unit. The surroundings are 209 600 200 on the left and 200 560 1 on the right, making this the only ordered match with three numbers per side. The repeated 200 560 invites alignment error. The [drawing check](geometry.json) puts the P chevrons high beside the figure, centered at 36.5% and 35.9% of the preceding height with only 0.41 and 3.04 drawing units of horizontal overlap. In 560 they appear centrally in the head region. The proposed decomposition is locally plausible, with different spatial arrangement. No exact Q opportunity or independent surface confirmation. This window ends before the [later Hv04 discrepancies](../../discovery/REPORT.md).
- Hr05/67 **100** corresponds to Pr05/41–42 **22 22** in separate P units. Q has an extra 66 and fails the exact window. Repetition cannot test order.
- With just one exterior sign each side, H and P 343 both match the same C 254 63. Longer flanks and the other two editions lose this apparent transfer. Pr03/67 551 matches Ab03/31 741 8 in reverse component order, with 8 alone in a similar A passage. In three other intact CEIPP contexts outside the 450 52 and 15 22 settings there is no alternative at the specified flanks.
- [Census](loci.json) shows why equating 551 with a fixed pair is risky. After 15 22 and before 110, P has 386 8 or 8 386 depending on edition. Before 13 it has 81 61 and before 200 it has 8 61. The last endpoint alone also admits 67 15 34. Q has 551 in the corresponding closed intervals. The common h8 is expected throughout the series, so agreement on that part alone provides little evidence for a specific expansion.

## Which constraints survive?

[Strict count](frame.json) uses uninterrupted numbered runs on one line excluding 0 and 999. Hr05 and Hr06 contribute two gaps each, Pr05 nine and Qr05 three. Seven contain literal 8, nine contain a single-code equivalent (8 or 81), and all 16 contain exactly one mapped h8. Barthel, Fischer and rongopy also have 16/16, RRTop 18/18. These are editorial variants of related copies. The map may incorporate the same parallels.

An independent enumeration returned 18. The [direct SQLite audit](boundary.json) reproduces that count when flagged marks are admitted at Hr06/11–15 and /15–20 (anchor starts). Joining consecutive numbered lines adds Hr05/84 through Hr06/3, with 551 200. All four policies yield the same 14 distinct sequences and unique minimum. This also shows that a physical line end can interrupt the pattern.

[Exact covers](cover.json) search all subsets of observed gap numbers, counting positions with multiplicity. The seven solutions in each edition have sizes 5, 8, 8, 10, 10, 10, 10. Removing 8, 81, 82, 551 or 553 from the five leaves respectively 9, 14, 15, 11 or 15 strict CEIPP hits. Eleven of 16 single-gap deletions preserve the same unique minimum. Dropping Hr06/7 or Pr05/85 loses the only 82 or 553. Dropping Pr05/58, /63 or /72 allows 27 instead of 81, 61 instead of 81 or 5 instead of 82 respectively.

Learning the shortest set on two objects recovers 3/3 on Q, 3/4 on H and only 1–6/9 on P across four tied models. Unseen codes count as absent. This is a sensitivity test on related witnesses. The [pixel test](../eight/REPORT.md) detected 0/9 proposed carriers but also just 1/7 known series examples, leaving physical identity open. The separate [position study](../compound/README.md) mostly measures 76 and 42. It gives no reliable independent reason to call 22 an attached particle.

## Rivals and search costs

- Among openings with two following numbered positions, 17/18 have h8 in that span versus 13/237 for other 22s with known predecessor. **Pr05/88 continues 15 22 67 15 34**, defeating an unconditional prediction. Reverse 22 15 supplies no closed test. With gaps of 1–12, 15 alone gives 17/18 and 22 alone 26/95. The data barely separate 15 from 15 22 as a boundary.
- [Anchor scan](search.json) considers 24 different-number pairs with at least four gaps of length 1–12 across at least two objects. Four have a perfect non-anchor component, with next largest support six. No maximum reached 16 in 999 per-run rotations (plus-one Monte Carlo fraction 0.001). For the selected h8 alone the exact independent offset tail is 0.0000647 and common offset tail 2/14310. Rotations break alignment with the fixed anchors.
- Pooling and redistributing just the gap contents within runs preserves lengths and enrichment. The fixed rule survived 0/999 CEIPP shuffles. In a [separate line shuffle](refit.json) allowing a fresh solution each time, **7/999** admitted any set of five or fewer and 0/999 admitted the observed five. Both destroy copied local order. None accounts for all prior searches or distinguishes a linguistic rule from a copied formula.

## Next decisions

1. Independently register relief or raking-light views of Pr05/58–76 and Hr06/7–11. Hide codes and mix in controls including 5, 27, 61, known 8 and unrelated shapes. Score central ring, radial points and contact separately. Require reliable positive-control recovery before interpreting misses. These positions decide between tied classes.
2. Compare Hv04/8 and Pv06/5–6 with adjacent 560s in authenticated surface views. Test placement and presence separately. A missing chevron on an intact surface would weaken the spelling proposal.
3. Freeze the five numbers for a genuinely new parallel before inspecting its contents. A secure closed interval with zero or multiple members defeats the extension. Existing open tails must stay outside this test.

From rongorongo/language with [local atlas pixels](../../atlas/pixels/README.md), SQLite atlas, NumPy, SciPy and Pillow, run

```sh
for m in compare loci frame search geometry cover refit boundary; do python3 -m spellings.$m; done
python3 -m spellings.geometry /tmp/c560
python3 -m unittest test_spellings compound.test_study
OPENBLAS_NUM_THREADS=1 python3 -m compound.study
(cd eight && python3 motif.py && python3 -m unittest)
```
