# Does the identity of a small drawing component predict its position?

**Numeric code improved position predictions across atlas families and host types for a covered subset. Codes 76 and 42 supplied 97% of the aggregate log-probability gain in Barthel and 93% in Fischer.** For the previously examined codes 5, 22 and 64, the test supplies few predictions and gives none outside the reduced discovery material. A small drawing component can be a separate sign or part of a figure. Its attachment remains unresolved.

## Held-family and held-host results

A candidate is a short numbered path between two tall numbered paths on the same line. Barthel has 324 candidates in 10,230 opportunities across 22 objects. Fischer has 338 in 10,690 across 23 objects. An opportunity requires two tall flanks and three intact consecutive paths. None of the selected candidates had missing ink geometry. The models predict one of six locations relative to the preceding path from the middle path's size and flank geometry, with and without the middle numeric code. Both models are scored on the same candidates, each having at least five training examples of the same middle code across at least two other families and two other preceding host types. [Frozen protocol](DESIGN.md)

| Comparison | Barthel covered | Barthel gain, bits | Fischer covered | Fischer gain, bits |
|---|---:|---:|---:|---:|
| Primary | 171/324 | +0.606 | 164/338 | +0.741 |
| Middle height under 45% of both flanks | 70/151 | +0.749 | 93/178 | +0.692 |
| Both flank types held out | 169/324 | +0.598 | 163/338 | +0.732 |
| Staff, Great Washington and previously examined lines excluded | 0/183 | — | 0/187 | — |

In the primary test, the most probable bin was correct in 132/171 Barthel cases with code and 111/171 without it, and 134/164 Fischer cases with code and 102/164 without it. Mean gain weighting each covered family equally was +0.617 and +1.055 bits, respectively. C and T had negative gains in both editions. Fischer O contributed +3.093 bits on its only covered case. The 64 shuffles within family and height-ratio bands gave Barthel gains from −0.224 to +0.165 bits and Fischer gains from −0.285 to +0.007 bits. Coverage ranged from 170 to 174 and 163 to 165. The shuffles describe how the result changes with reassigned codes. Repetition and variable coverage limit inferential use. [Counts, code listings and shuffled runs](results.json)

| Middle code | Barthel coverage and gain | Fischer coverage and gain |
|---|---:|---:|
| 5 | 3/9, −0.359 bits | 2/8, −0.263 bits |
| 22 | 3/10, +0.904 bits | 3/10, +0.554 bits |
| 64 | 3/6, +0.199 bits | 1/6, +0.170 bits |

The three covered 22 cases in each edition are one Staff position and two Great Washington positions. At those cases the observed bin received more probability on average with code, but neither model put any observed bin first. The same top-bin result applies to the covered 64s. In the reduced study all four remaining 22s and both remaining 64s come from the shared parallel family in each edition. The zero reduced coverage is sparse evidence. It leaves the proposed transfer untested at the specified support threshold. [Source addresses and training counts](results.json)

## Limits and handover

The outcome is measured from ink within two digital drawing editions with shared editorial ancestry. The model knows the preceding figure only as a spatial reference and matches layouts using size and available gap. The result can reflect drawing conventions or the placement of inherently short signs. There is no physical attachment or linguistic classification in the model. All numeric codes were eligible and suffixes were unused. For the original small-addition proposal, prioritize authenticated relief of the Great Washington pair and nonparallel examples from new host types. Record whether contours join and the positions of intact neighboring contours before consulting numeric codes. Carry code-specific coverage into any expanded test. [Great Washington and Staff evidence](../host22/README.md)

## Reproduce

Run from `rongorongo/language` with Python, NumPy, SciPy and the local atlas `pixels/index.csv` and `pixels/alpha.u8`. The results identify the input index and frozen protocol by SHA-256. [Pixel build instructions](../../atlas/pixels/README.md)

```sh
OPENBLAS_NUM_THREADS=1 python3 -m compound.study
python3 -m unittest compound.test_study
```
