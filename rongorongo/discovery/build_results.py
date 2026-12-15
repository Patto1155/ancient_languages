#!/usr/bin/env python3
"""Combine outputs of Experiments 1-3 into a concise (<100 KB) results.json."""

from __future__ import annotations

import json
from pathlib import Path

DISCOVERY_DIR = Path(__file__).resolve().parent
LOCAL_DIR = DISCOVERY_DIR / "local"
OUT_PATH = DISCOVERY_DIR / "results.json"


def main() -> None:
    exp1 = json.loads((LOCAL_DIR / "exp1_core_vs_tail.json").read_text(encoding="utf-8"))
    exp2 = json.loads((LOCAL_DIR / "exp2_segmentation_particles.json").read_text(encoding="utf-8"))
    exp3 = json.loads((LOCAL_DIR / "exp3_adjudicate_disputes.json").read_text(encoding="utf-8"))

    # Keep results.json concise (<100 KB) while preserving all headline tables & key cases
    compact_exp1 = {
        "inventory": exp1["inventory"],
        "object_localization": {
            "n_tablets": exp1["object_localization"]["n_tablets"],
            "core_summary": exp1["object_localization"]["core_summary"],
            "tail_summary": exp1["object_localization"]["tail_summary"],
            "tail_vs_core_mannwhitney": exp1["object_localization"]["tail_vs_core_mannwhitney"],
            "tablet_concentration_top12": exp1["object_localization"]["tablet_concentration"][:12],
            "top_localized_tail_signs": exp1["object_localization"]["top_localized_tail_signs"][:15],
        },
        "positional_ligature": exp1["positional_ligature"],
        "visual_similarity": {
            k: (v[:10] if isinstance(v, list) else v)
            for k, v in exp1["visual_similarity"].items()
        },
        "distributional_context": {
            k: (v[:10] if isinstance(v, list) else v)
            for k, v in exp1["distributional_context"].items()
        },
    }

    compact_exp3 = {
        "queue_overview": exp3["queue_overview"],
        "overall_adjudication": exp3["overall_adjudication"],
        "positive_control_2way_loo": exp3["positive_control_2way_loo"],
        "code_114_diagnostic": exp3["code_114_diagnostic"],
        "focus_pairs": {
            k: {
                "total_queue_rows_all_editions": v["total_queue_rows_all_editions"],
                "unique_ceipp_slots_bf": v["unique_ceipp_slots_bf"],
                "summary": v["summary"],
                "cases": [
                    {
                        "ceipp_id": c["ceipp_id"],
                        "edition": c["edition"],
                        "ceipp_code": c["ceipp_code"],
                        "target_code": c["target_code"],
                        "n_loo_ceipp": c["n_loo_ceipp"],
                        "n_loo_target": c["n_loo_target"],
                        "cos_ceipp": c["cos_ceipp"],
                        "cos_target": c["cos_target"],
                        "delta": c["delta_proto_ceipp_minus_target"],
                        "pair_cos": c["proto_pair_cosine"],
                        "verdict": c["verdict"],
                    }
                    for c in v["cases"]
                ],
            }
            for k, v in exp3["focus_pairs"].items()
        },
    }

    combined = {
        "schema_version": "1.0.0",
        "seed": 42,
        "experiment_1_core_vs_tail": compact_exp1,
        "experiment_2_segmentation_and_particles": exp2,
        "experiment_3_blind_visual_adjudication": compact_exp3,
    }
    text = json.dumps(combined, indent=2) + "\n"
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
