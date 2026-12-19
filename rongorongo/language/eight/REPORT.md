# Raw 008 motif in H/P/Q drawing masks

A template trained on Barthel Mamari 008 drawings barely recognized 008 on held-out objects or in the H/P/Q 015–022 series. None of the nine proposed carrier slots passed the comparison cutoff in either tracing. The low sensitivity makes this outcome inconclusive for the common-motif hypothesis.

## Frozen pixel comparison

[Design](DESIGN.md) records the recipe adopted after viewing only the 14 training masks. The score searches for an oval and its surrounding pointed lobes at several scales, translations and modest rotations. Raw labels select training examples and comparison sets. The scorer uses only pixels. The held-out calibration spans seven objects outside the complete shared parallel cluster. The 85 unique geometry-matched comparison slots give a cutoff of 0.512840, with four scores strictly above it. At that cutoff, 3/25 held-out exact 008 slots pass, two on D and one on S. Their median score is 0.455 and matched controls have a median of 0.442.

| Slots in the 16 closed intervals or on their lines | Barthel median | Barthel above cutoff | Fischer median | Fischer above cutoff |
| --- | ---: | ---: | ---: | ---: |
| Proposed carriers | 0.467 | 0/9 | 0.436 | 0/9 |
| Same-series code 8 | 0.436 | 1/7 | 0.458 | 1/7 |
| Other gap slots | 0.423 | 0/21 | 0.440 | 1/21 |
| Anchor slots | 0.416 | 0/40 | 0.424 | 0/40 |
| Geometry-matched off-series line controls, deduplicated | 0.447 | 1/38 | 0.440 | 0/31 |

Barthel carriers score above 25/45 matched comparison pairs and Fischer above 26/45. The same control can appear in more than one pair. The carrier groups contain five 551, one 553, one 082 and two 081 slots in each tracing. The independent units are also fewer than the slot count because H/P/Q carry parallel text. Fischer repeats the same physical loci through a related editorial tracing.

## Visual review after scoring

- Both Barthel 081 drawings at Pr05/55 and Pr05/60 and the 553 drawing at Pr05/87 show a free central ring within a pointed outline. The 081 outlines extend downward, and 553 also has an upper span with rounded projections. Several same-series 008 drawings share the free central ring and pointed outline, including Pr05/65 and Pr05/78. Most Mamari templates instead join the oval to enclosed petals. The matcher often selected a single lobe on these drawings, including all three of the 081 and 553 cases.
- The Barthel 082bx at Hr06/9 resembles the neighboring Hr06/5 008 in its connected radial outline with pointed extensions. At 082bx the best score comes from a crop on the left side. The 551c/d examples have lower projections below an elongated upper figure. The best windows vary between a small lobe crop and a larger crop spanning the lower section, so the matcher did not consistently identify a common localized motif.
- These impressions come from the editorial drawings after the scoring results were available. They suggest specific shapes to compare on the original surfaces, with the ring and the radial outline recorded separately. They establish neither component identity nor a reading.

## Reproduction

From this directory run `python3 motif.py` with the local atlas pixels and NumPy, Pillow and SciPy, then `python3 -m unittest -v`. [Results](results.json) records all slot IDs, raw forms, mask hashes, scores, best-patch boxes in normalized candidate coordinates, and the matched-control distances. Source masks remain in the local atlas.
