# Functional mark recovery on synthetic Rapa Nui inscriptions

This benchmark asks how much can be inferred about a rare, already recognized mark from its observable distribution. The answer is conditional on the source texts, the writing model and eight operational placement rules. The [protocol](DESIGN.md) defines the rules and controls. [Machine-readable results](results.json) include every confusion matrix, seed interval, per-role recall and candidate-pool size. No Rongorongo sign labels, real marked positions, discovery passages or measurements of their geometry are used in training or evaluation.

## Held-out results

The model trained on five Kieviet chapters. The other chapters yielded 15,734–17,344 visible slots per encoded corpus, including damage placeholders. The chants yielded 6,804–7,732 slots. Both genres contributed 240 trials per role and occurrence count across 20 encoding seeds. The same source texts recur across seeds, so the intervals describe encoding and placement variability conditional on these texts.

| Visible marks | Held chapters, sequence only | Held chapters, with geometry (95% interval) | Chants, sequence only | Chants, with geometry (95% interval) |
|---:|---:|---:|---:|---:|
| 4 | 44.5% | 55.7% (53.4–58.2%) | 41.9% | 51.9% (49.4–54.4%) |
| 10 | 52.4% | 68.0% (66.1–69.9%) | 50.1% | 64.2% (61.6–66.6%) |
| 30 | 65.3% | 81.0% (79.0–83.2%) | 59.6% | 76.8% (73.6–80.2%) |
| 60 | 70.6% | 88.4% (86.2–90.8%) | 62.2% | 80.4% (76.9–84.1%) |

These are macro recall percentages. Frequency alone gave 12.5% throughout under matched counts. The uniform guess and within-row shuffled-site controls ranged from 12.1% to 13.1%. Shuffling preserved mark offsets and the number of marks per row. Its reduction to chance shows that those variables alone did little in this scoring setup.

| Proxy | Recall at 4, chapters / chants | Recall at 10, chapters / chants | Recall at 60, chapters / chants | First count with at least 80% in both |
|---|---:|---:|---:|---:|
| Optional particle | 47.9 / 32.5 | 62.9 / 46.3 | 91.3 / 48.8 | — |
| Phonetic complement | 27.1 / 28.3 | 36.3 / 39.6 | 49.6 / 46.7 | — |
| Semantic classifier | 60.0 / 54.6 | 69.6 / 57.5 | 80.0 / 68.8 | — |
| Boundary | 42.9 / 35.0 | 62.9 / 48.3 | 97.9 / 87.9 | 60 |
| Repetition or enumeration | 57.5 / 59.2 | 67.9 / 76.3 | 96.7 / 98.8 | 30 |
| Detached graphic detail | 88.3 / 81.3 | 95.4 / 92.1 | 99.6 / 96.7 | 4 |
| Space-dependent convention | 84.2 / 87.1 | 91.7 / 95.8 | 99.6 / 100 | 4 |
| Random artefact | 37.5 / 37.1 | 57.5 / 57.5 | 92.5 / 95.4 | 60 |

The 80% criterion uses point recall. At four occurrences the lower seed-interval bounds for detached detail are 84.6% in held chapters and 76.7% in chants. The early recoveries depend on strong simulated signatures. One detail repeats after the same common glyph, while the space convention selects sites from the high-clearance tail. At four occurrences sequence alone recovered detached detail with 83.3% and 74.6% recall, and the space convention with 16.7% and 20.0% recall. With 60 occurrences the chant classifier still called 108 of 240 particle trials artefacts. Across both genres at 60, artefact was the most frequent wrong prediction for the complement, which had the lowest recall in each genre. Broad local host reuse, absence of a visible syllabic reading and context shift still limit the simple classification. Even additional trials cannot demonstrate linguistic function if distinct roles produce equivalent observations.

## Replay

The experiment requires Python 3 and NumPy, plus the local [Rapa Nui sources](../../rapanui/README.md). Follow that document's fetch and lexicon build commands from the repository root if the files are missing. The runner verifies the frozen source and code digests before the holdout run. From `rongorongo/language`:

```sh
python3 -m unittest markbench.test_markbench
python3 -m markbench.run --output /tmp/markbench.json
cmp markbench/results.json /tmp/markbench.json
```

The frozen design uses directional context and coarse feature contrasts. A larger model could improve discrimination of these generators, but it could also learn cues peculiar to the synthetic writing model. A real mark may have multiple roles or fall outside the eight proxies. Examples and chant lines have different editorial segmentation, and this directly affects the boundary proxy. Recognition and localization uncertainty are represented by simple missingness and random placement errors. Real-case transfer would also have to contend with correlated damage, disagreement about catalogue splits and reliance on drawings. The [character identification benchmarks](../../identification/REPORT.md) show that performance on real surface images can be materially below performance on tracings.

## Next experiment

Predeclare a second simulation family that reuses the **same host eligibility and placement distributions** across two alternative roles. For example, use one narrow set of written hosts both for an optional complement and for a graphic detail. With equal priors and identical observed sign streams and geometry, even a perfect binary classifier has 50% accuracy. Introduce measured contact, repeated independent realizations, or independent copy evidence one at a time to see which breaks the tie. Include a version in which gap accommodation also widens the *observed* space, so the geometry channel alone cannot infer when the space became available.

For a physical validation corpus, record both marked sites and eligible unmarked controls under masked relief review. Preserve uncertainty and uncertain joins, measure clearance before considering function, and block by object and textual parallel family. Aim for several dozen independently verified instances **per competing mechanism or site regime** before testing frequency differences. Treat that as a design target to pilot, with a formal power estimate based on measured annotation error, match rates, and within-family dependence. Sparse repeated occurrences from a single family cannot substitute for independent cases.
