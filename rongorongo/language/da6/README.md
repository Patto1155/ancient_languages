# Échancrée Da6, immediately before 243

**Retain the unknown.** The mesh shows a pair of grooves narrowing toward a single lower end. Both masked readers saw a taper. Neither resolved whether the grooves meet. The frozen comparison failed because the reference 22 itself shows an interior feature to both readers, while the candidate has no agreed interior reading. The sign could be 22 but this is neither a confirmed prediction nor a clear counterexample. Do not increase the count of intact 22–243 pairs.

## Evidence and location

The [prediction](../syntax/DESIGN.md) was frozen at 3c7a85c after seeing the missing slot. [Lastilla et al., section 4.1.1](https://cris.unibo.it/retrieve/693a1397-b798-41be-916a-67c2c791f435/Ferrara_Modelling_%20the_Rongorongo.pdf#page=13) leave both neighbors of 243 unidentified. We examined the first unknown in 700 • 243 • 7, CEIPP Da06/18 (Barthel path 19). The status of 243 is itself uncertain in CEIPP. Do not confuse this site with CEIPP /19 or the gap on the right.

An agent localized the slot from the [D-a photograph](https://commons.wikimedia.org/wiki/File:Rongorongo_D-a_%C3%89chancr%C3%A9e_(natural).jpg) rotated 180°, using the two 700 tails around a seated figure and the next damaged 243. In the native unrotated 684 × 385 JPEG the conservative box is x 184–203 and y 100–135, exclusive upper bounds. The two local copies have identical hashes. The locator called the gap 019 in one message, reflecting the vector index. The location is the interval after the second fish.

The investigator registered this row beneath the long split on the [INSCRIBE 3D model](https://www.inscribercproject.com/%C3%89chancr%C3%A9e_-_Tablet_D.php), © Museum Archives of the Congregazione dei Sacri Cuori di Gesù e Maria. This is the published mesh underlying the re-reading, not a new scan. The investigator knew the prediction and saw the surface and masks before selecting crops. The new evidence is a measured shape constraint with blinded reader checks. A visual comparison with the damaged path in the tracing would recycle the same outline.

## What the readers saw

[Protocol](DESIGN.md) · [Raw calls](calls.json) · [Decoded calls and controls](audit.json)

Two fresh AI readers each saw only ten shuffled lower windows in grayscale relief. Codes give terminal shape (P tapered, U parallel/blunt, F spreading), clear internal strokes and visible closure (Y, N or ?). Their judgments share a model and images. These are not independent epigraphic readings.

| Window | Reader 1806 | Reader 617 |
|---|---|---|
| Da6 target | P?? | PN? |
| Db4 reference 22 | PYY | PYY |
| Db6 22f, opposite tip rotated | PN? | PN? |
| Da6 1 | UN? | UNN |
| Da6 50 | PY? | PY? |
| Da6 700 pair | F?N, F?N | FYN, FYN |

Reader 1806 grouped the target with the rotated 22f tip and one 50. Reader 617 grouped the tapering examples together and saw a secure join only at Db4 22. The 22f crop is a sensitivity comparison from the opposite surviving end of a damaged sign. It cannot replace the primary reference. Disagreement over internal strokes in the fish figures includes possible grain crossing the outlines. We asked about visible strokes, without requiring a distinction between carving and wood texture.

## Physical measurements and attempted falsification

The orthographic depth buffers use 20 pixels per model unit. These are sampled coordinates, not guaranteed scanner precision. The target's nominal terminal is (3550,1944) on side A. Each cross section takes the darkest detrended depression on each side, averaged over 11 rows. At 90 and 30 pixels above the end the separation falls from **48 to 34 pixels**, against 39 to 26 on Db4 22 and 39 to 38 on Da6 1. All 45 combinations of center, endpoint and smoothing perturbations give 11–20 pixels of narrowing at the target versus 1–5 for both 1s. These are not 45 independent trials. The reference 22 is less stable (37/45 positive). One forked 700 changes sign as the detector switches grooves. [Profiles](profiles.json) · [Sensitivity](sensitivity.json)

**A truncated 50 is a serious alternative.** Both Db4 50s narrow markedly in the default measurement. A post-hoc interior check looked for a horizontal or angled depression in a 15-pixel span 55–150 pixels above the end. The peak median depression was 0.020 at the target, 0.055 on Db4 22, 0.039–0.068 on the two 1s and 0.099–0.118 on the three 50s in model coordinates. This weakens a clear surviving 50-like bar in the tested band. It cannot exclude a higher or effaced one. All lower maxima were horizontal, several at search boundaries. Grain, centering, side grooves and the stronger upper response on an unmarked 1 limit interpretation. No numerical threshold was fitted to classify the unknown.

## Replay

Use Node 22, curl, Python with NumPy, Pillow and SciPy, from rongorongo/language. Use a fresh local directory outside Git. The replay downloads the public 124,510,720-byte Nexus file and viewer Corto decoder, checks both SHA-256 digests before executing the decoder, and produces two 5000 × 2800 float depth buffers. No third-party images, mesh or decoder are redistributed.

```sh
python3 -m da6.replay /tmp/echancree-da6
python3 -m da6.measure /tmp/echancree-da6
python3 -m da6.audit /tmp/echancree-da6
python3 -m unittest test_da6
```

[Projection](project.cjs) uses 917 leaf nodes, checks 19,569,346 triangles and retains the outermost Z on each side. [Panels](panel.py) use Gaussian scales 2 and 10 pixels on depth alone. No texture or reconstruction is added. The wider context files mark positions and were excluded from the blinded readings. Replaying the calls reads the stored judgments. For a genuinely new test, commission a masked specialist comparison of full surviving outlines with matched damage and alternative 1, 22, 50 and other narrow forms. Prioritize determining whether the interior line on Db4 22 is grain or carved. Do not give the new reader the contextual prediction. If the upper discriminator is physically lost, move to a new intact 243 occurrence.
