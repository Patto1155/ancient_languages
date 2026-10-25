# Raw fraction constraints: frozen follow-up protocol

2026-10-24. Follow-up after the initial account replication. It is not blind: HT104, HT9a, HT9b, HT13, HT88, HT102, HT119 and HT122 were already discussed. No conventional fraction numerical labels are to be read by this experiment. HT104 is a known discovery anchor; other previously discussed cases are not novel validation.

Input: only raw `words`, raw `transcription`, physical record name/site/support and exact raw marker strings: KU-RO=𐙂𐘁, KI-RO=𐘸𐘁, PO-TO-KU-RO=𐘊𐘄𐙂𐘁. Raw marker identities are conventional assumptions, not phonetic deductions. Integer glyph values come from Unicode Aegean numerals U+10107–U+10133, not source Arabic numeral fields. Every distinct glyph U+10740–U+10755 is a separate unknown fraction variable; do not assume composite fraction signs are additive decompositions of other signs.

Quantity groups: consecutive raw quantity tokens within a displayed parsed entry, comprising known integer/fraction glyphs, optionally damaged. Newline and nonnumeric tokens end a group. Any unknown codepoint within an otherwise numeric-looking token makes that quantity uncertain. Fully unreadable nonquantity tokens inside a scope are unresolved possible entries and also exclude it, unless embedded in a readable heading label. Marker followed by the next quantity group gives a candidate total; intervening commodity labels are retained in audit. At least2 preceding quantity groups required. Uncertain quantity or relevant marker excludes equation. Header-label uncertainty is allowed; all raw scopes are printed for review.

Competing scope models fixed in advance:

- M0: quantities since the preceding KU-RO quantity on the same face (or face beginning) form the next account. The preceding total is excluded. No arbitrary entry omissions.
- M1: same, but an explicit KI-RO marker resets the scope to immediately after that marker. This is a structural alternative motivated by already-inspected HT88; it is not a learned lexical translation of KI-RO.

Do not join faces for ordinary subtotals, select subsets to force equality, delete WI, or adjust integers to repair mismatches. Reject candidate scopes containing other total markers (PO-TO-KU-RO) to avoid mixed-level accounts. Equations including fractions are the primary raw-fraction analysis; integer-only equations are diagnostic checks of scope model adequacy.

For each eligible equation write signed glyph coefficients A and integer residual b exactly, then exact rational row reduction. Report unique values, rank, free variables, and inconsistent rows; do not suppress inconsistent accounts. Display unrestricted algebraic solutions and whether inferred variables lie strictly between0 and1. No positivity-constrained cherry-picking among equation subsets.

Leave one entire base-tablet group out: solve remaining fractional equations only if globally consistent; predict held-out equations only if their linear combination is uniquely determined by training equations. Report error or inability to predict, including previously known material. No near-duplicate tablets are counted as independent replicates. For a deliberately easy known-anchor view, report which other equations are predicted by HT104's raw constraint2J=1, without changing full-model results. Shuffle fraction glyph identities independently at each occurrence (global renaming is uninformative), preserving occurrence counts and integer quantities, 1000seeded controls. Test whether full-system consistency and held-out predictability beat this control; if real system inconsistent, do not claim success. Synthetic accounts must pass the same raw parser and algebra, and intentional corrupted totals must be flagged. Seed20261024.

If neither model supports cross-tablet fraction prediction, conclude that scope/transcription/coverage prevents recovery; examine grand-total composition as a separately labelled descriptive follow-up, not a rescued primary result.
