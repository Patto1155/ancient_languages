# Which parts of a recurring sequence can be read separately?

Research handover, 17 December 2026. This supersedes the interpretation in PR #13 at f90611e. The original report remains in Git history. See the [prediction log](DESIGN.md), [ranked register](hypotheses.json) and [synthetic controls](BENCHMARK.md).

[Follow-up on masked readings and parallel substitutions](junctions/README.md) updates the next experiments below.

## Main finding

A proposed grammatical prefix often starts **inside one drawn or catalogued group**. In 225 non-Staff occurrences of the eligible A B [X] C frames, 86 A–B edges are internal to one expanded code and 96 connect components of the same CEIPP unit. Only 43 cross a unit boundary. A particle could be attached in writing. These observations remove the basis for reading the two components as independent words purely from positional asymmetry.

[Decomposition](ablation.json) holds the minimum at five fillers, three objects and two outside H/P/Q. It finds 29 qualifying frames on Tier 1, seven on raw components and none when grouping by hyphen unit. The last encoding also has fewer windows and a larger vocabulary. Loss under grouping alone cannot decide the true unit of writing. The first two signs account for 46 h200 h6 and 42 h4 h6 occurrences among qualifying windows. In the broader [direction test](transfer.json), neither pair favors forward catalogue order across units on any informative isolated object (0/3 and 0/4). The small denominators preclude a strong reverse-direction claim.

## What the joined spellings tell us

[Barthel discussed the two ligatures](https://kohaumotu.org/Rongorongo/Barthel/Barthel_259-291.pdf#page=27) and proposed ritual meanings. We test the distribution without assuming his glosses. Among clean non-Staff CEIPP joined components, 4 takes 64 in 73/75 cases while 73 takes 64 in 5/39. Thus collapsing 4 with 73 and 6 with 64 hides a marked dependency. An exact within-object fixed-margin tail is 4.43e-10, conditional on exchangeable occurrences. Selection after inspection, shared texts and repeated formulae invalidate a discovery-level interpretation of that number. Removing the entire parallel cluster gives 15/16 and 3/9, with conditional p = .183. Few objects contain both alternatives. Keep both whole forms and their components available.

The rarer 73.64 and 4.6 combinations both occur on D. They survive in the [3D-based edition](https://academic.oup.com/dsh/article/37/2/497/6387816), Da4 and Db3 respectively. This is a check on transcription, not a fresh object. The local text loses underlining for doubtful readings. The Db3 indeterminate span comes later. Do not silently normalize exceptions.

[Geometry](geometry.json) tests bounding boxes of consecutive numbered paths, without projecting CEIPP units onto another edition. Horizontal ranges intersect for 71/74 Barthel 4→64 and 33/33 73→6 versus 4/16 reversed pairs pooled. Fischer gives 68/73, 31/33 and 3/16. Overlap can reflect placement, the way an editor splits paths, or simple crowding. It cannot demonstrate physical contact. Both editions share ancestry. The pixel cache names an older database hash. The test compares all 31,270 path IDs, labels of uncertainty, codes and raw strings with the current database. It does not authenticate the paths against wood.

[Context test](joined.json) leaves the shared cluster out together and every isolated object out separately. Across 96 occurrences with both neighbors visible, left and right log gains were .010 and .020 bits per family against a pooled prior. Within-object label shuffles give adjusted p = .105 and .492. Requiring external neighbors leaves 85, with neither test passing. All 96 object/flank combinations were distinct. No cross-family pair of identical two-sided flanks showed a switch. The 16 isolated-only examples gave zero gain on both sides. Context scarcity means neither synonymy nor semantic contrast follows. An alternative is a convention for drawing an attachment on different bases.

## Corrections and negative evidence

[Three reruns](results.json) keep unknown, flagged, gap and divider marks as barriers. Genre profiles still use physical lines, with opportunities, motifs and moving diversity computed within runs. Phrase and morpheme sequences use 873 nonempty runs, including 665 outside Staff. In the morpheme output RR line counts refer to runs. Cluster training defines the phrase holdout Core set. One extra unigram bucket pools unseen signs.

* At k = 3, tablet bootstrap adjusted Rand index drops from .705 to .541 and agreement with Ward from 1 to .467. Line bootstrap is .746. The 11/13 recto h200 excess remains descriptive given multiple features and uncertain side order.
* The particle optimizer recovers 30/30 in its word cipher. On all isolated texts the pinned model gains .230 nats over random assignments versus .345 with permuted Rapa Nui rows. Removing Staff reverses that comparison (.464 vs .351). A single permuted matrix and corpus-wide vocabulary selection cannot exclude a writing system or establish a mapping.
* Nine distinct B signs occur in the 29 non-Staff frames. Comparing signs occurring at least ten times with their disjoint complement gives nominal one-sided p = .01453 (.11624 across eight side × pattern × corpus comparisons). Frame means remain descriptive. We removed both repeated-sign tests. Eligibility and entropy share data, and token-level Tail tests also reuse observations.
* On 756 non-Staff isolated A [X] B hits the top guess succeeds 11.2% vs 6.2% for frequency, but top five falls to 28.7% vs 30.3% and probability loss increases by .502 bits. Only nine longer-frame hits qualify. In a separate test on 1,643 distinct object/triple combinations unseen in training, immediate left and right models lose 1.052 and .944 bits on average per object. Loss persists allowing familiar triples and under Barthel. This rejects the fixed estimator, not sequential structure. Sparse counts and the novelty screen penalize conditional models.

## Adversarial checks and strategy

[Whole-unit shuffles](order_null.json) give 25.58 Tier frames on average (central 95% range 19–33, adjusted p = .627), 4.70 raw (2–8, .384), and .085 complete-unit (0–1, 1). The 999 draws keep damaged edge fragments fixed, omit them in complete-unit counts and preserve readable runs and local inventories. A second implementation checks observed counts. This comparison shows how many apparent frames survive random ordering. It does not test particular formulas or preserve cross-tablet copying.

[Boundary ablation](boundaries.json) scores correct form and exact span together on synthetic text. Fit transitions on anonymous lines with no gold breaks, then reuse the repository PMI and Harris rules and the same nine-label matcher. Compare single glyphs and gold spans. Five encodings of 11,474 held Kieviet words yield mixed-script token F1 of .644 with gold boundaries, .265 with singletons, .164 with PMI and .169 with Harris. On 4,951 chant words the corresponding scores are .323, .054, .005 and .024. Clean word substitution reaches 1.0 with singletons on Kieviet. Gold targets are unambiguous codebook forms, which excludes some homophones. For this reason these scores measure recoverable forms. The ablation stops before fusion or deletion alters ground truth. [Full noise](benchmark.json) with surviving boundaries supplied recovers 5/9 and 2.6/9 types. Shared source and five encodings do not give five independent replications. Modern grammar examples and edited chants are imperfect proxies for historical speech.

**Interpretive ceiling.** Retain a graphic grouping constraint. No new sound or word is supported. Even a gloss like “ritual X” has no independent referent. Mamari's repeated crescents remain a plausible counting device in context. The [calendar collation](../mamari/README.md) and [previous synthesis](../synthesis/README.md) already used those positions. Nothing here ties the joined pairs uniquely to a night name or to a Staff slot. We did not treat pictographic resemblance, catalogue labels and their tracings as separate semantic votes.

**Next experiments, in order**

1. Obtain blinded photo or 3D judgments on attachment and orientation for the seven exceptional CEIPP pairings and matched common forms, including D. Mask catalogue numbers and adjacent text. Freeze the classification rubric and predicted junctions first. Compare independent annotators and retain abstentions. Then test substitutions in independently aligned parallel passages with the target masked. This distinguishes a real spelling constraint from editorial decomposition.
2. Require a joint segmentation and function-word model to beat singletons on synthetic mixed chants and unseen historical text before assigning particles. Score exact spans, allow omission and compare reversed order.
3. Reserve any new nonparallel inscription intact. Predict complete joined forms in context before transcription release. For calendar claims require another independently recognized sequence with prospective counts. All current tablet scores are retrospective. The pre-score commits constrain analysis choices but cannot undo earlier exposure.

## Reproduction

Build the [atlas](../atlas/README.md), [pixel index](../atlas/pixels/README.md) and [Rapa Nui data](../rapanui/README.md) including the lexicon. From this directory with Python 3.10+, NumPy and SciPy run

```sh
export OPENBLAS_NUM_THREADS=1
bash run.sh
for study in transfer ablation order_null joined geometry benchmark boundaries
do
    python3 "$study.py" || exit 1
done
python3 -m unittest discover
```

Use [DESIGN.md](DESIGN.md) for which analyses followed inspection. The array order in the register is the ranking by evidence for the stated claim, with failed predictions retained. No external source imagery is included.
