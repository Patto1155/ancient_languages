# Which neighboring signs can a compound predict?

**The strongest constraint concerns 243. Every clearly numbered predecessor is 22.** Two texts also share a longer passage in which a single sign and a two-sign group occupy the same position. The evidence supports a local written construction. No sign has a demonstrated grammatical role, sound or gloss.

## The 243 prediction

Among 146 CEIPP types with resolved Tier 1 expansions, at least ten intact predecessor observations and at least three atlas families, only 243 always has the same predecessor. The ten contexts are five A, one C, three H/P/Q and one S. Barthel, Fischer and rongopy also have ten. RRTop admits an eleventh at Qr07 corresponding to a flagged 22 in CEIPP. Each edition has just this one fixed type under the filter. [All sites, competing types and windows](frame243.json)

This was selected after looking at the edge scores. Only 243 among scored compound types supported in at least three test families beat the side marginal on average. The S case itself lost to the marginal. The repeated H/P/Q continuation and possible A/S textual dependence reduce the effective sample. [Two shuffles](null243.json) reassign predecessors within lines, first freely and then preserving whether each edge crosses a unit boundary. In each, 0/9,999 had **any** eligible type with a fixed predecessor (plus-one fraction 0.0001). These disrupt repeated phrases and normal graphic pairings. The scan adjustment excludes earlier searches and threshold selection. This is evidence of arrangement, not of language.

- 9/10 clear CEIPP 22–243 pairs share one catalogue unit. Ca03/10 is the exception. Bounding boxes overlap in 10/10 Barthel and 8/10 Fischer, against 80/278 and 77/280 for all numbered continuations of 22 including the targets. Fischer separates Ca03/10 by 35.3 drawing units. Horizontal overlap cannot establish a joined incision. [Drawing measurements](layout.json)
- 253 and 343 have the same proposed h256 h63 expansion. Only 1/3 and 2/3 respectively follow 22. Pooling them destroys the invariant. Preserve the raw contrast.
- **Frozen prediction for Da06**. Conditional on the identification of 243 and one recoverable preceding position, predict 22. CEIPP flags 243 and leaves the predecessor unknown. The repository's [3D transcription source](../../rapanui/README.md) gives Da6 with 700, unknown, 243, unknown, 7 in the local INSCRIBE transcription. We already saw the missing position. It supplies neither a hit nor a miss. Do not fill the transcript. Have an independent reader trace the preceding area without seeing the prediction. A clear alternative defeats the extension.

## A longer correspondence

| CEIPP | Left | Variable position | Right |
|---|---|---|---|
| Aa02/88–94 | 22 243 | 5 | 77 34 522 11 |
| Sa02/24–31 | 22 243 | 27 6 | 77 34 522 11 |

These are the only two occurrences of this four-number ending in intact runs. In a corpus-wide search for one versus two positions with two identical left and four identical right neighbors, excluding retention of the singleton in the pair, this was the only cross-family match in each of five editions. RRTop calls the S line Sb03. This is one comparison, chosen after seeing these windows. [Tahua formatting losses](../../tahua/README.md) elsewhere make agreement with the longer layers important.

CEIPP and rongopy group both strings as five units, with 27 and 6 together. RRTop instead groups 243 with 5 on A and 243 with 27 on S. Thus the sign flanks survive but the boundaries do not. A cautious schematic reconstruction is **22 243 [variable material] 77 34 522 11**. Copy variation, distinct list entries and an alternative spelling all fit. Do not equate 5 with 27 6. Keep both passages in one validation block going forward. Historical shape labels and shared editions cannot establish semantic equivalence.

## Compound order and 551

[Protocol](DESIGN.md) · [Scores](edges.json) · [Robustness](diagnose.json) · [Known Rapa Nui control](KNOWN.md)

Train on singleton centers outside the test family, without Staff or the suspected Cb02/Qr08 parallel. For a two-component center, predict the raw preceding number from the first component and the following number from the second. Compare reverse order, either label alone and the training side marginals. Require five training triples per component. Scores in bits give the sum for the two edges, averaged over distinct contexts within type then over types. The four macro columns are forward, reverse, first alone and second alone relative to the marginal. In the primary file each detail row gives family, center, expansion, exterior, first representative line and sequence, then scores or null.

| Test | Scored / eligible | Forward vs marginal | Forward minus reverse |
|---|---:|---:|---:|
| CEIPP | 749/885 | −1.910 | +0.365 |
| Both exterior edges cross units | 178/583 | −1.799 | +0.122 |
| Without shared family anywhere | 111/142 | −1.878 | −0.038 |
| Barthel | 752/858 | −1.958 | +0.200 |
| Fischer | 756/863 | −1.957 | +0.249 |

74 of 150 types favor forward, 27 tie. Two-sided whole-code sign flips give 0.0391 under exchangeability, doubtful for related codes and shared frames. Adjacent singletons give +0.548 directionally and +0.770 on matching component pairs. Weighting conditionals only 10% on each edge gives +0.011 over marginal on CEIPP, below first alone (+0.016) and negative outside shared material. Evidence for transferable predictive value is weak.

Known word pairs in held Rapa Nui examples favor correct order by 4.470 bits and chants by 2.481. Even chants lose to marginal frequencies in absolute terms. Pairs lacking any of nine frequent function forms also have large directional effects. These are normalized known words with boundaries, not an estimate of historical grammar or a frequency-matched particle classifier. No particle identification follows.

For 551 the eight distinct scorable CEIPP contexts favor h381 before h8 by 1.726 bits, but both orders lose to the marginal. Hr06/1 lacks a left flank and repeated frames collapse. On the five contexts with both edges crossing units, the orders tie on average. In the 52 … 3 frame reverse wins by 5.978 bits and agrees with the exposed Ab03 741 8 order. Remove Mamari and this becomes **exactly a tie** in all three tested editions. The leverage comes from Ca03/14 (52 380 1) and Cb05/9 (94 81 3), two different locations on one object. Do not assign a reading order from these scores.

## B and N

[Exact slots](slots.json) · [Controls and masked calls](check.json). An independent enumeration and this scan found ten different-center pairs across nine four-flank CEIPP keys. The only overlap in resolved components is Bv09/55 vs Na01/19, extending to **4 64 22 [215 or 205] 381 9**. The five layers agree. The catalogued difference is an initial h10. One masked reader saw both arms raised on B and only the viewer-right arm on N. In the selected Barthel panel, 12/13 examples of 205 have one raised arm and one is unclear. Among 215, eight have both, one only the left and four are unclear. Several tips are incomplete. This supports a local graphic difference, independent of any assumed word value.

Na01/28 repeats 22 205 with 301 9 after it and an intervening 670 before 22. Excluding both discovery lines, none of 51 internal 205 or ten 215 has either immediate neighbor 22 on the left or 381 on the right. All three separate 10 205 sequences cross CEIPP units, but RRTop groups them together. Among 9,999 within-object permutations of the middle codes with the observed flanks fixed, 2,508 had at least one shared-component key and 1,546 at least one strict containment. The B/N evidence is insufficient to establish a productive affix.

## Replay and next steps

Run from rongorongo/language with local atlas, pixels, Rapa Nui lexicon and chants, NumPy, SciPy and Pillow. Reader judgments are replayed, not regenerated.

```sh
export OPENBLAS_NUM_THREADS=1
for m in edges diagnose slots check frame243 null243 layout known; do python3 -m syntax.$m; done
python3 -m syntax.draw barthel /tmp/arms.png
python3 -m unittest test_syntax syntax.test_known
```

1. Obtain a masked independent assessment of the damaged Da6 slot if source relief is accessible. Abstain if it is lost.
2. Register the A/S variable material and the adjacent 22 and 243 independently of the machine segmentation. Test whether 27 and 6 are distinguishable and attached.
3. Check Ca03/10 against the competing drawing placements. Require new nonparallel contexts before fitting function-word identities.
