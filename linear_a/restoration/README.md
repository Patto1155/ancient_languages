# Can another site restore a Linear A sign?

Run `python linear_a/restoration/experiment.py` from the project root. The script writes the complete event ledger to results.json. This exploratory test used the pinned raw transcription only. Familiar formula examples and scholarship were inspected before scoring. The prediction for each site uses inscriptions from other sites only.

Across 60 stone-vessel records from 16 sites, mask one visible sign at a time. Keep two adjacent characters on each side, preserving word dividers and removing physical newlines. Eligible characters are U+10600 through U+10656 (an operational repertoire including *301 and *302); a divider can flank a gap but cannot fill it. Try every attested 0–3 sign completion in other sites with those exact flanks. Abstain unless all those examples agree. The search allows zero signs because the damage marker in this digital edition does not specify how many signs are missing. Missing dividers, large gaps and end damage fall outside the model.

| All eligible single-sign masks | Unique predictions | Correct | Wrong | Abstentions |
|---:|---:|---:|---:|---:|
|251|78|69|9|173|

Predictions span 25 vessels at eight sites. Most-frequent training-site sign gives 8/78 on the same covered positions. This is a weak baseline. Repeated formulae and overlapping windows make the 251 positions dependent. The result measures completion of familiar formulae in this edition. It gives no calibrated probability for an actual damaged object.

**A diagnostic failure.** Nine other vessels support WA for a masked sign on AP Za 1. The transcription has U. GORILA V p. 282 independently prints sign 10 at that position on AP Za 1 and sign 54 in the common version. This is a known real variant that unanimous parallels would erase. The conventional sound labels identify the contrast. [Published alternations table](https://diposit.ub.edu/server/api/core/bitstreams/1419cfea-e25f-44dd-9a8c-74e9836ae05e/content#page=181)

**Actual damage.** Eleven U+1076B positions had eligible flanks. Four had a unique result, all zero-width: IO Za 2 (offset 17), IO Za 9 (3 and 10), and SY Za 8 (2). The other seven had no attested candidate. For IO Za 9, multiple sites attest contiguous SA-SA-RA-ME and NA-KA-NA-SI in the corresponding local windows. The alignment reproduces an existing editorial possibility. Local damage can coexist with a complete expected sequence. Physical gap width cannot be inferred from these matches; preserve the marks. The assay supplied no new nonempty restoration on a damaged vessel. [Published discussion of IO Za 9](https://davidtsiokos.com/wp-content/uploads/2023/05/A-Fragmentary-Libation-Table-in-Linear-A-rom-Petsophas.pdf)

The next discriminating test is to predict a damaged reading with alternatives recorded, then score it against a withheld photograph or new edition in which the trace is legible. A shared transcription used by two websites supplies one witness.
