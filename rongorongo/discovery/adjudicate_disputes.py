#!/usr/bin/env python3
"""Experiment 3: Blind Visual Adjudication of Top Disputed Cross-Edition Readings.

Queries `discrepancy_queue` in `atlas.sqlite` for `kind = 'disputed'` rows,
and scores each Barthel/Fischer vector-witnessed disputed slot *blind* against
leave-one-object-out (LOO) prototypes of `ceipp_code` vs. `target_code` using
`pixels/features.npy` and `pixels/index.csv`.

Also evaluates a 500-slot positive control on undisputed `exact_5gram` anchors
to calibrate blind LOO prototype accuracy, and diagnoses the top recurring
disagreement pairs (`2/114`, `1/11`, `255/760`, `200/600`, `61/64`, `344/346`,
`300/330`, `61/63`).
"""

from __future__ import annotations

import csv
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

DISCOVERY_DIR = Path(__file__).resolve().parent
RR_DIR = DISCOVERY_DIR.parent
ATLAS_PATH = RR_DIR / "atlas" / "local" / "atlas.sqlite"
PIXELS_DIR = RR_DIR / "atlas" / "local" / "pixels"

SEED = 42
FOCUS_PAIRS = [(2, 114), (1, 11), (255, 760), (200, 600), (61, 64), (344, 346), (300, 330), (61, 63)]


def load_pixel_index() -> tuple[dict[str, dict], dict[tuple[str, int], list[tuple[str, int]]]]:
    """Return (id -> row dict, (edition, code) -> list of (item, row_idx))."""
    by_id: dict[str, dict] = {}
    bank: dict[tuple[str, int], list[tuple[str, int]]] = defaultdict(list)

    with open(PIXELS_DIR / "index.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            r_idx = int(row["row"])
            row["row_idx"] = r_idx
            by_id[row["id"]] = row
            if row["status"] == "numbered" and row["code"]:
                c = int(row["code"])
                if c != 0:
                    bank[(row["edition"], c)].append((row["item"], r_idx))
    return by_id, bank


def build_loo_prototype(
    feats: np.ndarray,
    bank: dict[tuple[str, int], list[tuple[str, int]]],
    edition: str,
    code: int,
    exclude_item: str,
) -> tuple[np.ndarray | None, np.ndarray | None, int]:
    """Return (unit_proto, instance_rows_array, n_instances) excluding `exclude_item`."""
    rows = [idx for it, idx in bank.get((edition, code), []) if it != exclude_item]
    if not rows:
        return None, None, 0
    arr = np.array(rows, dtype=np.int32)
    v = feats[arr].mean(axis=0).astype(np.float64)
    nrm = np.linalg.norm(v)
    if nrm > 0:
        v /= nrm
    return v, arr, len(rows)


def topk_mean_cos(feats: np.ndarray, q: np.ndarray, rows: np.ndarray, k: int = 5) -> float:
    sims = feats[rows] @ q
    if len(sims) <= k:
        return float(sims.mean())
    top = np.partition(sims, -k)[-k:]
    return float(top.mean())


def run() -> dict:
    feats = np.load(PIXELS_DIR / "features.npy", mmap_mode="r")
    by_id, bank = load_pixel_index()

    uri = f"file:{ATLAS_PATH.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        all_disputed = con.execute(
            """
            SELECT ceipp_id, item, line, seq, ceipp_raw, ceipp_code,
                   edition, target_id, target_raw, target_code, score,
                   context_before, context_after
            FROM discrepancy_queue
            WHERE kind = 'disputed'
            ORDER BY ceipp_id, edition
            """
        ).fetchall()

        # Check corpus-wide counts of code 114 and code 2 across editions
        code114_counts = dict(
            con.execute(
                """
                SELECT l.edition, COUNT(*)
                FROM marks m JOIN lines l ON m.line = l.id
                WHERE m.code = 114 AND m.status = 'numbered'
                GROUP BY l.edition
                """
            ).fetchall()
        )
        code114_items = con.execute(
            """
            SELECT l.edition, l.item, COUNT(*)
            FROM marks m JOIN lines l ON m.line = l.id
            WHERE m.code = 114 AND m.status = 'numbered'
            GROUP BY l.edition, l.item
            ORDER BY l.edition, l.item
            """
        ).fetchall()

        # Positive control: 500 undisputed exact_5gram Barthel & Fischer pairs
        # where both the true code and a random frequent distractor code exist
        exact_anchors = con.execute(
            """
            SELECT a.ceipp, l.item, cm.code, a.edition, a.target, tm.code
            FROM anchors a
            JOIN marks cm ON cm.id = a.ceipp
            JOIN marks tm ON tm.id = a.target
            JOIN lines l ON l.id = cm.line
            WHERE a.edition IN ('barthel', 'fischer')
              AND cm.status = 'numbered' AND tm.status = 'numbered'
              AND cm.code = tm.code AND cm.code NOT IN (0, 999)
            ORDER BY a.edition, a.target
            """
        ).fetchall()
    finally:
        con.close()

    # Summary of all 187 disputed rows
    pair_counts_all = Counter(tuple(sorted((int(r[5]), int(r[9])))) for r in all_disputed)

    # Adjudicate all Barthel & Fischer disputed rows (118 rows)
    bf_rows = [r for r in all_disputed if r[6] in ("barthel", "fischer")]
    adjudicated = []

    for r in bf_rows:
        ceipp_id, item, line, seq, c_raw, c_code, ed, t_id, t_raw, t_code, score, ctx_b, ctx_a = r
        c_code = int(c_code)
        t_code = int(t_code)
        px_row = by_id.get(t_id)
        if px_row is None:
            continue
        q = feats[px_row["row_idx"]].astype(np.float64)

        p_ceipp, rows_c, n_c = build_loo_prototype(feats, bank, ed, c_code, item)
        p_targ, rows_t, n_t = build_loo_prototype(feats, bank, ed, t_code, item)

        if p_ceipp is not None and p_targ is not None:
            cos_c = float(q @ p_ceipp)
            cos_t = float(q @ p_targ)
            delta_proto = cos_c - cos_t
            knn_c = topk_mean_cos(feats, q, rows_c, k=5)
            knn_t = topk_mean_cos(feats, q, rows_t, k=5)
            delta_knn = knn_c - knn_t
            proto_cos_between = float(p_ceipp @ p_targ)
            if abs(delta_proto) < 0.01:
                verdict = "tie_ambiguous"
            elif delta_proto > 0:
                verdict = "favors_ceipp"
            else:
                verdict = "favors_target"
            winner_strict = "ceipp" if delta_proto > 0 else "target"
            winner_knn = "ceipp" if delta_knn > 0 else "target"
            testable = True
        else:
            cos_c = float(q @ p_ceipp) if p_ceipp is not None else None
            cos_t = float(q @ p_targ) if p_targ is not None else None
            delta_proto = None
            knn_c = topk_mean_cos(feats, q, rows_c, k=5) if rows_c is not None else None
            knn_t = topk_mean_cos(feats, q, rows_t, k=5) if rows_t is not None else None
            delta_knn = None
            proto_cos_between = None
            verdict = "untestable_missing_other_obj_proto"
            winner_strict = None
            winner_knn = None
            testable = False

        adjudicated.append(
            {
                "ceipp_id": ceipp_id,
                "item": item,
                "edition": ed,
                "target_id": t_id,
                "ceipp_code": c_code,
                "target_code": t_code,
                "pair": f"{min(c_code, t_code)}/{max(c_code, t_code)}",
                "ceipp_raw": c_raw,
                "target_raw": t_raw,
                "n_loo_ceipp": n_c,
                "n_loo_target": n_t,
                "testable": testable,
                "cos_ceipp": round(cos_c, 4) if cos_c is not None else None,
                "cos_target": round(cos_t, 4) if cos_t is not None else None,
                "delta_proto_ceipp_minus_target": round(delta_proto, 4) if delta_proto is not None else None,
                "knn5_ceipp": round(knn_c, 4) if knn_c is not None else None,
                "knn5_target": round(knn_t, 4) if knn_t is not None else None,
                "delta_knn5": round(delta_knn, 4) if delta_knn is not None else None,
                "proto_pair_cosine": round(proto_cos_between, 4) if proto_cos_between is not None else None,
                "winner_strict": winner_strict,
                "winner_knn5": winner_knn,
                "verdict": verdict,
            }
        )

    # Aggregate overall stats by edition
    def summarize(rows: list[dict]) -> dict:
        testable = [r for r in rows if r["testable"]]
        fav_c = sum(1 for r in testable if r["winner_strict"] == "ceipp")
        fav_t = sum(1 for r in testable if r["winner_strict"] == "target")
        fav_c_knn = sum(1 for r in testable if r["winner_knn5"] == "ceipp")
        fav_t_knn = sum(1 for r in testable if r["winner_knn5"] == "target")
        verdicts = Counter(r["verdict"] for r in rows)
        deltas = [r["delta_proto_ceipp_minus_target"] for r in testable]
        return {
            "n_total": len(rows),
            "n_testable": len(testable),
            "n_untestable": len(rows) - len(testable),
            "strict_favors_ceipp": fav_c,
            "strict_favors_target": fav_t,
            "strict_ceipp_rate": round(fav_c / len(testable), 4) if testable else None,
            "strict_target_rate": round(fav_t / len(testable), 4) if testable else None,
            "knn5_favors_ceipp": fav_c_knn,
            "knn5_favors_target": fav_t_knn,
            "knn5_target_rate": round(fav_t_knn / len(testable), 4) if testable else None,
            "mean_delta_ceipp_minus_target": round(float(np.mean(deltas)), 4) if deltas else None,
            "median_delta_ceipp_minus_target": round(float(np.median(deltas)), 4) if deltas else None,
            "verdict_counts": dict(verdicts),
        }

    # Barthel vs Fischer cross-edition agreement on shared disputed ceipp_ids
    by_ceipp: dict[str, dict[str, dict]] = defaultdict(dict)
    for r in adjudicated:
        by_ceipp[r["ceipp_id"]][r["edition"]] = r

    both_testable = [
        (d["barthel"], d["fischer"])
        for d in by_ceipp.values()
        if "barthel" in d and "fischer" in d and d["barthel"]["testable"] and d["fischer"]["testable"]
    ]
    bf_agree_strict = sum(1 for b, f in both_testable if b["winner_strict"] == f["winner_strict"])
    bf_both_ceipp = sum(1 for b, f in both_testable if b["winner_strict"] == "ceipp" and f["winner_strict"] == "ceipp")
    bf_both_target = sum(1 for b, f in both_testable if b["winner_strict"] == "target" and f["winner_strict"] == "target")

    # Focus pair breakdown
    focus_summary = {}
    for a, b in FOCUS_PAIRS:
        key = f"{a}/{b}"
        sub = [r for r in adjudicated if r["pair"] == key]
        focus_summary[key] = {
            "total_queue_rows_all_editions": pair_counts_all[(a, b)],
            "unique_ceipp_slots_bf": len({r["ceipp_id"] for r in sub}),
            "summary": summarize(sub),
            "cases": sub,
        }

    # Positive control: blind LOO 2-way accuracy on 500 undisputed exact_5gram anchors
    # Pair each anchor's true code against the closest competing code from our disputed pairs
    # (or a random other code with LOO prototype).
    rng = np.random.default_rng(SEED)
    valid_anchors = [a for a in exact_anchors if a[4] in by_id]
    sample_idx = rng.choice(len(valid_anchors), size=min(500, len(valid_anchors)), replace=False)
    # Build pool of frequent codes per edition
    ed_codes = {
        ed: [c for (e, c), lst in bank.items() if e == ed and len({it for it, _ in lst}) >= 3]
        for ed in ("barthel", "fischer")
    }
    ctrl_correct_rand = 0
    ctrl_total_rand = 0
    for idx in sample_idx:
        _, item, code, ed, t_id, _ = valid_anchors[int(idx)]
        p_true, _, n_true = build_loo_prototype(feats, bank, ed, int(code), item)
        if p_true is None:
            continue
        # Pick a random distinct distractor code
        cand_codes = ed_codes[ed]
        dist_code = int(cand_codes[int(rng.integers(0, len(cand_codes)))])
        while dist_code == int(code):
            dist_code = int(cand_codes[int(rng.integers(0, len(cand_codes)))])
        p_dist, _, _ = build_loo_prototype(feats, bank, ed, dist_code, item)
        if p_dist is None:
            continue
        q = feats[by_id[t_id]["row_idx"]].astype(np.float64)
        if float(q @ p_true) > float(q @ p_dist):
            ctrl_correct_rand += 1
        ctrl_total_rand += 1

    return {
        "queue_overview": {
            "total_disputed_rows_all_editions": len(all_disputed),
            "unique_ceipp_slots_all_editions": len({r[0] for r in all_disputed}),
            "bf_disputed_rows": len(bf_rows),
            "bf_unique_ceipp_slots": len(by_ceipp),
        },
        "overall_adjudication": {
            "all_bf": summarize(adjudicated),
            "barthel": summarize([r for r in adjudicated if r["edition"] == "barthel"]),
            "fischer": summarize([r for r in adjudicated if r["edition"] == "fischer"]),
            "barthel_fischer_agreement": {
                "n_both_testable": len(both_testable),
                "agree_strict": bf_agree_strict,
                "agree_rate": round(bf_agree_strict / len(both_testable), 4) if both_testable else None,
                "both_favor_ceipp": bf_both_ceipp,
                "both_favor_target": bf_both_target,
                "split_disagree": len(both_testable) - bf_agree_strict,
            },
        },
        "positive_control_2way_loo": {
            "n_tested": ctrl_total_rand,
            "n_correct": ctrl_correct_rand,
            "accuracy": round(ctrl_correct_rand / ctrl_total_rand, 4) if ctrl_total_rand else None,
        },
        "code_114_diagnostic": {
            "corpus_counts_by_edition": code114_counts,
            "corpus_counts_by_edition_item": [
                {"edition": e, "item": it, "count": c} for e, it, c in code114_items
            ],
        },
        "focus_pairs": focus_summary,
    }


def main() -> None:
    res = run()
    out_dir = DISCOVERY_DIR / "local"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "exp3_adjudicate_disputes.json").write_text(
        json.dumps(res, indent=2), encoding="utf-8"
    )
    print("=== OVERALL ADJUDICATION ===")
    print(json.dumps(res["overall_adjudication"], indent=2))
    print("=== POSITIVE CONTROL ===")
    print(json.dumps(res["positive_control_2way_loo"], indent=2))
    print("=== CODE 114 DIAGNOSTIC ===")
    print(json.dumps(res["code_114_diagnostic"], indent=2))
    print("=== FOCUS PAIRS ===")
    for k, v in res["focus_pairs"].items():
        s = v["summary"]
        print(f"\n[{k}] queue_rows={v['total_queue_rows_all_editions']}, unique_bf={v['unique_ceipp_slots_bf']}, testable={s['n_testable']}/{s['n_total']}")
        print(f"  strict: ceipp={s['strict_favors_ceipp']} vs target={s['strict_favors_target']} | knn5: ceipp={s['knn5_favors_ceipp']} vs target={s['knn5_favors_target']} | mean_delta={s['mean_delta_ceipp_minus_target']}")
        for c in v["cases"]:
            print(f"    {c['ceipp_id']} ({c['edition']:7s}): ceipp={c['ceipp_code']} (n={c['n_loo_ceipp']}) vs targ={c['target_code']} (n={c['n_loo_target']}) | cos={c['cos_ceipp']} vs {c['cos_target']} (d={c['delta_proto_ceipp_minus_target']}) | pair_cos={c['proto_pair_cosine']} -> {c['verdict']}")


if __name__ == "__main__":
    main()
