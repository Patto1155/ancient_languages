# Stress test of rare mark classification

The frozen [markbench classifier](../markbench/README.md) scored the same eight generated roles on six fresh canvases each for held Kieviet chapters and chants. Each count and genre has 72 trials per role and 576 trials overall for each condition. The sequence and full classifiers use the original centroids and standardization from the five reference chapters. The full classifier adds geometry to sequence features. Test canvases never enter training.

## Interventions

| Condition | Change on held canvases |
|---|---|
| Unchanged | Original eight placement rules and rendered geometry |
| Four hosts | Replace the detached-detail eligibility pool with the union of sites after the four most frequent left glyphs among damage-eligible gaps. Sample from that union by site, which permits unequal glyph frequencies. |
| Neutral offset | Give detached details the same clipped Gaussian draws as ordinary marks, with nominal mean .49, standard deviation .18 and clipping to [0, 1]. Keep the sampled locations fixed. |
| Permuted geometry | Independently permute gap widths and upper clearances across all visible gaps on each canvas. Preserve both marginal distributions, the sign sequences, and all eligible mark locations. Select the space sites according to original clearance before permuting. |
| Combined | Apply all three interventions. |

Each condition shares the same text, writer seed, damage, lines and gap locations as its unchanged counterpart. Trial RNG seeds are shared between the original placement rule and the four-host rule, and only the latter alters detached-detail sites. Offset and geometry changes preserve the number and locations of marked sites. The [results](results.json) give the full per-role confusion matrices and the number of predictions that changed from the paired unchanged trial, including alternate calls for the targeted roles.

## Results

| Corpus | Marks | Macro recall, sequence baseline → combined | Macro recall, full baseline → combined | Detached detail recall, full baseline → combined | Space recall, full baseline → combined |
|---|---:|---:|---:|---:|---:|
| Held chapters | 4 | 45.3% → 38.4% | 55.0% → 34.5% | 87.5% → 20.8% | 76.4% → 4.2% |
| Held chapters | 10 | 50.3% → 44.4% | 65.6% → 40.6% | 95.8% → 15.3% | 93.1% → 0.0% |
| Chants | 4 | 37.8% → 30.6% | 48.1% → 30.2% | 77.8% → 12.5% | 83.3% → 2.8% |
| Chants | 10 | 50.2% → 42.7% | 63.7% → 39.4% | 88.9% → 4.2% | 100.0% → 1.4% |

The four-host intervention alone reduced sequence-only detached detail recall from 83.3% to 27.8% at four marks in the held chapters and from 76.4% to 18.1% in the chants. At ten marks it fell from 90.3% to 43.1% and from 73.6% to 13.9%, respectively. Neutral offsets alone also reduced full-model detail recall in every cell. Permuting the geometry alone produced the same loss in space recall as the combined condition and left sequence-only predictions identical.

Under the combined condition, the full model most often called a space trial an artefact, with 27 of 72 and 46 of 72 such calls in the held chapters at four and ten marks and 31 of 72 and 49 of 72 in chants. For detached detail, wrong calls were spread mainly across repetition, artefact and phonetic complement. Under the combined shift, the full model's macro recall fell below sequence-only macro recall in all four cells.

## Limits and replay

The geometry intervention is a measurement channel stress test. Independent permutations can yield implausible clearance and width combinations and remove boundary-related cues alongside the space proxy's defining clearance signal. The four-host test changes host identity and eligible-site composition alongside host diversity. The offset test resamples drawing noise for the detached-detail marks. These paired comparisons concern transfer of the frozen classifier to these synthetic conditions, conditional on the same source texts. The six repeated encodings within a genre do not represent six independent texts. The experiment contains no historical marks, image observations or historical role assignments.

Run from `rongorongo/language` after fetching and building the same [Rapa Nui inputs](../../rapanui/README.md) used by markbench.

```sh
python3 -m unittest markstress.test_markstress
python3 -m markstress.run --output /tmp/markstress.json
cmp markstress/results.json /tmp/markstress.json
```
