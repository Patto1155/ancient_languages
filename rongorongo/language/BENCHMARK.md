# Synthetic recovery of frequent Rapa Nui function words

This known-answer test asks how often a distributional matcher can name nine common normalized Rapa Nui function-word forms after a synthetic writing system conceals their spellings. The targets are `a e he i ka ki ko o te`. Scores measure form identity. Some of these forms have several grammatical uses.

## Replication

From the repository root, with the Rapa Nui lexicon and chant files available under `rongorongo/rapanui/local/` and NumPy installed for the shared loader:

```sh
python3 -B -m unittest discover -s rongorongo/language -p test_benchmark.py
python3 -B rongorongo/language/benchmark.py
```

The script writes `benchmark.json` beside itself. Use `--output PATH` to write elsewhere. The JSON records input hashes, chapter membership, corpus sizes, rates, five fixed seeds, and per-seed scores and recovered words. It also records a one-sided Monte Carlo random-assignment tail probability for each run.

## Design

- The reference is drawn from five whole Kieviet chapters. The remaining chapters and the chant corpus are encoded and evaluated separately against the same reference. Exact duplicate normalized lines are removed within and across splits, with priority given to the reference and then to the held chapters. This prevents verbatim line reuse. Shared provenance, near-duplicates, and formulaic overlap may still occur.
- Each seed randomizes glyph IDs independently of spelling and frequency. Word-cipher and CV-only runs establish clean endpoints. The mixed run selects a logogram with probability 0.35 per word occurrence and otherwise writes its CV sequence. Successive stages add sign variants (0.25 per sign), boundary ligatures (0.10 per surviving word entry when both boundary signs are intact), damage (0.12 per sign replaced by a gap marker), omitted words (0.15 per word), repeated spans (0.25 per line, up to eight words), and reading errors (0.08 per sign replaced by a random base glyph, with possible redraw of the same glyph). Repetition is applied before encoding. Omission suppresses the whole unit. Damage masks substitutions. The evaluator accepts either spelling and its variants when the form has one possible owner in the codebook. It treats ambiguous, gapped and fused units as ineligible.
- The matcher sees line boundaries and anonymous units retaining synthetic word boundaries wherever a ligature did not remove them. It selects the 15 most frequent units, then assigns nine distinct units to the nine known text labels by minimizing total squared distance between profiles. Profiles use log token share, relative line-start and line-end rates, and four directional context statistics based on neighbor concentration and adjacency to common types. The feature scales are fixed heuristic weights. The evaluator consults the answer key after matching.
- Frequency-only matching uses the same pool and assignment rule. The order control shuffles plaintext tokens over existing line slots before applying the same synthetic encoder, preserving pre-encoding word counts and line lengths. Chance is uniform sampling of distinct candidates per target. Its analytic expected hit count is the number of eligible candidate forms divided by 15. The chance tail estimates use 999 random assignments with a plus-one correction. The eligibility ceiling counts target identities with any correct candidate in the pool. With multiple runs on fixed texts, scores describe sensitivity to encoding draws. Tail probabilities condition on each resulting pool and carry no pooled or multiple-testing inference.

## Results

Mean labels recovered out of nine across five seeds. Each results cell lists distributional, frequency-only, shuffled order, and random assignment scores in that order.

| Encoding | Held Kieviet chapters | Chants |
| --- | ---: | ---: |
| Word cipher | 9.00 / 3.40 / 1.00 / 0.60 | 5.00 / 1.00 / 1.00 / 0.60 |
| CV only | 5.00 / 3.00 / 1.00 / 0.53 | 5.00 / 1.00 / 1.00 / 0.60 |
| Mixed | 6.20 / 3.60 / 1.80 / 0.80 | 3.00 / 2.00 / 0.80 / 0.97 |
| Variant | 5.80 / 3.00 / 2.00 / 0.87 | 3.40 / 1.80 / 1.20 / 1.00 |
| Ligature | 5.20 / 3.00 / 2.40 / 0.87 | 2.80 / 1.40 / 0.80 / 1.00 |
| Damage | 4.60 / 0.20 / 1.20 / 0.83 | 2.80 / 1.40 / 1.20 / 0.93 |
| Omission | 4.80 / 0.80 / 1.60 / 0.84 | 3.20 / 1.00 / 0.80 / 0.93 |
| Repetition | 4.40 / 0.80 / 0.60 / 0.87 | 2.20 / 1.20 / 0.80 / 0.93 |
| Error | 5.00 / 0.80 / 0.60 / 0.85 | 2.60 / 0.40 / 0.60 / 0.93 |

The reference contains 892 distinct lines and 10,227 tokens. The held chapters contain 851 lines and 11,474 tokens, and the chants contain 85 lines and 4,951 tokens.

At full noise, the chapter matcher recovered 4–6 labels per seed, with seven eligible targets in the pool each time. The chant matcher recovered 1–5 labels per seed, with an average of 7.8 eligible targets. The clean word cipher already shows a transfer gap of four labels between chapters and chants. The cumulative rows include nonmonotonic changes, so individual differences are descriptive for these texts and encoding draws.

## Limitations and next test

Word boundaries and a short closed target list make the task easier than work with inscriptions. Variant rates, feature weights and corruption processes are modeling choices. The evaluator scores codebook-level forms, so a reading error landing on another valid surface can reinforce that surface's count. The reference is modern edited material, and the two target partitions do not model a historical corpus. The benchmark measures synthetic recovery under its stated assumptions.

A next test would flatten synthetic glyph lines, blind candidate segmentation and identity matching to the answer key, and preregister the same baselines. Evaluate jointly against held chapters and chants, reporting segmentation coverage, candidate eligibility and identity accuracy separately.
