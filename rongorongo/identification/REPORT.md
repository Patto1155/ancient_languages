# Rongorongo Character Identification Engine v2 — Benchmark Report

**Branch:** `feature/character-identification-v2`  
**Scope:** Leak-free cross-tablet & cross-family character identification, simulated wood-loss robustness, calibrated abstention, and real surface photograph transfer (Keiti `Ev`).

## 1. Summary of Results

### A. Apples-to-Apples Transfer (`transfer_v1`, n = 507 held-out triplet centers)
Exact split match to [`rongorongo/pixel_experiments/transfer.py`](../pixel_experiments/transfer.py): train on `B,E,G,H,K,M,N,P,Q,R` (`n = 7,425`), test on held-out lines of `C,D,T` (`n = 507`).

| Edition | Condition | 24×24 Baseline | Prev Best (Pix+Skel) | Tier A Geo | Tier B MetricNet | **Hybrid v2** | **Top-5** | **Macro Recall** | **Sel @ 70%** | **Abstention AUROC** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Barthel** | Intact | 58.19% | 59.17% | 66.47% | 73.77% | **74.16%** | **87.57%** | **57.90%** | **88.17%** | **0.852** |
| **Barthel** | Band loss | 49.31% | 50.69% | 61.54% | 63.12% | **65.88%** | **83.23%** | **48.94%** | **81.41%** | **0.834** |
| **Barthel** | Random damage | 51.08% | — | 59.96% | 66.47% | **67.65%** | **86.59%** | **50.51%** | **83.66%** | **0.855** |
| **Fischer** | Intact | 50.10% | 54.83% | 61.34% | **70.61%** | 69.63% | **84.02%** | **51.23%** | **85.63%** | **0.864** |
| **Fischer** | Band loss | 45.56% | 44.97% | 57.00% | 57.00% | **62.72%** | **81.26%** | **43.22%** | **77.46%** | **0.832** |
| **Fischer** | Random damage | 46.55% | — | 58.58% | 63.91% | **65.88%** | **83.23%** | **45.38%** | **80.28%** | **0.829** |

### B. Zero-Leak Parallel-Family Holdout (`family_holdout`)
Train strictly on `cluster_01` (`{A,B,E,G,H,K,P,Q,R}`, `n = 8,993` Barthel / `8,997` Fischer); test on **all** numbered glyphs of the isolated tablets (`{C,D,F,I,J,L,M,N,O,S,T,U,V,W,X,Y}`, `n = 4,868` Barthel / `5,060` Fischer).

| Edition | Condition | 24×24 Baseline | Tier A Geo | Tier B MetricNet | **Hybrid v2** | **Top-5** | **Macro Recall** | **Sel @ 70%** | **Abstention AUROC** |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Barthel (n=4,868)** | Intact | 54.56% | 63.85% | 71.06% | **71.59%** | **83.24%** | **38.39%** | **88.64%** | **0.871** |
| **Barthel (n=4,868)** | Band loss | 45.79% | 59.14% | **64.19%** | 62.70% | **79.87%** | **32.99%** | **77.08%** | **0.785** |
| **Barthel (n=4,868)** | Random damage | 50.60% | 59.92% | 65.59% | **67.71%** | **81.90%** | **34.10%** | **83.83%** | **0.857** |
| **Fischer (n=5,060)** | Intact | 50.47% | 58.46% | **69.49%** | 69.11% | **82.59%** | **34.59%** | **84.39%** | **0.828** |
| **Fischer (n=5,060)** | Band loss | 46.23% | 54.21% | 61.07% | **62.53%** | **79.41%** | **29.14%** | **77.61%** | **0.827** |
| **Fischer (n=5,060)** | Random damage | 45.89% | 55.12% | 63.04% | **64.82%** | **80.36%** | **31.11%** | **79.45%** | **0.818** |

### C. Real Surface Photograph Benchmark — Keiti `Ev`
1. **Photo-to-Photo (other-line retrieval, n = 108, direct match to `surface/audit.py`):**
   - Previous Hessian ridge 32×32 cosine: **12/108 (11.11%)**
   - Commonest frequency baseline: **20/108 (18.52%)**
   - **Hessian ridge + multi-scale HOG (`ridge_hog`)**: **24/108 (22.22%)**, Top-5 **32.41%** *(2× previous visual retrieval; first visual method to beat the frequency baseline)*
   - `ridge_metric_net`: **16/108 (14.81%)** | `raw_photo_metric_net`: **14/108 (12.96%)** | `raw_photo_hog`: **13/108 (12.04%)**
2. **Zero-Shot Photo → Other-Tablet Vector Bank (n = 190 single-component crops; tablet `E` completely excluded):**
   - `raw_photo_to_vector_hog`: **24/190 (12.63%)**, Top-5 **25.79%**, Tier-1 **13.16%**, Sel @ 70% **17.29%**
   - `raw_photo_to_vector_hybrid`: **23/190 (12.11%)**, Top-5 **25.26%**, Abstention AUROC **0.678**

## 2. Key Findings & Next Engineering Priorities

1. **Large, consistent leap on tracings & damaged glyphs (+15 to +19 pts):** Combining polarity-invariant multi-scale HOG + Chamfer distance transforms (Tier A) with a compact damage-augmented ResNet-SE CosFace encoder (Tier B) lifts held-out recognition from **54.8–59.2%** to **69.6–74.2%** Top-1 (**82.6–87.6%** Top-5), with **+16 to +19 pts** on unweighted macro recall and **84–89%** selective accuracy at 70% coverage (`AUROC 0.82–0.87`).
2. **Live check on `barthel/Gv06/0008`:** Top-5 candidates are `354` (`h256`), `254` (`h256`), `760`, `375`, `344` (`h256`) — `002` does not appear in Top-5, reinforcing that `Gv06/0008` does not visually match an intact `002`.
3. **Why real surface photos remain hard (22.2% vs. 71–74%):** Keiti crops use unverified/estimated bounding boxes (often clipping strokes or including neighboring lines) and bright chalk retouching. Synthetic photo augmentation alone is not enough to bridge loose photographic crops to clean vector masks.
4. **Recommended next build steps:**
   - **Cataloging & Surface Registration Workbench:** Piecewise line-curve registration with held-out landmark RMSE checks + upgraded blind multi-plate tracing UI so surface crops have verified coordinates and clean groove/damage masks.
   - **2D Ligature Decomposition:** Native-coordinate component segmentation for the 2,428 entries in `ligature_catalog`, feeding decomposed components into the v2 identification engine.
   - **Part-Level Fine-Grained Head:** Dedicated attribute/tip discriminators (e.g., forked tip vs. curved fingers on `6` vs. `64`) once higher-resolution surface photography or 3D reliefs are acquired.
