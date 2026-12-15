# Rapa Nui Corpora & Échancrée 3D Collation

Zero-heavy-dependency (Python 3 stdlib) fetcher and collation tools for Rapa Nui linguistic reference corpora and the INSCRIBE 3D re-reading of tablet **D** (*Échancrée*).

## Provenance & Licensing

All third-party datasets are downloaded into `local/` (git-ignored) and SHA-256-verified in `local/sources.json`:

1. **Walworth Polynesian CLDF (`walworth_forms.csv`)**
   - Source: `lexibank/walworthpolynesian` (`cldf/forms.csv`)
   - License: CC BY 4.0 (Lexibank / CLDF)
2. **Horley allograph map (`horley_map.json`)**
   - Source: `john-agentic-ai-tools/rongorongo-lab` (`data/horley_map.json`)
   - Purpose: Barthel-to-Horley sign/allograph reduction mapping
3. **Échancrée 3D transcription (`tablets_echancree.json`)**
   - Source: `john-agentic-ai-tools/rongorongo-lab` (`data/tablets_echancree.json`)
   - Citation: Lastilla, L., Ravanelli, R., Valerio, M. & Ferrara, S. (2022), *Digital Scholarship in the Humanities* 37(2): 497–518 (`doi:10.1093/llc/fqab070`), CC BY-NC. Textual catalogue of readings only; no figures or 3D meshes are reproduced.
4. **Rapa Nui chants (`rapanui_chants.txt`)**
   - Source: `john-agentic-ai-tools/rongorongo-lab` (`data/rapanui_chants.txt`)
5. **Rongopy Rapa Nui texts (`rongopy_rapanui/`)**
   - Source: `jgregoriods/rongopy` (`rapa_nui_texts/`: `barthel.txt`, `blixen.txt`, `fischer.txt`)

## Reproduction

```bash
python3 rongorongo/rapanui/fetch.py
python3 rongorongo/rapanui/collate_echancree.py
```

Outputs are written to `rongorongo/rapanui/local/`:
- `local/sources.json` (URL, relative path, SHA-256, byte count for all 7 fetched files)
- `local/echancree_collation.json` and `local/echancree_collation.txt`

## Échancrée (Tablet D) Collation Summary

Comparing INSCRIBE 3D (`local/tablets_echancree.json`) against CEIPP (`item='D', edition='ceipp'`) in `rongorongo/atlas/local/atlas.sqlite` (read-only) across all 14 lines (`Da1–Da8`, `Db1–Db6`):

| Metric | Value |
|---|---:|
| Lines compared | 14 (`Da1–Da8`, `Db1–Db6`) |
| CEIPP units | 202 |
| INSCRIBE units | 209 |
| Aligned unit pairs | 197 |
| Exact Barthel code match | 116 (58.9%) |
| Alternative / stacking-order match | 24 |
| Both uncertain (`000!` vs `*` / `[...]`) | 9 |
| Compatible total | 149 (75.6%) |
| Substantive discrepancies | 48 |
| CEIPP-only units | 5 |
| INSCRIBE-only units | 12 |

### `NEXT.md` Spot-Check Positions

| Position | CEIPP (`atlas.sqlite`) | INSCRIBE 3D | Status & Note |
|---|---|---|---|
| `Da1.7` | `007` | `7` (pos 10) | `exact_match` (offset by 3 extra leading lost/damaged `*` tokens in INSCRIBE `Da1`; immediately followed by `Da1.8`: CEIPP `000!` vs INSCRIBE `94`) |
| `Da3.2` | `200:042.041` | `42:200.41/11` (pos 2) | `alt_or_order_match` (reversed stacking order `42:200` vs `200:042`, plus `41/11` alternative) |
| `Db6.14` | `041` | `22f` (pos 14) | `discrepancy` (substantive re-reading on 3D surface; preceded by `Db6.13` stacking swap `009:042` vs `42:9`) |
