# Frozen protocol

Written before extracting or scoring the triples. The preceding reports already exposed small marks around 407/607, the Great Washington and Staff cases, and the selected Mamari and H/P/Q parallels. This is a retrospective test on the vector editions.

## Population and outcome

Analyze Barthel and Fischer separately. An opportunity is a contiguous, same-line triple of unflagged numbered paths, excluding 0 and 999, with both outer paths at least 60 drawing units tall. A candidate is an opportunity whose middle path is under 60% of both flank heights. Enumerate all numeric middle codes. The short path can be a free-standing sign. Treat the preceding path as the reference host by convention. Its actual attachment is unknown.

The outcome is the middle ink bounding-box center relative to the preceding ink bounding box. Use three bands (upper, middle and lower thirds, with coordinates outside the host clamped to its end bands) and two sides (at or left of the preceding right edge, versus farther right). Reconstruct ink positions from alpha at least 128. The suffix is never used for selection, identity, outcomes or modeling.

## Transfer

Exclude the whole held atlas family (the existing A/B/E/G/H/K/P/Q/R shared cluster, all others singly) and all events with the same preceding host type. Host type is the complete published Tier 1 tuple, or the numeric code where unmapped. Geometry features are the middle-to-host height and width ratios, horizontal bounding-box gap of the flanks, their relative top offset, and the signed horizontal gap between their facing ink edges in each of the three host bands. Normalize gaps by host width and top offset by host height. Cap ratios or signed measurements to [-2, 2]; missing gaps use 2. The kernel is exp(-mean(squared scaled feature differences)/2), with scales (0.20, 0.50, 0.50, 0.25, 0.50, 0.50, 0.50).

The generic model predicts the kernel-weighted six-bin frequency plus a total weight of one distributed uniformly. The code model uses same-middle-code weighted counts plus a total weight of five distributed according to the generic probability vector. A code can transfer only with at least five eligible training examples across two families and two preceding host types. Report abstentions and score both models on the same covered targets using mean log2 probability gain and paired top-bin accuracy. Also report equal-family mean gain and held-family gains. For unsupported codes, record the count and distinct observed hosts and families. No significance criterion is intended.

## Sensitivities and controls

Repeat with the tighter middle-height ratio of 45%, the removal of all Staff and Great Washington examples and the previously examined Hr08/Pr07/Pr08/Qr08, Hv10/Pv11 and Cb02/Cb04 lines, and a block excluding a matching held preceding or following host type in either training flank. The two previously exposed motifs 22 and 64 and the 5 in the Great Washington pair get separate support counts. As a diagnostic, rerun the primary model on 64 seeded code shuffles within family and height-ratio bins below 0.35, 0.35 to below 0.50 and 0.50 and up. Shuffles preserve each group's code frequencies and geometry, but may alter coverage, so compare their own paired gains and report coverage ranges. Repeated passages and dependencies between editions preclude treating this as a calibrated null significance test.

A positive result would show transfer for a subset of catalogued small drawing components. A fit can reflect editorial placement conventions, local writing layout, sign-specific proportions omitted from the generic model, or real variation in small additions.
