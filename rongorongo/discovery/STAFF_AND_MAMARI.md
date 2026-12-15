# Artifact-Level Structural Tests: Santiago Staff (`I`) & Mamari (`C`)

Two falsifiable, zero-overclaim structural studies examining what kinds of texts the **Santiago Staff (`I`)** and **Mamari (`C`)** actually contain—without assuming phonetic values.

---

## 1. Santiago Staff (`I`): Triad Enumeration vs. Genealogical / Creation-Chant Chaining (`staff_chains.py`)

**Hypothesis tested:** If the Staff's `[X.76 — Y — Z]` triads encode a linked genealogy (*"A begat B, B begat C"*) or a creation chant (*"X + Y → Z, Z + W → …"*), then signs at the end of frame $k$ should carry over into frame $k+1$ significantly more often than when frame order is shuffled within each line (`1,000` shuffles, `seed = 42`).

### Frame-Length Distribution (`359` clean `76`-closed frames across 14 lines)
- **Exact 2-interior triads (`X.76 — Y — Z`):** **`212 / 359` (`59.1%`)** — dominant on 13 of 14 lines (`50%–68%`; only `Ia04` drops to `30.4%`).
- Other clean frame lengths: `0` interiors (`36`), `1` (`63`), `3` (`26`), `4+` (`22`).

### Adjacent-Frame Chaining vs. 1,000 Within-Line Shuffles (`296` clean pairs; `118` triad pairs)

| Metric | Observed | Shuffle Null Mean | Ratio | $p_{\text{greater}}$ | $p_{\text{less}}$ | Verdict |
|---|---:|---:|---:|---:|---:|---|
| Head repeat (`X_k` overlaps `X_{k+1}`) | 7.56% | 8.72% | 0.87× | 0.754 | 0.253 | Null |
| **Genealogy chain (`last_k → head_{k+1}`)** | 5.74% | 4.95% | 1.16× | 0.256 | 0.746 | **Null** |
| **Triad chain (`Z_k → next X or Y`)** | 7.63% | 9.37% | 0.81× | 0.703 | 0.298 | **Null** |
| **Last interior → next first interior** | **0.68%** | **3.26%** | **0.21×** | 1.000 | **0.000** | **Strong anti-chaining** |
| Any interior overlap (excl. `76/530/532/90`) | **9.80%** | **13.30%** | **0.74×** | 0.976 | **0.024** | **Anti-chaining** |

**Rapa Nui chant benchmark (`609` digitized lines):** Real Rapa Nui chants show the *opposite* behavior—strong positive line-to-line content-word overlap (**`24.34%`** vs. `6.43%` shuffled, `p = 0.000`) and positive last→first chaining (**`0.82%`** vs. `0.15%`, `p = 0.000`).

**Interpretation:** The Santiago Staff is genuinely dominated by 2-interior triads (`59.1%`), **but it does not chain like a genealogy or linked creation chant**. Consecutive frames actively *avoid* repeating interior content signs (`0.74×`, `p = 0.024`; `0.21×` last→first, `p = 0.000`), consistent with an **enumeration / register of distinct items or pairs** rather than a linked `A–B | B–C` chain.

---

## 2. Full 28-Line Structural Map of Mamari (`C`) (`mamari_map.py`)

Mamari (`951` CEIPP numbered signs / `1,059` Tier-1 tokens across 28 lines) is **not** a single homogeneous text. It partitions into distinct structural blocks:

| Section | Lines | CEIPP Signs | `040` / 100 | `711` | `200` | `076` | Redup / 100 | `ABAB` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Calendar (`Ca06–08`)** | 3 | 119 (12.5%) | **21.85** | 7 | 0 | 0 | **12.50** | 1 |
| **Recto non-calendar (`Ca01–05, 09–14`)** | 11 | 373 (39.2%) | 2.14 | 0 | **11** | 0 | 8.01 | 6 |
| **Verso (`Cb01–14`)** | 14 | 459 (48.3%) | 2.40 | 3 | **0** | 0 | 5.68 | **14** |

### Key Structural Findings Outside the Calendar (`87.5%` of Mamari)
1. **Calendar isolation:** Crescent `040` density drops **10×** outside `Ca06–08`, and none of the 8-sign calendar divider bigrams (`390-41-378-41-670-8-78-711`) recur anywhere else on Mamari. Sign `076` is completely absent (`0 / 951`) from the entire tablet, and `200` occurs exclusively on Recto non-calendar lines (`11` vs. `0` on Verso).
2. **Three additional repeating formulaic blocks** (two anchored by Mamari's signature localized Tail sign **`760`**):
   - **`Ca03`:** `380 — 1 — 22` repeats **5×** on `Ca03` alone (`380 — 1` occurs `20×` across 6 lines).
   - **`Ca10–Ca12`:** A long repeating formula **`2 — 10 — 70 — 760 — 40 — 6 — (400 | 430 — 47)`** repeats **6×** across `Ca10–12`.
   - **`Cb06–Cb07`:** **`66 — 760 — 4`** repeats **6×** (`Cb06` ×3, `Cb07` ×3), with its reordered variant `66 — 4 — 760` on `Ca04` (×2) and `Cb10`.
   - **`Cb08–Cb11`:** Concentrated rhythmic `ABAB` chant alternation (`14` ABABs on Verso vs. `1` in the calendar), including `4-3-4-3` (shared with `P:Pr05`, `Q:Qr05`) and `4-2-4-2` (shared with `A:Ab05`).
3. **Cross-tablet bridges outside the calendar:** `Ca01` shares the 5-sign opening sequence `1 — 9 — 755 — 50 — 10` with `E:Er09`, `R:Ra05`, `S:Sa07`, `P:Pr01`; `Cb03` shares a 5-sign sequence `1 — 72 — 77 — 27 — 711` with Vienna `N:Na02`.

## Reproduction

```bash
python3 rongorongo/discovery/staff_chains.py
python3 rongorongo/discovery/mamari_map.py
```
