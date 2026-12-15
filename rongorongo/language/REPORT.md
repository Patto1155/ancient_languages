# Whole-Corpus Rongorongo Language-Structure Investigation (`A–Z`)

Three deterministic (`seed = 42`), leak-free structural experiments across the full CEIPP Rongorongo corpus (`15,512` Tier-1 Horley tokens, `181` types across `A–Z`), tested against the Rapa Nui reference corpus (`1,889` Kieviet grammar sentences + `85` chant lines) and strict positive/negative controls. All machine-readable results are in [`results.json`](results.json).

---

## Executive Summary

| Experiment | Main Hypothesis Tested | Outcome | Headline Evidence |
|---|---|---|---|
| **1. Corpus Genres & Compendiums** (`corpus_genres.py`) | How many structural registers exist across `A–Z`, which tablets are multi-section compendiums, and do Recto/Verso shifts generalize? | **3 robust tablet groups (`ARI = 1.00` k-means vs. Ward); `E` & `P` are contiguous compendiums; corpus-wide Recto `h200` excess** | Tablet-level `k=3` (`sil = 0.334`, `boot ARI = 0.705`, `km/Ward ARI = 1.000`): (1) `h76`-triad register **`{I, T}`** (`21.3%` `h76`), (2) fragmented short/high-TTR **`{F, M, O, X}`**, (3) 13 main tablets. Line-level `k=3` (`sil = 0.199`, `boot ARI = 0.777`) separates **motif-rich/rhythmic** (`94` lines), **open/high-TTR** (`127` lines), and **`h76`-triad** (`18` lines: all 14 of `I` + 2 of `G` + 2 of `T`). **Keiti (`E`)** is the strongest contiguous multi-section compendium (`adj = 0.81` vs. `0.47` null, `p = 0.004`). Across all 13 two-sided tablets, **`h200` is higher on Recto on `11/13` tablets** (Wilcoxon `p = 0.0215`; `E`: `65` vs `19`, `q = 1.2e-4`; `D`: `24` vs `5`, `p = 0.0024`), while `G` shifts strongly to `h76` on Verso (`1` vs `42`, `q < 1e-12`). |
| **2. Morpheme Chunking & Particle QAP** (`morpheme_structure.py`) | Do PMI/Harris chunks match Rapa Nui word distributions, and does Top-30 Core ↔ Top-30 Rapa Nui word/particle QAP succeed where CV-syllable QAP failed? | **Chunking yields word-like Zipf/Heaps curves, BUT 1-to-1 Top-30 particle QAP cleanly FAILS** | `PMI > 0` chunking yields `8,049` chunks (`V = 2,014`, mean `1.93` signs/chunk, `Zipf α = 1.273, R² = 0.967`, `Heaps β = 0.787`, `Top-30 = 53.2%`), closely paralleling Rapa Nui chants (`Zipf α = 0.951`, `Heaps β = 0.754`, `Top-30 = 50.9%`) and Kieviet words (`1.79` CV/word). However, in Top-30 word/particle QAP, the solver recovers **`100.0%` (`30/30`)** on a known-answer Rapa Nui word cipher (`+2.114` / `+1.246` nats), yet real Rongorongo **fails Negative Control B (row-permuted Rapa Nui matrix)**: `breaks_30x30` holdout `+0.402` vs. `+0.308` (`excl. I`: `+0.598` vs. `+0.582`); `pinned_content_31x31` holdout **`+0.293` vs. `+0.295`** (`cons = 0.152` vs. `1.000` positive control). |
| **3. Whole-Corpus Phrase Templates** (`phrase_grammar.py`) | Do cross-tablet `A [X] B` and `A B [X] C` frames attract Tail signs, show proclitic→enclitic asymmetry, and predict held-out isolated slots? | **Mixed: strong `A B [X] C` proclitic prefixes (`p = 6.2e-7`) & 2× Top-1 filler generalization; NO global Tail enrichment or Tail-class predictability** | Excluding Staff `I`, `398` `A [X] B` frames (`5,479` slots) are **slightly Core-enriched** (`12.94%` Tail vs. `14.30%` base, `OR = 0.823`, `p = 1.5e-4`), with `19.0%` of tokens in symmetric `A [X] A` bracketing (`h6 [X] h6`, `h3 [X] h3`, `h10 [X] h10`). Only `h69 [X] h200` is significantly Tail-enriched after FDR (`64%` Tail, `OR = 10.35`, `q = 0.0099`). By contrast, the **`32` cross-tablet `A B [X] C` frames** show strong **proclitic left framing (`+0.556 bits`, `p = 6.24e-7`, paired `L > R` `p = 2.1e-4`)**, led by `h200-h6 [X]` and `h4-h6 [X]`. On leak-free isolated holdout, `cluster_01` frames **nearly double Top-1 exact filler accuracy** (`8.9%` vs. `5.6%`; `10.9%` vs. `6.1%` excl. `I`), but do **not** predict Tail vs. Core class (`AUC = 0.530` vs. `0.503` shuffled, `p = 0.79`). |

---

## Experiment 1 — Whole-Corpus Genre & Compendium Map (`corpus_genres.py`)

**Setup.** All `19` tablets with `>= 3` numbered CEIPP lines (`A, B, C, D, E, F, G, H, I, K, M, N, O, P, Q, R, S, T, X`; `J, L, U, V, W, Y, Z` have `< 3` numbered lines—`U` has only 2 lines with numbered marks). Eight standardized features were computed per tablet and per line (`239/274` lines with `>= 15` Tier-1 tokens): `h76_rate`, `c040_rate` (raw code `040`), `h200_h600_rate`, `abab_rate`, `redup_rate`, `tail_rate`, `ttr`, and `motif_rate` (within-tablet repeating 3-gram coverage).

### 1.1 Tablet-Level and Line-Level Genre Clusters

| Level | Best $k$ | K-means Sil. | Ward Sil. | K-means vs. Ward ARI | Bootstrap ARI (100×) | Cluster Interpretation |
|---|---:|---:|---:|---:|---:|---|
| **Tablet (`N = 19`)** | `k = 3` (tie with `k=2`: `0.335`) | **0.3335** | **0.3335** | **1.0000** | `0.705 ± 0.193` | **C0 (`2`: `I, T`):** `h76`-triad register (`h76 = 21.3%`, `z = +2.86`). **C1 (`4`: `F, M, O, X`):** short/damaged high-TTR/redup fragments (`ttr = 0.57`, `n_t1 = 18–62`). **C2 (`13`: `A–E, G, H, K, N, P–S`):** main narrative/formulaic tablets. |
| **Line (`N = 239`)** | `k = 3` | **0.1988** | **0.1952** | `0.4658` | `0.777 ± 0.152` | **C0 (`94` lines):** motif-rich rhythmic/formulaic (`motif = 47.1%`, `abab = 3.1%`, `ttr = 0.406`, `tail = 11.4%`). **C1 (`127` lines):** open/diverse continuous text (`motif = 19.0%`, `ttr = 0.560`, `tail = 15.9%`). **C2 (`18` lines):** `h76`-triad register (`h76 = 22.4%`, `z = +3.20`: all 14 lines of `I` + 2 of `G` + 2 of `T`). |

*Note on `k = 4` line clusters (`sil = 0.1969`, `boot ARI = 0.714`):* splits off a `2`-line calendar outlier cluster (`c040_rate` spike on Mamari `C`), while keeping the same three broad registers (`114` open, `105` motif-rich, `18` `h76`-triad). Overall line-level silhouette (`~0.20`) is modest: outside the sharp **`h76`-triad register (`I`, `Gv06–08`, `T`)** and **Mamari's `040` calendar (`Ca06–08`)**, the remaining Rongorongo text forms a **continuous gradient** from formulaic/rhythmic (`C0`) to lexically open (`C1`), rather than discrete walled-off genres.

### 1.2 Single-Genre Tablets vs. Multi-Section Compendiums (`k = 3` Line Clusters)

| Classification | Tablets | Evidence |
|---|---|---|
| **Single-genre (`dom >= 75%`)** | **`I`** (`100%` C2), **`A`** (`81%` C0, motif-rich), **`Q`** (`75%` C1, open), `O` (`1` valid line) | `I` is completely uniform in the `h76`-triad register; Tahua `A` is overwhelmingly formulaic/motif-rich (`13/16` lines in C0). |
| **Contiguous multi-section compendium (`dom < 75%`, `contig p < 0.10`)** | **`E`** (`adj = 0.81` vs. `0.47`, **`p = 0.004`**), **`P`** (`adj = 0.67` vs. `0.49`, `p = 0.084`) | Keiti `E` switches cleanly between a motif-rich/high-`h200` Recto block (`9` C0 lines) and an open Verso block (`8` C1 lines). |
| **Mixed / heterogeneous (`dom < 75%`, interleaved)** | **`G`** (`H_norm = 0.887`, all 3 clusters: `6` C0, `8` C1, `2` C2), **`C`** (`0.622`), **`H`** (`0.618`), **`N`**, **`T`**, **`K`**, **`B`**, **`D`**, **`S`**, **`R`** | Small Santiago `G` is the only tablet spanning all three line registers (including the `h76`-triad block on Verso). Mamari `C` interleaves formulaic and open lines across both sides in addition to its localized `Ca06–08` calendar. |

### 1.3 Recto vs. Verso Systematic Shifts (`13` Two-Sided Tablets with `>= 3` Lines)

- **Corpus-wide directional shift in Tier-1 `h200`:** **`h200_rate` is higher on Recto than Verso on `11 of 13` two-sided tablets** (`2` Verso > Recto, Wilcoxon **`p = 0.0215`**, median `V − R = −0.0133`). Individually, **`E` (Keiti)** shows `65` vs. `19` (`13.5%` vs. `4.4%`, `p = 2.0e-6`, **BH-FDR `q = 1.2e-4`**), **`D` (Échancrée)** shows `24` vs. `5` (`17.1%` vs. `4.5%`, `p = 0.0024`), and **`A` (Tahua)** shows `61` vs. `37` (`5.9%` vs. `3.5%`, `p = 0.0169`). *(Note: on Mamari `C`, raw code `200` is `11` vs. `0`, whereas Tier-1 `h200` including merged bird/anthropomorph variants is `23` vs. `21`.)*
- **Strongest tablet-specific side shift:** **Small Santiago `G` `h76_rate`** jumps from **`1` on Recto to `42` on Verso** (`+10.9%`, **`q < 1e-12`**), confirming its Verso triad register.
- **Length-confound check on `ttr`:** Raw `ttr` is higher on Verso on `11/13` tablets (`p = 0.0171`), but Verso lines are also slightly shorter on `9/13` tablets (`p = 0.094`) and length-controlled `mattr20` is only marginal (`9/13`, `p = 0.094`). `h600`, `c040`, `abab`, `redup`, `tail`, and `motif_rate` show no corpus-wide directional Recto→Verso bias (`p >= 0.17`).

---

## Experiment 2 — Morpheme Chunking & Particle-Graph QAP (`morpheme_structure.py`)

### 2.1 Unsupervised PMI / Harris Chunking vs. Rapa Nui Distributions

| Stream | Tokens ($N$) | Vocab ($V$) | Mean Len | Zipf $\alpha$ ($R^2$) | Heaps $\beta$ | Top-10 Share | Top-30 Share |
|---|---:|---:|---:|---:|---:|---:|---:|
| Rongorongo raw Tier-1 | 15,512 | 181 | 1.00 | 1.928 (0.792) | 0.227 | 41.5% | 70.3% |
| **Rongorongo `PMI > 0` chunks** | **8,049** | **2,014** | **1.93 signs** | **1.273 (0.967)** | **0.787** | **33.0%** | **53.2%** |
| Rongorongo `PMI + Harris` chunks | 11,825 | 1,136 | 1.31 signs | 1.507 (0.945) | 0.672 | 41.9% | 67.7% |
| Rongorongo `PMI > 0` (holdout isolated) | 3,482 | 714 | 1.51 signs | 1.300 (0.952) | 0.720 | 39.1% | 60.4% |
| Shuffled RR `PMI > 0` (control) | 11,539 | 1,883 | 1.34 signs | 1.625 (0.951) | 0.787 | 47.2% | 70.9% |
| **Rapa Nui Kieviet words (`1,889` sent.)** | **23,170** | **1,231** | **1.79 CV** | **1.136 (0.986)** | **0.530** | **41.7%** | **60.1%** |
| **Rapa Nui chants (words)** | **4,951** | **915** | **1.87 CV** | **0.951 (0.993)** | **0.754** | **37.0%** | **50.9%** |
| Rapa Nui Kieviet CV syllables | 41,355 | 50 | 1.00 | 1.453 (0.639) | 0.027 | 57.4% | 93.2% |

**Interpretation:** Raw Tier-1 signs sit between a pure syllabary (`Heaps β = 0.027`, `Top-30 = 93.2%`) and a word stream (`Heaps β = 0.53–0.75`, `Top-30 = 51–60%`). Parameter-free `PMI > 0` chunking merges strongly bonded sign pairs into `1–3`-sign units (mean **`1.93` signs** vs. `1.34` on shuffled Rongorongo; `57.7%` len-1, `20.9%` len-2, `9.6%` len-3, `11.9%` len-4+), shifting Zipf ($1.93 \to 1.27$, $R^2 = 0.967$), Heaps ($0.23 \to 0.79$), and Top-30 share ($70.3\% \to 53.2\%$) directly into the Rapa Nui word/chant regime. Notably, the Top-10 standalone PMI chunks are single high-frequency Core signs (`h600`, `h1`, `h200`, `h6`, `h76`, `h10`, `h2`, `h4`, `h381`, `h430`), behaving distributionally like standalone particles/function markers.

### 2.2 Controlled Top-30 Core ↔ Top-30 Rapa Nui Word/Particle QAP Alignment (Clean Negative Result)

Aligning Top-30 Rongorongo Core signs to Top-30 Rapa Nui words (`te, i, he, a, e, era, ki, o, ko, mai, nei, ai, mo, ka, koe, ...`), trained on `cluster_01` and evaluated frozen on the 17 isolated objects (and 16 excl. `I`):

| Formulation | Condition | Holdout LL | Gain vs. Random | Gain vs. Freq-Rank | Excl. `I` Gain vs. Rand | Exact Recov. (`/30`) | Restart Consensus |
|---|---|---:|---:|---:|---:|---:|---:|
| **`breaks_30x30`** | **Positive Control (Rapa Nui cipher)** | `-1.5008` | **+2.1142** | — | — | **100.0% (`30/30`)** | 0.081 |
| *(non-top-30 = breaks)* | **Real Rongorongo (holdout)** | `-4.1529` | **+0.4022** | `+0.1630` | **+0.5978** | n/a | 0.077 |
| | Negative Control A (Shuffled RR) | `-4.4435` | `+0.1090` | — | `+0.3525` | n/a | 0.141 |
| | **Negative Control B (Permuted RN)** | `-4.2190` | **+0.3083** | — | **+0.5819** | n/a | 0.060 |
| **`pinned_content_31x31`** | **Positive Control (Rapa Nui cipher)** | `-1.1984` | **+1.2463** | — | — | **100.0% (`30/30`)** | **1.000** |
| *(pinned `<CONTENT>` slot)* | **Real Rongorongo (holdout)** | `-3.6717` | **+0.2925** | `+0.0262` | **+0.4624** | n/a | 0.152 |
| | Negative Control A (Shuffled RR) | `-3.8944` | `+0.0609` | — | `+0.2841` | n/a | 0.197 |
| | **Negative Control B (Permuted RN)** | `-3.6695` | **+0.2954** | — | **+0.3646** | n/a | 0.094 |

**Honest Verdict:** The 1-to-1 Top-30 Core ↔ Top-30 Rapa Nui word/particle mapping **fails**. While the annealing solver is overwhelmingly powerful on real Rapa Nui text (**`100.0%` exact recovery** in both modes, with **`1.000` restart consensus** when `<CONTENT>` is pinned), real Rongorongo beats order-shuffled Rongorongo (`+0.402` vs. `+0.109`; `+0.293` vs. `+0.061`) **only because Rongorongo has genuine, cross-tablet-replicable sparse bigram syntax**, NOT because that syntax matches Rapa Nui's particle graph. Negative Control B (row-permuted Rapa Nui matrix, which destroys Rapa Nui syntax while keeping row sparsity) achieves virtually identical holdout gain (`+0.308` / `+0.582 excl. I` in `30×30`; **`+0.295` vs. `+0.293`** in `31×31`), and restart consensus remains near noise (`0.077–0.152` vs. `1.000`).

---

## Experiment 3 — Whole-Corpus Syntactic Phrase Templates (`phrase_grammar.py`)

**Setup.** Extracted all `A [X] B` and `A B [X] C` Tier-1 frames with `>= 5` distinct fillers `[X]`, across `>= 3` tablets, and `>= 2` tablets outside `{H, P, Q}` (preventing parallel-copy leakage).

### 3.1 Whole-Corpus Frame Discovery & Linguistic Predictions

| Corpus & Pattern | Eligible Frames | Slot Tokens | Slot Tail Rate (vs. Base) | Tail OR ($p$) | Left Framer Mean Asym ($p$ vs. Base) | Right Framer Mean Asym ($p$ vs. Base) | Paired $L > R$ ($p$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`excl_I` `A [X] B`** | **398** | 5,479 | 12.94% (vs. 14.30%) | `0.823` (`1.5e-4`, depleted) | `+0.004` (`0.58`) | `−0.049` (`0.18`) | 46% (`0.12`) |
| **`excl_I` `A B [X] C`** | **32** | 255 | 14.90% (vs. 14.30%) | `1.050` (`0.79`, null) | **`+0.556`** (**`6.24e-7`**) | `−0.047` (`0.40`) | 56% (**`2.14e-4`**) |
| `incl_I` `A [X] B` | 464 | 6,701 | 12.83% (vs. 14.01%) | `0.840` (`2.2e-4`, depleted) | `+0.001` (`0.48`) | `−0.066` (`0.20`) | 48% (`0.054`) |
| `incl_I` `A B [X] C` | 36 | 286 | 13.99% (vs. 14.01%) | `0.998` (`1.00`, null) | **`+0.483`** (**`2.11e-6`**) | `−0.022` (`0.57`) | 50% (**`7.29e-4`**) |

**Key Structural Findings:**
1. **Why `A [X] B` is Core-enriched and symmetric:** `36` symmetric `A [X] A` bracketing frames (`h6 [X] h6` `108×`, `h3 [X] h3` `81×`, `h10 [X] h10` `80×`, `h1 [X] h1` `79×`, `h200 [X] h200` `72×`, `h600 [X] h600` `59×`) account for **`19.0%` (`1,042/5,479`)** of all eligible `A [X] B` slots, reflecting rhythmic/list bracketing rather than directional framing. Only **one** `A [X] B` frame survives BH-FDR for Tail enrichment: **`h69 [X] h200`** (`14` tokens, `10` fillers, `6` tablets, **`64.3%` Tail**, `OR = 10.35`, **`q = 0.0099`**).
2. **Whole-corpus 2-sign proclitic prefixes in `A B [X] C`:** Extending to 4-token frames immediately recovers a highly significant proclitic left-framing signature (`+0.556 bits`, **`p = 6.24e-7`**) completely outside Staff `I`. The dominant cross-tablet templates are **`h200 h6 [X] {h200, h1, h430, h10}`** and **`h4 h6 [X] {h6, h4}`**—pairing a pre-restricted sign (`h200 = −0.73`, `h4 = −0.87`) with a strongly proclitic opener (`h6 = +0.90`) immediately before the open slot `[X]`. This mirrors the *structural topology* of two-particle prepositional-determiner prefixes (e.g., `i/o/ki + te + [X]`) without assigning phonetic values.

### 3.2 Leak-Free Holdout Prediction (`cluster_01` → Isolated Tablets)

| Pattern & Holdout Set | Train Frames | Eval Hits | Top-1 Acc (Unigram) | Top-5 Acc (Unigram) | Bits Saved vs. Uni | Tail ROC-AUC (Shuf.) | High- vs. Low-Tail Frames ($p$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `A [X] B` → 17 isolated | 283 | 1,196 | **8.9%** (5.6%) | 24.7% (29.1%) | −0.590 | 0.530 (0.503) | 12.2% vs. 11.6% (`0.79`) |
| `A [X] B` → 16 isolated (excl. `I`) | 283 | 851 | **10.9%** (6.1%) | 27.7% (30.7%) | −0.514 | 0.531 (0.504) | 13.3% vs. 12.4% (`0.76`) |
| `A B [X] C` → 17 isolated | 12 | 15 | **13.3%** (6.7%) | 26.7% (26.7%) | −0.300 | 0.607 (0.512) | 9.1% vs. 0.0% (`1.00`) |
| `A B [X] C` → 16 isolated (excl. `I`) | 12 | 13 | **15.4%** (7.7%) | 30.8% (30.8%) | −0.075 | 0.625 (0.498) | 11.1% vs. 0.0% (`1.00`) |

**Interpretation:** Discovered `cluster_01` frames **nearly double Top-1 exact filler accuracy** on completely unseen tablets (`8.9%` vs. `5.6%`; `10.9%` vs. `6.1%` excl. `I`), confirming that recurring modal formulas generalize across independent objects. At the same time, cross-entropy is worse than unigram (`−0.51` to `−0.59` bits) and Tail-vs-Core class prediction is essentially null (`AUC = 0.530`, `p = 0.79`), because outside the modal filler the slot `[X]` is genuinely open to novel, tablet-specific Core and Tail signs alike.

---

## Synthesis: What Picture of the Language & Writing System Emerges?

Putting our verified baseline (`REPORT.md`, `LOGOSYLLABIC_CONTROL.md`, `STAFF_AND_MAMARI.md`) together with these three whole-corpus tests narrows the hypothesis space substantially:

1. **Neither a pure 1-to-1 CV syllabary NOR a pure 1-to-1 word/particle cipher of spoken Rapa Nui:** Both Core-49 ↔ CV-49 (`+0.435` vs. `+0.432` shuffled) and Top-30 Core ↔ Top-30 Rapa Nui words (`+0.293` vs. `+0.295` permuted matrix) cleanly fail controlled QAP tests where known-answer Rapa Nui ciphers score `96%–100%`. The surviving script does **not** transcribe prose Rapa Nui 1-to-1 at either the syllable or grammatical-word level.
2. **Real, cross-tablet-replicable directional syntax with multi-sign prefixes:** Rongorongo is emphatically not orderless or purely mnemonic lists—its bigram structure beats order-shuffled controls across unseen tablets, its directional branching asymmetries replicate at `r = 0.712`, its `A B [X] C` templates expose recurring 2-sign directional prefixes (`h200-h6 [X]`, `h4-h6 [X]`, `p = 6.2e-7`), and its modal `A [X] B` fillers generalize to double Top-1 accuracy on isolated tablets.
3. **A compressed, register-structured semiographic / morphosyllabic system:** Unsupervised `PMI > 0` chunking turns Tier-1 signs into `~1.9`-sign units with Rapa Nui chant-like Zipf/Heaps curves, while the corpus splits into a sharp **`h76`-triad enumeration register (`I`, `Gv06–08`, `T`)**, a **calendar register (`Ca06–08`)**, and a **broad formulaic-to-open continuum** across the remaining tablets—with a corpus-wide **Recto excess of `h200` (`11/13` two-sided tablets, `p = 0.0215`)** and contiguous multi-section organization on tablets like Keiti (`E`). This strongly favors a **compressed/telegraphic ritual-register notation** (combining recurring structural/proclitic operators, symmetric list bracketing, and specialized content logograms) rather than full phonetic transcription of ordinary Rapa Nui prose.

---

## Reproduction

```bash
bash rongorongo/language/run.sh
python3 verify_research.py
```
