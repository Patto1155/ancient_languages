# Rongorongo: attempted equivalence generalization

**No learned sign-equivalence rule qualified for withheld testing under the frozen support threshold.** This is an actual failure of the chosen narrow discovery method on this corpus snapshot, rather than a successful decipherment or a rejection of all proposed sign decompositions.

## Frozen question and data

Could fixed 1↔1 or 1↔2 relationships found in the H/P/Q copy family predict new parallel contexts elsewhere? The input is the exact offline `../snapshot/ga_lstm/tablets/tablets.json`, 13 artifacts and 230 lines; input and protocol SHA-256 hashes are saved. The prior experiment's global Horley map is **not** used for detection, selection, scoring or controls.

Primary units are numeric Barthel glyph molecules. Explicit compounds remain physical glyph units; suffix variants are removed, orientation sign numbers retained, colon order follows the upstream convention, and uncertainty/damage ? ! 000 and parenthesized forms are boundaries. Comparison does not bridge inscription lines. Interiors have one/two molecules and at most two explicit numeric components. The same three physical glyph molecules must occur unchanged on each side. Only different H/P/Q artifacts supply discovery contrasts. A changed physical grouping of the same explicit components is bookkeeping, not a newly inferred decomposition.

Automatic candidates are restricted to equivalence of two single base codes or one code versus two ordered codes. No reordering, recursive rules, omitted extra glyphs, exceptional cases or site-specific mappings are allowed. The frozen threshold requires at least **two distinct nonoverlapping discovery contexts**, with deterministic ranking and a cap of ten rules. `learned_rules.json` was written before evaluation.

Evaluation uses only other artifacts. Any context sharing a four-glyph run or edit distance <=2 to an HPQ seven/eight-glyph window is excluded to prevent familiar copied passages from becoming evidence of generalization. Retained contexts are joined into families if expanded occurrences overlap on any artifact or share a four-glyph run. Each connected family counts once. A strong result would require at least two families, two artifact-pair types, positive support after a one-/two-rule complexity cost, and max-T p<=.05 against frequency-/length-matched randomized mappings. Exact-variant and explicit-component streams were specified as sensitivity checks. This is computational withholding; it is not a blind historical reading.

## What happened

| Stage | Whole-molecule primary | Explicit-component exploratory discovery |
|---|---:|---:|
| HPQ contrast contexts | 10 | 26 |
| Candidate rules | 11 | 27 |
| Candidates with >=2 nonoverlapping contexts | **0** | **0** |
| Qualified frozen rule set | empty | empty |

All 11 primary candidates are listed below. Each has exactly **one** context, even where multiple copies of the same context occur.

| One-context candidate | Development example |
|---|---|
| 21 ~ 2 | Pr2 `21e` / Hr2 `2a` |
| 290 ~ 280 | Pr6 `290` / Hr7 `280` |
| 356 ~ 316 | Qv5 `316bs` / Pv4 `356` |
| 464 ~ 309 | Pv8 `464c` / Hv7 `309a` |
| 607 ~ 307 | Pr3 `307` / Hr3 `607a` |
| 630 ~ 430 | Qr3 `630c` / Hr3 `430c` |
| 110 ~ 59.141 | Qr5 `110a` / Hr5 `141h:59x` |
| 13 ~ 59.141 | Qr5 `13` / Hr5 `141h:59x` |
| 216 ~ 214.214 | Pr6 `214-214` / Hr7 `216s` |
| 551 ~ 8.386 | Qr5 `551d` / Pr5 `386:8` |
| 551 ~ 8.61 | Qr5 `551d` / Pr5 `8.61` |

These are **candidate structural correspondences**, not established sign equations or phonetic readings. For example, `216 ~ 214.214` says that two sequences share the chosen flanks in this machine transcription; it does not establish that sign216 is graphically or linguistically composed of two214s. The two competing right sides for551 and two left sides for59.141 warn against cherry-picking a single attractive relation.

For the targeted future216 collation, zero-based **raw hyphen-molecule** coordinates are Pr6 indices38–39 (`214-214`) versus Hr7 index8 (`216s`). Corresponding literal contexts are:

```text
Pr6: 2a-40-50-[214-214]-1a-366.76t-200.200
Hr7: 2-40-50-[216s]-1a-366.76t-200.200
```

The integer/suffix normalization makes the leftmost2a/2 match. This record is sufficient to locate the claim in an edition, without silently pretending it has been visually verified.

The non-HPQ primary whole-molecule comparison pool retained **zero contrast contexts** after conservative HPQ similarity exclusion. The exact-variant pool also retained zero. The explicit-component pool retained **11 contrast contexts in three connected families**, but the frozen primary rule set was empty, so these did not become successful predictions. No selected-rule p-values exist; it would be misleading to report a significance test of an empty model as evidence for identity or against equivalence.

We ran the specified 999 randomized-mapping and 99 within-line shuffle loops. With no selected rules they are vacuous for the real corpus and cannot rescue inference. The synthetic control provides an independently implemented useful check: five H/P training contexts containing a deliberately planted300↔10.20 rule led to recovery in **three new evaluation families**, with complexity-penalized support1. This checks that the parser, selection, holdout exclusion and family grouping can pass a real planted rule; it does not demonstrate that a real undeciphered script is identifiable. The synthetic RHS frequency-matched alternative pool is small, so no claim of significant decipherment follows from the positive control.

After this failure the lead authorized the explicitly logged component-stream discovery check. It used the unchanged width/support thresholds and found no qualifying rule either. `COMPONENT_EXPLORATION.md` discloses that the size of that evaluation pool was already known, and that no individual evaluation rule outcomes were used to choose hypotheses. It does not replace the failed primary analysis.

## Interpretation, tempting claims and next experiment

The strongest surviving conclusion is methodological: **this particular exact-flank assay lacks enough independent recurring training contrasts to learn a supported rewrite rule**, even with the H/P/Q copy family. Removing the support threshold would yield a catalogue of one-off substitutions, exactly the flexibility the experiment was designed to penalize. We did not lower it.

The one-context216↔214.214 correspondence is a useful target for a future photograph/edition check because it directly contrasts one physical glyph with two consecutive glyphs. It has no evidential support outside that one contextual event here. The competing551 expansions particularly fail to license a fixed decomposition. Broader allography, grammatical substitution, copied-text variation, omissions and erroneous transcription remain alternatives.

The next useful experiment should acquire externally edited parallel alignments and their photographs/tracings, rather than relax anchors until something passes. A frozen monotone alignment model can allow a bounded number of neighboring variations and use longer passage context, while entire related-passage families remain in one partition. It should then ask whether a rule inferred from H/P/Q correctly predicts another *independent* passage family, with atomic-compound versus component models and an explicit cost for each additional equivalence. Lines should be handled as layout, not presumed linguistic boundaries. A critical-edition collation could either confirm the proposed physical decomposition of216 or reject it immediately. No original-image check was completed in this follow-up; raw encoded positions and the exact source snapshot are preserved.

## Reproduce

Python3 standard library, no network:

```bash
python experiment.py
python component_exploration.py
```

`protocol.json` is the original frozen primary design. `learned_rules.json` contains every discovered candidate and its raw coordinates. `results.json` includes each representation, filtering counts, all surviving test contrasts, controls and the synthetic result. `component_discovery.json` separately records the explicitly exploratory development-only check. No sound value, word meaning or language-family inference is claimed.
