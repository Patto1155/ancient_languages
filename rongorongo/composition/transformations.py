#!/usr/bin/env python3
"""Computational Dictionary of Character Transformations in Rongorongo.

Measures how frequent CEIPP glyph codes transform in aspect ratio (width/height)
and bounding-box area (width*height) when appearing standalone vs. joined in
compounds (and left-member part=1 vs. right-member part>1), separately across
Barthel and Fischer vector editions, with cross-object consistency checks and
leave-one-object-out held-out prediction tests.
"""

from __future__ import annotations

import collections as co
import csv
import math
import sqlite3
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ATLAS_DIR = HERE.parent / "atlas" / "local"
DB_PATH = ATLAS_DIR / "atlas.sqlite"
PIXELS_DIR = ATLAS_DIR / "pixels"
INDEX_CSV = PIXELS_DIR / "index.csv"
SLOTS_CSV = PIXELS_DIR / "slots.csv"
OUT_MD = HERE / "TRANSFORMATIONS.md"

HPQ = {"H", "P", "Q"}
MIN_FREE = 15
MIN_JOIN = 15
MIN_OBJECTS = 3


def load_data():
    """Load CEIPP unit structure from atlas.sqlite and anchored boxes from pixels."""
    db = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    # Group CEIPP marks by (line_id, unit) to get unit length and part position
    unit_marks: dict[tuple[str, int], list[tuple[str, str, int, int, str, str]]] = co.defaultdict(list)
    for item, line_id, mark_id, unit, part, code, status in db.execute(
        """
        SELECT lines.item, lines.id, marks.id, marks.unit, marks.part, marks.code, marks.status
        FROM lines
        JOIN marks ON lines.id = marks.line
        WHERE lines.edition = 'ceipp'
        ORDER BY lines.id, marks.seq
        """
    ):
        unit_marks[(line_id, unit)].append((item, mark_id, part, code, status, line_id))
    db.close()

    ceipp_info: dict[str, dict] = {}
    for (_line_id, _unit), rows in unit_marks.items():
        unit_len = len(rows)
        for item, mark_id, part, code, status, _ in rows:
            if status != "numbered" or code is None:
                continue
            ceipp_info[mark_id] = {
                "item": item,
                "code": int(code),
                "unit_len": unit_len,
                "part": int(part),
                "joined": unit_len > 1,
                "is_left": unit_len > 1 and int(part) == 1,
                "is_right": unit_len > 1 and int(part) > 1,
            }

    # Load index.csv rows by integer row index
    with open(INDEX_CSV, newline="") as f:
        idx_rows = list(csv.DictReader(f))

    # Map CEIPP mark_id -> anchored Barthel / Fischer row index via slots.csv
    anchors: dict[str, dict[str, int]] = {}
    with open(SLOTS_CSV, newline="") as f:
        for row in csv.DictReader(f):
            cid = row["id"]
            if not cid.startswith("ceipp/"):
                continue
            d = {}
            if row["proposed_barthel"]:
                d["barthel"] = int(row["proposed_barthel"])
            if row["proposed_fischer"]:
                d["fischer"] = int(row["proposed_fischer"])
            if d:
                anchors[cid] = d

    # Build per-edition observation lists grouped by CEIPP code
    obs: dict[str, dict[int, list[dict]]] = {
        "barthel": co.defaultdict(list),
        "fischer": co.defaultdict(list),
    }
    for cid, info in ceipp_info.items():
        anc = anchors.get(cid)
        if not anc:
            continue
        for ed in ("barthel", "fischer"):
            ridx = anc.get(ed)
            if ridx is None:
                continue
            r = idx_rows[ridx]
            w = max(1e-6, float(r["right"]) - float(r["left"]))
            h = max(1e-6, float(r["bottom"]) - float(r["top"]))
            obs[ed][info["code"]].append(
                {
                    "item": info["item"],
                    "joined": info["joined"],
                    "is_left": info["is_left"],
                    "is_right": info["is_right"],
                    "part": info["part"],
                    "unit_len": info["unit_len"],
                    "aspect": w / h,
                    "area": w * h,
                }
            )
    return ceipp_info, obs


def spearman_corr(x: np.ndarray, y: np.ndarray) -> float:
    if len(x) < 3:
        return float("nan")
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    return float(np.corrcoef(rx, ry)[0, 1])


def summarize_code(rows: list[dict]) -> dict:
    free = [r for r in rows if not r["joined"]]
    join = [r for r in rows if r["joined"]]
    left = [r for r in rows if r["is_left"]]
    right = [r for r in rows if r["is_right"]]

    ar_free = float(np.median([r["aspect"] for r in free]))
    ar_join = float(np.median([r["aspect"] for r in join]))
    ar_left = float(np.median([r["aspect"] for r in left])) if left else float("nan")
    ar_right = float(np.median([r["aspect"] for r in right])) if right else float("nan")
    ar_ratio = ar_join / ar_free

    area_free = float(np.median([r["area"] for r in free]))
    area_join = float(np.median([r["area"] for r in join]))
    area_left = float(np.median([r["area"] for r in left])) if left else float("nan")
    area_right = float(np.median([r["area"] for r in right])) if right else float("nan")
    area_ratio = area_join / area_free

    # Cross-object consistency: per-object sign of (med_join - med_free)
    global_sign = 1 if ar_ratio >= 1.0 else -1
    by_obj: dict[str, tuple[list[float], list[float]]] = co.defaultdict(lambda: ([], []))
    for r in rows:
        if r["joined"]:
            by_obj[r["item"]][1].append(r["aspect"])
        else:
            by_obj[r["item"]][0].append(r["aspect"])

    obj_same = 0
    obj_tot = 0
    non_hpq_same = 0
    non_hpq_tot = 0
    for item, (f_vals, j_vals) in by_obj.items():
        if len(f_vals) >= 2 and len(j_vals) >= 2:
            s = 1 if float(np.median(j_vals)) >= float(np.median(f_vals)) else -1
            obj_tot += 1
            if s == global_sign:
                obj_same += 1
            if item not in HPQ:
                non_hpq_tot += 1
                if s == global_sign:
                    non_hpq_same += 1

    return {
        "n_free": len(free),
        "n_join": len(join),
        "n_left": len(left),
        "n_right": len(right),
        "n_obj": len({r["item"] for r in rows}),
        "ar_free": ar_free,
        "ar_join": ar_join,
        "ar_left": ar_left,
        "ar_right": ar_right,
        "ar_ratio": ar_ratio,
        "log2_ar": math.log2(ar_ratio),
        "area_free": area_free,
        "area_join": area_join,
        "area_left": area_left,
        "area_right": area_right,
        "area_ratio": area_ratio,
        "log2_area": math.log2(area_ratio),
        "obj_same": obj_same,
        "obj_tot": obj_tot,
        "non_hpq_same": non_hpq_same,
        "non_hpq_tot": non_hpq_tot,
        "frac_part1": len(left) / max(1, len(join)),
    }


def looo_aspect_test(rows: list[dict]) -> dict:
    """Leave-one-object-out 1D aspect-ratio classifier (standalone vs. joined)."""
    items = sorted({r["item"] for r in rows})
    y_true = []
    y_pred = []
    y_maj = []

    for held_out in items:
        train = [r for r in rows if r["item"] != held_out]
        test = [r for r in rows if r["item"] == held_out]
        tr_free = [r["aspect"] for r in train if not r["joined"]]
        tr_join = [r["aspect"] for r in train if r["joined"]]
        if not tr_free or not tr_join or not test:
            continue

        # Simple 1D midpoint threshold between training medians (no overfitting)
        m_free = float(np.median(tr_free))
        m_join = float(np.median(tr_join))
        thresh = 0.5 * (m_free + m_join)
        join_higher = m_join >= m_free
        maj_class = 1 if len(tr_join) >= len(tr_free) else 0

        for r in test:
            yt = 1 if r["joined"] else 0
            yp = int((r["aspect"] >= thresh) if join_higher else (r["aspect"] < thresh))
            y_true.append(yt)
            y_pred.append(yp)
            y_maj.append(maj_class)

    yt_arr = np.array(y_true, dtype=int)
    yp_arr = np.array(y_pred, dtype=int)
    ym_arr = np.array(y_maj, dtype=int)

    acc = float((yt_arr == yp_arr).mean())
    maj_acc = float((yt_arr == ym_arr).mean())
    # Balanced accuracy
    pos = yt_arr == 1
    neg = yt_arr == 0
    tpr = float((yp_arr[pos] == 1).mean()) if pos.any() else float("nan")
    tnr = float((yp_arr[neg] == 0).mean()) if neg.any() else float("nan")
    bal_acc = 0.5 * (tpr + tnr)
    return {
        "n": int(len(yt_arr)),
        "acc": acc,
        "maj_acc": maj_acc,
        "lift": acc - maj_acc,
        "bal_acc": bal_acc,
    }


def main():
    _ceipp_info, obs = load_data()

    # Qualifying codes: >=15 standalone AND >=15 joined across >=3 distinct objects in BOTH editions
    qual_codes = []
    for code in sorted(set(obs["barthel"]) & set(obs["fischer"])):
        ok = True
        for ed in ("barthel", "fischer"):
            rows = obs[ed][code]
            n_free = sum(1 for r in rows if not r["joined"])
            n_join = sum(1 for r in rows if r["joined"])
            n_obj = len({r["item"] for r in rows})
            if n_free < MIN_FREE or n_join < MIN_JOIN or n_obj < MIN_OBJECTS:
                ok = False
                break
        if ok:
            qual_codes.append(code)

    summaries = {
        code: {ed: summarize_code(obs[ed][code]) for ed in ("barthel", "fischer")}
        for code in qual_codes
    }

    # Rank by mean |log2(ar_ratio)| across Barthel & Fischer
    ranked = sorted(
        qual_codes,
        key=lambda c: 0.5 * (abs(summaries[c]["barthel"]["log2_ar"]) + abs(summaries[c]["fischer"]["log2_ar"])),
        reverse=True,
    )

    # Concordance between Barthel and Fischer
    b_ar = np.array([summaries[c]["barthel"]["log2_ar"] for c in ranked])
    f_ar = np.array([summaries[c]["fischer"]["log2_ar"] for c in ranked])
    b_area = np.array([summaries[c]["barthel"]["log2_area"] for c in ranked])
    f_area = np.array([summaries[c]["fischer"]["log2_area"] for c in ranked])

    ar_pearson = float(np.corrcoef(b_ar, f_ar)[0, 1])
    ar_spearman = spearman_corr(b_ar, f_ar)
    ar_sign_agree = int(np.sum((b_ar >= 0) == (f_ar >= 0)))

    area_pearson = float(np.corrcoef(b_area, f_area)[0, 1])
    area_spearman = spearman_corr(b_area, f_area)
    area_sign_agree = int(np.sum((b_area >= 0) == (f_area >= 0)))

    # Held-out LOOO test on top 15 shifting codes
    top_n = min(15, len(ranked))
    top_codes = ranked[:top_n]
    looo = {
        c: {ed: looo_aspect_test(obs[ed][c]) for ed in ("barthel", "fischer")}
        for c in top_codes
    }

    # Print concise stdout summary
    print(f"Qualifying CEIPP codes (>= {MIN_FREE} free, >= {MIN_JOIN} joined, >= {MIN_OBJECTS} objects in both editions): {len(ranked)}")
    print(f"Barthel vs Fischer aspect-ratio shift concordance: r={ar_pearson:.3f}, rho={ar_spearman:.3f}, sign={ar_sign_agree}/{len(ranked)}")
    print(f"Barthel vs Fischer area-ratio shift concordance:   r={area_pearson:.3f}, rho={area_spearman:.3f}, sign={area_sign_agree}/{len(ranked)}")
    print("\nTop 10 shifting codes (code | B_ar_ratio | F_ar_ratio | B_area_ratio | F_area_ratio | part1% | LOOO_B_acc/maj | LOOO_F_acc/maj):")
    for c in top_codes[:10]:
        sb, sf = summaries[c]["barthel"], summaries[c]["fischer"]
        lb, lf = looo[c]["barthel"], looo[c]["fischer"]
        print(
            f"  {c:4d} | B_ar={sb['ar_ratio']:.3f} ({sb['obj_same']}/{sb['obj_tot']}) | "
            f"F_ar={sf['ar_ratio']:.3f} ({sf['obj_same']}/{sf['obj_tot']}) | "
            f"B_area={sb['area_ratio']:.3f} | F_area={sf['area_ratio']:.3f} | "
            f"p1={100*sb['frac_part1']:4.1f}% | "
            f"LOOO_B={lb['acc']:.3f} (maj {lb['maj_acc']:.3f}) | "
            f"LOOO_F={lf['acc']:.3f} (maj {lf['maj_acc']:.3f})"
        )

    # Write TRANSFORMATIONS.md
    lines = [
        "# Computational Dictionary of Character Transformations",
        "",
        "Generated by `transformations.py` from `rongorongo/atlas/local/atlas.sqlite` (read-only),",
        "`pixels/index.csv`, and `pixels/slots.csv`.",
        "",
        "## Method & Inclusion Criteria",
        "",
        f"- **Qualifying CEIPP codes:** `>= {MIN_FREE}` standalone (`unit_len == 1`) occurrences AND `>= {MIN_JOIN}` joined (`unit_len > 1`) occurrences across `>= {MIN_OBJECTS}` distinct objects in **both** anchored Barthel and Fischer vector editions.",
        f"- **Qualifying count:** **{len(ranked)}** CEIPP codes.",
        "- **Metrics:** Median aspect ratio (`width / height`) and median bounding-box area (`width * height`) for standalone vs. joined, plus left-member (`part == 1`) vs. right-member (`part > 1`) inside compounds.",
        "- **Cross-object consistency:** Fraction of objects (with `>= 2` standalone and `>= 2` joined occurrences) whose per-object median aspect shift has the same sign as the global shift, reported both overall and strictly outside the `{H, P, Q}` parallel family.",
        "- **Held-out test:** Leave-one-object-out (LOOO) 1D aspect-ratio classifier using only the midpoint of training standalone/joined medians, compared against the training majority-class baseline on unseen objects.",
        "",
        "## Barthel vs. Fischer Concordance",
        "",
        "| Metric | Pearson r | Spearman rho | Sign Agreement |",
        "| --- | ---: | ---: | ---: |",
        f"| Aspect ratio shift (`log2(joined/free)`) | {ar_pearson:.3f} | {ar_spearman:.3f} | {ar_sign_agree}/{len(ranked)} ({100*ar_sign_agree/len(ranked):.1f}%) |",
        f"| Area ratio shift (`log2(joined/free)`) | {area_pearson:.3f} | {area_spearman:.3f} | {area_sign_agree}/{len(ranked)} ({100*area_sign_agree/len(ranked):.1f}%) |",
        "",
        f"## Ranked Transformation Dictionary ({len(ranked)} Codes)",
        "",
        "Ranked by mean `|log2(aspect_ratio_joined / aspect_ratio_free)|` across Barthel and Fischer.",
        "`AR_ratio < 1.0` = narrower/taller when joined; `AR_ratio > 1.0` = wider/squatter when joined.",
        "",
        "| Code | B Free/Join | B AR (free→join, ratio) | B Left/Right AR | B Area ratio | B Obj / non-HPQ | F AR (free→join, ratio) | F Area ratio | F Obj / non-HPQ | Part=1 % |",
        "| ---: | ---: | --- | --- | ---: | --- | --- | ---: | --- | ---: |",
    ]

    for c in ranked:
        sb, sf = summaries[c]["barthel"], summaries[c]["fischer"]
        b_lr = f"{sb['ar_left']:.2f}/{sb['ar_right']:.2f}"
        lines.append(
            f"| {c} | {sb['n_free']}/{sb['n_join']} | "
            f"{sb['ar_free']:.2f}→{sb['ar_join']:.2f} (**{sb['ar_ratio']:.2f}×**) | "
            f"{b_lr} | {sb['area_ratio']:.2f}× | "
            f"{sb['obj_same']}/{sb['obj_tot']} ({sb['non_hpq_same']}/{sb['non_hpq_tot']}) | "
            f"{sf['ar_free']:.2f}→{sf['ar_join']:.2f} (**{sf['ar_ratio']:.2f}×**) | "
            f"{sf['area_ratio']:.2f}× | "
            f"{sf['obj_same']}/{sf['obj_tot']} ({sf['non_hpq_same']}/{sf['non_hpq_tot']}) | "
            f"{100*sb['frac_part1']:.0f}% |"
        )

    lines.extend(
        [
            "",
            f"## Leave-One-Object-Out (LOOO) Held-Out Test (Top {top_n} Shifting Codes)",
            "",
            "Can aspect ratio alone predict standalone vs. joined on unseen objects above majority baseline?",
            "",
            "| Code | B Acc | B Maj | B Lift | B BalAcc | F Acc | F Maj | F Lift | F BalAcc |",
            "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )

    b_beats = 0
    f_beats = 0
    for c in top_codes:
        lb, lf = looo[c]["barthel"], looo[c]["fischer"]
        if lb["lift"] > 0:
            b_beats += 1
        if lf["lift"] > 0:
            f_beats += 1
        lines.append(
            f"| {c} | {lb['acc']:.3f} | {lb['maj_acc']:.3f} | {lb['lift']:+.3f} | {lb['bal_acc']:.3f} | "
            f"{lf['acc']:.3f} | {lf['maj_acc']:.3f} | {lf['lift']:+.3f} | {lf['bal_acc']:.3f} |"
        )

    lines.extend(
        [
            "",
            f"- **Summary:** Aspect ratio alone beats the majority-class baseline on unseen objects for **{b_beats}/{top_n}** top codes in Barthel and **{f_beats}/{top_n}** in Fischer.",
            "",
        ]
    )

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nWrote {OUT_MD}")


if __name__ == "__main__":
    main()
