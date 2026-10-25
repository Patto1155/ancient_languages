# Rongorongo initial experiment — 24 October 2026

**Result: the fixed exact-context test did not support a broadly optional glyph 200. This does not refute every taxogram hypothesis. No sound value or translation was recovered.** The useful positive result is a reproducible demonstration that corpus normalisation changes which units are being counted; it is unsafe to import the simplified stream directly into a lunar-night model.

## Corpus and epistemic status

We used Jonas Gregorio de Souza's `rongopy`, commit `f7f6e80de273d756f68215b351c05df986e1fa70`, specifically the Barthel-numbered `ga_lstm/tablets/tablets.json`. This snapshot contains **13 artifacts and 230 lines**, not all known objects. It retains line labels, glyph compounds, variant suffixes, uncertain signs, and damage markers. The package preserves the exact input and SHA-256 hashes in `snapshot/` and `provenance.json`.

The repository describes its corpus and revised sign catalogues, but does not supply a critical apparatus linking every encoded glyph to a particular photograph or edition state. This is a derivative computational corpus, not a newly verified critical edition. `horley_parallels.csv` supplies exemplar passages; it is not a complete table of aligned variants and was not treated as one. Upstream GPL-3.0 is retained; exact underlying inscription-transcription/edition rights remain to be clarified before public dataset republication. No paid corpus scans or figure reproductions are included.

The prewritten `protocol.json` freezes a hypothesis already proposed in scholarship: **glyph 200 is disproportionately inserted/omitted in otherwise matching contexts**. A/B served as development material, other artifacts as computationally withheld material, with H/P/Q treated as one copy family. This is not blind decipherment: scholars and the language model may already know these texts, and Mamari was inspected during reconnaissance. No mapping was fitted, no training was performed, and no parameter was selected using the scored results. This is a paired structural comparison, not a predictive generalization holdout: matching passages necessarily occur on both sides of the comparison. Exact repeated contexts are one scoring group, H/P/Q are one artifact family, and no independent-sample confidence claim is made for overlapping or related contexts. A future learned decomposition must keep entire related passage families within one train/test partition.

## What ran

For every possible slot, preserve three components on the left and three on the right. Find an otherwise identical zero-interior slot in a text from the opposite development/withheld partition and a different copy family. Count distinct flank-context types, not all pairwise copies. Record all coordinates. A sign needs at least 20 eligible center occurrences for the exploratory all-sign ranking.

The primary representation separates explicit Barthel components and applies the repository's fixed `horley_encoding` map. Strict mode treats a compound containing `?`, `!`, or `000` as an opaque boundary; unknown map outputs remain boundaries. It never bridges a boundary. Lines remain separate, so this deliberately misses parallels spanning line breaks. Sensitivities retain numeric Barthel components, retain whole glyph molecules, allow uncertain forms, or use two/four flank components. Colon order follows the upstream `clean_char` reversal rule; dot components are expanded in order.

Controls: 999 frequency-preserving permutations of labels among the observed center slots, 99 within-line shuffles preserving damage positions and per-line sign counts, and a synthetic label-cipher control with deliberately optional markers. Max-T compares 200's frequency-normalized rate against the maximum over every scored sign for each permutation; exploratory inventory searching cannot silently become a single-sign p-value. All alternatives and null values are saved.

**Protocol wording discrepancy:** `protocol.success` mistakenly says “site/line-block-preserving label-permutation.” Its detailed `controls.frequency_control` correctly specified **global center-label permutation**, and that is what ran. The frozen protocol has not been silently rewritten. The separate token shuffle is within each line. The label control is a conditional randomization of center-label association, not a fully consistent shuffled inscription: a token can participate as a flank in another slot. This control does not establish a general generative model of writing. The negative result does not depend on calling it one.

## Results

| Encoding | Damage | Flank width each side | Eligible 200 centers | Distinct optional contexts for 200 | Label/max-T p |
|---|---|---:|---:|---:|---:|
| Horley components, primary | strict | 3 | 645 | **0** | 1.000 / 1.000 |
| Numeric Barthel components | strict | 3 | 183 | 0 | 1.000 / 1.000 |
| Horley components | permissive | 3 | 776 | 0 | 1.000 / 1.000 |
| Horley components | strict | 2 | 664 | 1 | 1.000 / 1.000 |
| Horley components | strict | 4 | 588 | 0 | 1.000 / 1.000 |
| Whole Barthel glyph molecules | strict | 3 | 43 | 0 | 1.000 / 1.000 |

The width-two hit is Ca9 (raw hyphen-molecule index 19, zero-based; glyph `200`) against Ab6, with flanks `2 2 _ 10 200`; an apparent omitted 200 occurs within a repetitive numeric-looking context containing another 200, rather than a securely identified parallel passage. Within-line shuffles average **1.101** such contexts at width two. The confirmatory criterion required at least three contexts spanning two withheld families; this fails it. A p-value of 1.0 means no measured enrichment, not proof that every optional-marker interpretation is false.

The synthetic control recovered all **80/80** deliberately optional-marker contexts, while no other sign had an optional context. That validates the assay on its own narrow insertion model, not on allography, complex ligatures, historical languages, or actual decipherment.

At width three the exploratory ranking finds two contexts for sign 15 and one each for 451, 10 and 6. The 15 examples both concern A's initial repetitive passage versus P, hence they are not two independent textual discoveries. They are neither a tested reading nor grounds to replace 200 with a new “determinative.” Context overlap and related passages are retained in output; no independence-based confidence interval is claimed.

## Transcription/model audit and Mamari

A full strict count, including tokens ineligible as centers, gives:

| Representation | Retained tokens | Inventory | 200 tokens |
|---|---:|---:|---:|
| Whole glyph molecules, suffix-sensitive | 8,079 | 2,700 | 67 |
| Numeric explicit Barthel components | 10,896 | 561 | 244 |
| Fixed Horley components | 12,364 | 127 | 859 |

Many normalized 200s are generated by decomposing other numbered glyphs. The 859 count is not 859 visibly free-standing glyph 200s. Increasing 200 frequency by normalisation is not independent evidence that 200 is a common particle or syllable.

More seriously for a calendar experiment, the fixed Horley dictionary maps `40`, `41`, `42`, and `43` all to `40`. In this snapshot Ca6–8 contains **23 literal numeric 40 components and 15 numeric 41 components**, producing **38 normalized 40s**; adding Ca9 gives 41 normalized 40s. These are label counts under a derivative encoding, not a count of visible lunar-night signs. They cannot establish “thirty nights,” nor can their disagreement with a modern edition invalidate the calendar hypothesis. A current critical drawing may recognize integrated crescents or revise these earlier readings.

Valério's 2024 chapter discusses 27 right-facing crescents and the separate role of reversed crescents, a 6-then-5 arrangement reminiscent of the Kokore nights, and the boundaries of the passage. His morphographic/logo-phonetic proposal competes with syllabic and numerical models. The transcription audit shows why an orientation-merging stream cannot fairly distinguish those explanations. A calendar is a plausible domain identification; it is not a complete bilingual or sound-value key. Modern Rapanui, historical oral lists and related Eastern Polynesian evidence must be considered with contact history and variation, rather than selecting whichever oral version fits best.

## Edition/image checks and limits

Read the full author-uploaded chapter text and its published figure captions on ResearchGate; the main OUP endpoint failed and the Horley 2011 OpenEdition page returned a bot wall. The old Kohaumotu Mamari pages timed out. ResearchGate's direct figure download eventually returned a web image reference, but no local inspectable pixel image was obtained by this investigator; **no visual collation against the artifact or drawing is claimed**. The lead investigator may independently obtain/inspect that drawing. Therefore the strongest results have been checked against raw encoded line strings and the chapter's critical discussion, not verified against the wooden tablet.

## Strongest surviving hypothesis and next discriminating experiment

Surviving: sign choices and ligatures are structured, but **graphical decomposition is not the same as linguistic segmentation**. The fixed simple optional-200 model gains no support here. Broader conditional allography/ligature or mixed logo-phonetic accounts remain possible. No assignment such as 200 = a, 6 = a, 40 = a particular spoken night-name is established by this experiment. No language-affiliation result is offered.

Next: create a photograph-linked alignment of a small number of externally documented parallel passage families, preserving 40/41 orientation and compound membership. Freeze one explicit decomposition rule using some families, and test its predictions on wholly withheld families. Compare (a) atomic compounds, (b) proposed component expansion and (c) morphographic/optional-classifier models with penalties for exceptions and arbitrary reordering. For Mamari, first reconcile the 23/27 crescent discrepancy against a modern edition; only then score all documented Rapanui oral calendar variants, withholding an entire list tradition and using order-shuffled oral lists and non-calendar passages as controls. Do not optimize the count to thirty.

## Reproduce

Python 3 standard library only, no network after extraction:

```bash
python experiment.py
python audit.py
```

Run inside this folder or pass the absolute script paths; paths resolve relative to the script. `results.json` includes every permutation value, sensitivity, ranking and candidate coordinate. `normalized_lines.tsv` exposes each exact token stream; `audit.json` and `provenance.json` preserve counts and input fingerprints. `protocol.json` preserves the original frozen decision rule including the disclosed wording discrepancy. `SEARCH_LOG.md` records access failures and investigated alternatives.
