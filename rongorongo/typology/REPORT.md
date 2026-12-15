# Rongorongo & Rapa Nui Typological Comparison

Information-theoretic, Zipf/Heaps, and structural repetition comparison across six streams: raw and Horley-mapped Rongorongo (CEIPP unflagged numbered codes), Rapa Nui CV syllables and words, and matched shuffled negative controls.

## Methodology

### Corpora & Filtering
- **Rongorongo CEIPP (`atlas.sqlite`, read-only):** All marks where `edition='ceipp'`, `status='numbered'`, `code IS NOT NULL`, and `code <> 0` (`13,662` tokens across `287` lines). Bigrams, adjacent reduplications, and `ABAB` 4-grams are computed strictly within line boundaries.
- **Horley-mapped CEIPP:** Raw CEIPP lines transformed by `rongorongo/rapanui/local/horley_map.json` (precedence: `ligatures > splits > merges`; `116` ligature hits, `2` split hits, `189` merge hits). **Caveat:** `horley_map.json` is explicitly marked `PRELIMINARY / ILLUSTRATIVE` in its `_meta.STATUS`; stream 2 exercises the transform pipeline and is **not** a verified Horley (2021) corpus.
- **Rapa Nui running texts:** Combined `rapanui_chants.txt` (`85` lines) and `rongopy_rapanui/{barthel,blixen,fischer}.txt` (`351 + 242 + 10` lines), stripping `[...]` citation headers and deduplicating exact normalized lines (`688` raw -> `576` unique lines).
- **Walworth CLDF lexical check (`walworth_forms.csv`, `Language_ID='Rapanui'`):** `252` lexical entries yielding `610` CV tokens and `51` distinct CV syllable types, cross-checking the phonemic syllabifier against a curated Polynesian wordlist.

### Exact Rapa Nui `(C)V` Syllabifier
Rapa Nui has strictly open `(C)V` syllables (no consonant clusters, no codas) over 10 consonants `{p, t, k, m, n, ŋ, v, h, r, ʔ}` and 5 vowels `{a, e, i, o, u}` (55 theoretical syllable types):
1. Lowercase and NFD-decompose Unicode, stripping combining diacritics/macrons (`ā -> a`, etc.).
2. Map glottal stop variants (`'`, `’`, `ʻ`, `` ` ``, `ʔ`) to `ʔ`.
3. Map velar nasal spellings (`ng` and Barthel/Polynesian `g`, e.g. `ga`, `rega`) to `ŋ`.
4. Drop non-phonemic characters, then scan each word left-to-right: emit `CV` if a consonant is followed by a vowel (advance 2), emit `V` if a vowel appears without onset (advance 1), and skip any stray coda consonant.

### Metrics
- **H1 (bits):** Unigram Shannon entropy $-\sum p(x)\log_2 p(x)$.
- **H2|1 (bits) & H2/H1:** Conditional bigram entropy $H(X_t \mid X_{t-1})$ within line boundaries, and its ratio to `H1`.
- **Top-52:** Share of all tokens covered by the 52 most frequent types (Pozdniakov & Pozdniakov 2007 benchmark).
- **Zipf $\alpha$:** Negated OLS slope of $\log(\text{freq})$ vs $\log(\text{rank})$.
- **Heaps $\beta$:** OLS slope of $\log V(N)$ vs $\log N$ across 50 log-spaced checkpoints.
- **Redup:** Adjacent repetition rate $P(X_t = X_{t+1})$ over within-line bigrams.
- **ABAB:** Alternating 4-gram rate $P(X_t = X_{t+2} \land X_{t+1} = X_{t+3} \land X_t \neq X_{t+1})$ over within-line 4-grams.
- **Negative controls (A & B):** Global random permutation of tokens preserving exact line lengths, averaged over `20` shuffles (`seed=42`).

## Results

| Stream | Tokens | Types | H1 (bits) | H2\|1 (bits) | H2/H1 | Top-52 | Zipf $\alpha$ | Heaps $\beta$ | Redup | ABAB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Rongorongo CEIPP (raw Barthel) | 13,662 | 629 | 7.230 | 4.840 | 0.669 | 65.4% | 1.517 | 0.692 | 3.51% | 1.47% |
| 2. Rongorongo CEIPP (`horley_map`) | 13,778 | 627 | 7.181 | 4.822 | 0.671 | 66.4% | 1.519 | 0.690 | 3.50% | 1.47% |
| 3. Rapa Nui CV syllables | 13,336 | 49 | 5.012 | 4.376 | 0.873 | 100.0% | 1.156 | 0.391 | 3.72% | 3.23% |
| 4. Rapa Nui words | 7,005 | 956 | 7.791 | 3.512 | 0.451 | 55.9% | 1.042 | 0.813 | 1.51% | 0.71% |
| 5. Control A: Shuffled CEIPP (20×) | 13,662 | 629 | 7.230 | 5.353 | 0.740 | 65.4% | 1.517 | 0.634 | 1.40% | 0.01% |
| 6. Control B: Shuffled Rapa Nui CV (20×) | 13,336 | 49 | 5.012 | 4.884 | 0.974 | 100.0% | 1.156 | 0.293 | 4.11% | 0.16% |
| 7. CEIPP `grapheme_map` Tier 1 merge-only | 13,662 | 499 | 6.748 | 4.956 | 0.734 | 75.0% | 1.637 | 0.656 | 3.78% | 1.59% |
| 8. CEIPP `grapheme_map` Tier 1 (merges + splits) | 15,512 | 181 | 5.984 | 4.982 | 0.832 | 86.0% | 1.928 | 0.502 | 4.18% | 1.59% |
| 9. CEIPP `grapheme_map` Tier 1+2 | 15,512 | 180 | 5.975 | 4.982 | 0.834 | 86.4% | 1.936 | 0.501 | 4.19% | 1.59% |
| 10. Control C: Shuffled Tier 1 (20×) | 15,512 | 181 | 5.984 | 5.455 | 0.912 | 86.0% | 1.928 | 0.455 | 2.42% | 0.06% |

Streams 7–10 use the audited [`grapheme_map.json`](../taxonomy/REPORT.md), built from rongopy's Horley encoding plus empirical parallels. Unlike stream 2's illustrative `horley_map.json`, this is a published encoding, but it includes compound decomposition (321 codes split, +1,850 tokens). Use stream 7 for allograph merging alone.

## Honest Interpretation

0. **The grapheme-map update partly tests hypothesis (b) below.** Under Tier 1, CEIPP moves toward the Rapa Nui syllable stream: types 629→181, H2/H1 0.669→0.832 and Heaps β 0.692→0.502. Its sequential structure persists against a matched shuffle (H2|1 4.982 vs 5.455; ABAB 1.59% vs 0.06%). Most of the shift comes from splitting compounds into components; merge-only gives 629→499 and H2/H1 0.734. 181 types remain about 3.5× a CV syllabary's 49, so this is not evidence of a syllabic reading.

1. **Rongorongo has strong non-random sequential structure:** Relative to its length- and vocabulary-matched shuffled control (Control A), CEIPP shows lower conditional entropy (`H2|1 = 4.840` vs `5.353` bits; `H2/H1 = 0.669` vs `0.740`), 2.5× higher adjacent reduplication (`3.51%` vs `1.40%`), and ~150× higher alternating `ABAB` patterning (`1.47%` vs `0.01%`).
2. **Intermediate between a pure CV syllabary and word-level Rapa Nui:** At nearly identical corpus length (`13,662` vs `13,336` tokens), raw CEIPP sits between Rapa Nui CV syllables (`H1 = 5.012`, `49` types, `Heaps β = 0.391`, `H2/H1 = 0.873`) and Rapa Nui words (`H1 = 7.791`, `956` types, `Heaps β = 0.813`, `H2/H1 = 0.451`).
3. **Why this does not establish decipherment or script type:** Two distinct hypotheses can produce this intermediate profile: (a) a mixed logosyllabic or semasiographic/mnemonic system, or (b) an over-split Barthel catalogue where uncollapsed allographs and ligatures inflate type count (`629` types, `Top-52 = 65.4%`) and `H1`. Because `horley_map.json` is only an illustrative placeholder (`629 -> 627` types), testing hypothesis (b) requires a plate-verified allograph reduction.
4. **Rhythmic `ABAB` repetition is elevated in both corpora:** Both Rongorongo (`1.47%` vs `0.01%` shuffled) and Rapa Nui chants (`3.23%` CV / `0.71%` word vs `0.16%` shuffled CV) exhibit strong `ABAB` alternation, consistent with—but not uniquely diagnostic of—chant/reduplicative structure.

## Reproduction

```bash
python3 rongorongo/rapanui/fetch.py
python3 rongorongo/typology/analyze.py
```

Machine-readable metrics are saved to `rongorongo/typology/results.json`.
