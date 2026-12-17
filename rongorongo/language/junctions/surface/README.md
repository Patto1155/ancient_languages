# Pr04 and Hr05 surface comparison

**Decision: abstain on both disputed tips.** The 2019 P reproduction has a fork-like mark in the disputed position. That weakens the visual case for an obvious curved hand in this print. The nearby control is indistinct and the H print does not reliably separate forks from neighboring shapes. Keep both readings in the apparatus. This examination cannot count as a second occurrence of the G/K alternation.

[Protocol](design.md) · [Measurements](measurements.json) · [Source fingerprints](sources.py) · [Earlier parallel-text study](../README.md)

## What was examined

The preceding study identified a 23-component match around a disagreement between editors. One prediction is Hr05/19 = 64 and Pr04/86 = 6. The competing prediction is 64 in both. Both predict 64 for the second occurrence seven components later. The observer knew these predictions. The image analysis uses no traced shape, glyph template or generated restoration. There was no additional blind reader, new photography, calibrated depth data or direct examination of the wood.

* **P** — [Kunstkamera volume, page 502, figure 2](https://lib.kunstkamera.ru/files/lib/978-5-88431-363-7/978-5-88431-363-7.pdf#page=502) shows both sides with conspicuously bright outlines. [The other P scan](https://commons.wikimedia.org/wiki/File:Rongorongo_P-r_Great_St_Petersburg.jpg) comes from a 1988 publication and has prominent halftone dots. The photography and enhancement histories may overlap. A printed contour cannot establish the original incision. The library server presented an incomplete certificate chain. The reproduction script pins the observed digest before extracting the image. This supports repeatability, not independent authentication.
* **H** — [Thomson, plate XLVII](https://archive.org/details/annualreportofbo1889smith/page/n651/mode/1up) labels the image reverse. The outline, damage and inscription match the convention called Hr in the atlas. Use JP2 member 0651, not a PDF page offset. Both the original page capture and the processed JP2 were inspected. The [Commons reproduction](https://commons.wikimedia.org/wiki/File:Rongorongo_H-r_Great_Santiago.jpg) also credits Thomson. All three count as one published witness. The original page capture is a scan of a book, not the original camera negative.

## Locate the sites

Count components from one. Look for repeated anthropomorphic figures, then a blade with a raised terminal, the intervening 44–4–49–4–44 sequence with a distinct central projection, and a second blade with a raised terminal. The interior sequence and figures on either side allow localization of the **group** in both illustrated plates. The following coordinates denote analysis bands only. They are not validated photo-to-sign links. Coordinates are zero-based, half-open, in the rotated images at native resolution.

| Source and orientation | Disputed terminal x, y | Control x, y |
|---|---|---|
| P figure 2, 90° counterclockwise | 1000–1010, 444–452 | 1055–1065, 446–454 |
| H processed JP2, 90° clockwise | 996–1019, 923–940 | 1182–1204, 919–936 |
| H original page capture, 180° | 1282–1304, 1175–1192 | 1466–1488, 1170–1187 |

In the other P scan, after 180° rotation, the candidate first tip is near (1512,142). The full-frame search used the plate rectangle x 922–1100, y 440–468. Exclude the upper 14 rows around both tips including pixels touched by interpolation. A 19-pixel mask at each tip gave normalized correlation −.259, and widening both to 31 pixels gave −.268. Both select the same origin (1393,132) and scale 1.45. The negative sign reflects opposite print polarity. Searching with just the lower 14 rows instead selected (709,424), far outside the expected area. Even requiring negative polarity did not rescue that check. These are maxima after searching locations and scales. Do not treat them as significant or copy a sign label across the images.

## Attempted falsification

The earlier PDF rendering of H loses detail. Recovering its page scan improves localization. The H terminals still have broken or merged contours. In P the first terminal looks like two branches meeting near the stem. The right branch of the control is visible but the opposite side is intermittent. Suppressing periodic screen noise in the 1988 scan helped locate the repeated group without recovering decisive finger contours.

For a reproducible sensitivity check, count rows of separate bright segments at four cutoffs between the local fifth and 95th intensity percentiles, both raw and after a Gaussian blur of 0.65 pixel. Require two consecutive rows with two segments and a later row with one. This loose diagnostic detects converging marks, including rounded tops and print artifacts. The settings are correlated, not votes or probabilities.

* P86 passes 7/8 settings versus 4/8 at P93. Moving the window by one pixel in either axis gives 4–7/8 at P86. Adjacent 44 controls P87 and P91 pass 2/8 and 1/8 at nominal positions.
* H19 and H26 pass 3/8 and 4/8 on the processed page, 4/8 and 3/8 on the original capture. Adjacent 44 controls H20 and H24 pass 5/8 and 7/8. The test fails specificity here. The adjacent 44 checks and jitter are exploratory.

The bands were chosen after viewing the plates. A split does not establish the absence of a third stroke. Neither the control requirement nor the stability needed for an attribution is met. No sound or meaning follows.

## Reproduction and next decision

From this directory use Python 3.10+, NumPy, SciPy, Pillow with JPEG 2000, curl and Poppler pdfimages.

```sh
python3 measure.py
python3 -m unittest discover
```

The script saves private inspection crops in rongorongo/language/local/hp and writes measurements.json. It downloads the original H page by a byte range of the archive TAR. The extracted member is verified before decoding. No images are committed. If a host changes the served bytes, verify the source before revising a digest.

Prioritize a raking-light or depth capture of Pr04 components 84–94 from the Kunstkamera. Include both terminals in the same exposure and vary illumination direction. Require blind agreement on the tip and nearby control before comparing with an independently photographed Hr05/17–27. Further threshold tuning on these printed plates would reuse the same evidence.
