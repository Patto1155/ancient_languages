# 551 across the corpus

**The 14 Barthel 551 drawings share a notched head and a radial lower figure. Only six show four or more radial points.** The other eight have three. The relative order of the two forms changes between copies of a repeated passage. This limits the [earlier interval result](../spellings/README.md). A perfect rule for the catalogue label h8 does not imply a fully drawn 008 at every position.

## Is there an independent occurrence?

An independent SQL census and the [reproducible audit](census.json) agree. In each of CEIPP, Barthel, Fischer, rongopy and RRTop there are two A, five H, two P and five Q numbered cases, no flagged 551. These are the same sites. A provides a separate setting from H/P/Q but belongs to the same conservative [family](../variants/object_test.py). Aa01 has [known transcription problems](../../tahua/README.md). The tests below use other families as controls and search for possible expanded spellings. There is no independent family of direct 551 attestations.

- Outside the shared cluster the only exact two-singleton candidate is X. CEIPP Xa06/3–4 and both vector editions Xa06/4–5 give **380 008** in separate units, opposite the Tier 1 order. X has 205 022f to the left. Only the nearest number 22 matches either Aa01 left flank. CEIPP breaks into unknowns on the right and the vector versions continue with 024 rather than 061 or 022. RRTop Xg01 ends at 380 and rongopy lacks X. This is insufficient for equivalence.
- The broader external candidate on I is 082b 386 in separate units (CEIPP Ia14, Barthel and Fischer Ia12). These carry additional h45 and h6. Counting them as an exact expansion would erase those components.
- Within the shared cluster, Ab03 has 741 008cx and Hr06 has 381 008. CEIPP and rongopy also have 008 380 on E. Every exact adjacent pair in this scan crosses a unit boundary. The previously observed Pr05 386 008 belongs to the broader category. Adjacency alone supplies no reading order for a compound.

## Masked comparison

The [protocol](DESIGN.md) and panel generator were committed before the two readers received separate shuffled sheets of 35 drawings. A preparer had inspected the masks. The two AI readers saw the same underlying images without codes and both excluded stems and arms from radial counts. They are correlated observers. [Raw calls](calls.json) were entered manually. [Decoded records](sites.json) preserve panel numbers and disagreements. These are normalized tracing masks, not photographs.

External objects C, D, I and S each contributed one 381 and one 008. Both readers identified the notched head on all four 381 and none of the four 008. The reverse held for the four-or-more-point radial feature. All three available 380 controls also have the head. Thus it cannot identify 381 specifically. None of ten 550 or 552–555 comparison drawings had the head. The three-point criterion had no independent positive calibration and does not establish identity with 008.

| Barthel positions, in line order | At least four points (R) or three (T) |
|---|---|
| Aa01/22,27 | R R |
| Hr03/67,76 | R T |
| Pr03/59,68 | T R |
| Qr03/47,56 | T R |
| Hr05/79,84 and Hr06/1 | R T T |
| Qr05/60,64,68 | T T T |

In line 03 the two positions both end in 551 003 60x 003. H and Q repeat 450 052 before them. P uses 450 010 in the first and 450 052 in the second. H and Q therefore disagree in point count even where the immediate frame matches. The Fischer renderings are visually consistent with the reversal on inspection after decoding, though the upper points of Qr03/56 blend into the arm. The second edition is a sensitivity check only. Neither a fixed point count per position nor a universal full radial form works in the Barthel drawings. A contrast between words cannot be inferred from this reversal.

All five 551d are T. The single 551c is R. These labels encode visual variation and cannot independently confirm the calls. Four of the five 551 in the strict 16 intervals are T, placing an upper bound of 12/16 on a requirement for four visible points at the predicted sites. The 554 controls also include both R and T. Reduction in a compound, drawing convention and a distinct three-point element remain alternatives. Both readers saw fingers on 11/14 examples, with two joint negatives and one unresolved.

## Attempts to falsify and transfer

The [lower interior measurement](shape.json) uses the largest enclosed dark region with bounding-box center below mid-height. At alpha 128 T exceeds R in height/width in only 21/48 Barthel comparisons and 27/48 Fischer. Varying the threshold gives 20–21 and 26–27 wins. All 14 within-edition mask hashes differ. The region can be a lobe rather than the hub, so these weak rankings do not validate a shape mechanism.

The [geometric retrieval screen](retrieval.json) used the identification engine without training. Only 9/14 Barthel and 6/14 Fischer sites had another object's 551 closer than the strongest external lookalike. Both A sites missed this benchmark in both editions. The highest external hits were Barthel Ia04/38 (326) among 4,868 and Fischer Ia01/24 (396) among 5,060. Visual review of the ten highest in each found figures with similar arms or heads and different bases. Staff 518 appears on both lists with a radial base but paired loops above it. The weak recovery on A means absence of a high-ranked external counterpart cannot exclude unrecognized variants. These selected comparisons are descriptive, with no independent sample for significance testing.

## Next test and replay

Blindly compare the two 03 positions on registered H, P and Q surface views with calibration examples for three versus four points. Trace only the lower projections before exposing the arm, suffix or parallel position. If the reversal disappears, downgrade it to an editorial difference. If it survives, test whether available space or arm placement predicts the missing point on other compounds before assigning linguistic value.

From rongorongo/language with the atlas SQLite database and pixel store, use an environment with the [identification dependencies](../../identification/README.md). The optional output directories below are local. Run with existing directories for the shape and retrieval sheets.

```sh
python3 -m class551.panel /tmp/551
python3 -m class551.census
python3 -m class551.read
python3 -m class551.shape /tmp/551
PYTHONPATH=.. OPENBLAS_NUM_THREADS=1 python3 -m class551.retrieve /tmp/551
python3 -m class551.summary
python3 -m unittest test_class551
```

[Summary](summary.json) · [Hypothesis register SP7 and SP8](../hypotheses.json)
