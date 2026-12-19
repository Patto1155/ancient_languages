# Which positions show a radial figure?

**On the P print, both masked readers saw four or more pointed projections from a common hub at both 081 positions and at 553.** They did not see this at the adjacent 061. The Hr06 082bx/005 group remains unresolved. Central rings failed calibration on both prints. Keep these distinctions separate from the [one-per-interval rule](../spellings/README.md).

## What was visible

| Barthel location | Comparison | Consensus on radial projections |
|---|---|---|
| Pr05/65,70,78,82 | ordinary 008 | 4/4 present |
| Pr05/52,57,67,71 | 110,027,200,451 | 4/4 absent |
| Pr05/55,60 | 081 | both present |
| Pr05/61 | adjacent 061 | absent |
| Pr05/87 | 553 | present |
| Pr05/74–75 | 008d with 005 | unresolved |
| Hr06/5,13 | ordinary 008 | 2/2 present |
| Hr06/2,6 | 200,451 | 2/2 absent |
| Hr06/9–10 | 082bx with 005 | unresolved |

The ring was jointly recognized in 2/4 P and 0/2 H ordinary positives. Both readers mentioned blur around loop closure. Reader one noted uncertain contact on panel 173 tile 13. Reader two excluded terminal loops and treated triangular spaces cautiously. No conclusion on contact or ring absence follows. Unlike the [earlier Mamari template test](../eight/REPORT.md), this test asks about a coarse outline without requiring matching internal geometry.

## Registration and masking

One agent independently located H, followed by two fresh readers in sequence. The investigator located P and prepared both panels with knowledge of the hypotheses. Each reader saw one independently shuffled sheet and the [feature instructions](DESIGN.md), with no sign key or earlier judgments. The printed texture may reveal source groups. These are correlated AI readings of two reproductions, with no human epigrapher or direct relief observation. The reader calls were recorded manually. The fixed [crop key](panel.py) and protocol were committed before scoring.

- [Kunstkamera p. 502 figure 2](https://lib.kunstkamera.ru/files/lib/978-5-88431-363-7/978-5-88431-363-7.pdf#page=502), rotated clockwise. Follow the repeated bar and toothed upright pairs from the 110 to the 200 with outstretched upper strokes, then the hook and the final broad 553 before another pair. Context x=510–950, y=163–196. Crops are 20×24 pixels. The touching 60 and 61 crops overlap by eight columns. A negative center on 61 does not delimit its strokes.
- [Thomson plate XLVII](https://archive.org/details/annualreportofbo1889smith/page/n651/mode/1up), processed JP2 0651 rotated counterclockwise. Context x=300–730, y=1037–1155. Locate three paired columns after 551 and 200, the intervening curved hook and the upturned arm above the crack. The middle group spans roughly x=552–596, y=1079–1133 with uncertain division around y=1105–1110. Crops are 50×60. Barthel puts 082bx before 005 while CEIPP reverses them. Use the combined column.

Coordinates are approximate print locations, not traced groove boundaries. Both sheets use grayscale, 1% autocontrast, inversion for H and bicubic enlargement. The same plates were used elsewhere in this repository. Brightened contours, print loss and source dependence preclude an independent check of the original incisions. No images redistributed.

## Conditional interpretation and next test

[Post-hoc comparison](rivals.json) asks whether exact membership in each candidate set predicts visible radial shape. Exclude all calibration sites, abstentions and shared columns. Of the seven CEIPP exact covers, only the five-number minimum agrees with all four remaining calls. All six rivals exclude 81. All seven include 553, so its positive call does not discriminate. Removing Pr05/58 or /63 from the structural constraints gives tied minima. The calls favor 81 over 27 or 61 respectively. Removing /72 leaves 82 versus 5 tied even with the calls. These are perturbations of exposed data. The four calls include two examples of one code. A broader class could mix shapes, and a nonmember could have radial strokes. No evidence here tests 551 or establishes a sound or meaning.

**Next** obtain registered raking-light or depth images of Hr06/9–10 and Pr05/74–75 alongside isolated 005 and 008 controls. Ask blinded readers to trace the lower projections and upper bar separately before assigning them to components. An isolated 005 with the same projections would challenge the specificity of the feature.

## Reproduce

From rongorongo/language with Pillow and the existing atlas pixel index, run the following. The first step acquires the [pinned sources](../junctions/surface/sources.py) if needed. Scoring replays [recorded judgments](calls.json), without rerunning readers. [Decoded sites and control counts](results.json) include tile numbers in seed order 173 then 421.

```sh
python3 -m junctions.surface.sources
python3 -m relief8.panel /tmp/reader-sheets
python3 -m relief8.score
python3 -m relief8.rivals
python3 -m unittest test_relief8
```
