#!/usr/bin/env python3
"""Collate 3D-verified INSCRIBE Échancrée (tablet D) transcription against CEIPP in atlas.sqlite.

Reads:
  - local/tablets_echancree.json (Lastilla et al. 2022 INSCRIBE 3D transcription)
  - ../atlas/local/atlas.sqlite (read-only, item='D', edition='ceipp')

Outputs:
  - local/echancree_collation.json
  - local/echancree_collation.txt
"""

from __future__ import annotations

import json
import re
import sqlite3
from difflib import SequenceMatcher
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOCAL_DIR = BASE_DIR / "local"
ECHANCREE_PATH = LOCAL_DIR / "tablets_echancree.json"
ATLAS_PATH = BASE_DIR.parent / "atlas" / "local" / "atlas.sqlite"
OUT_JSON = LOCAL_DIR / "echancree_collation.json"
OUT_TXT = LOCAL_DIR / "echancree_collation.txt"


def _line_key_to_ceipp_label(key: str) -> str:
    # Da1 -> Da01, Db6 -> Db06
    m = re.fullmatch(r"(D[ab])(\d+)", key)
    if not m:
        return key
    return f"{m.group(1)}{int(m.group(2)):02d}"


def _parse_inscribe_line(raw_line: str) -> list[str]:
    """Split an INSCRIBE line into graphic-element units."""
    s = raw_line.strip()
    if s.startswith("]"):
        s = s[1:]
    if s.endswith("["):
        s = s[:-1]
    s = s.strip()
    if not s:
        return []
    # Preserve '--' or '- -' (indeterminate element noted in _meta for Db3)
    s = re.sub(r"-\s+-", "-?INDET-", s)
    s = s.replace("--", "-?INDET-")
    # Protect '(-)' parenthetical joiner so it doesn't split a unit
    s = s.replace("(-)", "\x00")
    parts = [p.replace("\x00", "(-)").strip() for p in s.split("-") if p.strip()]
    return parts


def _extract_inscribe_code_sets(unit_str: str) -> tuple[list[set[int]], bool]:
    """Return (list of alternative integer-code sets per component, is_indeterminate)."""
    if unit_str in {"*", "[...]", "?INDET"} or re.fullmatch(r"\*+", unit_str):
        return [], True
    # Strip editorial equations like (=5.225/325)
    cleaned = re.sub(r"\(=[^)]*\)", "", unit_str)
    # Split components on '.' or ':'
    comps = [c for c in re.split(r"[.:]", cleaned) if c]
    comp_sets: list[set[int]] = []
    indet = False
    for comp in comps:
        alts = comp.split("/")
        codes: set[int] = set()
        for alt in alts:
            if "*" in alt:
                indet = True
            nums = re.findall(r"\d+", alt)
            for n in nums:
                codes.add(int(n))
        if codes:
            comp_sets.append(codes)
    return comp_sets, indet


def _ceipp_unit_codes(marks: list[dict]) -> tuple[list[int], bool]:
    codes: list[int] = []
    has_unknown = False
    for m in marks:
        c = m["code"]
        if c is None or c == 0 or m["status"] == "unknown":
            has_unknown = True
        if c is not None and c != 0:
            codes.append(int(c))
    return codes, has_unknown


def _unit_similarity(ceipp_codes: list[int], inscribe_sets: list[set[int]]) -> float:
    if not ceipp_codes and not inscribe_sets:
        return 0.5
    if not ceipp_codes or not inscribe_sets:
        return 0.0
    inscribe_union = set().union(*inscribe_sets)
    ceipp_set = set(ceipp_codes)
    inter = len(ceipp_set & inscribe_union)
    union = len(ceipp_set | inscribe_union)
    return inter / union if union else 0.0


def _classify_pair(ceipp_unit: dict, inscribe_raw: str) -> str:
    c_codes, c_unk = _ceipp_unit_codes(ceipp_unit["marks"])
    i_sets, i_indet = _extract_inscribe_code_sets(inscribe_raw)

    if c_unk and i_indet and not c_codes and not i_sets:
        return "both_uncertain"
    if not c_codes or not i_sets:
        return "discrepancy"

    # Exact ordered match: same number of components and each CEIPP code in INSCRIBE component
    if len(c_codes) == len(i_sets) and all(c in s for c, s in zip(c_codes, i_sets)):
        # Check if INSCRIBE had alternatives or uncertainty
        if "/" in inscribe_raw or "*" in inscribe_raw:
            return "alt_or_order_match"
        return "exact_match"

    # Unordered/stacking-order match: every CEIPP code appears in INSCRIBE union and vice versa
    i_union = set().union(*i_sets)
    if set(c_codes) == i_union and len(c_codes) == len(i_sets):
        return "alt_or_order_match"
    if len(c_codes) == len(i_sets) and all(c in i_union for c in c_codes):
        return "alt_or_order_match"

    return "discrepancy"


def _align_units(ceipp_units: list[dict], inscribe_units: list[str]) -> list[tuple[int | None, int | None]]:
    """Align CEIPP units to INSCRIBE units using a simple Needleman-Wunsch DP."""
    n, m = len(ceipp_units), len(inscribe_units)
    gap = -0.35
    dp = [[0.0] * (m + 1) for _ in range(n + 1)]
    bt = [[0] * (m + 1) for _ in range(n + 1)]  # 1=diag, 2=up(ceipp), 3=left(inscribe)

    for i in range(1, n + 1):
        dp[i][0] = i * gap
        bt[i][0] = 2
    for j in range(1, m + 1):
        dp[0][j] = j * gap
        bt[0][j] = 3

    c_parsed = [_ceipp_unit_codes(u["marks"])[0] for u in ceipp_units]
    i_parsed = [_extract_inscribe_code_sets(u)[0] for u in inscribe_units]

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sim = _unit_similarity(c_parsed[i - 1], i_parsed[j - 1])
            score_diag = dp[i - 1][j - 1] + (2.0 * sim - 0.5)
            score_up = dp[i - 1][j] + gap
            score_left = dp[i][j - 1] + gap
            best = score_diag
            move = 1
            if score_up > best:
                best = score_up
                move = 2
            if score_left > best:
                best = score_left
                move = 3
            dp[i][j] = best
            bt[i][j] = move

    pairs: list[tuple[int | None, int | None]] = []
    i, j = n, m
    while i > 0 or j > 0:
        move = bt[i][j]
        if move == 1:
            pairs.append((i - 1, j - 1))
            i -= 1
            j -= 1
        elif move == 2:
            pairs.append((i - 1, None))
            i -= 1
        else:
            pairs.append((None, j - 1))
            j -= 1
    pairs.reverse()
    return pairs


def load_ceipp_tablet_d(atlas_path: Path) -> dict[str, list[dict]]:
    uri = f"file:{atlas_path.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    try:
        lines = con.execute(
            "SELECT id, label FROM lines WHERE item='D' AND edition='ceipp' ORDER BY label"
        ).fetchall()
        result: dict[str, list[dict]] = {}
        for line in lines:
            marks = con.execute(
                "SELECT seq, unit, part, raw, code, joiner, status FROM marks "
                "WHERE line=? ORDER BY seq",
                (line["id"],),
            ).fetchall()
            units_by_num: dict[int, list[dict]] = {}
            for mk in marks:
                units_by_num.setdefault(mk["unit"], []).append(dict(mk))
            unit_list = []
            for u_num in sorted(units_by_num):
                u_marks = units_by_num[u_num]
                # Reconstruct compact CEIPP unit string
                raw_str = "".join(
                    (m["joiner"] if idx > 0 and m["joiner"] in {".", ":"} else "") + m["raw"]
                    for idx, m in enumerate(u_marks)
                )
                unit_list.append({"unit": u_num, "raw": raw_str, "marks": u_marks})
            result[line["label"]] = unit_list
        return result
    finally:
        con.close()


def collate() -> dict:
    inscribe_data = json.loads(ECHANCREE_PATH.read_text(encoding="utf-8"))
    inscribe_d: dict[str, str] = inscribe_data["D"]
    ceipp_d = load_ceipp_tablet_d(ATLAS_PATH)

    totals = {
        "lines_compared": 0,
        "ceipp_units": 0,
        "inscribe_units": 0,
        "aligned_pairs": 0,
        "exact_match": 0,
        "alt_or_order_match": 0,
        "both_uncertain": 0,
        "discrepancy": 0,
        "ceipp_only": 0,
        "inscribe_only": 0,
    }
    line_reports: list[dict] = []
    spot_targets = {("Da1", 7), ("Da1", 8), ("Da3", 2), ("Db6", 13), ("Db6", 14)}
    spot_checks: dict[str, dict] = {}

    for key in sorted(inscribe_d.keys()):
        ceipp_label = _line_key_to_ceipp_label(key)
        c_units = ceipp_d.get(ceipp_label, [])
        i_units = _parse_inscribe_line(inscribe_d[key])
        pairs = _align_units(c_units, i_units)

        line_counts = {
            "exact_match": 0,
            "alt_or_order_match": 0,
            "both_uncertain": 0,
            "discrepancy": 0,
            "ceipp_only": 0,
            "inscribe_only": 0,
        }
        discrepancies: list[dict] = []

        for ci, ii in pairs:
            if ci is not None and ii is not None:
                c_u = c_units[ci]
                i_u = i_units[ii]
                cat = _classify_pair(c_u, i_u)
                line_counts[cat] += 1
                totals["aligned_pairs"] += 1
                totals[cat] += 1
                entry = {
                    "ceipp_unit": c_u["unit"],
                    "ceipp_raw": c_u["raw"],
                    "inscribe_pos": ii + 1,
                    "inscribe_raw": i_u,
                    "status": cat,
                }
                if cat in {"discrepancy", "alt_or_order_match"}:
                    discrepancies.append(entry)
                if (key, c_u["unit"]) in spot_targets:
                    spot_checks[f"{key}.{c_u['unit']}"] = entry
            elif ci is not None:
                c_u = c_units[ci]
                line_counts["ceipp_only"] += 1
                totals["ceipp_only"] += 1
                discrepancies.append(
                    {
                        "ceipp_unit": c_u["unit"],
                        "ceipp_raw": c_u["raw"],
                        "inscribe_pos": None,
                        "inscribe_raw": None,
                        "status": "ceipp_only",
                    }
                )
            else:
                assert ii is not None
                line_counts["inscribe_only"] += 1
                totals["inscribe_only"] += 1
                discrepancies.append(
                    {
                        "ceipp_unit": None,
                        "ceipp_raw": None,
                        "inscribe_pos": ii + 1,
                        "inscribe_raw": i_units[ii],
                        "status": "inscribe_only",
                    }
                )

        totals["lines_compared"] += 1
        totals["ceipp_units"] += len(c_units)
        totals["inscribe_units"] += len(i_units)
        line_reports.append(
            {
                "inscribe_line": key,
                "ceipp_line": ceipp_label,
                "ceipp_units": len(c_units),
                "inscribe_units": len(i_units),
                "counts": line_counts,
                "notable_differences": discrepancies,
            }
        )

    aligned = totals["aligned_pairs"]
    agree_strict = totals["exact_match"] / aligned if aligned else 0.0
    agree_compat = (
        (totals["exact_match"] + totals["alt_or_order_match"] + totals["both_uncertain"])
        / aligned
        if aligned
        else 0.0
    )

    summary = {
        "totals": totals,
        "exact_agreement_rate_aligned": round(agree_strict, 4),
        "compatible_agreement_rate_aligned": round(agree_compat, 4),
        "next_md_positions": {
            k: spot_checks.get(k) for k in ["Da1.7", "Da1.8", "Da3.2", "Db6.13", "Db6.14"]
        },
        "lines": line_reports,
    }
    return summary


def format_text(summary: dict) -> str:
    t = summary["totals"]
    lines = [
        "Échancrée (Tablet D) Collation: INSCRIBE 3D (Lastilla et al. 2022) vs CEIPP (atlas.sqlite)",
        "=" * 88,
        f"Lines compared:      {t['lines_compared']} (Da1-Da8, Db1-Db6)",
        f"CEIPP units:         {t['ceipp_units']}",
        f"INSCRIBE units:      {t['inscribe_units']}",
        f"Aligned unit pairs:  {t['aligned_pairs']}",
        f"  Exact code match:  {t['exact_match']} ({summary['exact_agreement_rate_aligned']*100:.1f}%)",
        f"  Alt/order match:   {t['alt_or_order_match']}",
        f"  Both uncertain:    {t['both_uncertain']}",
        f"  Compatible total:  {t['exact_match'] + t['alt_or_order_match'] + t['both_uncertain']} ({summary['compatible_agreement_rate_aligned']*100:.1f}%)",
        f"  Discrepancies:     {t['discrepancy']}",
        f"  CEIPP-only units:  {t['ceipp_only']}",
        f"  INSCRIBE-only:     {t['inscribe_only']}",
        "",
        "NEXT.md Spot-Check Positions:",
    ]
    for pos, info in summary["next_md_positions"].items():
        if info:
            lines.append(
                f"  {pos:6s}: CEIPP={info['ceipp_raw']:14s} | INSCRIBE(pos {info['inscribe_pos']})={info['inscribe_raw']:16s} | {info['status']}"
            )
        else:
            lines.append(f"  {pos:6s}: NOT FOUND")
    lines.append("")
    lines.append("Per-Line Breakdown:")
    lines.append(
        f"{'Line':5s} {'CEIPP':>5s} {'INSC':>5s} {'Exact':>5s} {'AltOr':>5s} {'Unk':>4s} {'Diff':>5s} {'C-on':>4s} {'I-on':>4s}"
    )
    for lr in summary["lines"]:
        c = lr["counts"]
        lines.append(
            f"{lr['inscribe_line']:5s} {lr['ceipp_units']:5d} {lr['inscribe_units']:5d} "
            f"{c['exact_match']:5d} {c['alt_or_order_match']:5d} {c['both_uncertain']:4d} "
            f"{c['discrepancy']:5d} {c['ceipp_only']:4d} {c['inscribe_only']:4d}"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    summary = collate()
    OUT_JSON.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    txt = format_text(summary)
    OUT_TXT.write_text(txt, encoding="utf-8")
    print(txt, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
