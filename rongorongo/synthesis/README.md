# Rongorongo structural studies

The three studies used the atlas at commit 5ec3fa6. The later pixel comparison challenges a proposed restoration. All results are retrospective.

* [Echo and order](echo/REPORT.md) finds four consecutive Gv06 groups that repeat their opening sign. Extending the rule left predicts 002 at CEIPP component 8 (zero-based hyphen unit 6). The [pixel comparison](../atlas/pixels/README.md) ranks the closest other-object 002 variant 235th in Barthel and 84th in Fischer. These related tracings give weak support for an intact 002. Keep the mark unknown.
* [Join alignment](joins/REPORT.md) finds a one-edge offset in the archived API groupings. Applying it in memory recovers every internal boundary on 163 of 170 aligned Staff trials. Agreement between editions cannot establish contact on the wood.
* [Combined analysis](combined/REPORT.md) reconciles the Staff tests. When either interior unit is 530 or 532, prefer it earlier. Prefer 90 later. This orders 28 of 29 selected pairs correctly, against 12 by catalogue order. It does **not** require both kinds of sign in one frame or identify a grammatical function. Two tracings of Mamari show a shape change near 152. No tested count fits an oral calendar exactly.

## Reproduction

Build the [local atlas](../atlas/README.md) first. From the repository root run the following with Python 3, Bash and GNU sha256sum.

    python3 rongorongo/tahua/check.py
    bash rongorongo/synthesis/run.sh

The runner rebuilds the echo and join studies before the combined analysis and verifies 18 local outputs against [original checksums](evidence.sha256). The generated text and TSV files stay beside each study and are ignored by Git. Use the reports for address conventions. The [staged plan](combined/PLAN.md) records which hypotheses followed inspection. The later pixel queries have separate [setup instructions](../atlas/pixels/README.md).
