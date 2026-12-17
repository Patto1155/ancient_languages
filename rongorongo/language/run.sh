#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"

cd "$ROOT"
python3 rongorongo/language/corpus_genres.py
python3 rongorongo/language/morpheme_structure.py
python3 rongorongo/language/phrase_grammar.py

python3 - <<'PY'
import json
from pathlib import Path

lang_dir = Path("rongorongo/language")
local_dir = lang_dir / "local"

ex1 = json.loads((local_dir / "corpus_genres.json").read_text(encoding="utf-8"))
ex2 = json.loads((local_dir / "morpheme_structure.json").read_text(encoding="utf-8"))
ex3 = json.loads((local_dir / "phrase_grammar.json").read_text(encoding="utf-8"))

# Keep results.json concise (< 150 KB) by trimming bulky per-line sequences from ex1
ex1_compact = {
    "meta": ex1["meta"],
    "tablet_level": ex1["tablet_level"],
    "line_level": {
        "pca": ex1["line_level"]["pca"],
        "clustering_metrics_by_k": ex1["line_level"]["clustering_metrics_by_k"],
        "best_k_by_silhouette": ex1["line_level"]["best_k_by_silhouette"],
        "best_k_clusters": ex1["line_level"]["best_k_clusters"],
        "compendium_k": ex1["line_level"]["compendium_k"],
        "tablet_compendium_map": [
            {k: v for k, v in row.items() if k != "line_sequence"}
            for row in ex1["line_level"]["tablet_compendium_map"]
        ],
    },
    "recto_vs_verso": {
        "n_two_sided_tablets": ex1["recto_vs_verso"]["n_two_sided_tablets"],
        "tablets": ex1["recto_vs_verso"]["tablets"],
        "corpus_wide_directional": ex1["recto_vs_verso"]["corpus_wide_directional"],
        "significant_tablet_shifts_fdr05": ex1["recto_vs_verso"]["significant_tablet_shifts_fdr05"],
    },
}

def compact_frame_row(r):
    return {
        "frame": r["frame"],
        "tokens": r["tokens"],
        "n_distinct_fillers": r["n_distinct_fillers"],
        "n_tablets": r["n_tablets"],
        "n_non_hpq_tablets": r["n_non_hpq_tablets"],
        "tail_rate": r["tail_rate"],
        "tail_odds_ratio": r["tail_odds_ratio"],
        "tail_p": r["tail_p"],
        "tail_bh_q": r["tail_bh_q"],
        "left_asym": r["left_asym"],
        "right_asym": r["right_asym"],
        "top3_fillers": r["top_fillers"][:3],
    }

def trim_ex3_block(b):
    return {
        "pattern": b["pattern"],
        "n_total_unique_frames": b["n_total_unique_frames"],
        "n_eligible_frames": b["n_eligible_frames"],
        "eligible_slot_tokens": b["eligible_slot_tokens"],
        "corpus_tokens": b["corpus_tokens"],
        "symmetry_breakdown": b.get("symmetry_breakdown"),
        "tail_enrichment": b["tail_enrichment"],
        "framing_asymmetry": b["framing_asymmetry"],
        "top_frames_by_freq": [compact_frame_row(r) for r in b["top_frames_by_freq"][:10]],
        "top_tail_enriched_frames": [compact_frame_row(r) for r in b["top_tail_enriched_frames"][:6]],
        "top_core_enriched_frames": [compact_frame_row(r) for r in b["top_core_enriched_frames"][:4]],
    }

ex3_compact = {
    "meta": ex3["meta"],
    "whole_corpus_excl_I": {k: trim_ex3_block(v) for k, v in ex3["whole_corpus_excl_I"].items()},
    "whole_corpus_incl_I": {k: trim_ex3_block(v) for k, v in ex3["whole_corpus_incl_I"].items()},
    "retrospective_holdout_cluster01_to_isolated": ex3["retrospective_holdout_cluster01_to_isolated"],
}

combined = {
    "experiment_1_corpus_genres": ex1_compact,
    "experiment_2_morpheme_structure": ex2,
    "experiment_3_phrase_grammar": ex3_compact,
}

out_path = lang_dir / "results.json"
text = json.dumps(combined, indent=2) + "\n"
out_path.write_text(text, encoding="utf-8")
size_kb = len(text.encode("utf-8")) / 1024.0
print(f"Wrote {out_path} ({size_kb:.1f} KB)")
assert size_kb < 150.0, f"results.json too large: {size_kb:.1f} KB"
PY
