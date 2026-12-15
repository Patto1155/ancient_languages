#!/usr/bin/env python3
"""Experiment 1: Core vs. Tail Test (Logosyllabary vs. Over-Split Syllabary).

Splits the 181 Tier-1 Horley graphemes (CEIPP unflagged numbered, code != 0)
into Core (top 52 by frequency, 86.0% of tokens) and Tail (remaining 129) and
tests:
  1. Object localization (tablet entropy & max-tablet share vs. 1,000-draw
     frequency-matched random-sampling null).
  2. Positional & ligature specificity (standalone vs. joined, part=1 vs.
     part>1, line-initial/final, Staff I frame-boundary vs. frame-interior).
  3. Visual similarity to Core (Barthel pixel prototypes in features.npy,
     both raw centroid cosine and sample-size-matched k-subsample control,
     plus ink coverage).
  4. Distributional context similarity (left+right bigram context cosine for
     Tail graphemes with count >= 5 vs. frequency-matched random-context null).
"""

from __future__ import annotations

import csv
import json
import math
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

DISCOVERY_DIR = Path(__file__).resolve().parent
RR_DIR = DISCOVERY_DIR.parent
ATLAS_PATH = RR_DIR / "atlas" / "local" / "atlas.sqlite"
GRAPHEME_MAP_PATH = RR_DIR / "taxonomy" / "grapheme_map.json"
PIXELS_DIR = RR_DIR / "atlas" / "local" / "pixels"

SEED = 42
N_NULL_DRAWS = 1000
N_CTX_NULL_DRAWS = 200
CORE_K = 52


def load_tier1_rules() -> dict[int, dict]:
    gmap = json.loads(GRAPHEME_MAP_PATH.read_text(encoding="utf-8"))
    return {int(r["code"]): r for r in gmap["tier1"]}


def load_ceipp_tokens(rules: dict[int, dict]) -> tuple[list[dict], list[list[dict]]]:
    """Load CEIPP unflagged numbered tokens expanded via Tier-1 grapheme_map.

    Returns:
      tokens: flat list of token dicts
      lines: list of token-dict lists per line (also includes divider positions
             on Staff I in a separate flag)
    """
    uri = f"file:{ATLAS_PATH.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        # Fetch all marks on CEIPP lines so we know unit sizes and divider adjacency
        all_rows = con.execute(
            """
            SELECT l.id, l.item, l.label, m.seq, m.unit, m.part, m.code, m.joiner, m.status
            FROM marks m
            JOIN lines l ON m.line = l.id
            WHERE l.edition = 'ceipp'
            ORDER BY l.item, l.label, m.seq
            """
        ).fetchall()
    finally:
        con.close()

    # Group by line to compute unit sizes and divider adjacency
    by_line: dict[str, list[tuple]] = defaultdict(list)
    for row in all_rows:
        by_line[row[0]].append(row)

    tokens: list[dict] = []
    lines_out: list[list[dict]] = []

    for line_id, rows in by_line.items():
        # Count numbered marks per (line, unit)
        unit_counts = Counter(
            r[4] for r in rows if r[8] == "numbered" and r[6] is not None and r[6] != 0
        )
        # Track divider seq positions on this line
        divider_seqs = {r[3] for r in rows if r[8] == "divider"}

        # Keep only unflagged numbered marks with code != 0 (matches typology/analyze.py)
        num_rows = [
            r for r in rows if r[8] == "numbered" and r[6] is not None and r[6] != 0
        ]
        if not num_rows:
            continue

        line_toks: list[dict] = []
        for idx, (lid, item, label, seq, unit, part, code, joiner, status) in enumerate(num_rows):
            code_int = int(code)
            rule = rules.get(code_int)
            if rule is None:
                gs = [f"b{code_int}"]
                op = "unlisted"
            else:
                gs = list(rule["graphemes"])
                op = rule["op"]
            is_split = op == "split" and len(gs) > 1
            u_size = unit_counts[unit]
            is_standalone_mark = (u_size == 1) and (not is_split)
            adj_divider = ((seq - 1) in divider_seqs) or ((seq + 1) in divider_seqs)

            for sub_i, g in enumerate(gs):
                tok = {
                    "line_id": lid,
                    "item": item,
                    "label": label,
                    "seq": seq,
                    "unit": unit,
                    "part": int(part),
                    "unit_size": int(u_size),
                    "joiner": joiner or "",
                    "raw_code": code_int,
                    "op": op,
                    "is_split": is_split,
                    "sub_i": sub_i,
                    "sub_len": len(gs),
                    "standalone": is_standalone_mark,
                    "adj_divider": adj_divider,
                    "grapheme": g,
                }
                line_toks.append(tok)

        # Mark line-initial, line-final, and Staff h76-boundary adjacency
        n_line = len(line_toks)
        for i, tok in enumerate(line_toks):
            tok["line_initial"] = i == 0
            tok["line_final"] = i == n_line - 1
            if tok["item"] == "I":
                prev_76 = i > 0 and line_toks[i - 1]["grapheme"] == "h76"
                next_76 = i + 1 < n_line and line_toks[i + 1]["grapheme"] == "h76"
                tok["staff_is_76"] = tok["grapheme"] == "h76"
                tok["staff_boundary"] = (
                    tok["grapheme"] == "h76" or prev_76 or next_76 or tok["adj_divider"]
                )
            else:
                tok["staff_is_76"] = False
                tok["staff_boundary"] = False

        lines_out.append(line_toks)
        tokens.extend(line_toks)

    return tokens, lines_out


def norm_entropy(counts: np.ndarray, max_bins: int) -> float:
    total = counts.sum()
    if total <= 0 or max_bins <= 1:
        return 0.0
    p = counts[counts > 0] / total
    h = -float(np.sum(p * np.log2(p)))
    return h / math.log2(max_bins)


def test_object_localization(
    tokens: list[dict], core_set: set[str], tail_set: set[str], g_counts: Counter
) -> dict:
    rng = np.random.default_rng(SEED)
    items = sorted({t["item"] for t in tokens})
    item_to_idx = {it: i for i, it in enumerate(items)}
    n_items = len(items)
    log_k = math.log2(n_items)

    # Corpus tablet vector (length 15,512)
    corpus_items = np.array([item_to_idx[t["item"]] for t in tokens], dtype=np.int32)
    n_total = len(corpus_items)
    corpus_item_counts = np.bincount(corpus_items, minlength=n_items)

    # Observed tablet distributions per grapheme
    g_item_counts: dict[str, np.ndarray] = {}
    for g in g_counts:
        g_item_counts[g] = np.zeros(n_items, dtype=np.int32)
    for t in tokens:
        g_item_counts[t["grapheme"]][item_to_idx[t["item"]]] += 1

    # Cache null distributions by unique count n (n >= 2)
    unique_counts = sorted({c for c in g_counts.values() if c >= 2})
    null_cache: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for n in unique_counts:
        # Vectorized multinomial approximation vs exact hypergeometric?
        # Drawing without replacement from corpus_items via random indices or
        # multivariate hypergeometric is exact and fast.
        draws = rng.multivariate_hypergeometric(corpus_item_counts, n, size=N_NULL_DRAWS)
        # Entropy per draw
        p = draws / float(n)
        with np.errstate(divide="ignore", invalid="ignore"):
            logp = np.where(p > 0, np.log2(p), 0.0)
        h_norm = -np.sum(p * logp, axis=1) / log_k
        max_share = draws.max(axis=1) / float(n)
        null_cache[n] = (h_norm, max_share)

    per_grapheme = []
    for g, cnt in sorted(g_counts.items(), key=lambda kv: (-kv[1], kv[0])):
        vec = g_item_counts[g]
        obs_h = norm_entropy(vec, n_items)
        modal_idx = int(np.argmax(vec))
        modal_item = items[modal_idx]
        obs_max = float(vec[modal_idx]) / cnt
        n_tablets_present = int(np.sum(vec > 0))
        group = "core" if g in core_set else "tail"

        if cnt >= 2:
            nh, nm = null_cache[cnt]
            null_h_mean = float(nh.mean())
            null_h_sd = float(nh.std(ddof=1))
            null_max_mean = float(nm.mean())
            null_max_sd = float(nm.std(ddof=1))
            z_h = (obs_h - null_h_mean) / null_h_sd if null_h_sd > 0 else 0.0
            z_max = (obs_max - null_max_mean) / null_max_sd if null_max_sd > 0 else 0.0
            p_h = float((np.sum(nh <= obs_h + 1e-12) + 1) / (N_NULL_DRAWS + 1))
            p_max = float((np.sum(nm >= obs_max - 1e-12) + 1) / (N_NULL_DRAWS + 1))
        else:
            null_h_mean = 0.0
            null_h_sd = 0.0
            null_max_mean = 1.0
            null_max_sd = 0.0
            z_h = 0.0
            z_max = 0.0
            p_h = 1.0
            p_max = 1.0

        per_grapheme.append(
            {
                "grapheme": g,
                "group": group,
                "count": cnt,
                "n_tablets": n_tablets_present,
                "modal_item": modal_item,
                "modal_count": int(vec[modal_idx]),
                "obs_norm_entropy": round(obs_h, 4),
                "null_norm_entropy": round(null_h_mean, 4),
                "delta_entropy": round(obs_h - null_h_mean, 4),
                "z_entropy": round(z_h, 3),
                "p_entropy": round(p_h, 4),
                "obs_max_share": round(obs_max, 4),
                "null_max_share": round(null_max_mean, 4),
                "delta_max_share": round(obs_max - null_max_mean, 4),
                "z_max_share": round(z_max, 3),
                "p_max_share": round(p_max, 4),
            }
        )

    # Aggregate statistics for count >= 2 (hapaxes have 0 entropy and 1.0 max_share trivially)
    def summarize_group(rows: list[dict]) -> dict:
        r2 = [r for r in rows if r["count"] >= 2]
        r5 = [r for r in rows if r["count"] >= 5]
        dh = np.array([r["delta_entropy"] for r in r2])
        dm = np.array([r["delta_max_share"] for r in r2])
        # Wilcoxon signed-rank test on delta_entropy < 0 and delta_max_share > 0
        w_h_stat, w_h_p = stats.wilcoxon(dh, alternative="less") if len(dh) >= 5 else (0.0, 1.0)
        w_m_stat, w_m_p = stats.wilcoxon(dm, alternative="greater") if len(dm) >= 5 else (0.0, 1.0)
        # BH FDR on p_entropy for r2
        pvals = np.array([r["p_entropy"] for r in r2])
        order = np.argsort(pvals)
        m_tests = len(pvals)
        fdr_sig = 0
        if m_tests > 0:
            ranked_p = pvals[order]
            thresholds = 0.05 * (np.arange(1, m_tests + 1) / m_tests)
            passing = np.where(ranked_p <= thresholds)[0]
            fdr_sig = int(passing.max() + 1) if len(passing) > 0 else 0
        return {
            "n_types_total": len(rows),
            "n_hapaxes": sum(1 for r in rows if r["count"] == 1),
            "n_types_ge2": len(r2),
            "n_types_ge5": len(r5),
            "mean_obs_entropy_ge2": round(float(np.mean([r["obs_norm_entropy"] for r in r2])), 4),
            "mean_null_entropy_ge2": round(float(np.mean([r["null_norm_entropy"] for r in r2])), 4),
            "mean_delta_entropy_ge2": round(float(dh.mean()), 4),
            "wilcoxon_delta_entropy_p": float(fdr_p_fmt(w_h_p)),
            "mean_obs_max_share_ge2": round(float(np.mean([r["obs_max_share"] for r in r2])), 4),
            "mean_null_max_share_ge2": round(float(np.mean([r["null_max_share"] for r in r2])), 4),
            "mean_delta_max_share_ge2": round(float(dm.mean()), 4),
            "wilcoxon_delta_max_share_p": float(fdr_p_fmt(w_m_p)),
            "n_indiv_p_lt_005_entropy": sum(1 for r in r2 if r["p_entropy"] < 0.05),
            "n_fdr05_entropy": fdr_sig,
            "mean_delta_entropy_ge5": round(float(np.mean([r["delta_entropy"] for r in r5])), 4) if r5 else None,
            "mean_delta_max_share_ge5": round(float(np.mean([r["delta_max_share"] for r in r5])), 4) if r5 else None,
        }

    core_rows = [r for r in per_grapheme if r["group"] == "core"]
    tail_rows = [r for r in per_grapheme if r["group"] == "tail"]

    # Compare delta_entropy (Core vs Tail, count >= 2 and count >= 5)
    core_dh2 = [r["delta_entropy"] for r in core_rows if r["count"] >= 2]
    tail_dh2 = [r["delta_entropy"] for r in tail_rows if r["count"] >= 2]
    mw_dh_stat, mw_dh_p = stats.mannwhitneyu(tail_dh2, core_dh2, alternative="two-sided")

    core_dm2 = [r["delta_max_share"] for r in core_rows if r["count"] >= 2]
    tail_dm2 = [r["delta_max_share"] for r in tail_rows if r["count"] >= 2]
    mw_dm_stat, mw_dm_p = stats.mannwhitneyu(tail_dm2, core_dm2, alternative="two-sided")

    # Tablet concentration of tail-localized signs (count >= 2, p_entropy < 0.05) and all tail signs
    tablet_stats = []
    tail_loc = [r for r in tail_rows if r["count"] >= 2 and r["p_entropy"] < 0.05]
    tail_hapax = [r for r in tail_rows if r["count"] == 1]
    for it in items:
        idx = item_to_idx[it]
        tot_tok = int(corpus_item_counts[idx])
        tail_tok = sum(1 for t in tokens if t["item"] == it and t["grapheme"] in tail_set)
        loc_signs = [r["grapheme"] for r in tail_loc if r["modal_item"] == it]
        hapax_signs = [r["grapheme"] for r in tail_hapax if r["modal_item"] == it]
        all_tail_modal = [r["grapheme"] for r in tail_rows if r["modal_item"] == it]
        tablet_stats.append(
            {
                "item": it,
                "total_tokens": tot_tok,
                "corpus_share": round(tot_tok / n_total, 4),
                "tail_tokens": tail_tok,
                "tail_token_rate": round(tail_tok / tot_tok, 4) if tot_tok else 0.0,
                "n_tail_localized_p05": len(loc_signs),
                "n_tail_hapaxes": len(hapax_signs),
                "n_tail_modal_all": len(all_tail_modal),
                "localized_rate_per_1k": round(1000.0 * len(loc_signs) / tot_tok, 2) if tot_tok else 0.0,
                "sample_localized": loc_signs[:8],
            }
        )
    tablet_stats.sort(key=lambda x: (-x["n_tail_localized_p05"], -x["tail_token_rate"]))

    top_localized_tail = sorted(
        [r for r in tail_rows if r["count"] >= 3],
        key=lambda r: (r["z_entropy"], -r["count"]),
    )[:20]

    return {
        "n_tablets": n_items,
        "core_summary": summarize_group(core_rows),
        "tail_summary": summarize_group(tail_rows),
        "tail_vs_core_mannwhitney": {
            "delta_entropy_u": float(mw_dh_stat),
            "delta_entropy_p": float(fdr_p_fmt(mw_dh_p)),
            "delta_max_share_u": float(mw_dm_stat),
            "delta_max_share_p": float(fdr_p_fmt(mw_dm_p)),
        },
        "tablet_concentration": tablet_stats,
        "top_localized_tail_signs": top_localized_tail,
    }


def fdr_p_fmt(p: float) -> float:
    return float(f"{p:.3e}")


def test_positional_ligature(tokens: list[dict], core_set: set[str], tail_set: set[str]) -> dict:
    def rates(subset: list[dict]) -> dict:
        n = len(subset)
        if n == 0:
            return {"n": 0}
        non_split = [t for t in subset if not t["is_split"]]
        n_ns = len(non_split)
        staff = [t for t in subset if t["item"] == "I"]
        n_st = len(staff)
        staff_no76 = [t for t in staff if not t["staff_is_76"]]
        n_st_no76 = len(staff_no76)
        return {
            "n_tokens": n,
            "split_derived_rate": round(sum(1 for t in subset if t["is_split"]) / n, 4),
            "part_gt_1_rate_all": round(sum(1 for t in subset if t["part"] > 1) / n, 4),
            "standalone_rate_all": round(sum(1 for t in subset if t["standalone"]) / n, 4),
            "n_nonsplit": n_ns,
            "nonsplit_part_gt_1_rate": round(sum(1 for t in non_split if t["part"] > 1) / n_ns, 4) if n_ns else 0.0,
            "nonsplit_standalone_rate": round(sum(1 for t in non_split if t["unit_size"] == 1) / n_ns, 4) if n_ns else 0.0,
            "line_initial_rate": round(sum(1 for t in subset if t["line_initial"]) / n, 4),
            "line_final_rate": round(sum(1 for t in subset if t["line_final"]) / n, 4),
            "staff_token_share": round(n_st / n, 4),
            "staff_n": n_st,
            "staff_boundary_rate_all": round(sum(1 for t in staff if t["staff_boundary"]) / n_st, 4) if n_st else 0.0,
            "staff_n_excl_76": n_st_no76,
            "staff_boundary_rate_excl_76": round(sum(1 for t in staff_no76 if t["staff_boundary"]) / n_st_no76, 4) if n_st_no76 else 0.0,
        }

    core_toks = [t for t in tokens if t["grapheme"] in core_set]
    tail_toks = [t for t in tokens if t["grapheme"] in tail_set]

    # Exact Fisher / chi-square tests on key 2x2 tables
    def chi2_2x2(c_yes: int, c_tot: int, t_yes: int, t_tot: int) -> dict:
        tab = [[t_yes, t_tot - t_yes], [c_yes, c_tot - c_yes]]
        or_val, p_val = stats.fisher_exact(tab)
        return {
            "tail_rate": round(t_yes / t_tot, 4) if t_tot else 0.0,
            "core_rate": round(c_yes / c_tot, 4) if c_tot else 0.0,
            "odds_ratio_tail_vs_core": round(float(or_val), 3),
            "fisher_p": float(fdr_p_fmt(p_val)),
        }

    c_ns = [t for t in core_toks if not t["is_split"]]
    t_ns = [t for t in tail_toks if not t["is_split"]]
    c_st = [t for t in core_toks if t["item"] == "I" and not t["staff_is_76"]]
    t_st = [t for t in tail_toks if t["item"] == "I" and not t["staff_is_76"]]

    tests = {
        "split_derived": chi2_2x2(
            sum(1 for t in core_toks if t["is_split"]), len(core_toks),
            sum(1 for t in tail_toks if t["is_split"]), len(tail_toks),
        ),
        "part_gt_1_all": chi2_2x2(
            sum(1 for t in core_toks if t["part"] > 1), len(core_toks),
            sum(1 for t in tail_toks if t["part"] > 1), len(tail_toks),
        ),
        "standalone_all": chi2_2x2(
            sum(1 for t in core_toks if t["standalone"]), len(core_toks),
            sum(1 for t in tail_toks if t["standalone"]), len(tail_toks),
        ),
        "nonsplit_part_gt_1": chi2_2x2(
            sum(1 for t in c_ns if t["part"] > 1), len(c_ns),
            sum(1 for t in t_ns if t["part"] > 1), len(t_ns),
        ),
        "nonsplit_standalone": chi2_2x2(
            sum(1 for t in c_ns if t["unit_size"] == 1), len(c_ns),
            sum(1 for t in t_ns if t["unit_size"] == 1), len(t_ns),
        ),
        "line_initial": chi2_2x2(
            sum(1 for t in core_toks if t["line_initial"]), len(core_toks),
            sum(1 for t in tail_toks if t["line_initial"]), len(tail_toks),
        ),
        "line_final": chi2_2x2(
            sum(1 for t in core_toks if t["line_final"]), len(core_toks),
            sum(1 for t in tail_toks if t["line_final"]), len(tail_toks),
        ),
        "staff_boundary_excl_76": chi2_2x2(
            sum(1 for t in c_st if t["staff_boundary"]), len(c_st),
            sum(1 for t in t_st if t["staff_boundary"]), len(t_st),
        ),
    }

    return {
        "core": rates(core_toks),
        "tail": rates(tail_toks),
        "tests": tests,
    }


def test_visual_similarity(
    rules: dict[int, dict], core_set: set[str], tail_set: set[str]
) -> dict:
    """Compare Tail vs. Core Barthel pixel prototypes in features.npy."""
    feats = np.load(PIXELS_DIR / "features.npy", mmap_mode="r")
    g_rows: dict[str, list[int]] = defaultdict(list)
    g_inks: dict[str, list[float]] = defaultdict(list)
    g_areas: dict[str, list[float]] = defaultdict(list)

    with open(PIXELS_DIR / "index.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["edition"] != "barthel" or row["status"] != "numbered":
                continue
            code_str = row["code"]
            if not code_str:
                continue
            code_int = int(code_str)
            if code_int == 0:
                continue
            rule = rules.get(code_int)
            if rule is None:
                gs = [f"b{code_int}"]
                op = "unlisted"
            else:
                gs = rule["graphemes"]
                op = rule["op"]
            # Only map non-split codes (1-to-1 pixel to Tier-1 grapheme)
            if op == "split" or len(gs) != 1:
                continue
            g = gs[0]
            if g not in core_set and g not in tail_set:
                continue
            idx = int(row["row"])
            g_rows[g].append(idx)
            # Normalized ink fraction over 192x192x255
            ink_frac = float(row["ink"]) / (192.0 * 192.0 * 255.0)
            g_inks[g].append(ink_frac)
            w = float(row["right"]) - float(row["left"])
            h = float(row["bottom"]) - float(row["top"])
            g_areas[g].append(max(0.0, w * h))

    core_with_px = sorted(g for g in core_set if len(g_rows[g]) > 0)
    tail_with_px = sorted(g for g in tail_set if len(g_rows[g]) > 0)
    tail_only_in_splits = sorted(g for g in tail_set if len(g_rows[g]) == 0)

    # Build L2-normalized prototypes
    protos: dict[str, np.ndarray] = {}
    for g in core_with_px + tail_with_px:
        v = feats[g_rows[g]].mean(axis=0).astype(np.float64)
        nrm = np.linalg.norm(v)
        protos[g] = v / nrm if nrm > 0 else v

    core_mat = np.vstack([protos[g] for g in core_with_px])

    # Core-to-Core nearest neighbor (excluding self)
    c2c_sim = core_mat @ core_mat.T
    np.fill_diagonal(c2c_sim, -1.0)
    c2c_nn = c2c_sim.max(axis=1)

    # Tail-to-Core nearest neighbor
    tail_mat = np.vstack([protos[g] for g in tail_with_px])
    t2c_sim = tail_mat @ core_mat.T
    t2c_nn = t2c_sim.max(axis=1)
    t2c_best_idx = t2c_sim.argmax(axis=1)

    # Sample-size-matched control!
    # A prototype averaged over small k instances has lower norm/higher variance than
    # one averaged over 200 instances, which attenuates cosine similarity.
    # For each Tail grapheme with k_t pixel instances, compare its cosine to Core
    # against Core graphemes subsampled to k_t instances (averaged over 20 draws,
    # excluding self from Core bank).
    rng = np.random.default_rng(SEED)
    unique_ks = sorted({len(g_rows[g]) for g in tail_with_px})
    core_matched_nn_by_k: dict[int, float] = {}
    for k in unique_ks:
        vals = []
        for ci, cg in enumerate(core_with_px):
            idxs = g_rows[cg]
            if len(idxs) < k:
                continue
            for _ in range(10):
                sub = rng.choice(idxs, size=k, replace=False)
                v = feats[sub].mean(axis=0).astype(np.float64)
                nrm = np.linalg.norm(v)
                if nrm > 0:
                    v /= nrm
                sims = core_mat @ v
                sims[ci] = -1.0
                vals.append(float(sims.max()))
        core_matched_nn_by_k[k] = float(np.mean(vals)) if vals else float(c2c_nn.mean())

    # Paired difference: tail_nn - core_matched_nn(k_tail)
    matched_diffs = []
    tail_details = []
    for i, tg in enumerate(tail_with_px):
        k_t = len(g_rows[tg])
        nn_cos = float(t2c_nn[i])
        nn_core = core_with_px[int(t2c_best_idx[i])]
        ctrl_cos = core_matched_nn_by_k[k_t]
        matched_diffs.append(nn_cos - ctrl_cos)
        tail_details.append(
            {
                "grapheme": tg,
                "n_px": k_t,
                "nn_core": nn_core,
                "nn_cosine": round(nn_cos, 4),
                "core_k_matched_cosine": round(ctrl_cos, 4),
                "delta_vs_matched": round(nn_cos - ctrl_cos, 4),
                "mean_ink": round(float(np.mean(g_inks[tg])), 4),
            }
        )

    # Also instance-level 1-to-centroid cosine (completely eliminates prototype-size bias):
    # For each Core/Tail grapheme, mean over its pixel instances of max cosine to Core prototypes
    # (excluding self for Core).
    core_inst_nn = []
    for ci, cg in enumerate(core_with_px):
        M = feats[g_rows[cg]] @ core_mat.T
        M[:, ci] = -1.0
        core_inst_nn.append(float(M.max(axis=1).mean()))
    tail_inst_nn = []
    for tg in tail_with_px:
        M = feats[g_rows[tg]] @ core_mat.T
        tail_inst_nn.append(float(M.max(axis=1).mean()))

    mw_proto_u, mw_proto_p = stats.mannwhitneyu(t2c_nn, c2c_nn, alternative="two-sided")
    mw_inst_u, mw_inst_p = stats.mannwhitneyu(tail_inst_nn, core_inst_nn, alternative="two-sided")
    w_match_stat, w_match_p = stats.wilcoxon(matched_diffs, alternative="two-sided")

    # Ink coverage & bounding-box area comparison (type-level means)
    core_ink_means = [float(np.mean(g_inks[g])) for g in core_with_px]
    tail_ink_means = [float(np.mean(g_inks[g])) for g in tail_with_px]
    mw_ink_u, mw_ink_p = stats.mannwhitneyu(tail_ink_means, core_ink_means, alternative="two-sided")

    core_area_means = [float(np.mean(g_areas[g])) for g in core_with_px]
    tail_area_means = [float(np.mean(g_areas[g])) for g in tail_with_px]
    mw_area_u, mw_area_p = stats.mannwhitneyu(tail_area_means, core_area_means, alternative="two-sided")

    # Bucket Tail graphemes by nearest-Core cosine
    high_sim_tail = sorted(tail_details, key=lambda r: -r["nn_cosine"])[:15]
    low_sim_tail = sorted(tail_details, key=lambda r: r["nn_cosine"])[:15]

    return {
        "n_core_with_px": len(core_with_px),
        "n_tail_with_px": len(tail_with_px),
        "n_tail_no_standalone_px": len(tail_only_in_splits),
        "core_to_core_proto_nn": {
            "mean": round(float(c2c_nn.mean()), 4),
            "median": round(float(np.median(c2c_nn)), 4),
            "iqr": [round(float(np.percentile(c2c_nn, 25)), 4), round(float(np.percentile(c2c_nn, 75)), 4)],
        },
        "tail_to_core_proto_nn": {
            "mean": round(float(t2c_nn.mean()), 4),
            "median": round(float(np.median(t2c_nn)), 4),
            "iqr": [round(float(np.percentile(t2c_nn, 25)), 4), round(float(np.percentile(t2c_nn, 75)), 4)],
            "frac_ge_090": round(float(np.mean(t2c_nn >= 0.90)), 4),
            "frac_ge_085": round(float(np.mean(t2c_nn >= 0.85)), 4),
            "frac_lt_075": round(float(np.mean(t2c_nn < 0.75)), 4),
        },
        "proto_nn_mannwhitney_p": float(fdr_p_fmt(mw_proto_p)),
        "k_matched_control": {
            "mean_tail_minus_core_k_matched": round(float(np.mean(matched_diffs)), 4),
            "median_tail_minus_core_k_matched": round(float(np.median(matched_diffs)), 4),
            "wilcoxon_p": float(fdr_p_fmt(w_match_p)),
        },
        "instance_to_core_proto_nn": {
            "core_mean": round(float(np.mean(core_inst_nn)), 4),
            "core_median": round(float(np.median(core_inst_nn)), 4),
            "tail_mean": round(float(np.mean(tail_inst_nn)), 4),
            "tail_median": round(float(np.median(tail_inst_nn)), 4),
            "mannwhitney_p": float(fdr_p_fmt(mw_inst_p)),
        },
        "ink_coverage": {
            "core_mean_ink_frac": round(float(np.mean(core_ink_means)), 4),
            "tail_mean_ink_frac": round(float(np.mean(tail_ink_means)), 4),
            "mannwhitney_p": float(fdr_p_fmt(mw_ink_p)),
            "core_mean_bbox_area": round(float(np.mean(core_area_means)), 1),
            "tail_mean_bbox_area": round(float(np.mean(tail_area_means)), 1),
            "area_mannwhitney_p": float(fdr_p_fmt(mw_area_p)),
        },
        "highest_visual_sim_tail": high_sim_tail,
        "lowest_visual_sim_tail": low_sim_tail,
    }


def test_distributional_context(
    lines: list[list[dict]], core_list: list[str], tail_list: list[str], g_counts: Counter
) -> dict:
    """Left+right bigram context cosine of Tail (count >= 5) to nearest Core vs. null."""
    vocab = sorted(g_counts.keys()) + ["<BOS>", "<EOS>"]
    v_idx = {g: i for i, g in enumerate(vocab)}
    V = len(vocab)

    # Collect (left_idx, right_idx) for every token occurrence
    token_contexts: list[tuple[str, int, int]] = []
    for line in lines:
        gs = [t["grapheme"] for t in line]
        n = len(gs)
        for i, g in enumerate(gs):
            li = v_idx[gs[i - 1]] if i > 0 else v_idx["<BOS>"]
            ri = v_idx[gs[i + 1]] if i + 1 < n else v_idx["<EOS>"]
            token_contexts.append((g, li, ri))

    all_left = np.array([c[1] for c in token_contexts], dtype=np.int32)
    all_right = np.array([c[2] for c in token_contexts], dtype=np.int32)
    n_tok = len(token_contexts)

    # Build L2-normalized [left_counts; right_counts] vector for every grapheme
    raw_vecs: dict[str, np.ndarray] = {g: np.zeros(2 * V, dtype=np.float64) for g in g_counts}
    for g, li, ri in token_contexts:
        raw_vecs[g][li] += 1.0
        raw_vecs[g][V + ri] += 1.0

    norm_vecs: dict[str, np.ndarray] = {}
    for g, vec in raw_vecs.items():
        nrm = np.linalg.norm(vec)
        norm_vecs[g] = vec / nrm if nrm > 0 else vec

    core_mat = np.vstack([norm_vecs[g] for g in core_list])
    c2c = core_mat @ core_mat.T
    np.fill_diagonal(c2c, -1.0)
    c2c_nn = c2c.max(axis=1)

    tail_ge5 = [g for g in tail_list if g_counts[g] >= 5]
    rng = np.random.default_rng(SEED)

    # Cache frequency-matched random context null by unique count n
    unique_ns = sorted({g_counts[g] for g in tail_ge5})
    null_ctx_cache: dict[int, tuple[float, float, np.ndarray]] = {}
    for n in unique_ns:
        null_nn = np.empty(N_CTX_NULL_DRAWS, dtype=np.float64)
        for d in range(N_CTX_NULL_DRAWS):
            idxs = rng.choice(n_tok, size=n, replace=False)
            vec = np.zeros(2 * V, dtype=np.float64)
            np.add.at(vec, all_left[idxs], 1.0)
            np.add.at(vec, V + all_right[idxs], 1.0)
            nrm = np.linalg.norm(vec)
            if nrm > 0:
                vec /= nrm
            null_nn[d] = float((core_mat @ vec).max())
        null_ctx_cache[n] = (float(null_nn.mean()), float(null_nn.std(ddof=1)), null_nn)

    rows = []
    for g in tail_ge5:
        cnt = g_counts[g]
        sims = core_mat @ norm_vecs[g]
        best_i = int(np.argmax(sims))
        obs_cos = float(sims[best_i])
        n_mean, n_sd, n_arr = null_ctx_cache[cnt]
        p_hi = float((np.sum(n_arr >= obs_cos - 1e-12) + 1) / (N_CTX_NULL_DRAWS + 1))
        p_lo = float((np.sum(n_arr <= obs_cos + 1e-12) + 1) / (N_CTX_NULL_DRAWS + 1))
        rows.append(
            {
                "grapheme": g,
                "count": cnt,
                "nn_core": core_list[best_i],
                "obs_ctx_cosine": round(obs_cos, 4),
                "null_ctx_cosine": round(n_mean, 4),
                "delta_vs_null": round(obs_cos - n_mean, 4),
                "p_higher_than_null": round(p_hi, 4),
                "p_lower_than_null": round(p_lo, 4),
            }
        )

    deltas = np.array([r["delta_vs_null"] for r in rows])
    w_stat, w_p = stats.wilcoxon(deltas, alternative="two-sided") if len(deltas) >= 5 else (0.0, 1.0)

    return {
        "n_tail_ge5": len(tail_ge5),
        "core_to_core_nn_mean": round(float(c2c_nn.mean()), 4),
        "core_to_core_nn_median": round(float(np.median(c2c_nn)), 4),
        "tail_ge5_obs_nn_mean": round(float(np.mean([r["obs_ctx_cosine"] for r in rows])), 4),
        "tail_ge5_obs_nn_median": round(float(np.median([r["obs_ctx_cosine"] for r in rows])), 4),
        "tail_ge5_null_nn_mean": round(float(np.mean([r["null_ctx_cosine"] for r in rows])), 4),
        "mean_delta_obs_minus_null": round(float(deltas.mean()), 4),
        "median_delta_obs_minus_null": round(float(np.median(deltas)), 4),
        "wilcoxon_obs_vs_null_p": float(fdr_p_fmt(w_p)),
        "n_tail_significantly_higher_p05": sum(1 for r in rows if r["p_higher_than_null"] < 0.05),
        "n_tail_significantly_lower_p05": sum(1 for r in rows if r["p_lower_than_null"] < 0.05),
        "top_context_matches": sorted(rows, key=lambda r: -r["delta_vs_null"])[:12],
        "lowest_context_matches": sorted(rows, key=lambda r: r["delta_vs_null"])[:12],
    }


def run() -> dict:
    rules = load_tier1_rules()
    tokens, lines = load_ceipp_tokens(rules)
    g_counts = Counter(t["grapheme"] for t in tokens)
    ranked = sorted(g_counts.keys(), key=lambda g: (-g_counts[g], g))
    core_list = ranked[:CORE_K]
    tail_list = ranked[CORE_K:]
    core_set = set(core_list)
    tail_set = set(tail_list)

    n_tokens = len(tokens)
    core_tokens = sum(g_counts[g] for g in core_list)
    tail_tokens = sum(g_counts[g] for g in tail_list)

    res = {
        "inventory": {
            "n_tokens": n_tokens,
            "n_types": len(ranked),
            "core_types": len(core_list),
            "tail_types": len(tail_list),
            "core_tokens": core_tokens,
            "tail_tokens": tail_tokens,
            "core_coverage": round(core_tokens / n_tokens, 4),
            "tail_coverage": round(tail_tokens / n_tokens, 4),
            "core_min_count": g_counts[core_list[-1]],
            "tail_max_count": g_counts[tail_list[0]],
        },
        "object_localization": test_object_localization(tokens, core_set, tail_set, g_counts),
        "positional_ligature": test_positional_ligature(tokens, core_set, tail_set),
        "visual_similarity": test_visual_similarity(rules, core_set, tail_set),
        "distributional_context": test_distributional_context(lines, core_list, tail_list, g_counts),
    }
    return res


def main() -> None:
    res = run()
    out_dir = DISCOVERY_DIR / "local"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "exp1_core_vs_tail.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({
        "inventory": res["inventory"],
        "localization_core": res["object_localization"]["core_summary"],
        "localization_tail": res["object_localization"]["tail_summary"],
        "localization_mw": res["object_localization"]["tail_vs_core_mannwhitney"],
        "top_tablets": res["object_localization"]["tablet_concentration"][:8],
        "positional_tests": res["positional_ligature"]["tests"],
        "visual": {k: v for k, v in res["visual_similarity"].items() if not k.endswith("_tail")},
        "context": {k: v for k, v in res["distributional_context"].items() if not k.endswith("_matches")},
    }, indent=2))


if __name__ == "__main__":
    main()
