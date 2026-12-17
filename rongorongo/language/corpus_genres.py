#!/usr/bin/env python3
"""Experiment 1: Whole-Corpus Genre & Compendium Map (Tablets A-Z).

Computes per-line and per-tablet structural profiles across all tablets with >= 3 lines
(20 tablets: A,B,C,D,E,F,G,H,I,K,M,N,O,P,Q,R,S,T,U,X), using 8 structural features:
  1. h76_rate       : Tier-1 h76 frequency per token
  2. c040_rate      : CEIPP raw code 040 (crescent) frequency per CEIPP sign
  3. h200_h600_rate : combined Tier-1 (h200 + h600) frequency per token
  4. abab_rate      : ABAB rhythmic alternation rate per (n - 3) windows
  5. redup_rate     : adjacent reduplication rate per (n - 1) transitions
  6. tail_rate      : non-Core-52 Tail-sign share
  7. ttr            : Tier-1 type-token ratio
  8. motif_rate     : fraction of Tier-1 positions covered by a repeating within-tablet 3-gram

Performs:
  - Standardized PCA + k-means (k=2..7, 50 restarts) and Ward hierarchical clustering
    at both tablet level (N=20) and line level (lines with >= 15 Tier-1 tokens).
  - Silhouette scores and bootstrap cluster stability (mean pairwise ARI across 100
    bootstrap resamples + k-means vs. Ward ARI).
  - Compendium vs. single-genre classification per tablet (line-cluster entropy,
    dominant cluster share, and contiguous-block coherence test vs. line-order shuffles).
  - Systematic Recto vs. Verso comparison across all 14 two-sided tablets (>= 3 lines),
    with per-tablet exact/Mann-Whitney tests (BH-FDR) and corpus-wide Wilcoxon signed-rank.

Outputs:
  - rongorongo/language/local/corpus_genres.json
"""
from __future__ import annotations

import collections
import json
import math
import sqlite3
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import pdist, squareform

LANG_DIR = Path(__file__).resolve().parent
RR_DIR = LANG_DIR.parent
ATLAS_DB = RR_DIR / "atlas" / "local" / "atlas.sqlite"
GRAPHEME_MAP = RR_DIR / "taxonomy" / "grapheme_map.json"
LOCAL_DIR = LANG_DIR / "local"

SEED = 42
MIN_TABLET_LINES = 3
MIN_LINE_TOKENS = 15

FEATURE_NAMES = [
    "h76_rate",
    "c040_rate",
    "h200_h600_rate",
    "abab_rate",
    "redup_rate",
    "tail_rate",
    "ttr",
    "motif_rate",
]


def bh_fdr(pvals: list[float]) -> list[float]:
    """Benjamini-Hochberg FDR-adjusted q-values."""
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


def load_corpus():
    gmap_doc = json.loads(GRAPHEME_MAP.read_text(encoding="utf-8"))
    code_to_t1: dict[int, list[str]] = {
        int(e["code"]): list(e["graphemes"]) for e in gmap_doc["tier1"]
    }

    con = sqlite3.connect(f"file:{ATLAS_DB.as_posix()}?mode=ro", uri=True)
    try:
        rows = con.execute(
            """
            SELECT l.item, l.label, m.seq, m.code, m.status
            FROM marks m JOIN lines l ON m.line = l.id
            WHERE l.edition = 'ceipp'
            ORDER BY l.item, l.label, m.seq
            """
        ).fetchall()
        pf_rows = con.execute(
            "SELECT item, split_role FROM parallel_families"
        ).fetchall()
    finally:
        con.close()

    cluster01 = {it for it, role in pf_rows if role == "shared_parallel_cluster"}

    by_line_codes: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
    by_line_t1: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    t1_counts: collections.Counter[str] = collections.Counter()

    runs = collections.defaultdict(dict)
    run = 0
    for item, label, seq, code, status in rows:
        if status == "numbered" and code not in (None, 0, 999):
            c = int(code)
            t1s = code_to_t1.get(c, [f"b{c}"])
            by_line_codes[(item, label)].append(c)
            by_line_t1[(item, label)].extend(t1s)
            t1_counts.update(t1s)
            runs[item, label].setdefault(run, []).extend(t1s)
        else:
            run += 1

    core52 = {g for g, _ in t1_counts.most_common(52)}

    by_tablet: dict[str, list[dict]] = collections.defaultdict(list)
    for (item, label) in sorted(by_line_t1.keys()):
        side_char = label[1] if len(label) >= 2 else "a"
        side = "recto" if side_char in ("a", "r") else ("verso" if side_char in ("b", "v") else side_char)
        by_tablet[item].append(
            {
                "item": item,
                "label": label,
                "side": side,
                "codes": by_line_codes[(item, label)],
                "runs": list(runs[item, label].values()),
                "t1": by_line_t1[(item, label)],
            }
        )
    return by_tablet, core52, cluster01


def repeating_3gram_coverage(seqs: list[list[str]]) -> list[float]:
    """Fraction of positions in each sequence covered by a 3-gram occurring >=2 times across seqs."""
    ng3 = collections.Counter()
    for s in seqs:
        for i in range(len(s) - 2):
            ng3[(s[i], s[i + 1], s[i + 2])] += 1
    rep = {k for k, v in ng3.items() if v >= 2}
    rates = []
    for s in seqs:
        n = len(s)
        if n == 0:
            rates.append(0.0)
            continue
        covered = [False] * n
        for i in range(n - 2):
            if (s[i], s[i + 1], s[i + 2]) in rep:
                covered[i] = covered[i + 1] = covered[i + 2] = True
        rates.append(sum(covered) / n)
    return rates


def mattr(seq: list[str], window: int = 20) -> float:
    n = len(seq)
    if n == 0:
        return 0.0
    if n <= window:
        return len(set(seq)) / n
    vals = [len(set(seq[i : i + window])) / window for i in range(n - window + 1)]
    return float(np.mean(vals))


def compute_line_profile(line: dict, motif_rate: float, core52: set[str]) -> dict:
    codes = line["codes"]
    t1 = line["t1"]
    nc = len(codes)
    nt = len(t1)
    c76 = sum(1 for g in t1 if g == "h76")
    c040 = sum(1 for c in codes if c == 40)
    c200 = sum(1 for g in t1 if g == "h200")
    c600 = sum(1 for g in t1 if g == "h600")
    runs = line["runs"]
    abab = sum(a == c and b == d and a != b for r in runs
               for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))
    redup = sum(a == b for r in runs for a,b in zip(r,r[1:]))
    opp3 = sum(max(0,len(r)-3) for r in runs)
    opp1 = sum(len(r)-1 for r in runs)
    tail = sum(1 for g in t1 if g not in core52)
    ttr = len(set(t1)) / max(1, nt)

    return {
        "item": line["item"],
        "label": line["label"],
        "side": line["side"],
        "n_codes": nc,
        "n_t1": nt,
        "c_h76": c76,
        "c_040": c040,
        "c_h200": c200,
        "c_h600": c600,
        "c_abab": abab, "opp3": opp3, "opp1": opp1,
        "c_redup": redup,
        "c_tail": tail,
        "h76_rate": c76 / max(1, nt),
        "c040_rate": c040 / max(1, nc),
        "h200_h600_rate": (c200 + c600) / max(1, nt),
        "h200_rate": c200 / max(1, nt),
        "h600_rate": c600 / max(1, nt),
        "abab_rate": abab / max(1, opp3) if nt >= 4 else 0.0,
        "redup_rate": redup / max(1, opp1) if nt >= 2 else 0.0,
        "tail_rate": tail / max(1, nt),
        "ttr": ttr,
        "mattr20": sum(len(r)*mattr(r) for r in runs)/nt,
        "motif_rate": motif_rate,
    }


def compute_tablet_profile(item: str, lines: list[dict], line_profs: list[dict], core52: set[str]) -> dict:
    all_codes = [c for ln in lines for c in ln["codes"]]
    all_t1 = [g for ln in lines for g in ln["t1"]]
    nc = len(all_codes)
    nt = len(all_t1)
    c76 = sum(p["c_h76"] for p in line_profs)
    c040 = sum(p["c_040"] for p in line_profs)
    c200 = sum(p["c_h200"] for p in line_profs)
    c600 = sum(p["c_h600"] for p in line_profs)
    abab = sum(p["c_abab"] for p in line_profs)
    abab_opp = sum(p["opp3"] for p in line_profs)
    redup = sum(p["c_redup"] for p in line_profs)
    redup_opp = sum(p["opp1"] for p in line_profs)
    tail = sum(p["c_tail"] for p in line_profs)
    motif_cov = sum(p["motif_rate"] * p["n_t1"] for p in line_profs) / max(1, nt)
    mean_line_ttr = float(np.mean([p["ttr"] for p in line_profs]))
    sides = sorted({p["side"] for p in line_profs})

    return {
        "item": item,
        "n_lines": len(lines),
        "sides": sides,
        "n_codes": nc,
        "n_t1": nt,
        "n_types": len(set(all_t1)),
        "h76_rate": c76 / max(1, nt),
        "c040_rate": c040 / max(1, nc),
        "h200_h600_rate": (c200 + c600) / max(1, nt),
        "h200_rate": c200 / max(1, nt),
        "h600_rate": c600 / max(1, nt),
        "abab_rate": abab / max(1, abab_opp),
        "redup_rate": redup / max(1, redup_opp),
        "tail_rate": tail / max(1, nt),
        "ttr": len(set(all_t1)) / max(1, nt),
        "mean_line_ttr": mean_line_ttr,
        "mattr20": sum(p["mattr20"]*p["n_t1"] for p in line_profs)/nt,
        "motif_rate": motif_cov,
    }


def standardize(X: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    return (X - mu) / sd, mu, sd


def pca_svd(Z: np.ndarray) -> dict:
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    var = (S**2) / max(1, Z.shape[0] - 1)
    evr = var / var.sum()
    scores = U * S
    return {
        "explained_variance_ratio": [round(float(x), 4) for x in evr],
        "cumulative_variance_ratio": [round(float(x), 4) for x in np.cumsum(evr)],
        "loadings_pc1_pc3": [
            {FEATURE_NAMES[j]: round(float(Vt[pc, j]), 4) for j in range(len(FEATURE_NAMES))}
            for pc in range(min(3, Vt.shape[0]))
        ],
        "scores": scores,
    }


def kmeans_numpy(Z: np.ndarray, k: int, n_init: int = 50, max_iter: int = 100, seed: int = 42) -> tuple[np.ndarray, float]:
    rng = np.random.default_rng(seed)
    n = Z.shape[0]
    best_labels = None
    best_inertia = float("inf")

    for _ in range(n_init):
        # k-means++ initialization
        centers = np.empty((k, Z.shape[1]), dtype=np.float64)
        idx0 = int(rng.integers(0, n))
        centers[0] = Z[idx0]
        d2 = np.sum((Z - centers[0]) ** 2, axis=1)
        for c in range(1, k):
            s = d2.sum()
            if s <= 1e-12:
                idx = int(rng.integers(0, n))
            else:
                probs = d2 / s
                idx = int(rng.choice(n, p=probs))
            centers[c] = Z[idx]
            d2 = np.minimum(d2, np.sum((Z - centers[c]) ** 2, axis=1))

        labels = np.zeros(n, dtype=np.int64)
        for _it in range(max_iter):
            dists = np.sum((Z[:, None, :] - centers[None, :, :]) ** 2, axis=2)
            new_labels = np.argmin(dists, axis=1)
            if np.array_equal(new_labels, labels) and _it > 0:
                break
            labels = new_labels
            for c in range(k):
                mask = labels == c
                if np.any(mask):
                    centers[c] = Z[mask].mean(axis=0)
                else:
                    centers[c] = Z[int(rng.integers(0, n))]

        inertia = float(np.sum((Z - centers[labels]) ** 2))
        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels.copy()

    return best_labels, best_inertia


def silhouette_score_numpy(Z: np.ndarray, labels: np.ndarray) -> float:
    uniq = np.unique(labels)
    if len(uniq) < 2 or len(uniq) >= len(labels):
        return 0.0
    D = squareform(pdist(Z, metric="euclidean"))
    n = len(labels)
    s_vals = np.zeros(n, dtype=np.float64)
    for i in range(n):
        ci = labels[i]
        same = (labels == ci)
        same[i] = False
        if not np.any(same):
            s_vals[i] = 0.0
            continue
        a_i = float(D[i, same].mean())
        b_i = min(float(D[i, labels == cj].mean()) for cj in uniq if cj != ci)
        denom = max(a_i, b_i)
        s_vals[i] = (b_i - a_i) / denom if denom > 1e-12 else 0.0
    return float(s_vals.mean())


def adjusted_rand_index(labels_a: np.ndarray, labels_b: np.ndarray) -> float:
    n = len(labels_a)
    if n < 2:
        return 1.0
    _, ia = np.unique(labels_a, return_inverse=True)
    _, ib = np.unique(labels_b, return_inverse=True)
    ka, kb = ia.max() + 1, ib.max() + 1
    cont = np.zeros((ka, kb), dtype=np.int64)
    for a, b in zip(ia, ib):
        cont[a, b] += 1

    def comb2(x):
        return x * (x - 1) / 2.0

    sum_comb = float(np.sum(comb2(cont)))
    sum_a = float(np.sum(comb2(cont.sum(axis=1))))
    sum_b = float(np.sum(comb2(cont.sum(axis=0))))
    total = comb2(n)
    expected = (sum_a * sum_b) / total if total > 0 else 0.0
    max_idx = 0.5 * (sum_a + sum_b)
    denom = max_idx - expected
    if abs(denom) < 1e-12:
        return 1.0 if abs(sum_comb - expected) < 1e-12 else 0.0
    return float((sum_comb - expected) / denom)


def cluster_suite(Z: np.ndarray, ks: list[int], n_boot: int = 100, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    link_ward = linkage(Z, method="ward")
    results_by_k = {}

    for k in ks:
        if k >= Z.shape[0]:
            continue
        km_labels, inertia = kmeans_numpy(Z, k, n_init=50, seed=seed + k)
        ward_labels = fcluster(link_ward, t=k, criterion="maxclust") - 1
        sil_km = silhouette_score_numpy(Z, km_labels)
        sil_ward = silhouette_score_numpy(Z, ward_labels)
        ari_km_ward = adjusted_rand_index(km_labels, ward_labels)

        # Bootstrap stability: resample 80% without replacement, re-cluster, compute ARI on overlap
        n = Z.shape[0]
        sub_n = max(k + 2, int(round(0.8 * n)))
        boot_aris = []
        for b in range(n_boot):
            idx = np.sort(rng.choice(n, size=sub_n, replace=False))
            b_lab, _ = kmeans_numpy(Z[idx], k, n_init=10, seed=seed + 1000 * k + b)
            boot_aris.append(adjusted_rand_index(km_labels[idx], b_lab))

        results_by_k[str(k)] = {
            "k": k,
            "kmeans_silhouette": round(sil_km, 4),
            "ward_silhouette": round(sil_ward, 4),
            "kmeans_ward_ari": round(ari_km_ward, 4),
            "bootstrap_ari_mean": round(float(np.mean(boot_aris)), 4),
            "bootstrap_ari_sd": round(float(np.std(boot_aris)), 4),
            "kmeans_sizes": [int(x) for x in np.bincount(km_labels, minlength=k)],
            "ward_sizes": [int(x) for x in np.bincount(ward_labels, minlength=k)],
            "kmeans_labels": [int(x) for x in km_labels],
            "ward_labels": [int(x) for x in ward_labels],
        }
    return results_by_k


def describe_clusters(profs: list[dict], labels: list[int], k: int) -> list[dict]:
    # Compute global mean/sd for z-score characterization
    X = np.array([[p[f] for f in FEATURE_NAMES] for p in profs], dtype=np.float64)
    mu = X.mean(axis=0)
    sd = np.where(X.std(axis=0) > 1e-12, X.std(axis=0), 1.0)
    out = []
    for c in range(k):
        idx = [i for i, lab in enumerate(labels) if lab == c]
        if not idx:
            continue
        sub = X[idx]
        means = sub.mean(axis=0)
        zs = (means - mu) / sd
        # Top distinguishing features (|z| >= 0.4)
        sigs = sorted(
            [(FEATURE_NAMES[j], round(float(zs[j]), 2), round(float(means[j]), 4)) for j in range(len(FEATURE_NAMES))],
            key=lambda x: abs(x[1]),
            reverse=True,
        )
        items = collections.Counter(profs[i]["item"] for i in idx)
        out.append(
            {
                "cluster": c,
                "n": len(idx),
                "feature_means": {FEATURE_NAMES[j]: round(float(means[j]), 4) for j in range(len(FEATURE_NAMES))},
                "feature_z": {FEATURE_NAMES[j]: round(float(zs[j]), 2) for j in range(len(FEATURE_NAMES))},
                "top_signatures": [{"feature": f, "z": z, "mean": m} for f, z, m in sigs[:4]],
                "top_tablets": items.most_common(6),
            }
        )
    return out


def analyze_recto_verso(tablet_line_profs: dict[str, list[dict]]) -> dict:
    """Compare Recto (a/r) vs Verso (b/v) across all two-sided tablets with >= 3 lines."""
    two_sided_items = sorted(
        it
        for it, ps in tablet_line_profs.items()
        if len(ps) >= MIN_TABLET_LINES and {"recto", "verso"}.issubset({p["side"] for p in ps})
    )

    test_feats = [
        ("h200_rate", "c_h200", "n_t1"),
        ("h600_rate", "c_h600", "n_t1"),
        ("h76_rate", "c_h76", "n_t1"),
        ("c040_rate", "c_040", "n_codes"),
        ("abab_rate", "c_abab", "abab_opp"),
        ("redup_rate", "c_redup", "redup_opp"),
        ("tail_rate", "c_tail", "n_t1"),
    ]

    per_tablet = []
    diffs_by_feat: dict[str, list[float]] = {f[0]: [] for f in test_feats}
    diffs_by_feat["motif_rate"] = []
    diffs_by_feat["ttr"] = []
    diffs_by_feat["mattr20"] = []
    diffs_by_feat["n_t1"] = []

    all_pvals = []
    pval_refs = []

    for it in two_sided_items:
        r_ps = [p for p in tablet_line_profs[it] if p["side"] == "recto"]
        v_ps = [p for p in tablet_line_profs[it] if p["side"] == "verso"]
        entry = {
            "item": it,
            "n_recto_lines": len(r_ps),
            "n_verso_lines": len(v_ps),
            "n_recto_t1": sum(p["n_t1"] for p in r_ps),
            "n_verso_t1": sum(p["n_t1"] for p in v_ps),
            "shifts": {},
        }

        for fname, ckey, dkey in test_feats:
            def denom(ps):
                if dkey == "abab_opp":
                    return sum(p["opp3"] for p in ps)
                if dkey == "redup_opp":
                    return sum(p["opp1"] for p in ps)
                return sum(p[dkey] for p in ps)

            rc = sum(p[ckey] for p in r_ps)
            rd = max(1, denom(r_ps))
            vc = sum(p[ckey] for p in v_ps)
            vd = max(1, denom(v_ps))
            rr = rc / rd
            vr = vc / vd
            _, pval = stats.fisher_exact([[rc, max(0, rd - rc)], [vc, max(0, vd - vc)]])
            entry["shifts"][fname] = {
                "recto_count": rc,
                "verso_count": vc,
                "recto_rate": round(rr, 4),
                "verso_rate": round(vr, 4),
                "diff_v_minus_r": round(vr - rr, 4),
                "fisher_p": round(float(pval), 6),
            }
            diffs_by_feat[fname].append(vr - rr)
            all_pvals.append(float(pval))
            pval_refs.append((entry["shifts"][fname], it, fname))

        for fname in ("motif_rate", "ttr", "mattr20", "n_t1"):
            r_vals = [p[fname] for p in r_ps]
            v_vals = [p[fname] for p in v_ps]
            rr = float(np.mean(r_vals))
            vr = float(np.mean(v_vals))
            _, pval = stats.mannwhitneyu(r_vals, v_vals, alternative="two-sided")
            entry["shifts"][fname] = {
                "recto_mean": round(rr, 4),
                "verso_mean": round(vr, 4),
                "diff_v_minus_r": round(vr - rr, 4),
                "mw_p": round(float(pval), 6),
            }
            diffs_by_feat[fname].append(vr - rr)
            all_pvals.append(float(pval))
            pval_refs.append((entry["shifts"][fname], it, fname))

        per_tablet.append(entry)

    qvals = bh_fdr(all_pvals)
    sig_shifts = []
    for (ref, it, fname), q in zip(pval_refs, qvals):
        ref["bh_q"] = round(q, 6)
        if q < 0.05:
            sig_shifts.append(
                {
                    "item": it,
                    "feature": fname,
                    "diff_v_minus_r": ref["diff_v_minus_r"],
                    "p": ref.get("fisher_p", ref.get("mw_p")),
                    "bh_q": round(q, 6),
                    "recto": ref.get("recto_count", ref.get("recto_mean")),
                    "verso": ref.get("verso_count", ref.get("verso_mean")),
                }
            )
    sig_shifts.sort(key=lambda x: x["bh_q"])

    # Corpus-wide directional test (Wilcoxon signed-rank across the 14 tablets)
    corpus_wide = {}
    for fname, diffs in diffs_by_feat.items():
        arr = np.array(diffs, dtype=np.float64)
        nz = arr[np.abs(arr) > 1e-12]
        if len(nz) >= 5:
            stat, pval = stats.wilcoxon(nz)
        else:
            stat, pval = 0.0, 1.0
        corpus_wide[fname] = {
            "n_tablets": len(diffs),
            "n_verso_higher": int(np.sum(arr > 1e-12)),
            "n_recto_higher": int(np.sum(arr < -1e-12)),
            "mean_diff_v_minus_r": round(float(arr.mean()), 5),
            "median_diff_v_minus_r": round(float(np.median(arr)), 5),
            "wilcoxon_p": round(float(pval), 5),
        }

    return {
        "n_two_sided_tablets": len(two_sided_items),
        "tablets": two_sided_items,
        "corpus_wide_directional": corpus_wide,
        "significant_tablet_shifts_fdr05": sig_shifts,
        "per_tablet": per_tablet,
    }


def main() -> None:
    by_tablet, core52, cluster01 = load_corpus()

    eligible_items = sorted(it for it, lns in by_tablet.items() if len(lns) >= MIN_TABLET_LINES)
    excluded_items = sorted(it for it, lns in by_tablet.items() if len(lns) < MIN_TABLET_LINES)

    tablet_line_profs: dict[str, list[dict]] = {}
    tablet_profs: list[dict] = []
    all_line_profs: list[dict] = []

    for it in eligible_items:
        lns = by_tablet[it]
        rates = iter(repeating_3gram_coverage([r for ln in lns for r in ln["runs"]]))
        m_rates = [sum(len(r)*next(rates) for r in ln["runs"])/len(ln["t1"]) for ln in lns]
        lprofs = [compute_line_profile(ln, mr, core52) for ln, mr in zip(lns, m_rates)]
        tablet_line_profs[it] = lprofs
        all_line_profs.extend(lprofs)
        tablet_profs.append(compute_tablet_profile(it, lns, lprofs, core52))

    # 1. Tablet-level PCA & clustering (N=20)
    X_tab = np.array([[p[f] for f in FEATURE_NAMES] for p in tablet_profs], dtype=np.float64)
    Z_tab, _, _ = standardize(X_tab)
    pca_tab = pca_svd(Z_tab)
    clust_tab = cluster_suite(Z_tab, ks=[2, 3, 4, 5, 6], n_boot=100, seed=SEED)

    # Pick best k by silhouette for tablet-level summary
    best_k_tab = max(clust_tab.keys(), key=lambda k: clust_tab[k]["kmeans_silhouette"])
    tab_k_int = int(best_k_tab)
    tab_labels = clust_tab[best_k_tab]["kmeans_labels"]
    tab_cluster_desc = describe_clusters(tablet_profs, tab_labels, tab_k_int)

    # Also check k=3 (often exact km=ward) and k=4 tablet clusters for finer genre resolution
    tab_k3_desc = describe_clusters(tablet_profs, clust_tab["3"]["kmeans_labels"], 3)
    tab_k4_desc = describe_clusters(tablet_profs, clust_tab["4"]["kmeans_labels"], 4)

    # 2. Line-level PCA & clustering (lines with >= MIN_LINE_TOKENS)
    valid_lines = [p for p in all_line_profs if p["n_t1"] >= MIN_LINE_TOKENS]
    X_line = np.array([[p[f] for f in FEATURE_NAMES] for p in valid_lines], dtype=np.float64)
    Z_line, _, _ = standardize(X_line)
    pca_line = pca_svd(Z_line)
    clust_line = cluster_suite(Z_line, ks=[2, 3, 4, 5, 6, 7], n_boot=100, seed=SEED + 100)

    # Choose best k (and also report k=4 and k=5 if distinct)
    best_k_line = max(clust_line.keys(), key=lambda k: clust_line[k]["kmeans_silhouette"])
    # For compendium analysis, use k=4 (or best_k if >=3; if best_k=2, report both best_k and k=4)
    comp_k = 4 if int(best_k_line) < 3 else int(best_k_line)
    line_labels_best = clust_line[best_k_line]["kmeans_labels"]
    line_labels_comp = clust_line[str(comp_k)]["kmeans_labels"]

    line_desc_best = describe_clusters(valid_lines, line_labels_best, int(best_k_line))
    line_desc_comp = describe_clusters(valid_lines, line_labels_comp, comp_k)

    # 3. Single-genre vs. Multi-section compendium map per tablet (using comp_k line clusters)
    rng = np.random.default_rng(SEED)
    by_it_seq: dict[str, list[tuple[str, int]]] = collections.defaultdict(list)
    for prof, lab in zip(valid_lines, line_labels_comp):
        by_it_seq[prof["item"]].append((prof["label"], int(lab)))

    compendium_table = []
    for it in eligible_items:
        seq_pairs = by_it_seq.get(it, [])
        labs = [lab for _, lab in seq_pairs]
        n = len(labs)
        if n == 0:
            continue
        cnt = collections.Counter(labs)
        probs = [v / n for v in cnt.values()]
        h_raw = -sum(p * math.log2(p) for p in probs if p > 0)
        h_norm = h_raw / math.log2(comp_k) if comp_k > 1 else 0.0
        dom_c, dom_n = cnt.most_common(1)[0]
        dom_share = dom_n / n

        # Contiguous-block coherence: fraction of adjacent lines sharing the same cluster
        if n >= 2 and len(cnt) >= 2:
            same_adj = sum(1 for a, b in zip(labs, labs[1:]) if a == b) / (n - 1)
            null_same = []
            arr = np.array(labs)
            for _ in range(500):
                sh = rng.permutation(arr)
                null_same.append(float(np.mean(sh[:-1] == sh[1:])))
            null_mean = float(np.mean(null_same))
            p_contig = float(np.mean([x >= same_adj - 1e-12 for x in null_same]))
        else:
            same_adj = 1.0
            null_mean = 1.0
            p_contig = 1.0

        # Classification rule:
        #   single_genre : dom_share >= 0.75
        #   multi_section_compendium : dom_share < 0.75 and (p_contig < 0.10 or h_norm >= 0.55)
        #   mixed_heterogeneous : otherwise
        if dom_share >= 0.75:
            status = "single_genre"
        elif p_contig < 0.10:
            status = "multi_section_compendium"
        else:
            status = "mixed_heterogeneous"

        compendium_table.append(
            {
                "item": it,
                "in_cluster01": it in cluster01,
                "n_valid_lines": n,
                "dominant_cluster": dom_c,
                "dominant_share": round(dom_share, 4),
                "cluster_entropy_norm": round(h_norm, 4),
                "cluster_counts": {str(c): int(cnt.get(c, 0)) for c in range(comp_k)},
                "adj_same_rate": round(same_adj, 4),
                "adj_null_mean": round(null_mean, 4),
                "contig_p": round(p_contig, 4),
                "classification": status,
                "line_sequence": [f"{lbl}:{lab}" for lbl, lab in seq_pairs],
            }
        )

    compendium_table.sort(key=lambda x: (-x["cluster_entropy_norm"], x["item"]))

    # 4. Recto vs Verso analysis
    rv = analyze_recto_verso(tablet_line_profs)

    # Compact output (strip raw label arrays from non-selected ks to keep JSON lean)
    tab_k_summary = {
        k: {key: val for key, val in v.items() if not key.endswith("_labels")}
        for k, v in clust_tab.items()
    }
    line_k_summary = {
        k: {key: val for key, val in v.items() if not key.endswith("_labels")}
        for k, v in clust_line.items()
    }

    tablet_profiles_out = []
    for i, p in enumerate(tablet_profs):
        tablet_profiles_out.append(
            {
                "item": p["item"],
                "in_cluster01": p["item"] in cluster01,
                "n_lines": p["n_lines"],
                "n_t1": p["n_t1"],
                "sides": p["sides"],
                "h76_rate": round(p["h76_rate"], 4),
                "c040_rate": round(p["c040_rate"], 4),
                "h200_h600_rate": round(p["h200_h600_rate"], 4),
                "h200_rate": round(p["h200_rate"], 4),
                "h600_rate": round(p["h600_rate"], 4),
                "abab_rate": round(p["abab_rate"], 4),
                "redup_rate": round(p["redup_rate"], 4),
                "tail_rate": round(p["tail_rate"], 4),
                "ttr": round(p["ttr"], 4),
                "mattr20": round(p["mattr20"], 4),
                "motif_rate": round(p["motif_rate"], 4),
                f"tablet_cluster_k{tab_k_int}": int(tab_labels[i]),
                "tablet_cluster_k4": int(clust_tab["4"]["kmeans_labels"][i]),
                "pc1": round(float(pca_tab["scores"][i, 0]), 3),
                "pc2": round(float(pca_tab["scores"][i, 1]), 3),
            }
        )

    out = {
        "meta": {
            "seed": SEED,
            "min_tablet_lines": MIN_TABLET_LINES,
            "min_line_tokens_for_clustering": MIN_LINE_TOKENS,
            "eligible_tablets": eligible_items,
            "n_eligible_tablets": len(eligible_items),
            "excluded_short_objects": excluded_items,
            "n_total_lines_eligible_tablets": len(all_line_profs),
            "n_valid_lines_clustered": len(valid_lines),
            "features": FEATURE_NAMES,
        },
        "tablet_level": {
            "pca": {
                "explained_variance_ratio": pca_tab["explained_variance_ratio"],
                "cumulative_variance_ratio": pca_tab["cumulative_variance_ratio"],
                "loadings_pc1_pc3": pca_tab["loadings_pc1_pc3"],
            },
            "clustering_metrics_by_k": tab_k_summary,
            "best_k_by_silhouette": tab_k_int,
            "best_k_clusters": tab_cluster_desc,
            "k3_clusters": tab_k3_desc,
            "k4_clusters": tab_k4_desc,
            "tablet_profiles": tablet_profiles_out,
        },
        "line_level": {
            "pca": {
                "explained_variance_ratio": pca_line["explained_variance_ratio"],
                "cumulative_variance_ratio": pca_line["cumulative_variance_ratio"],
                "loadings_pc1_pc3": pca_line["loadings_pc1_pc3"],
            },
            "clustering_metrics_by_k": line_k_summary,
            "best_k_by_silhouette": int(best_k_line),
            "best_k_clusters": line_desc_best,
            "compendium_k": comp_k,
            "compendium_k_clusters": line_desc_comp,
            "tablet_compendium_map": compendium_table,
        },
        "recto_vs_verso": rv,
    }

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    out_path = LOCAL_DIR / "corpus_genres.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== Experiment 1: Whole-Corpus Genre & Compendium Map ===")
    print(f"Eligible tablets (>= {MIN_TABLET_LINES} lines): {len(eligible_items)} | Valid lines (>= {MIN_LINE_TOKENS} T1): {len(valid_lines)}/{len(all_line_profs)}")
    print("Tablet-level clustering:")
    for k, m in tab_k_summary.items():
        print(f"  k={k}: sil_km={m['kmeans_silhouette']:.4f} sil_ward={m['ward_silhouette']:.4f} km_ward_ARI={m['kmeans_ward_ari']:.4f} boot_ARI={m['bootstrap_ari_mean']:.4f}+/-{m['bootstrap_ari_sd']:.4f} sizes={m['kmeans_sizes']}")
    print("Line-level clustering:")
    for k, m in line_k_summary.items():
        print(f"  k={k}: sil_km={m['kmeans_silhouette']:.4f} sil_ward={m['ward_silhouette']:.4f} km_ward_ARI={m['kmeans_ward_ari']:.4f} boot_ARI={m['bootstrap_ari_mean']:.4f}+/-{m['bootstrap_ari_sd']:.4f} sizes={m['kmeans_sizes']}")
    print(f"\nCompendium map (k={comp_k}):")
    for row in compendium_table:
        print(f"  {row['item']}: {row['classification']:25s} H_norm={row['cluster_entropy_norm']:.3f} dom={row['dominant_cluster']}({row['dominant_share']:.2f}) adj={row['adj_same_rate']:.2f} vs {row['adj_null_mean']:.2f} (p={row['contig_p']:.3f}) counts={row['cluster_counts']}")
    print(f"\nRecto vs Verso significant shifts (BH-FDR < 0.05): {len(rv['significant_tablet_shifts_fdr05'])}")
    for s in rv["significant_tablet_shifts_fdr05"][:15]:
        print(f"  {s['item']} {s['feature']:10s}: recto={s['recto']} verso={s['verso']} diff={s['diff_v_minus_r']:+.4f} p={s['p']:.2e} q={s['bh_q']:.2e}")
    print("Corpus-wide Recto->Verso Wilcoxon:")
    for fn, cw in rv["corpus_wide_directional"].items():
        print(f"  {fn:10s}: v>r={cw['n_verso_higher']:2d} r>v={cw['n_recto_higher']:2d} med_diff={cw['median_diff_v_minus_r']:+.5f} p={cw['wilcoxon_p']:.4f}")


if __name__ == "__main__":
    main()
