# Ten investigations from checkpoint 22bddf1

The [Rongorongo lead follow-up](LEADS.md) compares the two delimiter encodings and records the Ma2 passage witness with its edition history.

The aim is to predict structure before assigning sounds or meanings. These are exploratory results new to this checkout. No priority claim, decipherment or fresh reading of an artifact is implied. I reran the lead audit, inspected the earlier results and searched for contrary examples. The original snapshots remain intact.

## Results

1. **Resolve the open HT136a sign.** Use AB021F for the entry beside 30 in a SigLA-aligned word list. HT132 beside 27 has the same discrepancy. Both continuous forms agree with SigLA, including its F annotation. I checked the normalized entries in [GORILA I](https://github.com/mwenge/lineara.xyz/blob/9c81beba669a4ffec3f5b29d4e7748d02c060eff/papers/GORILA-Vol1.pdf) pp. 229 and 233 (PDF 265 and 269). The scan locates the entries, SigLA provides the catalogue IDs. [Scribi e pastori](https://www.academia.edu/44964264/Scribi_e_pastori) independently discusses the sheep classification and amounts. The underlying interpretation is established scholarship.

2. **Repair the class of conflicts without a global swap.** After the existing ownership fixes, select every record with a Unicode AB021 or AB022 sign, including F/M variants, in either field. Compare ordered subsequences of those signs. Of 42 records, nine differ. All 13 disputed positions agree with the continuous field in [SigLA](https://sigla.phis.me/). Twelve go from 22 to 21, one (KH6) goes the other way. ZA22 alone needs three F and one M changes. PH(?)31b keeps its earlier 22 signs and changes the final 22M. See proposals.json for zero-based word indices and exact before/after pairs (glyph string, conventional label). Apply only to a derivative after checking both before values. The crosswalk removes spaces and the PH(?) uncertainty marker for lookup only. The signs.json file reports all cases. Five lack an exact key, six have agreeing local fields but conflicting SigLA annotations (HT20, HT38, HT64, KN28a, KNWc29, PHWc44). Leave these unresolved. Catalogue agreement across related editions is not independent ancient evidence. No numerical conclusions follow.

3. **Recover HT10a's insertion order.** [GORILA I](https://github.com/mwenge/lineara.xyz/blob/9c81beba669a4ffec3f5b29d4e7748d02c060eff/papers/GORILA-Vol1.pdf) p. 21 (PDF 57) shows supplementary line 2a above 2 and places it after 2 in the analytical list. Moving U-*325-ZA 4 from offset 6 to 12 (zero-based after removal, signs, fractions and integers retained) uniquely reconciles the streams for that entry. Keep it after DA-RE 16 J and before *301 6 for account analysis. Keep both occurrences of U-*325-ZA, the later one has 14. Physical order remains useful for layout.

4. **Separate direction from substitution at Phaistos.** Across all records exactly PH13c, PH14a and PH14b have unequal base-sign strings that become identical on reversal (U+10600–1073F only). SigLA annotation order agrees with the word side for all three, respectively 4–79, 57–304–30 and 8–73. Use that orientation for SigLA comparisons. PH12a and PH13a fail this simple reversal test. No universal writing direction follows.

5. **Identify the single passage behind the Rongorongo successes.** At width two all three correct predictions outside the defined groups are reciprocal matches for 700 on Ra5, Ev6 and Hv12. Inspecting every clear 4–522 prefix gives seven hits. Bv12 and Gr2 write the following 700.600 compactly, the three above separate it, and Kr3 has 700.400. The existing Horley map already sends 400 to 600. All six then give 700–600–59. Aa4 gives 80–4–660 and disproves a universal continuation. Treat the six as one passage for evaluation. See passage.json and the [G/K comparison](https://www.garshin.ru/linguistics/scripts/rongo/corpus/g-k-comparison.htm). This is a grouping result, no new allograph.

6. **Measure the cost of losing parallel witnesses.** Mask each whole hyphen unit, require exact numeric flanks on both sides and unanimous clear witnesses from other lines. At width three, Qr3 index 25 predicts 205 from Hr3 and Hr8 index 5 predicts 5.10 from Qr7 and Pr7, consistent with the already tentative labels. Clear targets score 85/102. Exclude the same artifact and group HPQ and GK before computing unanimity and there are zero eligible width-three targets. At width two 237/307 becomes 3/9, only four distinct contexts outside groups. Reciprocal hits are dependent. No basis for restoring missing signs from this alone.

## Four discriminating next tests

7. **Hold out a ritual site.** On stone vessels predict SI-RU-TE after I-PI-NA-MA, comparing a fixed pair with a variable closing slot. APZa2 supplies a competing continuation. Score by site and keep TLZa1's damaged continuous ending separate from the segmented text. Use [the TL Za 1 record](https://lineara.eu/documents/TL-Za-1/) as an edition check. These examples are development data.
8. **Predict list order without quantities.** Test whether CYP followed by NI predicts VIN better than NI alone. Group HT94a/HT100 as possible near-copies, hold out scribes, and score both missing and reversed continuations. Stop if the advantage disappears outside that template.
9. **Test Rongorongo joining separately from order.** Pr1 has 1.9:5 where related Hr1 has 1a-9:5k. This isolates the first boundary while leaving 9:5 unresolved. Search other families for fully separated forms and compare both orders. [Horley 2007](https://doczz.net/doc/2709032/structural-analysis-of-rongorongo-inscriptions) motivated the example, so exclude the source comparison from scoring.
10. **Benchmark order recovery on a known script.** Mask whole Linear B entries in comparable administrative lists, split by archive, and test physical versus editorial order against a frequency baseline. Require improvement on unseen tablets before transferring the test. No Linear B evaluation has run.

## Reproduction and search log

Run from the repository root with Python 3.10+.

    python3 lead_evidence_audit.py
    python3 followup/check.py

The second command regenerates the five JSON outputs. SigLA-derived material credits Ester Salgarella and Simon Castellan, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The [rongopy](https://github.com/jgregoriods/rongopy) snapshot and mapping retain their supplied licence. The [explorer](https://github.com/mwenge/lineara.xyz) and GORILA retain their respective rights.

I inspected ritual and commodity sequences, then unequal sign strings, then AB21/22 including M and unmarked forms. I checked the HT10a and HT111b layouts. I did not resolve HT111b. In Rongorongo I inspected compact forms, tried matching split pairs with whole and flattened flanks, then masked whole units. Pair matching selected on the answer, so it is excluded from accuracy. I also tried asymmetric contexts. A five-left-only guess for Qr7's terminal gap conflicts with a related Hr8 continuation when the uncertain prior sign is admitted. No restoration proposed.

The mask files retain eligible trials and witnesses at widths 1–5. Preserve numeric component order, discard alphabetic variants and delimiter type, reject zero, damage and unusual punctuation in flanks or witnesses. No line crossing. This loses graphic distinctions. A question or exclamation mark at the target is evaluated separately from clear targets. The outside test can gain trials by removing conflicting witnesses. It does not control for every shared passage. No blind or preregistered result. Earlier permutation pipelines were unchanged and were not rerun.
