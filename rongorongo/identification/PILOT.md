# Retrospective gate, 2026-12-18

Baseline already exposed (including all lines and code counts), cohort ed950a0492103876ee5c28000f876d443e7adfa4cd08e2b74476cba8e3db7b0d.
All Ev01–04 development, Ev05–08 evaluation. First inspect only tablet geometry in
the raw thumbnail and enhanced reproduction. Require four shared internal
non-sign defects (two to fit a similarity, two unused) spanning both halves,
before attempting sign matches. Corners alone cannot verify local displacement.
If absent abstain on all, including damage, clipping and swaps. Otherwise sample
each edited/estimated × support 1–2/3+ cell per line by lowest ID, flag visible
loss blind to code. Require held landmark residual below half median sign width
and below simple resizing. Primary paired Top-1 change for registered plus
blindly isolated grooves vs original HOG, fixed original bank, count rejects
as misses. No groove labels without independent surface evidence. No tuning.

## Result

Single investigator, same images already seen, no independent annotation.
In the upper strip the raw thumbnail has candidate holes around (154,21),
(179,26), (190,35) resembling patches near (926,106), (1070,131), (1148,174)
on the enhanced image. I cannot identify the outer marks around (102,18)
or (279,38) securely on the latter. Three tentative central matches, no
verified fourth or lower-row control. Stop before fitting. Zero accepted,
registration error, swaps, clipping and recognition change unmeasured.
The enhancement cannot establish groove, background or damage truth.
Raw and enhanced SHA256 respectively
34dd04e6aa629d86067db762b49b5b76a37a80c2627cd3541d00e902602c219d
and 8ec9a8ce5dc6cb2cd5c17cd73d225bc329981191f2a2260a119e6c802adb3701.

Run python exposure.py /trusted/identification/local here in v2 environment.
SQL independently recovers 190 single numbered nonempty masks. Each query's
candidate IDs are every record on other lines in JSON order, even singletons.
108 have support. Counter ties use first appearance, similarity uses first max
(no HOG maximum ties). Scores rank exemplars, class ranks deduplicate in order.

|Method|hits|macro recall|Top five|median rank|
|---|---:|---:|---:|---:|
|32 cosine|12|7.42%|23|24.5|
|frequency (classes)|20|4%|42|13|
|ridge HOG|24|15.98%|35|19|
|same HOG deduplicated|24|15.98%|37|16|

HOG gains 13 and loses 9 against frequency. Ev01–08 hit differences
−1,+1,+3,−1,+2,+2,−3,+1 (omit one query line +1 to +7, banks unchanged).
11 hits are 1 and six are 2. Highest 76 similarities miss 56 vs 84/108
overall. Selection uses ordering only. Shared motifs and one object preclude
independent replication. All 190 raw arrays and all 190 ridge arrays have
distinct byte hashes, which cannot exclude overlapping or derived crops.

Checkpoint classes match all five reconstructions. IDs hashed as newline
joined index IDs in loader order are intended only, absent from weights.
No identical indexed hashes cross vector tests. Family training includes E
and relatives, non-E bank retains relatives. Same editorial traditions,
passages and prior label inspection remain dependencies. Vector scores
rank classes including misses for absent classes, ties at partition arbitrary,
70% uses inclusive 30th percentile. No transferred calibration or new CNN test.
