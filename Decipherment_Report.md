# Rongorongo and Linear A: first computational investigation

24 October 2026 · Research checkpoint, not a decipherment claim

**Two initial experiments were completed. Neither produced a defensible new sound value or translation.** The strongest outcomes are a measured failure of a narrow Rongorongo optional-sign hypothesis, a reproducible warning about calendar-destroying normalisation, and a Linear A accounting audit that separates exact sums from scope problems, damaged material and unsupported lexical interpretations.

The work began with source and data reconnaissance, followed by exactly two investigators, one per script. The lead reviewed their methods, reran the Linear A experiment, independently decoded selected Aegean integer numerals from Unicode glyphs, and independently checked the Rongorongo exact-context result. Detailed script reports, frozen protocols, every exclusion, code, input snapshots and machine results accompany this report.

## What the labels mean

| Level | What can be established | What does not follow automatically |
|---|---|---|
| Script | Graphic repertoire and writing conventions | Identity or family of the language |
| Transliteration / sign ID | A reproducible label such as Barthel 200 or AB81–AB02 | Pronunciation |
| Functional interpretation | A group accompanies an aggregate quantity | Its exact dictionary meaning or grammar |
| Phonetic reading | Evidence for a spoken value | A translation of the surrounding inscription |
| Translation | A constrained account of expressed meaning | Validation merely because it sounds fluent |

Linear A conventionally records an unidentified language, often called Minoan; this is not an established family affiliation. Linear B was deciphered as Mycenaean Greek in 1952, but that does not make Linear A Greek. Linear A's conventional syllabic labels borrow Linear B values. Some values have additional comparative support; this experiment independently establishes none of them. Rongorongo's graphic units, ligatures and linguistic segmentation remain disputed.

## Sources and corpus decisions

**Rongorongo.** The usable computational snapshot is Jonas Gregorio de Souza's [rongopy](https://github.com/jgregoriods/rongopy), commit `f7f6e80de273d756f68215b351c05df986e1fa70`. The selected JSON has **13 artifacts, 230 lines**, not the complete surviving corpus. It preserves compounds, variant suffixes and uncertainty marks. Its provenance is derivative; we could not verify every encoded glyph against a photograph or establish a complete edition-by-edition critical apparatus. The repository's Horley-style mapping and its GPL-3.0 notice are retained. The parallel CSV contains exemplars, not all aligned witnesses.

Korovina's [2026 computational evaluation](https://aclanthology.org/2026.lt4hala-1.16.pdf) tests a simple one-sign/one-syllable model and reports strong sensitivity to transcription and reference-text genre. Its speculative stable mappings are not established readings. Valério's [2024 chapter, author-uploaded text](https://www.researchgate.net/publication/383862124_The_Rongorongo_%27Lunar_Calendar%27_of_Rapa_Nui_Easter_Island_and_the_Type_of_Script) offers a competing logo-phonetic/morphemic account. Neither result licenses treating the script as an ordinary substitution cipher.

Rapanui knowledge is part of the evidence. Historian [Cristián Moreno Pakarati](https://rapanuihistorian.substack.com/p/rongorongo-in-2023-pt-i) places the script in its local history and criticises the exclusion of Indigenous leadership from its study. Loss of literacy during the nineteenth-century catastrophe, late recording, contact-induced language change, and variation among oral calendars limit the surviving comparison material. Metoro's and Ure Vaeiko's testimony cannot simply be discarded, nor treated as a verified parallel translation. Kieviet's [Rapa Nui grammar](https://zenodo.org/records/235525) is a linguistic reference, not a plaintext key. No people were contacted in this investigation.

An additional current resource was located: Valério, Tamburini and Corazza's [2026 study of 48 Polynesian lunar calendars](https://doi.org/10.1371/journal.pone.0353287), with [code/data](https://zenodo.org/records/20702913). The downloaded archive includes four Rapanui lists. It was inspected as a next-stage resource; its phylogenetic analysis was not rerun and does not itself decipher Mamari.

**Linear A.** GORILA, Godart and Olivier's five volumes (1976–1985), supplies editions with photographs, drawings and apparatus. Its [2025 supplement RILA-S1](https://editions.efa.gr/?id=1050&kroute=publication), by Del Freo and Zurbach, reports **1,534 documents and 7,574 signs**, including material published through 2023. The supplement's full text was not inspected. [SigLA](https://sigla.phis.me/) provides contextual sign drawings, palaeographic comparison and searchable records under CC BY-NC-SA 4.0. Its [updates](https://sigla.phis.me/about.html) say all GORILA *tablets* were included by 2021 and list 2026 additions. This is not a claim to include every surviving inscription. The initial accounting experiment did not use SigLA as input. In the follow-up, the lead decoded its downloadable data for a separate source/schema check; see below.

For a runnable initial test we selected [mwenge/lineara.xyz](https://github.com/mwenge/lineara.xyz), commit `9c81beba669a4ffec3f5b29d4e7748d02c060eff`. Its README traces material to GORILA, George Douros's tabulation and John Younger's commentary. The filtered snapshot has **1,721 representations**, including faces/composites, rather than that many independent objects. All suggested-translation fields were removed before analysis. Editorial word groups and conventional fractions remain assumptions. Photographs carry École française d'Athènes rights; a code disclaimer does not establish an open licence for all underlying content.

Other useful primary work was checked: Salgarella's [introduction](https://www.repository.cam.ac.uk/items/f50c0df4-f355-4bc0-be2a-8e960b2bb5da), Corazza et al.'s [fraction study](https://cris.unibo.it/handle/11585/789546), and Thomas's [libation-formula morphology paper](https://www.finnishsyntax.co.uk/wp-content/uploads/sites/3/2022/01/Reflections_on_Morphology_in_the_Language_of_the_Linear_A_Libation_Formula.pdf). Ritual formulas provide a second foothold, but their grammatical interpretations depend on assumptions; this session selected accounting as the more directly falsifiable experiment.

## Rongorongo: optional glyph 200

**Frozen question.** Does 200 occur as an optional inserted component unusually often between otherwise identical three-component left and right contexts? Success required an enriched rate after a maximum-statistic control, at least three distinct contexts and two comparison artifact families. This tests a narrow form of optionality, not whether the sign is silent, a determinative, a syllable or a word.

The assay uses fixed Horley-style components; comparisons retain numeric Barthel components or whole compounds, vary flank width and vary uncertainty handling. Damaged compounds become opaque boundaries in strict mode. Lines are not joined across breaks. A/B form one comparison partition; H/P/Q remain in one copy family. Distinct contexts, not all duplicate witness pairs, are counted.

**This is a descriptive cross-text assay, not a trained model's family-level predictive holdout.** Known related passages occur across the comparison partitions because their optionality is being measured. There is no fitted mapping; no claim of blind decipherment or generalisation to unseen passage families is made.

| Representation / sensitivity | Flank width each side | Distinct optional-200 contexts |
|---|---:|---:|
| Horley components, strict, primary | 3 | **0** |
| Numeric Barthel components, strict | 3 | 0 |
| Horley components, uncertainty allowed | 3 | 0 |
| Horley components, strict | 2 | 1 |
| Horley components, strict | 4 | 0 |
| Whole compounds, strict | 3 | 0 |

The primary stream contains 12,364 retained components; 645 occurrences of 200 qualify as center slots. The width-two candidate is Ca9 versus Ab6, in repetitive context `2 2 _ 10 200`. Within-line shuffling produces an average **1.10** such contexts. It supplies no enrichment. The primary enrichment p is 1, which means the assay found no positive signal; it does not prove that a general determinative hypothesis is false.

Controls included 999 center-label permutations preserving label frequencies, 99 within-line token shuffles, and synthetic texts with a deliberately optional marker. The synthetic control recovered **80/80** marker contexts. This checks the narrow assay's implementation, not historical decipherment. All six variants and exploratory sign rankings are retained. A wording discrepancy in the frozen protocol is disclosed: one sentence described the label permutation as block-preserving, but its detailed specification and implementation use global center-label permutation. No statistical conclusion depends on concealing that discrepancy.

**The calendar-related result is a preprocessing diagnosis.** Under strict handling the same source yields 67 standalone suffix-sensitive `200` molecules, 244 explicitly numbered `200` components, or **859** `200` components after the Horley mapping. These are different units, not independent confirmations of frequency.

The mapping also sends `40`, `41`, `42`, `43` to `40`. In Ca6–8, the numeric component stream has **23 instances of 40 and 15 of 41**, which become **38 normalized 40s**. This merges categories relevant to crescent orientation. Whole lines are also not the same as the proposed calendar's exact boundaries. Counting normalized 40s cannot establish thirty nights—or disprove a calendar when the count is different.

**Surviving hypothesis:** Mamari remains a plausible lunar-night list, supported by specialist structural and Rapanui calendrical comparisons, but our experiment adds no night-name reading. Mixed phonetic/logographic or morphemic accounts remain live competitors. A general optional-200 rule received no support in this assay; a context-dependent version was not decisively tested.

**Next discriminating experiment:** collate a small photograph-linked set of parallel families, retain orientation and compound membership, fit one explicit decomposition rule on some whole families and test others. For Mamari, reconcile the derivative encoding with a modern drawing before matching it to every documented Rapanui list. Compare atomic-compound, syllabic-component and morphemic models with the same exception penalty; use non-calendar passages and shuffled oral lists as controls. Never tune boundaries merely to reach thirty.

## Linear A: total quantities and accounting scope

**Frozen question.** Outside development examples HT13 and HT9a/b, does a unique terminal KU-RO accompany the exact sum of all prior quantities? Require a tablet, at least two prior quantities, no nested KU-RO/KI-RO and no later account entries. Group faces and duplicate numerical templates before scoring.

The primary screen excludes uncertainty anywhere in a record. **It retained zero accounts.** This is an uninformative test, not evidence against KU-RO's established aggregate function. Prespecified relaxed screens, and a separately labelled posthoc screen that excludes uncertainty only in numeric/total tokens, expose what the data can actually support.

| Evaluation record | Sum of earlier quantities | KU-RO quantity | Observation |
|---|---:|---:|---|
| HT11b | 180 | 180 | Exact; heading damaged |
| HT85a | 66 | 66 | Exact; total and KU-RO carry raw damage marks |
| HT102 | 1,070 | 1,060 | Difference −10; one numerical group damaged |
| HT104 | 95 | 95 | Exact with two conventional halves; header uncertain |
| HT119 | 159 | 160 | Difference +1; uncertainty is in a commodity label |

Allowing uncertainty yields **2/4 integer accounts** or **3/5 including conventional fractions**. The latter conditional quantity-position null gives p≈0.00521. That number alone is misleading: considering 19 explored terminal labels and four screens gives a conservative corrected p≈**0.396**. The posthoc numeric-uncertainty screen gives **2/3**, conditional p≈0.0417; it cannot replace the frozen primary result. All retained records come from Haghia Triada. Neither cross-site generalisation nor ritual-language morphology was demonstrated.

The null keeps each account's quantity multiset and randomly distinguishes which quantity is the alleged total. Synthetic accounts passed through the same parser give **100/100** closures; randomising total position leaves **17/100**. These validate an arithmetic operation and its chance baseline, not a language-decipherment method. No Linear B experiment was run, so there is no claim that our method recovered a known script or handled Linear B spelling conventions.

The lead independently decoded raw Unicode integer signs for HT11b, HT85a, HT102 and HT119 and recovered the same sums. GORILA-derived images/facsimiles were visually inspected for HT13, HT88, HT119, HT102, HT11b and HT104 as specified in `image_checks.json`. The HT119 facsimile supports the conspicuous terminal 160; the reproduction does not by itself explain its one-unit discrepancy. These are targeted checks, not a fresh palaeographic edition.

**A useful failed interpretation.** Removing the WI-labelled 10 from HT102 produces 1,060. Younger's commentary already notes this possible accounting exclusion. It is tempting to translate WI as “absent” or “excluded.” We froze a follow-up requiring success outside HT102. The snapshot contains only two standalone WI records; the other, KH37, supplies no qualifying account. **Zero independent validation cases:** no WI meaning was established.

Development examples also resist tidy demonstrations. With conventional fractions, HT13 sums to **131**, against **130½** recorded; the first quantity area is damaged. This is already recorded in scholarly commentary and the [Mnamon edition example](https://mnamon.sns.it/index.php?id=19&lang=en&page=Esempi), not a new discovery. HT88's terminal 6 matches six unit entries in its KI-RO section rather than all earlier numbers. That illustrates why a scope-free summation rule fails.

**Surviving interpretation:** the familiar KU-RO aggregate/total function, with account scope established independently. Supporting evidence is exact arithmetic and account placement; contradictory evidence concerns a universal mechanical parser, not necessarily the sign-group's function. No new exact lexical meaning, pronunciation, affix or language affiliation is claimed. KI-RO has no structurally comparable terminal cases under our rule, so its meaning was not tested successfully.

**Next discriminating experiment:** have account sections, commodity groups, numerical damage and exclusions annotated from editions before arithmetic is evaluated. Freeze scope rules on whole tablets and test other tablets/sites. Jointly solve shared fraction constraints across independently scoped accounts; HT104 conditionally gives `2J = 1`. Test that value elsewhere without repairing damaged cases or inventing per-tablet exceptions.


## Follow-up investigation after the initial tests

We continued with more demanding attempts to recover constraints, without relaxing failed thresholds to manufacture a success.

**Rongorongo learned-equivalence test.** A new protocol inferred only fixed one-to-one or one-to-two structural correspondences from the H/P/Q witnesses, without using the global Horley map. It required at least two nonoverlapping discovery contexts before evaluating independent passage families elsewhere, with frequency/length-matched alternative mappings and a complexity cost. Whole-compound units produced **11 candidates, none supported by two contexts**. A separately logged component-unit exploration produced **27 candidates, again none qualifying**. Therefore no learned rule acquired predictive validation. The model's synthetic planted decomposition did reach three new comparison families; the real corpus failed its support requirement.

One concrete but **unvalidated** graphic candidate is worth preserving for edition collation:

```text
Pr6: 2a-40-50-[214-214]-1a-366.76t-200.200
Hr7: 2-40-50-[216s]-1a-366.76t-200.200
```

This is one contextual event, not two independent confirmations. It suggests checking whether216 relates to a doubled214, but does not establish composition, identical pronunciation or meaning. Competing one-context expansions for551 are retained too. The exact-flank method is sparse and line-boundary-sensitive; its failure does not reject allographic or ligature analyses generally. See `rongorongo/generalization/REPORT.md`.

**Linear A unknown-fraction test.** We removed conventional numerical fraction values entirely. Each raw fraction glyph became an unknown rational variable. Two fixed scope rules summed entries since the previous KU-RO, with or without an additional reset at KI-RO. Neither allowed arbitrary subset selection. Three eligible fraction equations had rank three across six variables; **zero equations were independently predictable when whole tablets were withheld**.

The useful result is an exact diagnostic of model failure:

| Raw representation | HT104 constraint | HT9a constraint | Consequence under the assumed account scopes |
|---|---|---|---|
| Tokenised `words` | 2J = 1 | 2J + E = 2 | J = ½, E = 1 |
| Continuous `transcription` | 2J = 1 | JE + J = 2 | J = ½, JE = 3/2 |

J, E and JE here are inventory labels for raw glyphs, not input numerical values or sounds. Their difference arises because one source field combines signs where the other represents adjacent signs. If every alleged fraction is strictly between zero and one, **both received representations contradict the whole-scope additive model**. The exact impossible proposed reading changes with representation. Neither E=1 nor JE=3/2 is a valid decipherment result. The lead reproduced these coefficients by direct raw-codepoint counts in `lead_followup_verify.py`, independently of the investigator's parser.

Another received equation, HT123+124b, makes six positive fraction values sum to−7, exposing incompatible scope/units or incomplete data. Its facsimile visibly contains mixed sign groups and central damage. All1,000 frequency-preserving shuffled systems are algebraically consistent over unrestricted rationals too: mere consistency would be a false success criterion. The synthetic additive control recovers its planted halves/quarters, predicts omitted toy accounts and detects an intentionally corrupted total.

A further prospective grand-total test preserved the known HT122 relation31+1+65=97, but the other available PO-TO-KU-RO tablet, HT131, lacks the required explicit component subtotals and has damaged numbers. It supplies no independent replication. See `linear_a/fractions/REPORT.md`.

**Primary data access improved.** A data-only decoder now reads SigLA's OCaml Marshal strings, checking byte length and all56,734 shared objects. Its current map contains802document entries. Selected annotation sequences corroborate **twoA707 signs in HT104 and three in HT13**. The selected annotation lists do not contain the integer numerals needed to validate sums, so this database cannot simply replace a numerical transcription. The schema interpretation is provisional, documented and limited to the checked fields. Shared GORILA ancestry means this is not independent ancient evidence. The snapshot and its derived data retain Salgarella and Castellan's CC BY-NC-SA4.0 terms.

The strongest surviving readings remain **KU-RO as an aggregate marker** and **J=½ conditionally recovered from HT104**; both are established scholarly interpretations, not new discoveries here. WI='excluded', a universal scope-free summation rule, automatic global fraction recovery and a generalized216 decomposition all lack the necessary validation. We produced no new phonetic reading or language-family result. The next discriminating work is edition-linked account scope and parallel-family annotation, before larger optimisation searches.

## Evidence, access limits and continuation

Rongorongo drawings were harder to inspect than Linear A. The OUP chapter endpoint failed, but the author-uploaded chapter text was accessible. Horley 2011 encountered a bot wall; Kohaumotu timed out or returned service errors. ResearchGate returned an image reference, but local image retrieval failed and no inspectable pixels were obtained. **No Rongorongo visual collation is claimed.** Its findings concern encoded data and published textual discussion.

The archive preserves the consumed inscription snapshots, exact versions/hashes, protocols, alternatives, exclusions, settings, seeded controls and independent verification. Third-party licences/rights remain attached to their material. Full copyrighted commentary copies and plate photographs are excluded from the delivered archive; provenance records permit locating the inspected sources. The SigLA access audit and Polynesian-calendar resource have separate provenance; neither was silently substituted for the initial experimental inputs.

Start with `README.md`; run `python run_all.py` with Python 3.10+ and no network. `CHECKPOINT.md` gives the next actions and unresolved assumptions. New inscription readings should enter as versioned alternatives, never overwrite the frozen snapshots. The next session should improve independent edition-grounded annotation before attempting larger searches.


## 25 October continuation: verified data findings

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
