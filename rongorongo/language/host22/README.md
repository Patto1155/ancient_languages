# Variable additions beside 407 and 607

## Result and evidential strength

**Preserve the small upper-right additions as a separate annotation.** On Great Washington the same surrounding figures enclose two visibly different details. The evidence favors an available graphic position. Whether this expresses a sound, a modifier, a depicted object, or a difference in execution remains unresolved.

In Barthel's numbering Sa05/11–17 reads

```
068  607  005h  068  607  022h  068
```

Both occurrences of 607 have a small shape over the end of the right limb. The first looks internally divided, the second more like a simple oval. Fischer agrees, RRTop retains 5 and 22 with different grouping, CEIPP and rongopy give **068 607 068 607 068**. Sa06 has another disputed 022h after 607 before 045. These are disagreements about the same object. They cannot show that a scribe sometimes omitted an element in a second copy. The 005h label occurs only once in each vector inventory. A distinct label does not yet establish two distinct signs.

### Masked examination

The investigator used the [Thomson volume](https://archive.org/details/annualreportofbo1889smith/page/n635/mode/1up) plates XL and XLI, JP2 members 0635 and 0637. A separate model saw six anonymous crops with a question about the upper right limb. It identified the predicted addition in all three target cases and none in the three controls, including the predicted simple/complex contrast. See [crop coordinates and fingerprints](prints.py), [frozen predictions](DESIGN.md) and [scores](reader.json).

| Panel | Barthel host | Reader | Separation |
|---|---|---|---|
| 1 | Sa05/12 | Complex | Pale gap |
| 5 | Sa05/15 | Oval | Pale gap |
| 2 | Sa06/3 | Oval-like | Touch or unresolved gap |
| 0, 3, 4 | Sb03/10, 8, 16 | Absent | Not applicable |

The reader was masked to codes. The investigator selected and saw the crops. Controls come from the other face and plate, so page and condition are confounded. Images were resized to squares. Blur, possible enhancement and differences in contrast limit interpretation. A sensitivity check in the native print boxes counted enclosed light regions of at least three pixels under 18 blur/threshold settings. The first two marks each produced one hole in 7/18 settings. Neither produced two. The third yielded two in 2/18 and otherwise none. The apparent internal contrast is worth examining on the surface, but counting holes cannot currently recover it. Do not infer an incision or a stable 5/22 distinction from this print.

## How we found the example

Among intact Barthel triples each of four objects repeats a preceding Tier 1 base at its small 022h marks. I has 76, Q has 600 after folding 400, R has 200 as the first expansion of 207, and S has 607. **None recurs as the same preceding base across atlas families.** On I all four right neighbors also start with the same Tier 1 base. The primary interest is within-object consistency. Cases with fewer than two marks cannot supply a directional comparison.

[Exact enumeration](results.json) averages within-object pairwise left agreement minus right agreement. Reassigning the h subtype among eligible 22s within object yields a Barthel first-grapheme difference of +0.667 (tail .000234). Preserving line counts leaves just one informative object, S, and a tail of .0833. CEIPP loses S and no object varies under that line-conditioned test. With unmerged neighbors Barthel gives +.708 and 1/96 under line conditioning. These exploratory tails depend on encoding, repeated frames and eligibility. They do not establish a suffix. The previously inspected cases helped motivate the tests.

## Transfer, counterexamples and selection

Outside S, none of 41 intact Barthel 607 followers was 022h or 005h. One was 005j. Hr08/24 and Pv04/14 instead precede **062h and 006h**. Both occupy the predicted upper-right region. The next prediction used the related 407, which Tier 1 groups with 607. Searching for numbered 90 16 70 and 50 10 9 enclosing 522 at most 24 components apart found only Hr08 and Pr07 in each edition. The outer anchors were selected after viewing these lines. The components immediately after the first anchor run as follows.

```
Hr08   607s 062h      607       522y
Pr07   407  021h 095g 407 109h  522b
```

The aligned span preserves two related figures before 522. It does not align the small elements one-to-one. Both predicted P additions and a third 407 follower, Bv09/43 with 063h, meet the same geometric criteria in both vector editions. This brings the total to eight cases across seven raw addition types. The h suffix can itself encode graphic information. Drawing provenance and shared H/P text make these weak tests of transfer. [All anchors and geometries](paired.json) include misses.

We counted small followers regardless of suffix, with height below 60% of the preceding host and center above its midpoint at 70–130% of its width from the left. Only hosts at least 60 drawing units tall were compared on objects containing both classes. Conditional tails use a fixed number of hits per object across both classes, ignoring within-passage dependence.

| Comparison | 407/607 | 400/600 | One-sided tail |
|---|---:|---:|---:|
| Barthel | 8/57 | 7/358 | .00026 |
| Barthel excluding S | 5/48 | 6/342 | .00115 |
| Barthel excluding S, Hr08, Pr07 | 2/44 | 6/334 | .150 |
| Fischer | 8/56 | 5/366 | .000028 |
| Fischer excluding S, Hr08, Pr07 | 2/43 | 5/340 | .114 |

Other small positions show little difference (Barthel 1/57 versus 5/358). Requiring the center strictly inside the host width leaves no reduced Barthel hits for either class. These are [sensitivity tests](control.json) after discovery, not corrected search probabilities. The two reduced hits are B and P, still relatives of H/P. A specialized position remains plausible in selected passages. We cannot generalize it to an obligatory element.

## What the known-answer experiments permit

In the [eight-role benchmark](../markbench/README.md), four marked sites gave 55.7% mean recall on held grammar examples and 51.9% on chants, versus 12.5% by frequency. Precision matters too. Only 59% of four-mark chant trials called space-dependent actually were, despite 87% recall under balanced classes. [Precision audit](precision.json) recomputes each class from the confusion matrices. Particle recall differed sharply by genre even at 60 occurrences. Complement recall stayed below half on both.

The [adversarial replay](../markstress/README.md) broke two attractive results. With four chant marks, allowing four host types instead of one reduced detached-detail recall from 77.8% to 33.3%. Also neutralizing offsets and permuting spatial measurements reduced it to 12.5%. The combined changes reduced overall accuracy from 48.1% to 30.2%. Sequence-only classification then slightly outperformed the full model. Scrambling geometry is an extreme measurement failure, not an estimate of real damage. These models do not justify a historical class assignment. No synthetic classifier was fitted to the real marks.

## Next decisions

1. Obtain independently lit relief of **Sa05/11–17** with both 607 occurrences together. Mask the second detail while registering on the surrounding 068s. Have readers mark contours without sign labels, including same-face negative controls. A reproducible internal stroke in the first alone would favor a real contrast over print noise.
2. Verify whether Pr07/56–60 and Hr08/24–26 preserve separate contours. Keep H/P/Q together. Test alternate grouping of 095g before interpreting the two positions.
3. Construct rival generators with identical observed host and clearance distributions, then test whether measured physical attachment or repeat-copy evidence adds discriminating power. Prioritize new observations over additional simulated seeds.

## Reproduction

Use the existing local atlas including the pixel index. From rongorongo/language with Python, NumPy, SciPy, Pillow with JPEG2000 and curl, run

```sh
python3 -m host22.prints /tmp/wa-source /tmp/wa-panels
python3 -m host22.washington /tmp/wa-source/0635.jp2
for m in study extension slot paired control precision; do python3 -m host22.$m; done
python3 -m unittest test_host22 markbench.test_markbench markstress.test_markstress
```

The two linked benchmark reports give full regeneration commands. The panel script reconstructs stimuli only. Reader judgments are recorded data. Stage order and prior exposure appear in [DESIGN.md](DESIGN.md).
