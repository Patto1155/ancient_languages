#!/usr/bin/env python3
"""Experiment 2: Blind Segmentation vs. Physical Ligatures & Rapa Nui Proclitic Signatures.

Part A — Blind unsupervised segmentation vs. CEIPP physical ligatures:
  - Learns adjacent Tier-1 grapheme transition statistics (PMI, Harris H_right,
    Harris H_left) strictly on the parallel cluster (`cluster_01` = {A,B,E,G,H,K,P,Q,R}),
    completely ignoring all editorial `.` / `:` / `;` / `-` boundaries.
  - Evaluates prediction of CEIPP physical ligature boundaries (`.` / `:` / `;`, i.e.,
    part > 1) vs. unit splits (`-`, i.e., part == 1) on the leak-free holdout split
    (the 17 isolated objects {C,D,F,I,J,L,M,N,O,S,T,U,V,W,X,Y,Z}), both with and
    without Staff `I`, and also on raw Barthel codes (non-split robustness check).
  - Includes a unigram-frequency baseline and a shuffled-label negative control.

Part B — Rapa Nui proclitic/enclitic signature match:
  - Computes empirical branching-entropy signatures (`freq`, `H_right`, `H_left`,
    `asymmetry = H_right - H_left`, `redup_rate`, `line_final_rate`, `line_initial_rate`)
    for Rapa Nui's top grammatical particles (`te`, `e`, `he`, `i`, `ki`, `o`, `a`, `ko`)
    in both word space and CV-syllable space across the 1,889 Kieviet grammar examples
    + `rapanui_chants.txt`.
  - Computes the identical signature table for the top 30 Rongorongo Tier-1 graphemes
    plus highlighted markers (`h76`, `h532` [incl. 530], `h90`, `h200`, `h600`, `h1`,
    `h2`, `h6`), with 1,000-draw line-bootstrap 95% CIs for asymmetry and cross-split
    replication (`cluster_01` vs. isolated objects, with and without Staff `I`).
"""

from __future__ import annotations

import json
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

DISCOVERY_DIR = Path(__file__).resolve().parent
RR_DIR = DISCOVERY_DIR.parent
ATLAS_PATH = RR_DIR / "atlas" / "local" / "atlas.sqlite"
GRAPHEME_MAP_PATH = RR_DIR / "taxonomy" / "grapheme_map.json"
RAPANUI_LOCAL = RR_DIR / "rapanui" / "local"

sys.path.insert(0, str(RR_DIR / "typology"))
from analyze import normalize_rapanui_word, syllabify_rapanui_word  # noqa: E402

SEED = 42
N_BOOT = 1000
TARGET_PARTICLES = ["te", "e", "he", "i", "ki", "o", "a", "ko"]
HIGHLIGHT_RR = ["h76", "h532", "h90", "h200", "h600", "h1", "h2", "h6"]


def load_parallel_splits() -> tuple[set[str], set[str]]:
    uri = f"file:{ATLAS_PATH.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        rows = con.execute("SELECT item, family_label FROM parallel_families").fetchall()
    finally:
        con.close()
    cluster01 = {item for item, fam in rows if fam == "cluster_01"}
    isolated = {item for item, fam in rows if fam != "cluster_01"}
    return cluster01, isolated


def load_tier1_rules() -> dict[int, dict]:
    gmap = json.loads(GRAPHEME_MAP_PATH.read_text(encoding="utf-8"))
    return {int(r["code"]): r for r in gmap["tier1"]}


def load_ceipp_lines_with_boundaries(rules: dict[int, dict]) -> list[dict]:
    """Load CEIPP numbered lines with both raw codes and Tier-1 graphemes + inter-mark joiners."""
    uri = f"file:{ATLAS_PATH.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        rows = con.execute(
            """
            SELECT l.id, l.item, l.label, m.seq, m.unit, m.part, m.code, m.joiner
            FROM marks m
            JOIN lines l ON m.line = l.id
            WHERE l.edition = 'ceipp'
              AND m.status = 'numbered'
              AND m.code IS NOT NULL
              AND m.code <> 0
            ORDER BY l.item, l.label, m.seq
            """
        ).fetchall()
    finally:
        con.close()

    by_line: dict[str, list[tuple]] = defaultdict(list)
    for r in rows:
        by_line[r[0]].append(r)

    out = []
    for lid, mrows in by_line.items():
        item = mrows[0][1]
        label = mrows[0][2]
        raw_seq = []
        raw_trans = []  # (a, b, is_ligature) for consecutive CEIPP marks

        t1_seq = []
        t1_all_trans = []   # (a, b, is_ligature_or_split, is_inter_mark)
        t1_inter_trans = []  # (a, b, is_ligature) strictly between consecutive CEIPP marks

        prev_raw = None
        prev_t1_last = None

        for _, _, _, seq, unit, part, code, joiner in mrows:
            c_int = int(code)
            c_str = f"b{c_int}"
            is_lig = 1 if (joiner in (".", ":", ";") or int(part) > 1) else 0

            if prev_raw is not None:
                raw_trans.append((prev_raw, c_str, is_lig))
            raw_seq.append(c_str)
            prev_raw = c_str

            rule = rules.get(c_int)
            gs = [f"b{c_int}"] if rule is None else list(rule["graphemes"])

            for sub_i, g in enumerate(gs):
                if sub_i == 0:
                    if prev_t1_last is not None:
                        t1_inter_trans.append((prev_t1_last, g, is_lig))
                        t1_all_trans.append((prev_t1_last, g, is_lig, True))
                else:
                    t1_all_trans.append((gs[sub_i - 1], g, 1, False))
                t1_seq.append(g)
            prev_t1_last = gs[-1]

        out.append(
            {
                "line_id": lid,
                "item": item,
                "label": label,
                "raw_seq": raw_seq,
                "raw_trans": raw_trans,
                "t1_seq": t1_seq,
                "t1_inter_trans": t1_inter_trans,
                "t1_all_trans": t1_all_trans,
            }
        )
    return out


def fit_transition_model(seqs: list[list[str]], alpha: float = 0.5) -> dict:
    """Learn blind bigram PMI and Harris H_right/H_left from sequences (ignoring boundaries)."""
    uni = Counter()
    bi = Counter()
    right_dist: dict[str, Counter] = defaultdict(Counter)
    left_dist: dict[str, Counter] = defaultdict(Counter)
    total_uni = 0
    total_bi = 0

    for seq in seqs:
        for g in seq:
            uni[g] += 1
            total_uni += 1
        for a, b in zip(seq, seq[1:]):
            bi[(a, b)] += 1
            right_dist[a][b] += 1
            left_dist[b][a] += 1
            total_bi += 1

    V = len(uni)

    def entropy_from_counter(cnt: Counter) -> float:
        tot = sum(cnt.values())
        if tot <= 0:
            return 0.0
        return -sum((c / tot) * math.log2(c / tot) for c in cnt.values() if c > 0)

    h_right = {g: entropy_from_counter(right_dist[g]) for g in uni}
    h_left = {g: entropy_from_counter(left_dist[g]) for g in uni}
    mean_hr = float(np.mean(list(h_right.values()))) if h_right else 0.0
    mean_hl = float(np.mean(list(h_left.values()))) if h_left else 0.0

    def pmi(a: str, b: str) -> float:
        # Smoothed PMI so unseen pairs get a sensible low value
        p_ab = (bi.get((a, b), 0) + alpha) / (total_bi + alpha * V * V)
        p_a = (uni.get(a, 0) + alpha * V) / (total_uni + alpha * V * V)
        p_b = (uni.get(b, 0) + alpha * V) / (total_uni + alpha * V * V)
        return math.log2(p_ab / (p_a * p_b))

    def raw_pmi(a: str, b: str) -> float:
        c_ab = bi.get((a, b), 0)
        if c_ab == 0 or uni.get(a, 0) == 0 or uni.get(b, 0) == 0:
            return -10.0
        p_ab = c_ab / total_bi
        p_a = uni[a] / total_uni
        p_b = uni[b] / total_uni
        return math.log2(p_ab / (p_a * p_b))

    return {
        "uni": uni,
        "bi": bi,
        "total_uni": total_uni,
        "total_bi": total_bi,
        "h_right": h_right,
        "h_left": h_left,
        "mean_hr": mean_hr,
        "mean_hl": mean_hl,
        "pmi": pmi,
        "raw_pmi": raw_pmi,
    }


def roc_auc_fast(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact ROC-AUC via Mann-Whitney U (handles ties correctly)."""
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    u, _ = stats.mannwhitneyu(pos, neg, alternative="two-sided")
    return float(u / (len(pos) * len(neg)))


def avg_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Exact Average Precision (PR-AUC)."""
    order = np.argsort(-y_score, kind="mergesort")
    y_sorted = y_true[order]
    n_pos = int(y_true.sum())
    if n_pos == 0:
        return 0.0
    # A threshold admits all tied predictions at once, regardless of line order.
    scores = y_score[order]
    ends = np.flatnonzero(np.r_[scores[1:] != scores[:-1], True])
    tp = np.cumsum(y_sorted)[ends]
    precision = tp / (ends + 1)
    return float(np.dot(precision, np.diff(tp, prepend=0)) / n_pos)


def best_f1_threshold(y_true: np.ndarray, y_score: np.ndarray) -> tuple[float, float]:
    """Find threshold maximizing F1 on a dataset."""
    qs = np.unique(np.quantile(y_score, np.linspace(0.05, 0.95, 91)))
    best_f1 = -1.0
    best_t = 0.0
    for t in qs:
        pred = y_score >= t
        tp = int(np.sum(pred & (y_true == 1)))
        fp = int(np.sum(pred & (y_true == 0)))
        fn = int(np.sum((~pred) & (y_true == 1)))
        denom = 2 * tp + fp + fn
        f1 = (2 * tp / denom) if denom > 0 else 0.0
        if f1 > best_f1:
            best_f1 = f1
            best_t = float(t)
    return best_t, best_f1


def eval_f1_at(y_true: np.ndarray, y_score: np.ndarray, thresh: float) -> dict:
    pred = y_score >= thresh
    tp = int(np.sum(pred & (y_true == 1)))
    fp = int(np.sum(pred & (y_true == 0)))
    fn = int(np.sum((~pred) & (y_true == 1)))
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
    return {"f1": round(f1, 4), "precision": round(prec, 4), "recall": round(rec, 4)}


def evaluate_segmentation(
    train_seqs: list[list[str]],
    train_trans: list[tuple[str, str, int]],
    test_trans: list[tuple[str, str, int]],
    label: str,
) -> dict:
    model = fit_transition_model(train_seqs, alpha=0.5)

    def extract_scores(trans: list[tuple[str, str, int]]) -> tuple[np.ndarray, dict[str, np.ndarray]]:
        y = np.array([t[2] for t in trans], dtype=np.int32)
        pmi_sm = np.array([model["pmi"](a, b) for a, b, _ in trans], dtype=np.float64)
        pmi_raw = np.array([model["raw_pmi"](a, b) for a, b, _ in trans], dtype=np.float64)
        neg_hr = np.array([-model["h_right"].get(a, model["mean_hr"]) for a, _, _ in trans], dtype=np.float64)
        neg_hl = np.array([-model["h_left"].get(b, model["mean_hl"]) for _, b, _ in trans], dtype=np.float64)
        neg_h_avg = 0.5 * (neg_hr + neg_hl)
        freq_sum = np.array(
            [math.log1p(model["uni"].get(a, 0)) + math.log1p(model["uni"].get(b, 0)) for a, b, _ in trans],
            dtype=np.float64,
        )
        return y, {
            "pmi_smoothed": pmi_sm,
            "pmi_raw": pmi_raw,
            "neg_H_right": neg_hr,
            "neg_H_left": neg_hl,
            "neg_H_avg": neg_h_avg,
            "unigram_freq_baseline": freq_sum,
        }

    y_tr, s_tr = extract_scores(train_trans)
    y_te, s_te = extract_scores(test_trans)

    # Combined standardized score fitted strictly on train stats
    def z_tr_te(name: str) -> tuple[np.ndarray, np.ndarray]:
        mu = float(s_tr[name].mean())
        sd = float(s_tr[name].std()) or 1.0
        return (s_tr[name] - mu) / sd, (s_te[name] - mu) / sd

    z_pmi_tr, z_pmi_te = z_tr_te("pmi_smoothed")
    z_hr_tr, z_hr_te = z_tr_te("neg_H_right")
    z_hl_tr, z_hl_te = z_tr_te("neg_H_left")
    s_tr["combined_pmi_harris"] = z_pmi_tr + 0.5 * z_hr_tr + 0.5 * z_hl_tr
    s_te["combined_pmi_harris"] = z_pmi_te + 0.5 * z_hr_te + 0.5 * z_hl_te

    # Shuffled-label negative control on test
    rng = np.random.default_rng(SEED)
    y_shuf = rng.permutation(y_te)

    metrics = {}
    for name in [
        "pmi_smoothed",
        "pmi_raw",
        "neg_H_right",
        "neg_H_left",
        "neg_H_avg",
        "combined_pmi_harris",
        "unigram_freq_baseline",
    ]:
        thresh, tr_f1 = best_f1_threshold(y_tr, s_tr[name])
        te_auc = roc_auc_fast(y_te, s_te[name])
        tr_auc = roc_auc_fast(y_tr, s_tr[name])
        te_ap = avg_precision(y_te, s_te[name])
        te_at_tr = eval_f1_at(y_te, s_te[name], thresh)
        _, oracle_f1 = best_f1_threshold(y_te, s_te[name])
        shuf_auc = roc_auc_fast(y_shuf, s_te[name])
        metrics[name] = {
            "train_roc_auc": round(tr_auc, 4),
            "holdout_roc_auc": round(te_auc, 4),
            "holdout_pr_auc": round(te_ap, 4),
            "holdout_f1_at_train_thresh": te_at_tr["f1"],
            "holdout_precision": te_at_tr["precision"],
            "holdout_recall": te_at_tr["recall"],
            "holdout_oracle_f1": round(oracle_f1, 4),
            "shuffled_control_auc": round(shuf_auc, 4),
        }

    return {
        "label": label,
        "n_train_trans": int(len(y_tr)),
        "train_ligature_rate": round(float(y_tr.mean()), 4),
        "n_holdout_trans": int(len(y_te)),
        "holdout_ligature_rate": round(float(y_te.mean()), 4),
        "metrics": metrics,
    }


def compute_branching_signatures(
    lines: list[list[str]], targets: list[str] | None = None, do_boot: bool = True
) -> dict[str, dict]:
    """Compute freq, H_right, H_left, asymmetry, redup_rate, line_final/initial_rate."""
    uni = Counter()
    right_d: dict[str, Counter] = defaultdict(Counter)
    left_d: dict[str, Counter] = defaultdict(Counter)
    redup = Counter()
    line_init = Counter()
    line_fin = Counter()
    total_tok = 0

    for seq in lines:
        n = len(seq)
        if n == 0:
            continue
        line_init[seq[0]] += 1
        line_fin[seq[-1]] += 1
        for i, tok in enumerate(seq):
            uni[tok] += 1
            total_tok += 1
            if i + 1 < n:
                nxt = seq[i + 1]
                right_d[tok][nxt] += 1
                left_d[nxt][tok] += 1
                if nxt == tok:
                    redup[tok] += 1

    def h_bits(cnt: Counter) -> float:
        tot = sum(cnt.values())
        if tot <= 0:
            return 0.0
        return -sum((c / tot) * math.log2(c / tot) for c in cnt.values() if c > 0)

    if targets is None:
        targets = [g for g, _ in uni.most_common(30)]

    # Optional line-level bootstrap for asymmetry 95% CI
    ci_map: dict[str, tuple[float, float, float]] = {}
    if do_boot and len(lines) >= 10:
        rng = np.random.default_rng(SEED)
        tset = set(targets)
        # Pre-extract per-line right/left transitions involving target tokens for fast bootstrap
        line_r: list[dict[str, Counter]] = []
        line_l: list[dict[str, Counter]] = []
        for seq in lines:
            rd: dict[str, Counter] = defaultdict(Counter)
            ld: dict[str, Counter] = defaultdict(Counter)
            for a, b in zip(seq, seq[1:]):
                if a in tset:
                    rd[a][b] += 1
                if b in tset:
                    ld[b][a] += 1
            line_r.append(rd)
            line_l.append(ld)

        n_lines = len(lines)
        boot_asym: dict[str, list[float]] = {t: [] for t in targets}
        for _ in range(N_BOOT):
            idxs = rng.integers(0, n_lines, size=n_lines)
            agg_r: dict[str, Counter] = defaultdict(Counter)
            agg_l: dict[str, Counter] = defaultdict(Counter)
            for idx in idxs:
                for g, c in line_r[idx].items():
                    agg_r[g].update(c)
                for g, c in line_l[idx].items():
                    agg_l[g].update(c)
            for t in targets:
                boot_asym[t].append(h_bits(agg_r[t]) - h_bits(agg_l[t]))

        for t in targets:
            arr = np.array(boot_asym[t], dtype=np.float64)
            lo, hi = np.percentile(arr, [2.5, 97.5])
            sd = float(arr.std(ddof=1))
            ci_map[t] = (float(lo), float(hi), sd)

    out = {}
    for g in targets:
        cnt = uni[g]
        hr = h_bits(right_d[g])
        hl = h_bits(left_d[g])
        asym = hr - hl
        n_nonfinal = sum(right_d[g].values())
        entry = {
            "token": g,
            "count": int(cnt),
            "freq_pct": round(100.0 * cnt / total_tok, 3) if total_tok else 0.0,
            "H_right": round(hr, 4),
            "H_left": round(hl, 4),
            "asymmetry": round(asym, 4),
            "redup_rate": round(redup[g] / n_nonfinal, 4) if n_nonfinal else 0.0,
            "line_initial_rate": round(line_init[g] / cnt, 4) if cnt else 0.0,
            "line_final_rate": round(line_fin[g] / cnt, 4) if cnt else 0.0,
        }
        if g in ci_map:
            lo, hi, sd = ci_map[g]
            entry["asym_ci95"] = [round(lo, 4), round(hi, 4)]
            entry["asym_z"] = round(asym / sd, 2) if sd > 0 else 0.0
            entry["asym_sig95"] = bool((lo > 0) or (hi < 0))
        out[g] = entry

    return out


def load_rapanui_lines() -> tuple[list[list[str]], list[list[str]]]:
    """Load Rapa Nui word-tokenized and CV-syllable-tokenized lines from Kieviet + chants."""
    lex = json.loads((RAPANUI_LOCAL / "rapanui_lexicon.json").read_text(encoding="utf-8"))
    raw_lines: list[str] = []

    # 1. Kieviet 1,889 grammar examples
    for ex in lex["kieviet_examples"]:
        v = ex.get("vernacular", "")
        if v:
            # Replace Kieviet saltillo U+A78C before normalization
            raw_lines.append(v.replace("\ua78c", "ʔ"))

    # 2. Rapa Nui chants
    chants_path = RAPANUI_LOCAL / "rapanui_chants.txt"
    if chants_path.exists():
        for line in chants_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                raw_lines.append(line)

    word_lines: list[list[str]] = []
    syll_lines: list[list[str]] = []

    for line in raw_lines:
        words = []
        sylls = []
        for raw_w in re.split(r"\s+", line):
            # Collapse glottal stop for cross-corpus consistency (chants lack glottals)
            nw = normalize_rapanui_word(raw_w).replace("ʔ", "")
            if not nw:
                continue
            words.append(nw)
            sylls.extend(syllabify_rapanui_word(nw))
        if words:
            word_lines.append(words)
        if sylls:
            syll_lines.append(sylls)

    return word_lines, syll_lines


def run() -> dict:
    cluster01, isolated = load_parallel_splits()
    rules = load_tier1_rules()
    ceipp_lines = load_ceipp_lines_with_boundaries(rules)

    train_lines = [l for l in ceipp_lines if l["item"] in cluster01]
    holdout_lines = [l for l in ceipp_lines if l["item"] in isolated]
    holdout_no_i = [l for l in holdout_lines if l["item"] != "I"]

    # Part A: Blind segmentation vs. physical ligatures
    seg_t1_inter = evaluate_segmentation(
        [l["t1_seq"] for l in train_lines],
        [t for l in train_lines for t in l["t1_inter_trans"]],
        [t for l in holdout_lines for t in l["t1_inter_trans"]],
        "tier1_inter_mark_all_isolated",
    )
    seg_t1_inter_no_i = evaluate_segmentation(
        [l["t1_seq"] for l in train_lines],
        [t for l in train_lines for t in l["t1_inter_trans"]],
        [t for l in holdout_no_i for t in l["t1_inter_trans"]],
        "tier1_inter_mark_isolated_excl_I",
    )
    seg_t1_all = evaluate_segmentation(
        [l["t1_seq"] for l in train_lines],
        [(a, b, y) for l in train_lines for a, b, y, _ in l["t1_all_trans"]],
        [(a, b, y) for l in holdout_lines for a, b, y, _ in l["t1_all_trans"]],
        "tier1_all_transitions_incl_splits",
    )
    seg_raw = evaluate_segmentation(
        [l["raw_seq"] for l in train_lines],
        [t for l in train_lines for t in l["raw_trans"]],
        [t for l in holdout_lines for t in l["raw_trans"]],
        "raw_barthel_inter_mark_all_isolated",
    )

    # Part B: Rapa Nui proclitic/enclitic signatures
    rn_word_lines, rn_syll_lines = load_rapanui_lines()
    rn_word_sigs = compute_branching_signatures(rn_word_lines, TARGET_PARTICLES, do_boot=True)
    rn_syll_sigs = compute_branching_signatures(rn_syll_lines, TARGET_PARTICLES, do_boot=True)

    # Rongorongo Tier-1 signatures (top 30 + highlighted markers)
    all_t1_seqs = [l["t1_seq"] for l in ceipp_lines]
    t1_counts = Counter(g for s in all_t1_seqs for g in s)
    top30 = [g for g, _ in t1_counts.most_common(30)]
    rr_targets = list(top30)
    for h in HIGHLIGHT_RR:
        if h not in rr_targets:
            rr_targets.append(h)

    rr_all_sigs = compute_branching_signatures(all_t1_seqs, rr_targets, do_boot=True)
    rr_c01_sigs = compute_branching_signatures([l["t1_seq"] for l in train_lines], rr_targets, do_boot=False)
    rr_iso_sigs = compute_branching_signatures([l["t1_seq"] for l in holdout_lines], rr_targets, do_boot=False)
    rr_iso_no_i_sigs = compute_branching_signatures([l["t1_seq"] for l in holdout_no_i], rr_targets, do_boot=False)

    # Cross-split replication of asymmetry across top 30 (requiring >= 10 tokens in both splits)
    rep_pairs = [
        (g, rr_c01_sigs[g]["asymmetry"], rr_iso_sigs[g]["asymmetry"])
        for g in top30
        if rr_c01_sigs[g]["count"] >= 10 and rr_iso_sigs[g]["count"] >= 10
    ]
    c_vals = np.array([p[1] for p in rep_pairs])
    i_vals = np.array([p[2] for p in rep_pairs])
    pear_r, pear_p = stats.pearsonr(c_vals, i_vals)
    spear_r, spear_p = stats.spearmanr(c_vals, i_vals)
    sign_agree = int(np.sum(np.sign(c_vals) == np.sign(i_vals)))

    rep_pairs_no_i = [
        (g, rr_c01_sigs[g]["asymmetry"], rr_iso_no_i_sigs[g]["asymmetry"])
        for g in top30
        if rr_c01_sigs[g]["count"] >= 10 and rr_iso_no_i_sigs[g]["count"] >= 10
    ]
    c_ni = np.array([p[1] for p in rep_pairs_no_i])
    i_ni = np.array([p[2] for p in rep_pairs_no_i])
    pear_ni_r, pear_ni_p = stats.pearsonr(c_ni, i_ni)
    spear_ni_r, spear_ni_p = stats.spearmanr(c_ni, i_ni)

    # Combine split asymmetries into rr_table for easy inspection
    rr_table = []
    for g in rr_targets:
        row = dict(rr_all_sigs[g])
        row["in_top30"] = g in top30
        row["highlighted"] = g in HIGHLIGHT_RR
        row["c01_count"] = rr_c01_sigs[g]["count"]
        row["c01_asym"] = rr_c01_sigs[g]["asymmetry"]
        row["iso_count"] = rr_iso_sigs[g]["count"]
        row["iso_asym"] = rr_iso_sigs[g]["asymmetry"]
        row["iso_noI_asym"] = rr_iso_no_i_sigs[g]["asymmetry"]
        rr_table.append(row)

    return {
        "part_a_segmentation": {
            "tier1_inter_mark": seg_t1_inter,
            "tier1_inter_mark_excl_I": seg_t1_inter_no_i,
            "tier1_all_incl_splits": seg_t1_all,
            "raw_barthel_inter_mark": seg_raw,
        },
        "part_b_particles": {
            "rapanui_corpus": {
                "n_lines": len(rn_word_lines),
                "n_word_tokens": sum(len(s) for s in rn_word_lines),
                "n_syll_tokens": sum(len(s) for s in rn_syll_lines),
            },
            "rapanui_word_space": [rn_word_sigs[p] for p in TARGET_PARTICLES],
            "rapanui_cv_space": [rn_syll_sigs[p] for p in TARGET_PARTICLES],
            "rongorongo_top30_and_highlights": rr_table,
            "replication_cluster01_vs_isolated": {
                "n_graphemes_ge10_both": len(rep_pairs),
                "pearson_r": round(float(pear_r), 4),
                "pearson_p": float(f"{pear_p:.3e}"),
                "spearman_rho": round(float(spear_r), 4),
                "spearman_p": float(f"{spear_p:.3e}"),
                "sign_agreement": f"{sign_agree}/{len(rep_pairs)}",
                "excl_staff_I": {
                    "n_graphemes_ge10_both": len(rep_pairs_no_i),
                    "pearson_r": round(float(pear_ni_r), 4),
                    "pearson_p": float(f"{pear_ni_p:.3e}"),
                    "spearman_rho": round(float(spear_ni_r), 4),
                    "spearman_p": float(f"{spear_ni_p:.3e}"),
                },
            },
        },
    }


def main() -> None:
    res = run()
    out_dir = DISCOVERY_DIR / "local"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "exp2_segmentation_particles.json").write_text(
        json.dumps(res, indent=2), encoding="utf-8"
    )
    print("=== PART A: SEGMENTATION ===")
    for k, v in res["part_a_segmentation"].items():
        print(f"\n[{k}] train={v['n_train_trans']} (lig={v['train_ligature_rate']}), holdout={v['n_holdout_trans']} (lig={v['holdout_ligature_rate']})")
        for mname, m in v["metrics"].items():
            print(f"  {mname:22s}: holdout_AUC={m['holdout_roc_auc']:.4f}  PR_AUC={m['holdout_pr_auc']:.4f}  F1@tr={m['holdout_f1_at_train_thresh']:.4f}  (shuf={m['shuffled_control_auc']:.4f})")

    print("\n=== PART B: RAPA NUI PARTICLES (WORD SPACE) ===")
    for r in res["part_b_particles"]["rapanui_word_space"]:
        print(f"  {r['token']:4s} n={r['count']:4d} ({r['freq_pct']:4.2f}%)  Hr={r['H_right']:.3f}  Hl={r['H_left']:.3f}  asym={r['asymmetry']:+.3f} {r['asym_ci95']}  redup={r['redup_rate']:.3f}  fin={r['line_final_rate']:.3f}")

    print("\n=== PART B: RAPA NUI PARTICLES (CV SPACE) ===")
    for r in res["part_b_particles"]["rapanui_cv_space"]:
        print(f"  {r['token']:4s} n={r['count']:4d} ({r['freq_pct']:4.2f}%)  Hr={r['H_right']:.3f}  Hl={r['H_left']:.3f}  asym={r['asymmetry']:+.3f} {r['asym_ci95']}  redup={r['redup_rate']:.3f}  fin={r['line_final_rate']:.3f}")

    print("\n=== PART B: RONGORONGO STRONGEST ASYMMETRIES & HIGHLIGHTS ===")
    print("Replication:", res["part_b_particles"]["replication_cluster01_vs_isolated"])
    rows = sorted(res["part_b_particles"]["rongorongo_top30_and_highlights"], key=lambda r: -r["asymmetry"])
    for r in rows:
        tag = "*" if r["highlighted"] else " "
        sig = "SIG" if r.get("asym_sig95") else "   "
        print(f" {tag}{r['token']:5s} n={r['count']:4d} ({r['freq_pct']:4.2f}%)  Hr={r['H_right']:.3f}  Hl={r['H_left']:.3f}  asym={r['asymmetry']:+.3f} ({sig})  c01={r['c01_asym']:+.3f}  iso={r['iso_asym']:+.3f}  redup={r['redup_rate']:.3f}  fin={r['line_final_rate']:.3f}")


if __name__ == "__main__":
    main()
