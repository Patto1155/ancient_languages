# Do glyphs prefer one side of a dot?

Run `python3 followup/grammar/position.py` from the repository root to regenerate
`results.json`. Add `--reserve` to write `reserve.json` for S only. The default
skips every S line before tokenization. The reserve never contributes to
training or exclusions.

The model scored **78.80%** across 1,050 family × unordered pair tests.
Putting the component with fewer distinct partners first scored 62.22%,
lower dot-token frequency first 61.31%, and larger numeric ID first 63.54%.
With at least three other partners per component, the score was 80.18%
(678 tests). Among 999 reruns that independently flipped each unordered
type's orientation with probability 1/2, always together across all its
families and occurrences, none matched the observed score. The mean was
50.05% and SD 2.16 percentage points. This tests a specific randomization
model. Types share components and texts, and the test units are dependent.

- Use check.parse numeric skeletons on hyphen tokens with exactly two
  different components separated by a dot. Drop the nine dot_order.py
  seed lines, its five fixed exclusions and unordered pairs seen both
  joined and split between identical immediate flanks in the remaining
  non-S corpus. The latter screen uses unordered membership across the
  development data, including target families, without using direction.
- Exclude the whole target family (HPQ and GK grouped) and both orders
  of the target pair. For each component compute the mean of +1 for
  first and −1 for last separately for each other partner. Sum those
  means and divide by partner count plus two, shrinking rare signs
  toward zero. Predict the higher value first. An unseen sign scores
  zero. The frequency baselines use the same exclusions, since removing
  the target pair subtracts equal counts from both signs.
- Score each prediction by the fraction of that family's occurrences
  in the predicted order. Give ties half credit, then average equally
  over family × pair. In JSON, prediction +1 means ascending IDs, −1
  descending. Examples use zero-based hyphen-token indices.
- For example, 300 precedes 9 at Pv2[6] as predicted. The model expects
  200 before 76 but Qr7[10] reads `76t.200`. Cb10[17] has `3.305`
  against a strong preference for 3 to come last.

This predicts transcription order given the two components. Graphic
layout, catalogue conventions or variant normalization may explain it.
It does not determine spoken order, segmentation, or how to expand
a compound into separate signs.
