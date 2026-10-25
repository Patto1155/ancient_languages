# Evidence round: verified positive data findings

25 October 2026 (Australia/Sydney). These findings concern computational representations. No new sound value, translation or language affiliation has been validated.

## Linear A

The investigator froze `linear_a/evidence_round2/PROTOCOL.md` before a raw numeral-versus-Arabic-field scan. It found zero mismatches in 971 clear integer pairs across 266 records, with one unaligned record excluded. A separately disclosed second scan compared numeral multisets in `words` and continuous `transcription` across all 1,721 representations. It found four discrepancies, forming two conserving pairs. The lead independently implemented the scan and checked GORILA I photographs, facsimiles and normalized editions:

- HT61 has extra material corresponding to HT62[+]73 line 2 (15 plus a fraction mark, and 4). HT61 itself ends in 6 and lower lines are vacant in the edition (printed pp.114-117).
- HT135b has an extra entry ending in 30, which belongs to HT136a line 2. HT135b itself ends in 2; HT136a line 3 has 23 (printed pp.230-233).

The separate ownership-only derivative resolves all four numeral-inventory discrepancies while preserving every non-newline code point globally. These diagnostic integer sums are not account totals. Physical line breaks are not restored. AB021F in the moved span differs from AB022F in HT136a's word list; no sign substitution was made. A discrepancy count of zero does not certify the other records. The two modern boundary defects are supported; their original production mechanism is not known.

The ancient readings are already in GORILA. The findings are newly documented in this investigation for the pinned digital corpus, not new readings of inscriptions. Existing public issue #6 reports other errors; its checked body does not name these two pairs. Search-engine queries for the affected pairs and corpus names were not exhaustive evidence of priority. No universal novelty claim is made. Earlier HT9a/HT13/HT119 arithmetic anomalies are established in previous scholarship and were excluded from these new-findings PDFs.

## Rongorongo

Horley 2007 p.27 Fig.2 compares Bv4 and Sa5 expanded graphic compounds and proposes order 001-009-005 for compact 001.009:005. The upstream `clean_char` function demonstrably gives 1-5-9. The lead's initial normalization inherited this mismatch. A source-selected retrospective audit enumerates every exact compact type in the pinned tablet snapshot: 12 occurrences across A/P/R, 11 without explicit ?/! markers. Swapping only that order conserves unigrams but changes complete-line bigrams; 1-9 and 9-5 each change from 6 to 18. Complete changes and raw hyphen positions are recorded.

This verifies a mismatch between a published structural interpretation and a computational serialization. Horley's proposed order is not new. All compact occurrences have not been collated against original photographs. Both ordered paths should be retained, rather than declaring a universal reversal bug for all colon ligatures. The exact compact type occurs in zero rows of `horley_parallels.csv`, so no effect on its published seq2seq experiments was established. There is no p-value or held-out linguistic validation; the synthetic token check tests serialization only. A guessed Hr7 lozenge position was not verified and was excluded from the final findings.

## Search and validation log

Exactly two investigators were used in the broader investigation, with no recursive delegation. Round-2 Linear A work progressed from the zero-mismatch clear-integer scan to the all-record field-inventory scan. Round-2 Rongorongo visual work obtained Horley 2005/2007/2010 primary PDFs. The lead discarded 216~214.214 as new because the map already equates their component strings; Horley 2010 also discusses the related passage. The selected delimiter audit arose from reading Horley 2007, after exploratory candidates were known. It is not preregistered, blind or a new decipherment.

Validation: both investigator numeral scripts and the independent lead audit completed. Frozen inputs were not edited. Exact conservation and post-move inventory assertions passed. Two PDFs were generated, rendered and visually inspected: Linear A 3 pages; Rongorongo 2 pages. The prior expensive permutation experiments were not repeated because no change to their frozen pipelines was made; their existing results are preserved and explicitly superseded only as to the newly identified serialization sensitivity. The new order alternative has not been substituted into those old experiment results.

## Reproduce and continue

Run `python lead_evidence_audit.py` from this folder; Python standard library is sufficient. All original inputs remain in their existing paths. It generates `evidence_results/linear_a_verification.json`, the exact ownership moves, a corrected derivative, and `rongorongo_serialization_audit.json`. Use `python build_evidence_pdfs.py /chosen/output/directory` to recreate both PDFs from the bundled source crops (requires reportlab and Pillow). See `evidence_figures/provenance.json` for source/page/crop coordinates and rights cautions. Full copyrighted editions are not included. See the accompanying handover prompt for the next scientifically discriminating experiments and previous dead ends.
