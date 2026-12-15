# Controlled Core-49 ↔ Rapa Nui CV-Syllable Decipherment Test

`logosyllabic_control.py` tests whether the top 49 Tier-1 Rongorongo Core graphemes (leaving the 129 Tail signs as logographic breaks, per [REPORT.md](REPORT.md)) behave like a 1-to-1 phonetic substitution of the 49 Rapa Nui `(C)V` syllables (`1,974` Kieviet grammar + chant lines, `48,152` CV bigrams).

A simulated-annealing bigram QAP solver (`16` restarts × `8,000` swaps) fits a bijection on `cluster_01` (`{A,B,E,G,H,K,P,Q,R}`, `7,158` Core-49 bigrams) and evaluates the frozen mapping on the **17 isolated holdout objects** (`3,763` Core-49 bigrams).

## Results

| Condition | Holdout LL (nats/bigram) | Gain over Random | Gain over Freq-Rank | Exact Syllable Recovery | Restart Consensus |
|---|---:|---:|---:|---:|---:|
| **Positive control (Known-answer Rapa Nui CV cipher)** | `-3.1472` | **+1.6414** | — | **95.9% (`47/49`)** · Top-10: **100%** | 16.5% |
| **Rongorongo Core-49 ↔ Rapa Nui CV-49** | `-4.4023` | **+0.4353** | **−0.3106 (loses)** | n/a | **9.9%** |
| **Negative Control A: Shuffled Rongorongo Core-49** | `-4.4262` | **+0.4318** | — | n/a | **11.9%** |
| **Negative Control B: Permuted Rapa Nui matrix** | `-4.6537` | +0.1949 | — | n/a | 3.5% |

## Interpretation (Clean Negative Result)

1. **The solver works on a real cipher:** On a scrambled Rapa Nui CV stream, the exact same annealing solver recovers **47/49 syllables (95.9%)** and **10/10 top syllables** (`+1.6414` nats/bigram over random).
2. **Rongorongo Core-49 fails every control for a 1-to-1 Rapa Nui CV syllabary:**
   - Its held-out gain over random (`+0.4353`) is **indistinguishable from order-shuffled Rongorongo (`+0.4318`)** — meaning the apparent gain comes purely from matching unigram frequency shapes, not bigram phonotactics.
   - The annealed bijection **loses to naive frequency-rank matching** on unseen tablets (`-4.4023` vs. `-4.0916`, `Δ = -0.3106`).
   - Independent restarts converge **less** on real Rongorongo (`9.9%`) than on shuffled Rongorongo (`11.9%`), showing zero identifiable phonetic solution.

## What This Rules Out vs. Leaves Open

- **Rules out:** A clean 1-to-1 bijection from Tier-1 Core-49 graphemes to Rapa Nui CV syllables (under current Horley segmentation).
- **Leaves open:** (a) polyphony/homophony or vowel-underspecified syllabograms (e.g. `C+any V`), (b) morphemic/logographic/compressed-chant encoding where signs encode whole roots/stems or mnemonic cues rather than every spoken syllable, or (c) remaining allograph/compound segmentation errors in Tier 1.

## Reproduction

```bash
python3 rongorongo/discovery/logosyllabic_control.py
```
