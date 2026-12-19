# Alternating series and the G/K contrast

> Updated by the [raw variant and plate check](../marks22/README.md). The five-component core survives. The sixth component changes form in both passages.

## What changed

A search for counterexamples to a tablet preference for 400 or 600 exposed a passage on Mamari with **both forms in succession around 64**. Scanning pairs at distance two revealed Q. In CEIPP component coordinates the alignment is

| Site | First | Second | Third | Next |
|---|---|---|---|---|
| Cb02/22–27 | 600 64 | 400 64 | 660 64 | 660 |
| Qr08/26–31 | 600 22 | 400 22 | 660 22 | 244 flagged |

The spacing displays a pattern, without claiming three words. C joins only the first pair as a catalogue unit in CEIPP. Q splits all six. The same raw order occurs in all five editorial streams. They share sources. A separate read-only replay using consecutive SQL sequence numbers and the atlas family table independently recovered the CEIPP counts and locations.

Of 123 numbered A X B X C X windows with four distinct signs, 3,041 pairs differ in family and X. Only this pair shares the same three other signs, even ignoring their order. The reverse scan has zero among 2,715 pairs. **1/3,041 is not a probability of chance discovery.** Conditioning on the sets, a random permutation of one triple matches the other in one of six orders. This exploratory search selected the spacing and signs after examining the material. Windows overlap, and a shared formula itself could indicate unrecorded textual dependence. “Isolated C” is a database assignment, now suspect for this passage. Quarantine these lines together for future validation.

The frozen continuation prediction failed. Q has 244 in all five streams, flagged in four and numbered in RRTop. Neither exact four-sign flank retrieved H or P. After relaxing the search, 711 300 5 appears once per H/P/Q object. Between that anchor and the first subsequent 240/244/246 the CEIPP readings are

| Location | Prefix after anchor | Remaining sequence | Boundary |
|---|---|---|---|
| Qr08/17 | 591 4 21 | 600 22 660 600 22 400 22 660 22 | 244 flagged |
| Hr08/52 | 591 4 2 | 600 660 600 600 660 22 | 240 flagged |
| Pr08/11 | 9 4 2 | 400 652 606 403 | 246 |

The Q remainder becomes H by deleting three internal 22s and folding 400 into 600. The first 22 lies **before** the six-sign match with C. H preserves the last 22. P fails this simple rule. The endpoints and shorter anchor were chosen after inspection. RRTop ends the H line without 240. Fischer has an uncertain position on P. A local repeated mark, abbreviation, copy expansion, different words or editorial segmentation all remain possible. No evidence establishes which version came first, or makes 64 and 22 interchangeable words.

## Attempts to generalize

* Outside the three lines, five unique-per-side four-anchor H/P/Q comparisons had a single insertion after 400/600/660. None inserted 22. Relaxing the preceding sign yields one 22 among 63 comparisons, Pv11/56 against Hv10/47, after 224. The four signs alone need not identify parallel text.
* Excluding all four discovery lines, 121 alternating windows gave two terminal-only matches on another object, none retaining only the first or middle X, and 24 shorter matches dropping all X. **Zero** passed the required two-sided flank check. All matches are within the large shared family. Folding 400 made no difference.
* Both terminal-only hits arise from Bv04/35 `306 3 1 6 9 6 5 6` against Hr01 and Pr01/37 `306 3 1 9 5 6`. The next signs diverge. In CEIPP the last 6 belongs with the following 74 in H/P, but B groups each 6 with its predecessor. Barthel and Fischer reverse 9 and 5 on H/P. Thus exact retention depends on edition and grouping. Qr01 ends with flagged 306, 3 and a gap, leaving the predicted continuation unscorable. The only other CEIPP 306 3 1 leads to 89 5 1 on Sa05. Do not restore missing Q signs from this comparison.

## Why keep both 400 and 600?

* G has 14 numbered 600 and no 400, K four 400 and no 600. Both rows were independently localized using the prior 73.6, central 522 and fish, then 59 and the U shape. The [G plate](https://upload.wikimedia.org/wikipedia/commons/2/2f/Rongorongo_G-r_Small_Santiago.jpg) and [K plate](https://upload.wikimedia.org/wikipedia/commons/0/00/Rongorongo_K-r_Small_London.jpg) have opposite contrast and conspicuous reinforcement. In the plate script's order a context-masked model scored heads D U U D D U, all three G tips drooping and all three K tips rising. K13 is faint. Hand terminals scored ? C C ?, including an unreadable K control. The fork contrast abstains. Registration used atlas drawings and investigators viewed the plates before selecting crops. These are neither blind surface readings nor independent carving events.
* v2 geometric HOG centroids trained only on isolated non-Staff base drawings classified shared bases with 95.0% Barthel and 85.8% Fischer balanced accuracy. No indexed hash crosses the split. Upper halves retained 90.3% and 86.8%, lower halves 63.2% and 54.4%. On derived codes whole drawings gave 55.0% and 55.6%. Same-object same-suffix opposing pairs ranked correctly 25/50 and 39/50, with repeated tokens. No trained network or photographic calibration was used. Forced choices measure separability of editorial labels only.
* Predicting derived codes from the object's majority lost 33/38 to 36/38 for the family-excluded suffix baseline. Only two targets were 4xx and both missed. Six tied objects and one loss give one-sided sign p=1. Distinct line/suffix/class events give 22/25 vs 23/25. Barthel and Fischer also lose by three. The shared cluster alone favors the rule 101/119 vs 93/119. K itself has 607. A deterministic tablet-wide rule fails.
* Immediate neighbor scores trained on 22 versus 163 examples in the shared family transferred poorly after removing 522 lines and seen flank pairs. Of 30 remaining CEIPP cases only C and S had both classes. Equal-object AUC 0.538, one-sided within-object permutation p=0.4484. Staff AUC 0.365. C alone falls from 0.825 to 0.750 without Ca10–11 and 0.646 without Cb02 as well. Repeated contexts violate simple exchangeability. Sensitivities are descriptive. This cannot decide between two words and two graphic variants.

## Next experiments in order

1. Blindly register Qr08/23–32 against Hr08/58–64 and Pr08/17–21 on independently sourced relief images. Count internal 22-shaped elements and check for incorporated strokes in P before consulting codes. Verify the flagged endpoints. This would discriminate a real change in repetition from editorial splitting.
2. Establish the spatial order of the 9/5 group on H/P and its relation to 6 and 74 using independent tracings. Withhold B/H/P/Q as one family.
3. Test alternating-series compression on known-language synthetic controls before assigning a particle or list reading. Retain unchanged and folded inventories. None of these observations licenses a translation.

## Reproduction

See [staged decisions](DESIGN.md). From rongorongo/language with the local atlas and pixel cache, set IDPY to the identification environment's Python executable.

```sh
for m in object_test context_rank series reduction; do python3 -m variants.$m; done
PYTHONPATH=.. "$IDPY" -m variants.shape
python3 -m variants.plates /path/to/original-jpegs /tmp/terminals
python3 -m unittest discover
(cd junctions && python3 -m unittest discover)
(cd junctions/surface && python3 -m unittest discover)
(cd ../identification && "$IDPY" test_identification.py)
```

The optional plate export uses the two linked JPEGs with original basenames, SHA-256 checks, Pillow and ffmpeg. It reconstructs the stimulus crops only. The six analytical JSON outputs replayed byte-for-byte locally. Sequence numbers are edition-specific. See followup.json for the order sensitivity and series.json for the five editions. No new unexposed validation family was used.
