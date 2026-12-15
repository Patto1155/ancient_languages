#!/usr/bin/env python3
"""Experiment 3: Whole-Corpus Syntactic Phrase Templates (A [X] B and A B [X] C).

Generalizes the Santiago Staff framing discovery (`[76]->[530/532]->[interior]->[90]->[76]`)
to the entire A-Z corpus on Tier-1 graphemes, running both:
  - Primary: excluding Staff `I` (`excl_I`)
  - Comparison: including Staff `I` (`incl_I`)

Open-slot frame eligibility:
  - >= 5 distinct filler graphemes [X]
  - >= 3 distinct tablets
  - >= 2 tablets outside {H, P, Q} (prevents HPQ copy leakage)

Tests three concrete linguistic predictions:
  1. Tail enrichment in [X] vs. corpus baseline (Fisher exact test, token-level and
     per-frame BH-FDR).
  2. Proclitic / enclitic branching asymmetry (`H_right - H_left`):
     left framers A > baseline, right framers B (or C) < baseline, and paired
     `asym(A) - asym(B) > 0` across frames (Mann-Whitney U & Wilcoxon signed-rank).
  3. Leak-free holdout prediction: discover frames strictly on `cluster_01`
     ({A,B,E,G,H,K,P,Q,R}) and evaluate on the 17 isolated objects (and 16 excl. I):
       - Exact filler prediction (Top-1, Top-5, cross-entropy vs. unigram baseline)
       - Structural class prediction (`Tail` vs. `Core` ROC-AUC & train/holdout correlation)

Outputs:
  - rongorongo/language/local/phrase_grammar.json
"""
from __future__ import annotations

import collections
import json
import math
import sqlite3
from pathlib import Path

import numpy as np
from scipy import stats

LANG_DIR = Path(__file__).resolve().parent
RR_DIR = LANG_DIR.parent
ATLAS_DB = RR_DIR / "atlas" / "local" / "atlas.sqlite"
GRAPHEME_MAP = RR_DIR / "taxonomy" / "grapheme_map.json"
LOCAL_DIR = LANG_DIR / "local"

SEED = 42
HPQ = {"H", "P", "Q"}
MIN_FILLERS = 5
MIN_TABLETS = 3
MIN_NON_HPQ = 2


def bh_fdr(pvals: list[float]) -> list[float]:
    m = len(pvals)
    if m == 0:
        return []
    order = np.argsort(pvals)
    q = np.empty(m, dtype=np.float64)
    prev = 1.0
    for rank_rev, idx in enumerate(order[::-1]):
        rank = m - rank_rev
        val = min(prev, float(pvals[idx]) * m / rank)
        q[idx] = val
        prev = val
    return [float(x) for x in q]


def roc_auc_fast(y_true: np.ndarray, scores: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int64)
    s = np.asarray(scores, dtype=np.float64)
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    ranks = stats.rankdata(s)
    sum_pos = float(np.sum(ranks[y == 1]))
    return (sum_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def load_corpus():
    gmap_doc = json.loads(GRAPHEME_MAP.read_text(encoding="utf-8"))
    code_to_t1: dict[int, list[str]] = {
        int(e["code"]): list(e["graphemes"]) for e in gmap_doc["tier1"]
    }
    con = sqlite3.connect(f"file:{ATLAS_DB.as_posix()}?mode=ro", uri=True)
    try:
        c01 = {
            r[0]
            for r in con.execute(
                "SELECT item FROM parallel_families WHERE split_role = 'shared_parallel_cluster'"
            ).fetchall()
        }
        rows = con.execute(
            """
            SELECT l.item, l.label, m.code, m.status
            FROM marks m JOIN lines l ON m.line = l.id
            WHERE l.edition = 'ceipp'
            ORDER BY l.item, l.label, m.seq
            """
        ).fetchall()
    finally:
        con.close()

    by_line: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    all_counts = collections.Counter()
    for item, label, code, status in rows:
        if status == "numbered" and code not in (None, 0, 999):
            t1s = code_to_t1.get(int(code), [f"b{int(code)}"])
            by_line[(item, label)].extend(t1s)
            all_counts.update(t1s)

    core52 = {g for g, _ in all_counts.most_common(52)}
    lines = [
        {"item": item, "label": label, "t1": by_line[(item, label)]}
        for (item, label) in sorted(by_line.keys())
        if by_line[(item, label)]
    ]
    return lines, core52, c01


def compute_asymmetry(lines: list[dict]) -> dict[str, dict]:
    uni = collections.Counter()
    right_d: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    left_d: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for ln in lines:
        seq = ln["t1"]
        for i, g in enumerate(seq):
            uni[g] += 1
            if i + 1 < len(seq):
                right_d[g][seq[i + 1]] += 1
                left_d[seq[i + 1]][g] += 1

    def h_bits(c: collections.Counter) -> float:
        tot = sum(c.values())
        if tot <= 0:
            return 0.0
        return -sum((v / tot) * math.log2(v / tot) for v in c.values() if v > 0)

    out = {}
    for g, cnt in uni.items():
        hr = h_bits(right_d[g])
        hl = h_bits(left_d[g])
        out[g] = {"count": cnt, "H_right": hr, "H_left": hl, "asym": hr - hl}
    return out


def extract_frames(lines: list[dict], pattern: str) -> dict[tuple, dict]:
    """Extract all frame occurrences for pattern 'AXB' or 'ABXC'."""
    frames: dict[tuple, dict] = {}
    for ln in lines:
        item = ln["item"]
        seq = ln["t1"]
        n = len(seq)
        if pattern == "AXB":
            for i in range(n - 2):
                key = (seq[i], seq[i + 2])
                x = seq[i + 1]
                rec = frames.get(key)
                if rec is None:
                    rec = {"fillers": collections.Counter(), "tablets": set(), "tokens": 0}
                    frames[key] = rec
                rec["fillers"][x] += 1
                rec["tablets"].add(item)
                rec["tokens"] += 1
        elif pattern == "ABXC":
            for i in range(n - 3):
                key = (seq[i], seq[i + 1], seq[i + 3])
                x = seq[i + 2]
                rec = frames.get(key)
                if rec is None:
                    rec = {"fillers": collections.Counter(), "tablets": set(), "tokens": 0}
                    frames[key] = rec
                rec["fillers"][x] += 1
                rec["tablets"].add(item)
                rec["tokens"] += 1
        else:
            raise ValueError(pattern)
    return frames


def filter_eligible(frames: dict[tuple, dict]) -> dict[tuple, dict]:
    out = {}
    for key, rec in frames.items():
        non_hpq = rec["tablets"] - HPQ
        if (
            len(rec["fillers"]) >= MIN_FILLERS
            and len(rec["tablets"]) >= MIN_TABLETS
            and len(non_hpq) >= MIN_NON_HPQ
        ):
            out[key] = rec
    return out


def analyze_pattern(lines: list[dict], core52: set[str], asym_map: dict[str, dict], pattern: str) -> dict:
    all_frames = extract_frames(lines, pattern)
    elig = filter_eligible(all_frames)

    # Corpus baseline Tail rate (all tokens)
    all_toks = [g for ln in lines for g in ln["t1"]]
    n_corpus = len(all_toks)
    n_corpus_tail = sum(1 for g in all_toks if g not in core52)
    base_tail_rate = n_corpus_tail / max(1, n_corpus)

    # 1. Tail enrichment in slot fillers [X]
    slot_total = 0
    slot_tail = 0
    unique_filler_types = set()
    per_frame_rows = []
    per_frame_pvals = []

    for key, rec in sorted(elig.items(), key=lambda kv: (-kv[1]["tokens"], kv[0])):
        n_f = rec["tokens"]
        n_t = sum(c for g, c in rec["fillers"].items() if g not in core52)
        slot_total += n_f
        slot_tail += n_t
        unique_filler_types.update(rec["fillers"].keys())

        # Fisher exact vs rest of corpus
        _, p_enr = stats.fisher_exact(
            [[n_t, n_f - n_t], [max(0, n_corpus_tail - n_t), max(0, (n_corpus - n_corpus_tail) - (n_f - n_t))]],
            alternative="two-sided",
        )
        per_frame_pvals.append(float(p_enr))

        if pattern == "AXB":
            left_sign, right_sign = key[0], key[1]
            frame_str = f"{key[0]} [X] {key[1]}"
        else:
            left_sign, right_sign = key[1], key[2]  # immediate left B and right C (also track A)
            frame_str = f"{key[0]} {key[1]} [X] {key[2]}"

        per_frame_rows.append(
            {
                "frame": frame_str,
                "key": list(key),
                "tokens": n_f,
                "n_distinct_fillers": len(rec["fillers"]),
                "n_tablets": len(rec["tablets"]),
                "n_non_hpq_tablets": len(rec["tablets"] - HPQ),
                "tablets": sorted(rec["tablets"]),
                "tail_tokens": n_t,
                "tail_rate": round(n_t / max(1, n_f), 4),
                "tail_odds_ratio": round(
                    ((n_t + 0.5) / (n_f - n_t + 0.5)) / ((n_corpus_tail + 0.5) / (n_corpus - n_corpus_tail + 0.5)),
                    3,
                ),
                "tail_p": round(float(p_enr), 6),
                "left_asym": round(asym_map[left_sign]["asym"], 3),
                "right_asym": round(asym_map[right_sign]["asym"], 3),
                "top_fillers": [[g, int(c)] for g, c in rec["fillers"].most_common(5)],
            }
        )

    qvals = bh_fdr(per_frame_pvals)
    for row, q in zip(per_frame_rows, qvals):
        row["tail_bh_q"] = round(q, 6)

    # Aggregate Tail enrichment test (slot tokens vs rest of corpus)
    if slot_total > 0:
        rest_tail = max(0, n_corpus_tail - slot_tail)
        rest_core = max(0, (n_corpus - n_corpus_tail) - (slot_total - slot_tail))
        or_agg, p_agg = stats.fisher_exact([[slot_tail, slot_total - slot_tail], [rest_tail, rest_core]])
    else:
        or_agg, p_agg = 1.0, 1.0

    # Unique filler types Tail fraction vs corpus vocabulary (129/181)
    n_vocab_tail = sum(1 for g in asym_map if g not in core52)
    n_vocab_all = len(asym_map)
    n_uf_tail = sum(1 for g in unique_filler_types if g not in core52)

    # 2. Proclitic / Enclitic asymmetry of framing signs A and B (or B and C for ABXC)
    # Token-weighted corpus baseline asymmetry
    all_asym_vals = np.array([asym_map[g]["asym"] for g in all_toks], dtype=np.float64)
    corpus_tok_asym_mean = float(all_asym_vals.mean())
    corpus_type_asyms = np.array([v["asym"] for v in asym_map.values() if v["count"] >= 10], dtype=np.float64)

    left_tok_asyms = []
    right_tok_asyms = []
    frame_left_asyms = []
    frame_right_asyms = []
    unique_left_types = set()
    unique_right_types = set()

    for key, rec in elig.items():
        if pattern == "AXB":
            ls, rs = key[0], key[1]
        else:
            ls, rs = key[1], key[2]
        la = asym_map[ls]["asym"]
        ra = asym_map[rs]["asym"]
        frame_left_asyms.append(la)
        frame_right_asyms.append(ra)
        left_tok_asyms.extend([la] * rec["tokens"])
        right_tok_asyms.extend([ra] * rec["tokens"])
        unique_left_types.add(ls)
        unique_right_types.add(rs)

    if len(frame_left_asyms) >= 5:
        _, p_left_vs_base_type = stats.mannwhitneyu(
            [asym_map[g]["asym"] for g in unique_left_types],
            corpus_type_asyms,
            alternative="greater",
        )
        _, p_right_vs_base_type = stats.mannwhitneyu(
            [asym_map[g]["asym"] for g in unique_right_types],
            corpus_type_asyms,
            alternative="less",
        )
        _, p_left_vs_base_frame = stats.mannwhitneyu(
            frame_left_asyms, corpus_type_asyms, alternative="greater"
        )
        _, p_right_vs_base_frame = stats.mannwhitneyu(
            frame_right_asyms, corpus_type_asyms, alternative="less"
        )
        diffs = np.array(frame_left_asyms) - np.array(frame_right_asyms)
        nz = diffs[np.abs(diffs) > 1e-12]
        _, p_paired = stats.wilcoxon(nz, alternative="greater") if len(nz) >= 5 else (0.0, 1.0)
        frac_left_gt_right = float(np.mean(diffs > 0))
    else:
        p_left_vs_base_type = p_right_vs_base_type = 1.0
        p_left_vs_base_frame = p_right_vs_base_frame = p_paired = 1.0
        frac_left_gt_right = 0.0

    # Top Tail-enriched and Core-enriched frames
    tail_enriched = sorted(
        [r for r in per_frame_rows if r["tail_rate"] > base_tail_rate],
        key=lambda r: (r["tail_p"], -r["tail_rate"]),
    )[:12]
    core_enriched = sorted(
        [r for r in per_frame_rows if r["tail_rate"] < base_tail_rate],
        key=lambda r: (r["tail_p"], r["tail_rate"]),
    )[:8]

    # Symmetric (A == B) vs asymmetric (A != B) breakdown for AXB
    sym_frames = [r for r in per_frame_rows if pattern == "AXB" and r["key"][0] == r["key"][1]]
    asym_frames = [r for r in per_frame_rows if pattern == "AXB" and r["key"][0] != r["key"][1]]
    sym_summary = None
    if pattern == "AXB":
        sym_summary = {
            "n_symmetric_frames_A_eq_B": len(sym_frames),
            "symmetric_tokens": sum(r["tokens"] for r in sym_frames),
            "symmetric_token_share": round(sum(r["tokens"] for r in sym_frames) / max(1, slot_total), 4),
            "n_asymmetric_frames_A_ne_B": len(asym_frames),
            "asymmetric_tokens": sum(r["tokens"] for r in asym_frames),
        }

    return {
        "pattern": pattern,
        "n_total_unique_frames": len(all_frames),
        "n_eligible_frames": len(elig),
        "eligible_slot_tokens": slot_total,
        "corpus_tokens": n_corpus,
        "symmetry_breakdown": sym_summary,
        "tail_enrichment": {
            "corpus_baseline_tail_rate": round(base_tail_rate, 4),
            "slot_filler_tail_tokens": slot_tail,
            "slot_filler_tail_rate": round(slot_tail / max(1, slot_total), 4),
            "odds_ratio_vs_rest": round(float(or_agg), 4),
            "fisher_p": float(f"{p_agg:.4e}"),
            "unique_filler_types": len(unique_filler_types),
            "unique_filler_tail_types": n_uf_tail,
            "unique_filler_tail_share": round(n_uf_tail / max(1, len(unique_filler_types)), 4),
            "corpus_vocab_tail_share": round(n_vocab_tail / max(1, n_vocab_all), 4),
            "n_frames_sig_tail_enriched_fdr05": sum(
                1 for r in per_frame_rows if r["tail_bh_q"] < 0.05 and r["tail_rate"] > base_tail_rate
            ),
            "n_frames_sig_core_enriched_fdr05": sum(
                1 for r in per_frame_rows if r["tail_bh_q"] < 0.05 and r["tail_rate"] < base_tail_rate
            ),
        },
        "framing_asymmetry": {
            "corpus_type_asym_mean_cnt10": round(float(corpus_type_asyms.mean()), 4),
            "corpus_tok_asym_mean": round(corpus_tok_asym_mean, 4),
            "n_unique_left_framers": len(unique_left_types),
            "n_unique_right_framers": len(unique_right_types),
            "unique_left_mean_asym": round(float(np.mean([asym_map[g]["asym"] for g in unique_left_types])), 4) if unique_left_types else 0.0,
            "unique_right_mean_asym": round(float(np.mean([asym_map[g]["asym"] for g in unique_right_types])), 4) if unique_right_types else 0.0,
            "frame_left_mean_asym": round(float(np.mean(frame_left_asyms)), 4) if frame_left_asyms else 0.0,
            "frame_right_mean_asym": round(float(np.mean(frame_right_asyms)), 4) if frame_right_asyms else 0.0,
            "token_weighted_left_asym": round(float(np.mean(left_tok_asyms)), 4) if left_tok_asyms else 0.0,
            "token_weighted_right_asym": round(float(np.mean(right_tok_asyms)), 4) if right_tok_asyms else 0.0,
            "mw_p_unique_left_gt_base": float(f"{p_left_vs_base_type:.4e}"),
            "mw_p_unique_right_lt_base": float(f"{p_right_vs_base_type:.4e}"),
            "mw_p_frame_left_gt_base": float(f"{p_left_vs_base_frame:.4e}"),
            "mw_p_frame_right_lt_base": float(f"{p_right_vs_base_frame:.4e}"),
            "paired_wilcoxon_p_left_gt_right": float(f"{p_paired:.4e}"),
            "frac_frames_left_gt_right": round(frac_left_gt_right, 4),
        },
        "top_frames_by_freq": per_frame_rows[:20],
        "top_tail_enriched_frames": tail_enriched,
        "top_core_enriched_frames": core_enriched,
    }


def holdout_prediction_test(
    train_lines: list[dict],
    eval_lines: list[dict],
    core52: set[str],
    pattern: str,
    label: str,
) -> dict:
    """Discover frames strictly on cluster_01, predict held-out fillers & Core/Tail class on isolated objects."""
    train_frames = filter_eligible(extract_frames(train_lines, pattern))
    train_uni = collections.Counter(g for ln in train_lines for g in ln["t1"])
    train_total = sum(train_uni.values())
    train_vocab = list(train_uni.keys())
    V = max(1, len(train_vocab))
    train_top1 = train_uni.most_common(1)[0][0]
    train_top5 = {g for g, _ in train_uni.most_common(5)}
    train_tail_base = sum(c for g, c in train_uni.items() if g not in core52) / max(1, train_total)

    # Precompute frame-level training statistics
    frame_model = {}
    for key, rec in train_frames.items():
        tot = rec["tokens"]
        tail_n = sum(c for g, c in rec["fillers"].items() if g not in core52)
        frame_model[key] = {
            "fillers": rec["fillers"],
            "tokens": tot,
            "top1": rec["fillers"].most_common(1)[0][0],
            "top5": {g for g, _ in rec["fillers"].most_common(5)},
            # Smoothed empirical Bayes Tail rate
            "tail_rate_smooth": (tail_n + 2.0 * train_tail_base) / (tot + 2.0),
            "tail_rate_raw": tail_n / max(1, tot),
        }

    # Evaluate on matching frame occurrences in eval_lines
    hits = 0
    frame_top1_ok = 0
    frame_top5_ok = 0
    uni_top1_ok = 0
    uni_top5_ok = 0
    frame_nll = 0.0
    uni_nll = 0.0
    y_tail = []
    s_tail = []
    high_tail_hits = [0, 0]  # [tail, core] for frames with train tail_rate > base
    low_tail_hits = [0, 0]   # [tail, core] for frames with train tail_rate <= base
    per_frame_eval: dict[tuple, list[int]] = collections.defaultdict(list)

    alpha = 0.5
    for ln in eval_lines:
        seq = ln["t1"]
        n = len(seq)
        if pattern == "AXB":
            rng_i = range(n - 2)
        else:
            rng_i = range(n - 3)
        for i in rng_i:
            if pattern == "AXB":
                key = (seq[i], seq[i + 2])
                x = seq[i + 1]
            else:
                key = (seq[i], seq[i + 1], seq[i + 3])
                x = seq[i + 2]
            fm = frame_model.get(key)
            if fm is None:
                continue
            hits += 1
            if x == fm["top1"]:
                frame_top1_ok += 1
            if x in fm["top5"]:
                frame_top5_ok += 1
            if x == train_top1:
                uni_top1_ok += 1
            if x in train_top5:
                uni_top5_ok += 1

            # Dirichlet-smoothed unigram backoff: (count + m * p_uni) / (tokens + m)
            p_uni = (train_uni.get(x, 0) + alpha) / (train_total + alpha * V)
            m_prior = 5.0
            p_mix = (fm["fillers"].get(x, 0) + m_prior * p_uni) / (fm["tokens"] + m_prior)
            frame_nll += -math.log2(p_mix)
            uni_nll += -math.log2(p_uni)

            is_tail = 1 if x not in core52 else 0
            y_tail.append(is_tail)
            s_tail.append(fm["tail_rate_smooth"])
            per_frame_eval[key].append(is_tail)
            if fm["tail_rate_raw"] > train_tail_base:
                high_tail_hits[0 if is_tail else 1] += 1
            else:
                low_tail_hits[0 if is_tail else 1] += 1

    if hits == 0:
        return {"label": label, "pattern": pattern, "n_train_frames": len(train_frames), "n_eval_hits": 0}

    y_arr = np.array(y_tail, dtype=np.int64)
    s_arr = np.array(s_tail, dtype=np.float64)
    tail_auc = roc_auc_fast(y_arr, s_arr)

    # Shuffled-score negative control for Tail ROC-AUC
    rng = np.random.default_rng(SEED)
    shuf_aucs = [roc_auc_fast(y_arr, rng.permutation(s_arr)) for _ in range(200)]

    # Exact Fisher test on Tail-preferring vs Core-preferring frames
    or_hl, p_hl = stats.fisher_exact([high_tail_hits, low_tail_hits])

    # Frame-level train vs eval Tail-rate correlation (frames with >= 3 eval hits)
    tr_rates, ev_rates = [], []
    for k, ys in per_frame_eval.items():
        if len(ys) >= 3:
            tr_rates.append(frame_model[k]["tail_rate_raw"])
            ev_rates.append(float(np.mean(ys)))
    if len(tr_rates) >= 5:
        r_corr, p_corr = stats.pearsonr(tr_rates, ev_rates)
        rho_corr, p_rho = stats.spearmanr(tr_rates, ev_rates)
    else:
        r_corr, p_corr, rho_corr, p_rho = 0.0, 1.0, 0.0, 1.0

    return {
        "label": label,
        "pattern": pattern,
        "n_train_eligible_frames": len(train_frames),
        "n_eval_hits": hits,
        "n_eval_matched_frames": len(per_frame_eval),
        "filler_prediction": {
            "frame_top1_acc": round(frame_top1_ok / hits, 4),
            "unigram_top1_acc": round(uni_top1_ok / hits, 4),
            "frame_top5_acc": round(frame_top5_ok / hits, 4),
            "unigram_top5_acc": round(uni_top5_ok / hits, 4),
            "frame_mix_bits_per_slot": round(frame_nll / hits, 4),
            "unigram_bits_per_slot": round(uni_nll / hits, 4),
            "bits_saved_over_unigram": round((uni_nll - frame_nll) / hits, 4),
        },
        "tail_class_prediction": {
            "eval_tail_rate": round(float(y_arr.mean()), 4),
            "tail_roc_auc": round(tail_auc, 4),
            "shuffled_auc_mean": round(float(np.mean(shuf_aucs)), 4),
            "high_tail_frames_eval_rate": round(high_tail_hits[0] / max(1, sum(high_tail_hits)), 4),
            "low_tail_frames_eval_rate": round(low_tail_hits[0] / max(1, sum(low_tail_hits)), 4),
            "high_vs_low_counts": {"high_tail_frames": high_tail_hits, "low_tail_frames": low_tail_hits},
            "high_vs_low_or": round(float(or_hl), 4),
            "high_vs_low_fisher_p": float(f"{p_hl:.4e}"),
            "n_frames_ge3_eval_hits": len(tr_rates),
            "train_vs_eval_pearson_r": round(float(r_corr), 4),
            "train_vs_eval_pearson_p": float(f"{p_corr:.4e}"),
            "train_vs_eval_spearman_rho": round(float(rho_corr), 4),
            "train_vs_eval_spearman_p": float(f"{p_rho:.4e}"),
        },
    }


def main() -> None:
    lines, core52, c01 = load_corpus()
    lines_excl_i = [ln for ln in lines if ln["item"] != "I"]

    asym_excl_i = compute_asymmetry(lines_excl_i)
    asym_incl_i = compute_asymmetry(lines)

    res_excl_axb = analyze_pattern(lines_excl_i, core52, asym_excl_i, "AXB")
    res_excl_abxc = analyze_pattern(lines_excl_i, core52, asym_excl_i, "ABXC")
    res_incl_axb = analyze_pattern(lines, core52, asym_incl_i, "AXB")
    res_incl_abxc = analyze_pattern(lines, core52, asym_incl_i, "ABXC")

    # Leak-free holdout tests: cluster_01 -> isolated (all 17, and 16 excl. I)
    train_c01 = [ln for ln in lines if ln["item"] in c01]
    eval_iso_all = [ln for ln in lines if ln["item"] not in c01]
    eval_iso_noi = [ln for ln in lines if ln["item"] not in c01 and ln["item"] != "I"]

    ho_axb_all = holdout_prediction_test(train_c01, eval_iso_all, core52, "AXB", "isolated_all_17")
    ho_axb_noi = holdout_prediction_test(train_c01, eval_iso_noi, core52, "AXB", "isolated_excl_I_16")
    ho_abxc_all = holdout_prediction_test(train_c01, eval_iso_all, core52, "ABXC", "isolated_all_17")
    ho_abxc_noi = holdout_prediction_test(train_c01, eval_iso_noi, core52, "ABXC", "isolated_excl_I_16")

    out = {
        "meta": {
            "seed": SEED,
            "eligibility": {
                "min_distinct_fillers": MIN_FILLERS,
                "min_distinct_tablets": MIN_TABLETS,
                "min_tablets_outside_HPQ": MIN_NON_HPQ,
            },
            "n_lines_all": len(lines),
            "n_lines_excl_I": len(lines_excl_i),
        },
        "whole_corpus_excl_I": {
            "AXB": res_excl_axb,
            "ABXC": res_excl_abxc,
        },
        "whole_corpus_incl_I": {
            "AXB": res_incl_axb,
            "ABXC": res_incl_abxc,
        },
        "leak_free_holdout_cluster01_to_isolated": {
            "AXB_isolated_all": ho_axb_all,
            "AXB_isolated_excl_I": ho_axb_noi,
            "ABXC_isolated_all": ho_abxc_all,
            "ABXC_isolated_excl_I": ho_abxc_noi,
        },
    }

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    (LOCAL_DIR / "phrase_grammar.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== Experiment 3: Whole-Corpus Syntactic Phrase Templates ===")
    for tag, res in [
        ("excl_I AXB", res_excl_axb),
        ("excl_I ABXC", res_excl_abxc),
        ("incl_I AXB", res_incl_axb),
        ("incl_I ABXC", res_incl_abxc),
    ]:
        te = res["tail_enrichment"]
        fa = res["framing_asymmetry"]
        print(
            f"  [{tag:12s}] elig={res['n_eligible_frames']:3d} slots={res['eligible_slot_tokens']:4d} | "
            f"Tail: {te['slot_filler_tail_rate']:.4f} vs {te['corpus_baseline_tail_rate']:.4f} (OR={te['odds_ratio_vs_rest']:.3f}, p={te['fisher_p']}) | "
            f"Asym L={fa['frame_left_mean_asym']:+.3f} (p={fa['mw_p_frame_left_gt_base']}) R={fa['frame_right_mean_asym']:+.3f} (p={fa['mw_p_frame_right_lt_base']}) "
            f"paired L>R={fa['frac_frames_left_gt_right']:.2f} (p={fa['paired_wilcoxon_p_left_gt_right']})"
        )
    print("\nLeak-free holdout (cluster_01 -> isolated):")
    for tag, ho in out["leak_free_holdout_cluster01_to_isolated"].items():
        if ho.get("n_eval_hits", 0) == 0:
            print(f"  [{tag}] 0 hits")
            continue
        fp = ho["filler_prediction"]
        tp = ho["tail_class_prediction"]
        print(
            f"  [{tag:22s}] tr_frames={ho['n_train_eligible_frames']:2d} hits={ho['n_eval_hits']:3d} | "
            f"Top1={fp['frame_top1_acc']:.3f}(uni {fp['unigram_top1_acc']:.3f}) Top5={fp['frame_top5_acc']:.3f}(uni {fp['unigram_top5_acc']:.3f}) "
            f"dBits={fp['bits_saved_over_unigram']:+.3f} | "
            f"TailAUC={tp['tail_roc_auc']:.3f}(shuf {tp['shuffled_auc_mean']:.3f}) hi={tp['high_tail_frames_eval_rate']:.3f} vs lo={tp['low_tail_frames_eval_rate']:.3f} (p={tp['high_vs_low_fisher_p']})"
        )


if __name__ == "__main__":
    main()
