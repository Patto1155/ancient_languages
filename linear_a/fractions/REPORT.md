# Follow-up: recover fraction values from raw glyph equations

## Actual result

We removed the conventional numerical readings of fraction signs from the input and solved exact equations using raw glyph identities and known integer numerals. The straightforward account-scope models do **not** produce an independently validated fraction decipherment.

The useful result is a **non-circular diagnostic**: the same whole-account assumptions that recover a plausible half-sign from HT104 force implausible/impossible fraction values on other tablets. The exact bad value changes between the explorer's two raw-text representations. This exposes an account-scope/transcription problem; it does not establish a new value for any sign.

## Frozen input and models

`PROTOCOL.md` predates outcome calculation for this follow-up. It explicitly records earlier familiarity with HT104 and other discussed examples. This is not blind. The script reads raw `words`, original metadata and integer glyph identities only. It never reads `transliteratedWords` or their fraction values. Integer values derive from Unicode Aegean numerals; each distinct raw fraction glyph is an unknown rational variable. Composite encoded glyph JE is initially a distinct variable, not decomposed into J+E. Adjacent multiple fraction glyphs are assumed additive; this is a further model assumption, not a discovered orthographic rule.

Two rules were fixed before scoring:

- **M0:** sum quantities since the previous explicit KU-RO quantity, starting at the face beginning otherwise.
- **M1:** additionally reset at an explicit KI-RO marker, motivated by already-inspected HT88.

Neither rule omits arbitrary entries or joins ordinary subtotal accounts across faces. Damaged numerical tokens/total markers and standalone unreadable tokens exclude a scope. Recognisable damaged labels are permitted, so scope completeness is not guaranteed. Each rejected candidate is retained in the JSON audit.

## Exact raw equations

Both M0 and M1 retain37 candidate scopes, three eligible fraction-bearing equations and eleven integer-only diagnostic equations. All three fractional cases are from Haghia Triada. Six distinct unknown fraction glyphs appear; the algebra has rank3 and three free variables.

| Tablet | Raw `words` equation | Consequence |
|---|---|---|
| HT104 | 2J = 1 | J = ½, conditional on correct account scope and total |
| HT9a | 2J + E = 2 | Combining HT104 forces E = 1 |
| HT123+124b | JE + J + L2 + A + E + F = −7 | No solution with all glyph values strictly positive |

The letters above are conventional inventory names for raw glyph identities, not pronunciation or numerical input. Full codepoints, raw tokens, integer components and signed coefficients are in `results.json`.

The system is **algebraically consistent over unrestricted rationals**, but not a viable model of positive proper fractions. A negative sum of six positive quantities is impossible. Independently, if every fraction glyph has a value strictly between0 and1, E=1 is outside the allowed interval. The lead checked available GORILA-derived facsimiles: no independently justified numeral emendation was adopted. HT123+124b contains mixed categories and visible central damage, reinforcing that intact-looking individual numeral tokens do not establish a complete additive account.

M0 closes6/11 integer accounts. M1 closes7/11; the only improvement is the already-known HT88 case, where KI-RO marks the beginning of a six-entry section. Thus M1's improvement is not independent validation of a new lexical reading.

## Difficult validation

Leaving each whole base-tablet group out produces **zero uniquely predictable held-out fraction equations**. HT104's half-sign anchor alone also predicts none of the other complete equations: new fraction variables remain. Therefore we have not demonstrated that a newly inferred fraction value generalises across independent accounts.

We shuffled fraction glyph identities across occurrence slots, preserving their global frequencies, signs of entry-versus-total positions and all integer quantities. All1000 shuffled systems are also algebraically consistent with rank3; all1000 retain an obvious positive-value impossibility. Mere rank or unrestricted algebraic consistency is completely non-discriminative here. We do not report a decipherment probability from it.

Synthetic raw inscriptions pass the same parser and exact algebra: they recover J=½ and E=¼, predict every left-out synthetic account, and flag an intentionally corrupted total as inconsistent. This validates implementation on the specified additive toy system, not the historical scope assumptions.

## Representation sensitivity: a material provenance finding

The explorer's `words` and continuous `transcription` fields are not interchangeable. In HT9a, the `words` total uses a single encoded JE glyph; the continuous transcription uses adjacent J and E. We froze and ran a separate, explicitly posthoc retokenisation of the continuous field (`RAW_STREAM_SENSITIVITY.md`).

Under both scope rules it retains HT9a and HT104; HT123+124b is excluded because standalone damage is exposed. Its equations are:

- HT104: 2J=1.
- HT9a: JE+J=2.

These force J=½ and JE=3/2. Thus the exact pathological proposed value changes with transcription/segmentation, while the failure of the proper-fraction model remains. **Neither E=1 nor JE=3/2 is proposed as a true reading.** Treating editorially normalised tokens as unmediated original evidence would manufacture false certainty.

## Grand-total holdout attempt

As a separate follow-up, exact raw PO-TO-KU-RO occurs on HT122b and HT131b. HT122 was already known. Before inspecting HT131's quantities, `GRAND_TOTAL_PROTOCOL.md` fixed:

- G0: add explicit KU-RO subtotals across the physical tablet's faces.
- G1: also add ordinary entries written after each face's last subtotal.

For known HT122, G0 gives31+65=96 against97. G1 gives31+1+65=97. The trailing1 is included by a fixed positional rule, not by subset search. The sole prospective tablet, HT131, has no explicit KU-RO component subtotals and a damaged grand-total quantity containing a fraction. It supplies **zero eligible independent replications**. The familiar aggregate interpretation is not newly validated by this test.

## What survives and what failed

- **Conditional known value:** HT104 alone forces J=½ if its three entries comprise the stated total. This was recovered without reading conventional fraction values, but is not a new scholarly reading.
- **Rejected under positive/proper-fraction assumptions:** globally recover fraction values by summing every numeral in our two automatically delimited account scopes.
- **Failed validation:** unrestricted linear-system consistency; it also occurs in every shuffled control.
- **No independent validation available:** generalising J through these complete equations, or grand-total G1 from HT122 to HT131.
- **No result about:** sounds, morphology, word translations or language family.

The best next experiment is to annotate **which quantities share a commodity and account scope**, preserving damage and layout from reliable editions, before solving any equations. Freeze that model on some tablets and evaluate on other whole tablets. The present negative certificates identify exactly where the automatic model needs independent historical evidence; they must not be repaired by guessed translations.

## Reproduce

From this directory, Python3 stdlib only:

```sh
python experiment.py
python representation_sensitivity.py
python grand_totals.py
```

Parent `corpus_snapshot.json` is the required input. Its SHA256 is recorded in `results.json`. No conventional fraction values or proposed translations enter these computations. Rights and provenance follow the parent `source_manifest.json`; source photographs were inspected separately by the lead and are not silently relicensed here.
