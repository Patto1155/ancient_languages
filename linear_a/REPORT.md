# Linear A: arithmetic replication and counterexample audit

## Result

We ran a fixed account-summation test on actual inscription transcriptions. It does **not** decipher Linear A. The very conservative primary screen retains **zero** independent evaluation accounts. This is an uninformative primary test, not evidence against the established total/subtotal function of KU-RO. A prespecified sensitivity allowing damaged/uncertain records and conventional fractions retains five accounts, of which three balance exactly and two do not. A later quantity-only uncertainty screen retains three, of which two balance. All retained evaluation accounts are from Haghia Triada; cross-site generalisation is untested.

The strongest surviving interpretation is the familiar, conditional one: the sign-group conventionally labelled **KU-RO often accompanies an aggregate account quantity**, but the correct scope of the aggregation must be established from the account's organisation. “Sum every previous numeral on the face” is an inadequate universal parser. No new phonetic value, exact word meaning, morphology or language affiliation has been established.

## Corpus and scope

The source snapshot is `mwenge/lineara.xyz`, commit `9c81beba669a4ffec3f5b29d4e7748d02c060eff`, file `LinearAInscriptions.js`. The research snapshot has **1,721 representations**, including **435** classified as tablets, and **34** representations containing exact conventional label KU-RO. These are not 1,721 independent original documents: faces, composite records and duplicated representations occur. This dataset is a derivative explorer, not a replacement for the authoritative GORILA editions. Its README describes GORILA images, George Douros's tabulation, and John Younger's commentary as upstream sources. The snapshot's inclusion of more recent records must not be confused with complete, independently verified coverage of the new supplement.

The extraction copies raw Unicode `words`/`transcription` and conventional `transliteratedWords`, plus metadata. It **does not copy or read `translatedWords` in any experiment**. Corpus hash and source hash are in `results.json` and `source_manifest.json`. One unrelated record, KNZg57b, has misaligned raw/transliteration arrays; this is reported and does not enter KU-RO analyses.

GORILA is Godart and Olivier's five-volume corpus (1976–1985), with photographs, drawings and editorial apparatus. The publisher's **2025 RILA-S1 supplement**, by Del Freo and Zurbach, includes material published through 2023 and reports 1,534 documents and 7,574 signs. We did not inspect that supplement's full text. SigLA is a scholarly palaeographical database by Ester Salgarella and Simon Castellan: its update page states that all GORILA tablets were incorporated by 2021 and lists additional 2026 records. “All GORILA tablets” does not mean all Linear A inscriptions. Its dataset/drawings have CC BY-NC-SA 4.0 terms. This experiment did not use SigLA's machine-readable database. The derivative explorer's source-code disclaimer is not a verified blanket licence for the underlying editions, photographs and scholarly transcriptions; existing rights and attribution must be respected.

Linear A is a script, not the name of an established language family. “Minoan” is a conventional language label. KU-RO and WI below are labels based on sound values transferred from homomorphic Linear B signs; arithmetic can test their **function without proving those pronunciations**. Word grouping and fraction values are inherited editorial assumptions.

## Frozen design

`PREREGISTRATION.md` was written before scoring evaluation records. HT13, HT9a and HT9b were inspected for parser development and excluded from inferential results. This is a replication of a known hypothesis and is **not blind**.

The parser groups adjacent numeric tokens into quantities and asks whether one unique terminal KU-RO is followed by the sum of at least two preceding quantities. Accounts with nested KU-RO or KI-RO markers, later entries, or insufficient structure are excluded and logged. We test four prespecified uncertainty/fraction variants. Strict uncertainty screening excludes any damaged/unreadable raw glyph or bracket/question-mark uncertainty anywhere in the record; this deliberately includes uncertain commodity classifications. This rule is so conservative that it eliminates all otherwise eligible primary cases. We do not silently relax it.

The null distinguishes a random quantity as the alleged total within the same account, preserving that account's complete multiset of quantities. Exact Poisson-binomial tail probabilities and 10,000 seeded Monte Carlo draws are recorded. Faces of the same tablet and identical ordered numeric templates are grouped, selecting representatives lexicographically rather than by outcome. This protects the arithmetic test from duplicated records; it does not recover uncertain account semantics. A synthetic control correctly recognises 100/100 additive accounts, while randomising which quantity occupies the total slot preserves closure in 17/100. This is an arithmetic parser check, not a test on Linear B or known-language decipherment.

## Actual evaluation equations

| Account | Parsed preceding quantities | KU-RO quantity | Result / uncertainty |
|---|---|---:|---|
| HT11b | 40 + 30 + 50 + 30 + 30 | 180 | exact; raw damage belongs to heading DE-NU |
| HT85a | 12 + 12 + 6 + 24 + 5 + 3 + 4 | 66 | exact; raw KU-RO and total tokens carry damage markers |
| HT102 | 976 + 33 + 33 + 10 + 3 + 10 + 5 | 1060 | sum is1070; first33 and a label damaged/uncertain |
| HT104 | 45½ + 20½ + 29 | 95 | exact; TE+RO[ header classification uncertain; fractions conventional |
| HT119 | 34 + 68 + 13 + 10 + 7 + 7 + 10 + 2 + 8 | 160 | sum is159; quantity and KU-RO tokens have no raw damage marker; VIR+[?] label uncertain |

The prespecified integer-only damaged-material sensitivity is **2/4**, conditional position-null p≈0.02083. Adding conventional fractions gives **3/5**, p≈0.005208. Those are conditional reference statistics, not decipherment probabilities. The posthoc quantity-only screen rejects damage in numeric/total tokens while permitting uncertain labels; it retains HT11b, HT104 and HT119 and gives **2/3**, conditional p≈0.04167.

The strict screen has no valid KU-RO comparison set. In an explicitly posthoc relaxed comparison, all **19** terminal labels with at least two terminal attestations and any eligible record were retained; only KU-RO has exact closures (3/5). A conservative Bonferroni correction over the 19 labels and four uncertainty/fraction variants gives **p≈0.3958**. Other labels have fewer eligible cases and different functions, so this is an intentionally severe exploratory challenge, not a balanced lexical classification test. There is no strong new statistical discovery here. KI-RO occurs in twelve records but zero fit the same unique-terminal rule; this cannot establish or refute its proposed meaning.

## Edition and commentary checks

The lead separately inspected available GORILA-derived photographs/facsimiles of the strongest results and discrepancies. Our numeric transcriptions can also be checked against the pinned Younger commentary sources listed below (full copies are omitted from the delivered archive):

- **HT102, GORILA I:168–169:** Younger's account explicitly notices that omitting the quantity10 beside WI would yield1060. Therefore a special excluded entry is a known competing explanation, rather than proof that the sum or KU-RO interpretation is simply wrong.
- **HT119, GORILA I:202–203:** Younger independently records the mismatch159 versus160. This is a known discrepancy, not a newly discovered one. It could reflect an error, incomplete accounting context, categories with special treatment or an editorial issue. Our experiment cannot choose among these.

The development examples are retained as warnings: HT13's conventional numbers sum131, not its recorded130½. The raw RE-ZA5 and half-sign area is damaged. HT9a's conventional quantities sum31 while its total is31¾. Familiar textbook examples cannot be counted as clean successes without checking the edition. HT88, inspected by the lead, has a6 matching its six1 KI-RO section rather than all earlier quantities; this is a useful subtotal-scope demonstration excluded by the main nested-marker rule.

## A tempting reading tested outside its motivating example

After reading HT102's commentary, we froze an additional small protocol: exclude quantities directly labelled WI, and require prediction on at least two independent accounts outside HT102. Only two standalone WI records occur in this snapshot: HT102 and KH37. KH37 has no KU-RO and no directly attributed WI quantity. There are **zero independent eligible validation accounts**. Thus the arithmetic rescue of HT102 cannot currently validate WI as “absent”, “excluded”, or any other translation. `WI_FOLLOWUP_PROTOCOL.md`, `wi_followup.py` and `wi_results.json` preserve this attempted test and negative coverage result.

## Interpretation and next discriminating experiment

Evidence strength:

- **Strong inherited functional hypothesis, partially replicated:** KU-RO accompanies aggregate quantities in several administrative accounts. Exact lexical meaning and pronunciation remain separate questions.
- **Rejected as a universal mechanical rule:** add every preceding numeral on a face, regardless of account sections or exceptions.
- **Unsupported reading:** WI means “absent”. One account can be repaired that way, but the attempted independent test has no eligible material.
- **No evidence produced:** Greek, Semitic or another family affiliation; new morphology; new sound values; fluent translation.

The next useful experiment is a **double-annotated account-scope corpus** from GORILA/SigLA, with raw numeral uncertainty, commodity/recipient roles, physical line layout and entry scope encoded before arithmetic scoring. Freeze a scope model on some tablets and evaluate on different tablets/sites; do not learn exceptions from the same mismatches. As a narrower immediate check, solve shared fraction-sign values jointly across independently scoped accounts, using HT104's equation2J=1 as a conditional anchor and withholding damaged HT13 and HT9a. This can distinguish transcription/scope inconsistencies from claims that fractional signs have been misvalued. It still would not establish a language affiliation.

## Reproduce

With Python3, from this directory:

```sh
python experiment.py
python posthoc_quantity_audit.py
python wi_followup.py
```

The included snapshot is enough to rerun. To regenerate it from the pinned source checkout, run `node extract_corpus.js /path/to/LinearAInscriptions.js`. `audit.csv` and JSON files enumerate all evaluated and excluded KU-RO records, conventional values, residuals, clustering and settings. These files preserve uncertainties instead of presenting corrected readings as facts.

Sources: [SigLA](https://sigla.phis.me/), [SigLA updates](https://sigla.phis.me/about.html), [SigLA paper](https://sigla.phis.me/paper.html), [RILA-S1 publisher](https://editions.efa.gr/?id=1050&kroute=publication), [Salgarella Linear A overview](https://www.repository.cam.ac.uk/handle/1810/357340), [Mnamon edition examples](https://mnamon.sns.it/index.php?id=19&lang=en&page=Esempi), [pinned explorer](https://github.com/mwenge/lineara.xyz/tree/9c81beba669a4ffec3f5b29d4e7748d02c060eff), [pinned HT102 commentary](https://github.com/mwenge/lineara.xyz/blob/9c81beba669a4ffec3f5b29d4e7748d02c060eff/commentary/HT102.html), [pinned HT119 commentary](https://github.com/mwenge/lineara.xyz/blob/9c81beba669a4ffec3f5b29d4e7748d02c060eff/commentary/HT119.html).
