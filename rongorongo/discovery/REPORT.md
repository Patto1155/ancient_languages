# Rongorongo Structural-Decipherment Discovery Round

> [Surface re-evaluation](../atlas/surface/README.md) found no independently validated dispute winners. The visual scores measure agreement with editorial drawings. The data support differences in sign use, while grammar and logographic readings remain hypotheses.

Three structural tests on the Tier-1 Horley grapheme reduction (`181` types, `15,512` CEIPP unflagged numbered tokens), the Rapa Nui reference corpus (`1,889` Kieviet grammar examples + chants), and the `31,270`-glyph Barthel/Fischer pixel feature bank. All results are deterministic (`seed = 42`), leak-free where cross-object splits apply (`cluster_01` = `{A,B,E,G,H,K,P,Q,R}` vs. the 17 isolated objects), and machine-readable in [`results.json`](results.json).

---

## Executive Summary

| Experiment | Main Hypothesis Tested | Outcome | Headline Evidence |
|---|---|---|---|
| **1. Core vs. Tail** (`core_vs_tail.py`) | Are the 129 Tail graphemes unmerged allographs of a 52-sign syllabary, or specialized/logographic signs? | **Tail usage differs, linguistic role unconfirmed** | Tail signs are **2.0× more likely to stand alone** (`62.9%` vs. `45.9%` non-split, `p = 1.6e-40`), **more object-localized** than frequency-matched Core (`ΔH = -0.121` vs. `-0.060`, `p = 0.0034`), **visually further from Core** even after sample-size `k`-matching (`p = 1.0e-08`) with **18% larger area** (`p = 0.008`), and sit in **narrower/less Core-like contexts** than random draws (`p = 0.0046`). |
| **2A. Blind Segmentation** (`segmentation_and_particles.py`) | Do blind PMI / Harris entropy transitions predict CEIPP join annotations (`.`/`:`) vs. unit splits (`-`) on held-out objects? | **Modest positive (asymmetric: `H_left` & PMI, not `H_right`)** | Trained on `cluster_01`, evaluated on 17 isolated objects (inter-mark Tier-1): **`-H_left` hits `ROC-AUC = 0.6288`, `F1 = 0.5298`** (`0.6180` excl. Staff `I`); **`PMI` hits `PR-AUC = 0.3950`** (vs. `0.2784` base rate, `0.3139` unigram baseline, `0.496` shuffled ROC-AUC). `-H_right` is `< 0.50` (`0.4634`): ligatures are driven by a restricted attaching second sign, not a deterministic first sign. |
| **2B. Proclitic / Enclitic Signatures** (`segmentation_and_particles.py`) | Do Rongorongo graphemes show replicable directional branching asymmetry matching Rapa Nui particles? | **Strong, cross-object-replicable asymmetry** | Across the top 30 Tier-1 graphemes, `H_right - H_left` replicates between `cluster_01` and isolated objects at **`r = 0.545` (`p = 0.0018`)** and **`r = 0.712` (`p = 1.0e-05`) excluding Staff `I`**. Strong proclitic (`H_right >> H_left`, like Rapa Nui `te`/`he`) candidates: `h532` (`+2.02`), `h63` (`+0.83`), `h6` (`+0.78`), `h10` (`+0.68`). Strong pre-restricted/enclitic (`H_left >> H_right`, like Rapa Nui `i`/`o`/`ki`) candidates: `h381` (`-1.47`), `h90` (`-1.14`), `h4` (`-0.93`), `h200` (`-0.75`). |
| **3. Blind Visual Adjudication** (`adjudicate_disputes.py`) | On the 118 Barthel/Fischer dispute rows (78 distinct slots) in `discrepancy_queue`, do leave-one-object-out pixel prototypes favor CEIPP or the competing edition? | **84.3% favor competing edition; `2/114` is a CEIPP-only coding anomaly** | Positive control on 487 undisputed `exact_5gram` anchors: **`92.2%` accuracy**. On 108 testable disputes, LOO prototypes favor Barthel/Fischer **`91/108` (`84.3%`)** vs. CEIPP `17/108` (`15.7%`; kNN-5: `78.7%` target; B/F agree `78.0%`). Code `114` occurs **only 3 times in the entire 5-edition atlas—all 3 in CEIPP on `Aa01`** where all four other editions read `2`. |

---

## Experiment 1 — Core vs. Tail Test (`core_vs_tail.py`)

**Setup.** Applying `taxonomy/grapheme_map.json` (Tier 1 `published_horley`) to CEIPP unflagged numbered marks (`code != 0`) yields **15,512 tokens** across **181 types**:
- **Core (top 52 by frequency):** `13,338` tokens (`85.99%`), minimum count `85`.
- **Tail (remaining 129):** `2,174` tokens (`14.01%`), maximum count `83`; includes `37` hapaxes, `92` types with `count >= 2`, and `71` types with `count >= 5`.

### 1.1 Object Localization (Frequency-Matched 1,000-Draw Hypergeometric Null)

For every grapheme of count `n >= 2`, observed normalized tablet entropy $H / \log_2(25)$ and max-tablet share were compared against 1,000 exact without-replacement (`multivariate_hypergeometric`) draws of `n` tokens from the corpus tablet distribution.

| Group (`count >= 2`) | Types | Mean Obs $H_{\text{norm}}$ | Mean Null $H_{\text{norm}}$ | Mean $\Delta H$ | Wilcoxon $p$ | Mean Obs Max-Share | Mean Null Max-Share | Mean $\Delta\text{Max}$ | Indiv. $p < 0.05$ (BH-FDR 5%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Core** | 52 | 0.7255 | 0.7858 | −0.0603 | `1.47e-07` | 0.2350 | 0.1716 | +0.0634 | 28 (26) |
| **Tail** | 92 | 0.4445 | 0.5656 | **−0.1212** | `7.43e-13` | 0.4628 | 0.2953 | **+0.1675** | 37 (29) |
| **Tail vs. Core** | — | — | — | **MW `p = 0.00336`** | — | — | — | **MW `p = 0.00170`** | — |

Both Core and Tail show topic/object clustering, but **Tail signs are roughly 2× more object-localized than Core even after matching for frequency** (`ΔH = -0.1212` vs. `-0.0603`, `p = 0.0034`; `count >= 5` gives the identical `ΔH = -0.1204`).

**Top tablets concentrating tail-localized signs (`p < 0.05`):**

| Tablet | Total Tokens | Tail Token Rate | Localized Tail Signs (`p<0.05`) | Tail Hapaxes | Localized / 1k | Sample Localized Tail Signs |
|---|---:|---:|---:|---:|---:|---|
| **I** (Santiago Staff) | 2,543 | 12.54% | **14** | 6 | 5.51 | `h451`, `h75`, `h721`, `h72`, `h513`, `h29`, `h23`, `h83` |
| **B** (Aruku Kurenga) | 1,472 | 16.71% | **7** | 6 | 4.76 | `h77`, `h230`, `h32`, `h461`, `h17`, `h68`, `b133` |
| **G** (Small Santiago) | 767 | 17.47% | **3** | 5 | 3.91 | `h124` (15/16), `h98`, `h790` |
| **P** (Great St. Petersburg) | 1,707 | 13.83% | **3** | 5 | 1.76 | `h270`, `h15`, `b669` |
| **A** (Tahua) | 2,085 | 13.00% | **3** | 5 | 1.44 | `h450`, `h711`, `h25` (36/49) |
| **S** (Great Washington) | 810 | 15.68% | **2** | 0 | 2.47 | `h55`, `h102` |
| **E** (Keiti) | 916 | 14.63% | **2** | 3 | 2.18 | `h92`, `h35` |
| **C** (Mamari) | 1,059 | 14.54% | **2** | 3 | 1.89 | `h760` (23/40), `h86` |

### 1.2 Positional & Ligature Specificity

| Feature | Core Rate | Tail Rate | Odds Ratio (Tail / Core) | Fisher Exact $p$ |
|---|---:|---:|---:|---:|
| **Standalone (`unit_size = 1`, non-split)** | 35.08% | **52.07%** | **2.010** | `1.77e-50` |
| **Non-split standalone (`unit_size = 1`)** | 45.90% | **62.89%** | **1.997** | `1.58e-40` |
| **Joined (`part > 1`, all)** | 25.45% | **18.35%** | **0.659** | `2.73e-13` |
| **Joined (`part > 1`, non-split only)** | 31.42% | **20.56%** | **0.565** | `1.42e-21` |
| **Horley split-derived tokens** | 23.58% | **17.20%** | **0.673** | `1.77e-11` |
| Line-initial | 1.89% | 1.24% | 0.653 | `0.0363` |
| Line-final | 1.79% | 1.84% | 1.027 | `0.8619` (null) |
| Staff `I` frame-boundary (excl. `h76`) | 57.13% | 60.50% | 1.149 | `0.2929` (null) |

Tail signs resist both CEIPP ligatures (`OR = 0.565`) and Horley compound splits (`OR = 0.673`), appearing **2.0× more often as standalone glyphs**.

### 1.3 Visual Similarity to Core (`pixels/features.npy`)

Using Barthel non-split pixel prototypes (`52/52` Core, `126/129` Tail; `3` Tail graphemes occur only inside Horley splits):

| Visual Metric | Core | Tail | Test $p$ |
|---|---:|---:|---:|
| Prototype 1-NN cosine to Core (raw, excl. self) | mean **0.9015** (med 0.9046) | mean **0.7697** (med 0.8043) | MW `6.67e-15` |
| **Sample-size `k`-matched control** ($\text{Tail} - \text{Core}_k$) | — | mean **−0.0278** (med −0.0206) | Wilcoxon `1.02e-08` |
| **Instance-to-Core-prototype 1-NN** (zero sample-size bias) | mean **0.6632** (med 0.6495) | mean **0.6366** (med 0.6342) | MW `0.0193` |
| Mean normalized ink coverage | 0.1127 | **0.1257** (+11.5%) | MW `0.0255` |
| Mean bounding-box area (px²) | 3,323.2 | **3,926.0** (+18.1%) | MW `0.0080` |

*Key nuance:* Raw prototype cosine exaggerates the Core–Tail gap (`0.902` vs. `0.770`) because averaging fewer pixel instances yields noisier centroids. However, **both** the sample-size-matched `k`-subsample control (`p = 1.02e-08`) and the bias-free instance-to-prototype test (`p = 0.0193`) confirm that Tail signs genuinely sit further from Core in visual space and are physically larger/heavier (`+18.1%` area, `+11.5%` ink). Only `7.1%` of Tail signs reach prototype cosine `>= 0.90` to any Core sign, while `40.5%` sit below `0.75`.

### 1.4 Distributional Context Similarity (`count >= 5`)

For the `71` Tail graphemes with `count >= 5`, L2-normalized `[left; right]` bigram context vectors were compared to the nearest Core grapheme against `200` frequency-matched random-context draws:
- **Core-to-Core nearest-neighbor context cosine:** mean `0.7265` (median `0.7362`).
- **Tail (`count >= 5`) to Core:** observed mean **`0.5596`** (median `0.5438`) vs. frequency-matched random null mean **`0.6002`** (`mean Δ = -0.0406`, `median Δ = -0.0595`, Wilcoxon `p = 0.00461`; `26` Tail signs significantly *lower* than random vs. only `12` significantly *higher*).
- **Interpretation:** Unmerged allographs of Core signs should match a Core sign's context *better* than random draws. Instead, Tail signs match Core contexts *worse* than random draws—the expected signature of topic/formula-specific lexical or logographic signs occurring in narrow, idiosyncratic contexts.

---

## Experiment 2 — Blind Segmentation & Rapa Nui Proclitic Signatures (`segmentation_and_particles.py`)

### 2.1 Blind Unsupervised Segmentation vs. CEIPP Physical Ligatures

Transition models (`PMI`, Harris `H_right`, Harris `H_left`) were trained **strictly on `cluster_01`** (`{A,B,E,G,H,K,P,Q,R}`, `8,811` inter-mark transitions, ligature rate `27.18%`) while **ignoring all `.`/`:`/`;`/`-` boundaries**, and evaluated on the **17 isolated holdout objects** (`4,572` inter-mark transitions, ligature rate `27.84%`; `2,337` excluding Staff `I`). Thresholds for F1 were selected on `cluster_01` only.

| Evaluation Stream | Feature | Holdout ROC-AUC | Holdout PR-AUC | Holdout F1 (@train thr) | Shuffled Ctrl AUC |
|---|---|---:|---:|---:|---:|
| **Tier-1 inter-mark (all 17 isolated)** | **`-H_left(b)`** | **0.6288** | 0.3480 | **0.5298** | 0.4892 |
| *(primary, zero Horley-split circularity)* | **`pmi_smoothed`** | **0.5725** | **0.3950** | 0.4279 | 0.4959 |
| | `combined_pmi_harris` | 0.5740 | 0.3565 | 0.3372 | 0.4861 |
| | `-H_right(a)` | 0.4634 | 0.2716 | 0.4242 | 0.4851 |
| | `unigram_freq_baseline` | 0.5437 | 0.3139 | 0.4088 | 0.5112 |
| **Tier-1 inter-mark (isolated excl. `I`)** | **`-H_left(b)`** | **0.6180** | 0.3031 | **0.4513** | 0.4891 |
| | **`pmi_smoothed`** | **0.5823** | **0.4052** | 0.3857 | 0.4955 |
| | `combined_pmi_harris` | **0.5920** | 0.3625 | 0.3871 | 0.4915 |
| | `unigram_freq_baseline` | 0.5826 | 0.3264 | 0.4005 | 0.5038 |
| **Tier-1 all (incl. Horley splits)** | `-H_left(b)` | 0.6390 | 0.4308 | 0.6197 | 0.5001 |
| | `pmi_smoothed` | 0.6336 | 0.5456 | 0.4532 | 0.5103 |
| **Raw Barthel inter-mark (robustness)** | `pmi_raw` / `pmi_smoothed` | 0.5751 / 0.5522 | 0.3809 / **0.4101** | 0.3797 / 0.3157 | 0.4858 |
| | `-H_left(b)` | 0.3984 | 0.2417 | 0.4510 | 0.4974 |

Average precision (PR-AUC here) groups tied predictions at each distinct threshold. The shuffled column reports ROC-AUC.

**Findings & Caveats:**
1. Blind PMI generalizes across completely isolated tablets (`PR-AUC = 0.395–0.410` vs. `0.278` base rate and `0.314–0.326` unigram baseline), confirming that CEIPP join annotations carry real statistical cohesion beyond frequency.
2. In Tier-1 space, **`-H_left(b)` is strongly predictive (`AUC = 0.629`, `F1 = 0.530`; `0.618` excl. `I`) while `-H_right(a)` is anti-predictive (`0.463`)**, indicating that ligature attachment is driven by restricted second-position signs rather than deterministic first-position signs. (Note: in raw unreduced Barthel codes, `-H_left` flips below `0.50` because unmerged compound codes fragment left contexts.)
3. Overall AUC (`0.57–0.63`) is modest: edition joins are **partially correlated** with statistical cohesion, NOT 1-to-1 with word boundaries.

### 2.2 Rapa Nui Particle Signatures (`1,889` Kieviet Examples + Chants)

| Particle | Word Count (Freq%) | Word $H_r$ | Word $H_l$ | Word Asym ($H_r - H_l$) [95% CI] | Word Redup | Word Fin | CV Count (Freq%) | CV Asym [95% CI] |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`te`** | 2,335 (8.30%) | 7.737 | 4.834 | **+2.903** [+2.64, +2.98] | 0.001 | 0.000 | 2,698 (5.33%) | **+0.967** [+0.87, +1.09] |
| **`ko`** | 678 (2.41%) | 6.847 | 6.376 | **+0.471** [+0.10, +0.77] | 0.000 | 0.000 | 1,581 (3.12%) | −0.185 [−0.29, −0.06] |
| **`he`** | 1,389 (4.94%) | 7.343 | 6.946 | **+0.397** [+0.21, +0.66] | 0.001 | 0.001 | 1,601 (3.17%) | **+0.197** [+0.10, +0.32] |
| `a` | 1,211 (4.31%) | 6.013 | 6.373 | −0.360 [−0.54, −0.12] | 0.041 | 0.038 | 5,813 (11.49%) | −0.134 [−0.18, −0.09] |
| `e` | 1,403 (4.99%) | 6.757 | 7.429 | −0.672 [−0.80, −0.39] | 0.023 | 0.029 | 3,534 (6.99%) | −0.324 [−0.41, −0.24] |
| **`ki`** | 752 (2.67%) | 4.812 | 6.650 | **−1.838** [−1.96, −1.47] | 0.011 | 0.003 | 1,351 (2.67%) | −0.145 [−0.27, −0.02] |
| **`i`** | 1,563 (5.56%) | 4.881 | 7.195 | **−2.315** [−2.39, −1.97] | 0.000 | 0.003 | 4,994 (9.87%) | +0.079 [+0.02, +0.15] |
| **`o`** | 779 (2.77%) | 4.838 | 7.387 | **−2.549** [−2.70, −2.10] | 0.003 | 0.004 | 2,123 (4.20%) | −0.160 [−0.24, −0.08] |

*Structural insight:* In Rapa Nui word space, `te` is strongly **proclitic** (`+2.903`, precedes open-class nouns after closed-class prepositions), whereas the prepositions `i`, `o`, `ki` are strongly **pre-restricted / negative-asymmetry** (`-1.84` to `-2.55`, follow open-class verbs/nouns but precede the closed-class determiner `te`!). In CV-syllable space, homophony inside content words dampens every particle except **`te` (`+0.967`)** and **`he` (`+0.197`)**.

### 2.3 Rongorongo Top-30 & Highlighted Graphemes (Cross-Split Replication)

Across all 30 top Tier-1 graphemes (`count >= 10` in both splits), directional asymmetry (`H_right - H_left`) **strongly replicates** between `cluster_01` and the 17 isolated objects:
- **All isolated objects:** Pearson **`r = 0.5453` (`p = 0.00183`)**, Spearman **`ρ = 0.5266` (`p = 0.00280`)**, sign agreement **`21/30`**.
- **Excluding Staff `I`:** Pearson **`r = 0.7119` (`p = 1.03e-05`)**, Spearman **`ρ = 0.5960` (`p = 0.00051`)**.

Selected strongest proclitic (`+`), enclitic/pre-restricted (`-`), and highlighted (`*`) graphemes (full 31-row table in `results.json`; note `530` merges into `h532` in Tier 1):

| Grapheme | Count (Freq%) | $H_r$ | $H_l$ | Asymmetry (95% CI sig) | `cluster_01` | Isolated | Isolated excl. `I` | Redup | Line-Fin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`*h532`** (incl. 530) | 97 (0.62%) | 5.102 | 3.084 | **+2.018** (SIG) | +0.273 | +2.677 | +0.000 | 0.000 | 0.000 |
| **`h63`** | 160 (1.03%) | 5.328 | 4.501 | **+0.827** (SIG) | +0.824 | +0.856 | +0.630 | 0.057 | 0.019 |
| **`*h6`** | 921 (5.94%) | 5.490 | 4.706 | **+0.784** (SIG) | +0.979 | +0.292 | +0.587 | 0.024 | 0.022 |
| `h3` | 419 (2.70%) | 5.540 | 4.843 | **+0.697** (SIG) | +0.829 | +0.097 | +0.545 | 0.042 | 0.029 |
| **`h10`** | 699 (4.51%) | 5.663 | 4.987 | **+0.676** (SIG) | +0.640 | +0.652 | +0.768 | 0.007 | 0.020 |
| `h62` | 229 (1.48%) | 5.104 | 4.497 | **+0.607** (SIG) | +0.659 | +0.156 | +0.340 | 0.013 | 0.009 |
| `h61` | 199 (1.28%) | 5.225 | 4.686 | **+0.539** (SIG) | +0.495 | +0.383 | +0.647 | 0.015 | 0.030 |
| `*h1` | 763 (4.92%) | 5.658 | 5.432 | **+0.226** (SIG) | +0.135 | +0.374 | +0.310 | 0.041 | 0.020 |
| `*h76` | 673 (4.34%) | 5.622 | 5.406 | **+0.216** (SIG) | +0.139 | +0.180 | +0.134 | 0.029 | 0.013 |
| `*h2` | 425 (2.74%) | 5.378 | 5.619 | **−0.240** (SIG) | −0.221 | −0.078 | −0.109 | 0.072 | 0.019 |
| `*h600` | 605 (3.90%) | 5.383 | 5.664 | **−0.281** (SIG) | −0.174 | −0.355 | −0.299 | 0.079 | 0.021 |
| `h66` | 202 (1.30%) | 4.809 | 5.257 | **−0.449** (SIG) | −0.516 | −0.670 | −0.603 | 0.045 | 0.015 |
| **`*h200`** | 994 (6.41%) | 5.003 | 5.756 | **−0.754** (SIG) | −0.635 | −0.969 | −0.892 | 0.048 | 0.012 |
| **`h4`** | 476 (3.07%) | 4.755 | 5.683 | **−0.928** (SIG) | −0.878 | −0.952 | −0.742 | 0.047 | 0.015 |
| **`*h90`** | 237 (1.53%) | 4.404 | 5.543 | **−1.139** (SIG) | −0.050 | −1.961 | −0.471 | 0.094 | 0.013 |
| **`h381`** | 468 (3.02%) | 4.327 | 5.801 | **−1.473** (SIG) | −1.350 | −1.404 | −1.158 | 0.015 | 0.009 |

*Caveat:* `h532` (`+2.018`) and `h90` (`-1.139`) are overwhelmingly driven by Staff `I`'s rigid framing conventions. By contrast, **`h10` (`+0.676`, `redup = 0.007`), `h63` (`+0.827`), `h6` (`+0.784`)** on the proclitic side and **`h381` (`-1.473`), `h4` (`-0.928`), `h200` (`-0.754`)** on the pre-restricted/enclitic side replicate with near-identical magnitudes across completely independent tablets (`cluster_01` vs. isolated excl. `I`). Their magnitudes (`±0.7` to `±1.5` bits) sit right between Rapa Nui CV-syllable space and word space—consistent with a mixed logosyllabic or morphosyllabic grammar rather than a purely uniform CV syllabary. No phonetic values are assigned.

---

## Experiment 3 — Blind Visual Adjudication of Disputed Readings (`adjudicate_disputes.py`)

**Setup.** `discrepancy_queue` holds `187` `disputed` rows (`78` unique CEIPP slots across 4 editions), of which **`118` rows (`58` Barthel + `60` Fischer)** have direct pixel feature vectors in `pixels/features.npy`. Each slot was scored *blind* against leave-one-object-out (LOO) prototypes of `ceipp_code` vs. `target_code` built strictly from `item != disputed_item` in the same tracing edition.

- **Positive control (487 undisputed `exact_5gram` anchors, 2-way LOO vs. random distractor):** **`449/487` (`92.20%`)**.
- **Overall adjudication (`108` testable of `118`; `10` untestable due to zero other-object prototypes):**
  - **LOO Prototype Cosine:** favors competing edition (`target_code`) in **`91/108` (`84.26%`)** vs. CEIPP in `17/108` (`15.74%`), `mean Δ(ceipp − target) = −0.1210` (Barthel: `42/53 = 79.25%`; Fischer: `49/55 = 89.09%`).
  - **LOO Top-5-NN Cosine (multimodality-robust):** favors competing edition in **`85/108` (`78.70%`)** (Barthel: `73.58%`; Fischer: `83.64%`).
  - **Barthel/Fischer cross-edition agreement (`50` slots testable in both):** **`39/50` (`78.0%`)** agree—**`37/50` (`74.0%`) both favor target**, only **`2/50` (`4.0%`) both favor CEIPP**, `11/50` split.

### Top Recurring Disagreement Pairs

| Pair | Queue Rows (All / B+F) | Testable B+F | Proto: CEIPP vs. Target | kNN-5: CEIPP vs. Target | Mean $\Delta$ | Prototype Pair Cos | Diagnosis |
|---|---:|---:|---:|---:|---:|---:|---|
| **`2 / 114`** | 12 / 6 (3 slots) | 0 / 6 | — | — | — | — | **Systematic one-way CEIPP-only coding anomaly** (see below) |
| **`1 / 11`** | 12 / 8 (4 slots) | 8 / 8 | 3 vs. 5 | 5 vs. 3 | −0.0100 | **0.977–0.983** | **Genuine visual near-identity** (tiny margins, allographic boundary) |
| **`200 / 600`** | 6 / 4 (2 slots) | 4 / 4 | **0 vs. 4** | **0 vs. 4** | **−0.2292** | 0.706–0.804 | **Clear consensus for `200`** (`Hv04/0012, 0015`; `cos 0.77–0.84` vs `0.51–0.65`) |
| **`61 / 64`** | 6 / 4 (2 slots) | 4 / 4 | **0 vs. 4** | **0 vs. 4** | −0.0750 | 0.779–0.846 | **Unanimous consensus for `64`** (`Aa03/0009, Ia14/0077`) |
| **`255 / 760`** | 6 / 4 (2 slots) | 4 / 4 | 1 vs. 3 | 4 vs. 0 | −0.0297 | 0.721–0.744 | **Genuine ambiguity / low-match** (`cos 0.45–0.56`; needs Keiti `Ev03` photo) |
| **`344 / 346`** | 6 / 4 (2 slots) | 4 / 4 | 1 vs. 3 | 2 vs. 2 | −0.0136 | 0.765–0.794 | **Visual near-tie**; already merged into `h256` in Tier 1 |
| **`300 / 330`** | 6 / 4 (2 slots) | 4 / 4 | 1 vs. 3 | 0 vs. 4 | −0.0559 | 0.911–0.923 | **Favors `300`** (`Pv10/0007, 0008`), high pair similarity |
| **`61 / 63`** | 5 / 4 (2 slots) | 4 / 4 | 0 vs. 4 | 1 vs. 3 | −0.0310 | 0.799–0.806 | `Va01/0024` tie; `Va01/0025` favors `63` |

**Diagnosis of `2 / 114`:** Code **`114` occurs ONLY 3 times in the entire 5-edition atlas—all 3 in CEIPP on Tahua line `Aa01`** (`ceipp/Aa01/0067, 0094, 0103`), and **0 times** in Barthel, Fischer, `rongopy`, or `rrtop`, all four of which read `2` (`002b`/`002`). The blind LOO cosine of those 3 tracings to other-object `2` is `0.531–0.818` (Barthel) and `0.602–0.709` (Fischer). The coding difference is systematic. Whether the wood supports a distinct variant remains open.

**Critical Caveat (Tracing-Prior Bias):** Because `pixels/features.npy` is rendered from Barthel and Fischer's own line tracings rather than raw tablet photographs, the `84.3%` target-favoring rate partly reflects **draftsman confirmation bias** (an editor who reads a damaged glyph as `200` tends to draw it like `200`). Treat these scores only as priorities for review (separating coding anomalies like `2/114` and clean mismatches like `200/600` from genuine visual near-ties like `1/11` and `255/760`), but final settlement of substantive disputes still requires original surface photographs.

---

## Reproduction

```bash
python3 rongorongo/discovery/test_precision.py
bash rongorongo/discovery/run.sh
python3 verify_research.py
```
