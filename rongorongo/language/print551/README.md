# Can the 551 reversal be read on the prints?

**Unresolved.** Only Hr03/76 received two matching point counts. Neither control on that print passed. The [reversal](../class551/README.md) remains an observation in drawings. Failure to recover it on these prints does not show that an editor introduced it.

## Masked results

R means at least four visible projections from a common center. T means exactly three with adequate visibility to exclude a fourth. Rising arms and stems do not count. A question mark means abstention. Addresses are **Barthel sequence numbers**, which differ from CEIPP on P.

| Site | Drawing | Reader 306 | Reader 932 | Native center after rotation |
|---|---|---|---|---|
| Hr03/67 | R | ? | ? | 2468,1074 |
| Hr03/76 | T | T | T | 2822,1090 |
| Pr03/59 | T | ? | ? | 620,232 |
| Pr03/68 | R | ? | ? | 718,230 |
| Qr03/47 | T | T | ? | 634,614 |
| Qr03/56 | R | R | T | 788,594 |

[Protocol](DESIGN.md) · [Raw calls](calls.json) · [Decoded tiles and controls](results.json)

One agent located Q. The investigator located H and P and checked Q. Two fresh AI readers then saw independently shuffled panels, without keys or prior predictions. Their judgments share source images and model biases. The first reader saw short extra points at Qr03/56 and Qr05/68. The second judged both T, with indistinct tips. Broken strokes and blur affected both readers. Reader 306 reported edge truncation at both P targets and several reference sites. This is a limitation of the crops, especially on larger radial figures. No wider view was supplied for a second attempt.

Jointly recovered control predictions were 0/2 H, 0/2 P and 1/2 Q. Only the T reference Qr05/64 passed. P's putative three-point control was itself uncertain in the drawings. Even a matching call would have been exploratory. Both readers rejected the two simple diagnostic negatives. Recognizing those does not establish the ability to distinguish three from four. These plates cannot resolve the proposed contrast or support a reading.

## Registration and limits

Each site follows a branching figure and a tall bent group, and precedes a vertical dotted separator and broad figure. The intervening 381 and repeated opening help distinguish the two positions. P has 010 instead of 052 at the first and 606 instead of 600 after the second separator. Inspect the generated context strips with the site numbers above the relevant columns. The center estimates locate the groups, without assigning every stroke.

- H uses [Thomson XLVII](https://archive.org/details/annualreportofbo1889smith/page/n651/mode/1up), member 0651 rotated clockwise 90°, 58 × 42 native pixels per tile. The Hr06 comparison alone uses the opposite rotation.
- P and Q use [Kunstkamera pages 501–502](https://lib.kunstkamera.ru/files/lib/978-5-88431-363-7/978-5-88431-363-7.pdf#page=501). P page 502 clockwise 90°, 18 × 14 pixels. Q page 501 counterclockwise 90°, 26 × 20 pixels. The first Q figure is faint to the right. A separate halftone P reproduction was too indistinct to register confidently and did not enter scoring.

Grayscale, 1% autocontrast, H inversion and bicubic enlargement cannot recover lost detail. The prints may have enhanced contours. These are previously studied related inscriptions, without new photography, depth or access to the wood.

## Does less space predict fewer points?

This follow-up was specified after the reader calls. Using the prior Barthel classes for both drawing editions, measure the gap between neighboring bounding boxes divided by mean neighbor height. The hypothesis predicts **R greater than T** within each line. [Data and sensitivity measurements](spacing.json)

| Line | Barthel R | Barthel T | Fischer R | Fischer T |
|---|---:|---:|---:|---:|
| Hr03 | 0.9573 | 0.9849 | 0.8647 | 0.9124 |
| Pr03 | 0.8820 | 1.1706 | 1.0006 | 0.9916 |
| Qr03 | 1.1034 | 0.9890 | 0.9788 | 1.0370 |

Only Q in Barthel and P in Fischer meet the prediction. Neighbor center distances give the same directions. Unnormalized openings favor R in H and Q in Barthel and only P in Fischer. Across all 13 flanked sites (Hr06/1 lacks a predecessor), R wins 26/42 comparisons in Barthel and 20/42 in Fischer on normalized opening. The target's own aspect ratio gives 23/42 and 17/42. Comparisons reuse sites. Layout may respond to the sign itself. Reject a consistent spacing rule in these drawings, leaving local accommodation possible.

## Replay and next evidence

From rongorongo/language with SQLite atlas pixel index, NumPy, SciPy, Pillow and Poppler. The [source script](../junctions/surface/sources.py) acquires pinned inputs if needed. Use a fresh output directory since the reused plate helper also writes the earlier line-08 tiles. No print images are committed.

```sh
python3 -m junctions.surface.sources
python3 -m print551.panel /tmp/line03
python3 -m print551.score
python3 -m print551.spacing
python3 -m unittest test_print551
```

Seek registered raking-light or depth views of both Qr03 positions first. The second is the direct three-versus-four disagreement. Include the full lower outline with margins, adjacent grooves and verified three- and four-point references at comparable scale. Freeze calls before comparing H. A single resolved Q site cannot establish reversal across objects.
