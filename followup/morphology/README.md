# Does the last sign predict an intervening group?

From the repository root run

    python3 followup/morphology/test_position.py > followup/morphology/results.json

For a separate ZA-only score use the same script with `--za`. ZA was excluded throughout development. Training always uses HT1 through HT84.

On tablets with at least two numeric tokens (decimal or containing ⁄, possibly parts of one amount), take clear hyphenated labels except KU-RO, PO-TO-KU-RO and KI-RO. Ignore newlines and 𐄁. Score an immediate number against an immediate sign group with a number somewhere later on that face. Skip other neighbors. This measures segmented adjacency and can cross entries. The stem is simply everything before the final hyphen. Neither the labels nor the split establish pronunciation, word classes or morphemes.

Exploratory hypothesis focused on -TE. After inspecting training counts, use all endings with at least four examples and a strict majority before sign groups (DU, PA, RA₂, SE, TE). Otherwise predict an immediate number, the training majority. Test on remaining tablets, excluding every training stem. Both faces stay together, HT94 and HT100 share a test group, and exact duplicate token sequences collapse. Repeated entries within groups still count. Scribes and related lists can recur. This is an internal check, with some records familiar from earlier studies.

The training gain (175 vs 158 correct of 241) disappeared on test (124 vs 126 of 217). Giving each of 178 test stems equal weight gives 56.65% vs 56.93%. For -TE alone 3/4 training cases and 7/15 test cases precede another group. HT87 MA-KA-RI-TE precedes PI-TA-KE-SI. HT86a MI-NU-TE precedes 20, HT95a/b each have 10, and HT106 has CYP after that same label. Even RA₂'s 9/9 training cases include seven SA-RA₂ and leave just one unseen test stem. No transferable positional rule established.

Input is the local corrected ownership derivative of the [Linear A explorer](https://github.com/mwenge/lineara.xyz). Results use its segmented order without additional editorial changes.
