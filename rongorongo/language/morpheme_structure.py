#!/usr/bin/env python3
"""Experiment 2: Morpheme / Word-Level & Particle-Graph Alignment Against Rapa Nui.

Part A — Unsupervised PMI & Branching-Entropy Chunking vs. Rapa Nui:
  - Segments Tier-1 Rongorongo (hiding all editorial punctuation) using:
      1) `pmi_zero` : break wherever smoothed PMI(a, b) <= 0
      2) `pmi_harris`: break wherever PMI(a, b) <= 0 OR (H_right(a) > med & H_left(b) > med & PMI < 1)
      3) `pmi_zero_holdout`: PMI trained strictly on cluster_01, applied to 17 isolated objects
      4) `shuffled_rr_pmi_zero`: negative control on order-shuffled Rongorongo
  - Compares chunk-length distribution, Zipf slope, Heaps' law exponent beta, and
    Top-10 / Top-30 high-frequency-item share against Rapa Nui Kieviet 1,889 sentences
    (word-level & CV-syllable-level) and Rapa Nui chants (word-level).

Part B — Controlled Top-30 Core <-> Top-30 Rapa Nui Words/Particles QAP Alignment:
  - Uses the exact simulated-annealing QAP control harness from logosyllabic_control.py
    (16 restarts x 8,000 swaps, seed=42), aligning Top-30 Rongorongo Core signs to
    Top-30 Rapa Nui high-frequency words/particles (te, i, e, he, a, o, ki, ko, ka, ...).
  - Runs two complementary formulations:
      (1) `breaks_30x30`: rarer words / non-top-30 signs act as <CONTENT> breaks
          (exact 1-to-1 analogue of logosyllabic_control.py).
      (2) `pinned_content_31x31`: rarer words / non-top-30 signs collapse to a single
          fixed `<CONTENT>` node (index 30 pinned to itself) so particle <-> content
          transitions (e.g., `te <CONTENT>`, `<CONTENT> i te`) are directly scored.
  - Both formulations include:
      * Positive control: Known-answer Rapa Nui top-30 word cipher (60/40 split)
      * Real test: cluster_01 train -> 17 isolated objects holdout (and excl. Staff I)
      * Negative Control A: Order-shuffled Rongorongo
      * Negative Control B: Row-permuted Rapa Nui transition matrix

Outputs:
  - rongorongo/language/local/morpheme_structure.json
"""
from __future__ import annotations

import collections
import json
import math
import re
import sqlite3
import unicodedata
from pathlib import Path

import numpy as np

LANG_DIR = Path(__file__).resolve().parent
RR_DIR = LANG_DIR.parent
ATLAS_DB = RR_DIR / "atlas" / "local" / "atlas.sqlite"
GRAPHEME_MAP = RR_DIR / "taxonomy" / "grapheme_map.json"
LEXICON_JSON = RR_DIR / "rapanui" / "local" / "rapanui_lexicon.json"
CHANTS_TXT = RR_DIR / "rapanui" / "local" / "rapanui_chants.txt"
LOCAL_DIR = LANG_DIR / "local"

SEED = 42
VOWELS = set("aeiou")
CONSONANTS = set("ptkmnŋvhrʔ")


def normalize_rapanui_word(word: str) -> str:
    s = unicodedata.normalize("NFD", word.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"['’ʻ`ʔ\ua78c]", "", s)  # collapse glottal stop for cross-corpus consistency
    s = s.replace("ng", "ŋ").replace("g", "ŋ")
    s = re.sub(r"[^a-zŋ]", "", s)
    return s


def syllabify_word(word: str) -> list[str]:
    syls = []
    i = 0
    n = len(word)
    while i < n:
        ch = word[i]
        if ch in CONSONANTS and i + 1 < n and word[i + 1] in VOWELS:
            syls.append(ch + word[i + 1])
            i += 2
        elif ch in VOWELS:
            syls.append(ch)
            i += 1
        else:
            i += 1
    return syls


def load_rapanui_corpora():
    lex = json.loads(LEXICON_JSON.read_text(encoding="utf-8"))
    kieviet_word_lines: list[list[str]] = []
    kieviet_cv_lines: list[list[str]] = []
    for ex in lex.get("kieviet_examples", []):
        v = ex.get("vernacular", "")
        if not v:
            continue
        words = [normalize_rapanui_word(w) for w in re.split(r"\s+", v)]
        words = [w for w in words if w]
        if words:
            kieviet_word_lines.append(words)
            syls = [s for w in words for s in syllabify_word(w)]
            if syls:
                kieviet_cv_lines.append(syls)

    chant_word_lines: list[list[str]] = []
    if CHANTS_TXT.exists():
        for raw in CHANTS_TXT.read_text(encoding="utf-8").splitlines():
            clean = re.sub(r"\[[^\]]*\]", " ", raw).strip()
            if not clean or clean.startswith("#"):
                continue
            words = [normalize_rapanui_word(w) for w in re.split(r"\s+", clean)]
            words = [w for w in words if w]
            if words:
                chant_word_lines.append(words)

    return kieviet_word_lines, kieviet_cv_lines, chant_word_lines


def load_rongorongo_tier1() -> tuple[list[tuple[str, list[str]]], set[str]]:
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
            SELECT l.item, m.line, m.code, m.status
            FROM marks m JOIN lines l ON m.line = l.id
            WHERE l.edition = 'ceipp'
            ORDER BY l.item, l.label, m.seq
            """
        ).fetchall()
    finally:
        con.close()

    run = 0
    by_line: dict[tuple[str, str, int], list[str]] = collections.defaultdict(list)
    for item, line_id, code, status in rows:
        if status == "numbered" and code not in (None, 0, 999):
            by_line[(item, line_id, run)].extend(code_to_t1.get(int(code), [f"b{int(code)}"]))
        else:
            run += 1
    return [(item, seq) for (item, _, _), seq in sorted(by_line.items()) if seq], c01


# -------------------- Part A: PMI & Branching-Entropy Chunking --------------------

def fit_transition_stats(lines: list[list[str]], alpha: float = 0.5) -> dict:
    uni = collections.Counter()
    bi = collections.Counter()
    right_d: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    left_d: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    total_tok = 0
    total_bi = 0
    for seq in lines:
        for i, tok in enumerate(seq):
            uni[tok] += 1
            total_tok += 1
            if i + 1 < len(seq):
                nxt = seq[i + 1]
                bi[(tok, nxt)] += 1
                right_d[tok][nxt] += 1
                left_d[nxt][tok] += 1
                total_bi += 1

    V = max(1, len(uni))

    def h_bits(cnt: collections.Counter) -> float:
        tot = sum(cnt.values())
        if tot <= 0:
            return 0.0
        return -sum((c / tot) * math.log2(c / tot) for c in cnt.values() if c > 0)

    hr = {g: h_bits(right_d[g]) for g in uni}
    hl = {g: h_bits(left_d[g]) for g in uni}
    med_hr = float(np.median(list(hr.values()))) if hr else 0.0
    med_hl = float(np.median(list(hl.values()))) if hl else 0.0

    def pmi(a: str, b: str) -> float:
        p_ab = (bi.get((a, b), 0) + alpha) / (total_bi + alpha * V * V)
        p_a = (uni.get(a, 0) + alpha) / (total_tok + alpha * V)
        p_b = (uni.get(b, 0) + alpha) / (total_tok + alpha * V)
        return math.log2(p_ab / (p_a * p_b))

    return {
        "pmi": pmi,
        "hr": hr,
        "hl": hl,
        "med_hr": med_hr,
        "med_hl": med_hl,
    }


def segment_lines(lines: list[list[str]], model: dict, mode: str = "pmi_zero") -> list[list[str]]:
    pmi = model["pmi"]
    hr = model["hr"]
    hl = model["hl"]
    med_hr = model["med_hr"]
    med_hl = model["med_hl"]

    out_lines: list[list[str]] = []
    for seq in lines:
        if not seq:
            continue
        chunks: list[str] = []
        cur = [seq[0]]
        for a, b in zip(seq, seq[1:]):
            val = pmi(a, b)
            if mode == "pmi_zero":
                is_break = val <= 0.0
            elif mode == "pmi_harris":
                is_break = (val <= 0.0) or (
                    hr.get(a, med_hr) > med_hr and hl.get(b, med_hl) > med_hl and val < 1.0
                )
            else:
                raise ValueError(mode)
            if is_break:
                chunks.append("+".join(cur))
                cur = [b]
            else:
                cur.append(b)
        chunks.append("+".join(cur))
        out_lines.append(chunks)
    return out_lines


def stream_statistics(lines: list[list[str]], is_chunked: bool = False, seed: int = 42) -> dict:
    tokens = [tok for seq in lines for tok in seq]
    N = len(tokens)
    cnt = collections.Counter(tokens)
    V = len(cnt)
    freqs = np.array([c for _, c in cnt.most_common()], dtype=np.float64)

    # Zipf slope on log10(rank) vs log10(freq)
    k_fit = min(200, len(freqs))
    if k_fit >= 5:
        ranks = np.arange(1, k_fit + 1, dtype=np.float64)
        lx = np.log10(ranks)
        ly = np.log10(freqs[:k_fit])
        slope, intercept = np.polyfit(lx, ly, 1)
        pred = slope * lx + intercept
        ss_res = float(np.sum((ly - pred) ** 2))
        ss_tot = float(np.sum((ly - ly.mean()) ** 2))
        zipf_r2 = 1.0 - ss_res / max(ss_tot, 1e-12)
        zipf_alpha = -float(slope)
    else:
        zipf_alpha, zipf_r2 = 0.0, 0.0

    # Heaps' law exponent beta averaged over 10 random line permutations
    rng = np.random.default_rng(seed)
    betas = []
    n_lines = len(lines)
    if n_lines >= 10 and N >= 100:
        grid = np.unique(np.geomspace(max(50, N // 50), N, num=20).astype(int))
        for _ in range(10):
            order = rng.permutation(n_lines)
            seen = set()
            seen_n = 0
            xs, ys = [], []
            gi = 0
            for idx in order:
                for tok in lines[idx]:
                    seen.add(tok)
                    seen_n += 1
                    while gi < len(grid) and seen_n >= grid[gi]:
                        xs.append(math.log10(seen_n))
                        ys.append(math.log10(len(seen)))
                        gi += 1
            if len(xs) >= 5:
                b_slope, _ = np.polyfit(np.array(xs), np.array(ys), 1)
                betas.append(float(b_slope))
    heaps_beta = float(np.mean(betas)) if betas else 0.0

    # Chunk length (in signs for chunked Rongorongo, or in CV syllables for Rapa Nui words)
    if is_chunked:
        lens = np.array([tok.count("+") + 1 for tok in tokens], dtype=np.int64)
    else:
        lens = np.array([1] * N, dtype=np.int64)

    top10_share = float(freqs[:10].sum() / max(1, N))
    top30_share = float(freqs[:30].sum() / max(1, N))
    hapax_rate = float(np.sum(freqs == 1) / max(1, V))
    unigram_h = -float(np.sum((freqs / N) * np.log2(freqs / N))) if N > 0 else 0.0

    out = {
        "n_lines": n_lines,
        "n_tokens": N,
        "vocab_size": V,
        "ttr": round(V / max(1, N), 4),
        "hapax_type_share": round(hapax_rate, 4),
        "unigram_entropy_bits": round(unigram_h, 4),
        "zipf_alpha": round(zipf_alpha, 4),
        "zipf_r2": round(zipf_r2, 4),
        "heaps_beta": round(heaps_beta, 4),
        "top10_token_share": round(top10_share, 4),
        "top30_token_share": round(top30_share, 4),
        "top15_items": [[w, int(c), round(c / max(1, N), 4)] for w, c in cnt.most_common(15)],
    }
    if is_chunked:
        out["chunk_len_mean"] = round(float(lens.mean()), 3)
        out["chunk_len_median"] = round(float(np.median(lens)), 3)
        out["chunk_len_p90"] = round(float(np.percentile(lens, 90)), 3)
        out["chunk_len_dist"] = {
            "len_1": round(float(np.mean(lens == 1)), 4),
            "len_2": round(float(np.mean(lens == 2)), 4),
            "len_3": round(float(np.mean(lens == 3)), 4),
            "len_4plus": round(float(np.mean(lens >= 4)), 4),
        }
    return out


# -------------------- Part B: Top-30 Particle QAP Alignment --------------------

def build_matrix_breaks(lines: list[list[str]], vocab: list[str]) -> np.ndarray:
    """Exact logosyllabic_control.py semantics: non-vocab tokens act as breaks."""
    idx = {w: i for i, w in enumerate(vocab)}
    K = len(vocab)
    M = np.zeros((K, K), dtype=np.float64)
    for seq in lines:
        for a, b in zip(seq, seq[1:]):
            ia = idx.get(a)
            ib = idx.get(b)
            if ia is not None and ib is not None:
                M[ia, ib] += 1.0
    return M


def build_matrix_with_content(lines: list[list[str]], vocab: list[str]) -> np.ndarray:
    """(K+1)x(K+1) matrix where non-vocab tokens collapse to a single `<CONTENT>` node at index K."""
    idx = {w: i for i, w in enumerate(vocab)}
    K = len(vocab)
    M = np.zeros((K + 1, K + 1), dtype=np.float64)
    for seq in lines:
        mapped = []
        for w in seq:
            code = idx.get(w, K)
            # Collapse consecutive <CONTENT> tokens into a single content-phrase slot
            if code == K and mapped and mapped[-1] == K:
                continue
            mapped.append(code)
        for a, b in zip(mapped, mapped[1:]):
            M[a, b] += 1.0
    return M


def log_prob_matrix(counts: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    smoothed = counts + alpha
    row_sums = smoothed.sum(axis=1, keepdims=True)
    return np.log(smoothed / row_sums)


def score_perm(C: np.ndarray, logP: np.ndarray, perm: np.ndarray) -> float:
    return float(np.sum(C * logP[np.ix_(perm, perm)]))


def anneal_qap(
    C: np.ndarray,
    logP: np.ndarray,
    n_free: int,
    n_restarts: int = 16,
    n_steps: int = 8000,
    seed: int = 42,
) -> tuple[list[np.ndarray], list[float]]:
    """Simulated annealing over permutations of indices 0..n_free-1 (any indices >= n_free stay pinned)."""
    rng = np.random.default_rng(seed)
    M_dim = C.shape[0]
    total_c = max(1.0, float(C.sum()))
    perms: list[np.ndarray] = []
    scores: list[float] = []

    for r in range(n_restarts):
        perm = np.arange(M_dim, dtype=np.int64)
        if r > 0:
            perm[:n_free] = rng.permutation(n_free)
        cur = score_perm(C, logP, perm)
        best_p = perm.copy()
        best_s = cur

        t0 = 0.05 * total_c / n_free
        t1 = 1e-4 * total_c / n_free
        for step in range(n_steps):
            i = int(rng.integers(0, n_free))
            j = int(rng.integers(0, n_free - 1))
            if j >= i:
                j += 1
            pi, pj = perm[i], perm[j]
            old_row = np.dot(C[i], logP[pi, perm]) + np.dot(C[j], logP[pj, perm])
            old_col = np.dot(C[:, i], logP[perm, pi]) + np.dot(C[:, j], logP[perm, pj])
            old_4 = (
                C[i, i] * logP[pi, pi]
                + C[i, j] * logP[pi, pj]
                + C[j, i] * logP[pj, pi]
                + C[j, j] * logP[pj, pj]
            )
            perm[i], perm[j] = pj, pi
            new_row = np.dot(C[i], logP[pj, perm]) + np.dot(C[j], logP[pi, perm])
            new_col = np.dot(C[:, i], logP[perm, pj]) + np.dot(C[:, j], logP[perm, pi])
            new_4 = (
                C[i, i] * logP[pj, pj]
                + C[i, j] * logP[pj, pi]
                + C[j, i] * logP[pi, pj]
                + C[j, j] * logP[pi, pi]
            )
            delta = float((new_row + new_col - new_4) - (old_row + old_col - old_4))
            temp = t0 * ((t1 / t0) ** (step / max(1, n_steps - 1)))
            if delta >= 0.0 or rng.random() < math.exp(delta / max(temp, 1e-12)):
                cur += delta
                if cur > best_s:
                    best_s = cur
                    best_p = perm.copy()
            else:
                perm[i], perm[j] = pi, pj

        perms.append(best_p)
        scores.append(best_s / total_c)
    return perms, scores


def restart_consensus(perms: list[np.ndarray], n_free: int) -> float:
    if len(perms) < 2:
        return 1.0
    vals = []
    for i in range(len(perms)):
        for j in range(i + 1, len(perms)):
            vals.append(float(np.mean(perms[i][:n_free] == perms[j][:n_free])))
    return float(np.mean(vals))


def random_perm_ll(C: np.ndarray, logP: np.ndarray, n_free: int, rng: np.random.Generator, n_draws: int = 300) -> tuple[float, float]:
    M_dim = C.shape[0]
    tot = max(1.0, float(C.sum()))
    vals = []
    for _ in range(n_draws):
        p = np.arange(M_dim, dtype=np.int64)
        p[:n_free] = rng.permutation(n_free)
        vals.append(score_perm(C, logP, p) / tot)
    arr = np.array(vals, dtype=np.float64)
    return float(arr.mean()), float(arr.std())


def run_qap_suite(
    mode_name: str,
    rn_lines: list[list[str]],
    rn_vocab: list[str],
    rr_train_lines: list[list[str]],
    rr_eval_lines: list[list[str]],
    rr_eval_no_i_lines: list[list[str]],
    rr_vocab: list[str],
    with_content: bool,
    seed: int,
) -> dict:
    rng = np.random.default_rng(seed)
    K = len(rn_vocab)
    build_fn = build_matrix_with_content if with_content else build_matrix_breaks

    rn_full_C = build_fn(rn_lines, rn_vocab)
    rn_full_logP = log_prob_matrix(rn_full_C, alpha=0.5)

    # 1. Positive Control: Known-Answer Rapa Nui Top-30 Word Cipher (60/40 split)
    perm_idx = rng.permutation(len(rn_lines))
    split = int(0.6 * len(rn_lines))
    rn_tr = [rn_lines[i] for i in perm_idx[:split]]
    rn_ev = [rn_lines[i] for i in perm_idx[split:]]
    rn_ref_logP = log_prob_matrix(build_fn(rn_tr, rn_vocab), alpha=0.5)

    M_dim = rn_full_C.shape[0]
    secret = np.arange(M_dim, dtype=np.int64)
    secret[:K] = rng.permutation(K)
    inv_secret = np.argsort(secret)
    rn_ev_C = build_fn(rn_ev, rn_vocab)
    C_pos_cipher = rn_ev_C[np.ix_(inv_secret, inv_secret)]
    pos_perms, pos_scores = anneal_qap(C_pos_cipher, rn_ref_logP, n_free=K, n_restarts=12, n_steps=8000, seed=seed + 101)
    pos_best_perm = pos_perms[int(np.argmax(pos_scores))]
    pos_exact_acc = float(np.mean(pos_best_perm[:K] == inv_secret[:K]))
    top10_orig = set(range(10))
    pos_top10_acc = float(
        np.mean([pos_best_perm[a] == inv_secret[a] for a in range(K) if inv_secret[a] in top10_orig])
    )
    pos_consensus = restart_consensus(pos_perms, K)
    pos_rand_ll, _ = random_perm_ll(C_pos_cipher, rn_ref_logP, K, rng, n_draws=200)

    # 2. Real Rongorongo Top-30 Core <-> Rapa Nui Top-30 Words
    C_rr_tr = build_fn(rr_train_lines, rr_vocab)
    C_rr_ev = build_fn(rr_eval_lines, rr_vocab)
    C_rr_ev_noi = build_fn(rr_eval_no_i_lines, rr_vocab)

    rr_perms, rr_tr_scores = anneal_qap(C_rr_tr, rn_full_logP, n_free=K, n_restarts=16, n_steps=8000, seed=seed + 202)
    rr_best_perm = rr_perms[int(np.argmax(rr_tr_scores))]
    rr_ev_ll = score_perm(C_rr_ev, rn_full_logP, rr_best_perm) / max(1.0, C_rr_ev.sum())
    rr_ev_noi_ll = score_perm(C_rr_ev_noi, rn_full_logP, rr_best_perm) / max(1.0, C_rr_ev_noi.sum())
    ident = np.arange(M_dim, dtype=np.int64)
    rr_freq_ll = score_perm(C_rr_ev, rn_full_logP, ident) / max(1.0, C_rr_ev.sum())
    rr_freq_noi_ll = score_perm(C_rr_ev_noi, rn_full_logP, ident) / max(1.0, C_rr_ev_noi.sum())
    rr_rand_mean, rr_rand_sd = random_perm_ll(C_rr_ev, rn_full_logP, K, rng, n_draws=300)
    rr_rand_noi_mean, _ = random_perm_ll(C_rr_ev_noi, rn_full_logP, K, rng, n_draws=200)
    rr_consensus = restart_consensus(rr_perms, K)

    # 3. Negative Control A: Order-shuffled Rongorongo (preserving line lengths)
    def shuffle_lines(lns):
        flat = [g for s in lns for g in s]
        rng.shuffle(flat)
        out, pos = [], 0
        for s in lns:
            out.append(flat[pos : pos + len(s)])
            pos += len(s)
        return out

    shuf_tr = shuffle_lines(rr_train_lines)
    shuf_ev = shuffle_lines(rr_eval_lines)
    shuf_ev_noi = shuffle_lines(rr_eval_no_i_lines)
    C_shuf_tr = build_fn(shuf_tr, rr_vocab)
    C_shuf_ev = build_fn(shuf_ev, rr_vocab)
    C_shuf_ev_noi = build_fn(shuf_ev_noi, rr_vocab)
    shuf_perms, shuf_tr_scores = anneal_qap(C_shuf_tr, rn_full_logP, n_free=K, n_restarts=12, n_steps=8000, seed=seed + 303)
    shuf_best_perm = shuf_perms[int(np.argmax(shuf_tr_scores))]
    shuf_ev_ll = score_perm(C_shuf_ev, rn_full_logP, shuf_best_perm) / max(1.0, C_shuf_ev.sum())
    shuf_ev_noi_ll = score_perm(C_shuf_ev_noi, rn_full_logP, shuf_best_perm) / max(1.0, C_shuf_ev_noi.sum())
    shuf_rand_mean, _ = random_perm_ll(C_shuf_ev, rn_full_logP, K, rng, n_draws=200)
    shuf_rand_noi_mean, _ = random_perm_ll(C_shuf_ev_noi, rn_full_logP, K, rng, n_draws=200)
    shuf_consensus = restart_consensus(shuf_perms, K)

    # 4. Negative Control B: Row-permuted Rapa Nui matrix (destroys syntax, preserves row entropy)
    fake_C = rn_full_C.copy()
    for r in range(M_dim):
        fake_C[r, :K] = rng.permutation(fake_C[r, :K])
    fake_logP = log_prob_matrix(fake_C, alpha=0.5)
    fake_perms, fake_tr_scores = anneal_qap(C_rr_tr, fake_logP, n_free=K, n_restarts=12, n_steps=8000, seed=seed + 404)
    fake_best_perm = fake_perms[int(np.argmax(fake_tr_scores))]
    fake_ev_ll = score_perm(C_rr_ev, fake_logP, fake_best_perm) / max(1.0, C_rr_ev.sum())
    fake_ev_noi_ll = score_perm(C_rr_ev_noi, fake_logP, fake_best_perm) / max(1.0, C_rr_ev_noi.sum())
    fake_rand_mean, _ = random_perm_ll(C_rr_ev, fake_logP, K, rng, n_draws=200)
    fake_rand_noi_mean, _ = random_perm_ll(C_rr_ev_noi, fake_logP, K, rng, n_draws=200)
    fake_consensus = restart_consensus(fake_perms, K)

    return {
        "mode": mode_name,
        "K": K,
        "matrix_dim": M_dim,
        "transitions": {
            "rapanui_full": int(rn_full_C.sum()),
            "pos_ctrl_eval": int(C_pos_cipher.sum()),
            "rr_train_cluster01": int(C_rr_tr.sum()),
            "rr_eval_isolated": int(C_rr_ev.sum()),
            "rr_eval_isolated_excl_I": int(C_rr_ev_noi.sum()),
        },
        "positive_control_rapanui_word_cipher": {
            "best_ll": round(float(max(pos_scores)), 4),
            "random_ll": round(pos_rand_ll, 4),
            "gain_over_random": round(float(max(pos_scores)) - pos_rand_ll, 4),
            "exact_recovery_30": round(pos_exact_acc, 4),
            "exact_top10_recovery": round(pos_top10_acc, 4),
            "restart_consensus": round(pos_consensus, 4),
        },
        "rongorongo_vs_rapanui_words": {
            "train_best_ll": round(float(max(rr_tr_scores)), 4),
            "holdout_ll": round(rr_ev_ll, 4),
            "freq_rank_holdout_ll": round(rr_freq_ll, 4),
            "random_holdout_ll_mean": round(rr_rand_mean, 4),
            "random_holdout_ll_sd": round(rr_rand_sd, 4),
            "holdout_gain_over_random": round(rr_ev_ll - rr_rand_mean, 4),
            "holdout_gain_over_freq_rank": round(rr_ev_ll - rr_freq_ll, 4),
            "holdout_excl_I_ll": round(rr_ev_noi_ll, 4),
            "holdout_excl_I_gain_over_random": round(rr_ev_noi_ll - rr_rand_noi_mean, 4),
            "holdout_excl_I_gain_over_freq_rank": round(rr_ev_noi_ll - rr_freq_noi_ll, 4),
            "restart_consensus": round(rr_consensus, 4),
        },
        "neg_control_a_shuffled_rongorongo": {
            "holdout_ll": round(shuf_ev_ll, 4),
            "random_holdout_ll": round(shuf_rand_mean, 4),
            "holdout_gain_over_random": round(shuf_ev_ll - shuf_rand_mean, 4),
            "holdout_excl_I_gain_over_random": round(shuf_ev_noi_ll - shuf_rand_noi_mean, 4),
            "restart_consensus": round(shuf_consensus, 4),
        },
        "neg_control_b_permuted_rapanui_matrix": {
            "holdout_ll": round(fake_ev_ll, 4),
            "random_holdout_ll": round(fake_rand_mean, 4),
            "holdout_gain_over_random": round(fake_ev_ll - fake_rand_mean, 4),
            "holdout_excl_I_gain_over_random": round(fake_ev_noi_ll - fake_rand_noi_mean, 4),
            "restart_consensus": round(fake_consensus, 4),
        },
    }


def main() -> None:
    kieviet_words, kieviet_cv, chant_words = load_rapanui_corpora()
    rn_all_words = kieviet_words + chant_words
    rr_items_lines, c01 = load_rongorongo_tier1()
    rr_all_lines = [seq for _, seq in rr_items_lines]
    rr_c01_lines = [seq for item, seq in rr_items_lines if item in c01]
    rr_iso_lines = [seq for item, seq in rr_items_lines if item not in c01]
    rr_iso_noi_lines = [seq for item, seq in rr_items_lines if item not in c01 and item != "I"]

    # ---------------- Part A: Unsupervised Chunking & Distributional Comparison ----------------
    full_model = fit_transition_stats(rr_all_lines, alpha=0.5)
    rr_seg_pmi = segment_lines(rr_all_lines, full_model, mode="pmi_zero")
    rr_seg_harris = segment_lines(rr_all_lines, full_model, mode="pmi_harris")

    c01_model = fit_transition_stats(rr_c01_lines, alpha=0.5)
    rr_iso_seg_pmi = segment_lines(rr_iso_lines, c01_model, mode="pmi_zero")

    # Shuffled Rongorongo control
    rng = np.random.default_rng(SEED)
    flat_rr = [g for s in rr_all_lines for g in s]
    rng.shuffle(flat_rr)
    shuf_rr_lines, pos = [], 0
    for s in rr_all_lines:
        shuf_rr_lines.append(flat_rr[pos : pos + len(s)])
        pos += len(s)
    shuf_model = fit_transition_stats(shuf_rr_lines, alpha=0.5)
    shuf_seg_pmi = segment_lines(shuf_rr_lines, shuf_model, mode="pmi_zero")

    # Also measure Rapa Nui word lengths in CV syllables for comparison
    rn_word_syl_lens = np.array([len(syllabify_word(w)) for ln in kieviet_words for w in ln], dtype=np.int64)
    rn_chant_syl_lens = np.array([len(syllabify_word(w)) for ln in chant_words for w in ln], dtype=np.int64)

    part_a = {
        "streams": {
            "rr_raw_tier1": stream_statistics(rr_all_lines, is_chunked=False, seed=SEED),
            "rr_pmi_zero_chunks": stream_statistics(rr_seg_pmi, is_chunked=True, seed=SEED),
            "rr_pmi_harris_chunks": stream_statistics(rr_seg_harris, is_chunked=True, seed=SEED),
            "rr_pmi_zero_holdout_isolated": stream_statistics(rr_iso_seg_pmi, is_chunked=True, seed=SEED),
            "rr_shuffled_pmi_zero_ctrl": stream_statistics(shuf_seg_pmi, is_chunked=True, seed=SEED),
            "rapanui_kieviet_words": stream_statistics(kieviet_words, is_chunked=False, seed=SEED),
            "rapanui_chants_words": stream_statistics(chant_words, is_chunked=False, seed=SEED),
            "rapanui_kieviet_cv_syllables": stream_statistics(kieviet_cv, is_chunked=False, seed=SEED),
        },
        "rapanui_word_length_in_cv_syllables": {
            "kieviet_mean": round(float(rn_word_syl_lens.mean()), 3),
            "kieviet_median": round(float(np.median(rn_word_syl_lens)), 3),
            "kieviet_dist": {
                "len_1": round(float(np.mean(rn_word_syl_lens == 1)), 4),
                "len_2": round(float(np.mean(rn_word_syl_lens == 2)), 4),
                "len_3": round(float(np.mean(rn_word_syl_lens == 3)), 4),
                "len_4plus": round(float(np.mean(rn_word_syl_lens >= 4)), 4),
            },
            "chants_mean": round(float(rn_chant_syl_lens.mean()), 3),
        },
    }

    # ---------------- Part B: Top-30 Word/Particle QAP Alignment ----------------
    K = 30
    rn_word_counts = collections.Counter(w for ln in rn_all_words for w in ln)
    rn_top30 = [w for w, _ in rn_word_counts.most_common(K)]
    rr_counts = collections.Counter(g for s in rr_all_lines for g in s)
    rr_top30 = [g for g, _ in rr_counts.most_common(K)]

    qap_breaks = run_qap_suite(
        mode_name="breaks_30x30",
        rn_lines=rn_all_words,
        rn_vocab=rn_top30,
        rr_train_lines=rr_c01_lines,
        rr_eval_lines=rr_iso_lines,
        rr_eval_no_i_lines=rr_iso_noi_lines,
        rr_vocab=rr_top30,
        with_content=False,
        seed=SEED,
    )
    qap_content = run_qap_suite(
        mode_name="pinned_content_31x31",
        rn_lines=rn_all_words,
        rn_vocab=rn_top30,
        rr_train_lines=rr_c01_lines,
        rr_eval_lines=rr_iso_lines,
        rr_eval_no_i_lines=rr_iso_noi_lines,
        rr_vocab=rr_top30,
        with_content=True,
        seed=SEED + 1000,
    )

    out = {
        "meta": {
            "seed": SEED,
            "K_particles": K,
            "rapanui_top30_words": rn_top30,
            "rongorongo_top30_core": rr_top30,
        },
        "part_a_chunking_and_distributions": part_a,
        "part_b_particle_qap": {
            "breaks_30x30": qap_breaks,
            "pinned_content_31x31": qap_content,
        },
    }

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    (LOCAL_DIR / "morpheme_structure.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print("=== Experiment 2: Morpheme / Word-Level & Particle-Graph Alignment ===")
    print("Part A — Distributional comparison:")
    for name, st in part_a["streams"].items():
        cl = f" mean_len={st['chunk_len_mean']}" if "chunk_len_mean" in st else ""
        print(f"  {name:30s}: N={st['n_tokens']:5d} V={st['vocab_size']:5d} Zipf={st['zipf_alpha']:.3f}(R2={st['zipf_r2']:.3f}) Heaps={st['heaps_beta']:.3f} Top10={st['top10_token_share']:.3f} Top30={st['top30_token_share']:.3f}{cl}")
    print("\nPart B — Top-30 Particle QAP Alignment:")
    for mname, res in out["part_b_particle_qap"].items():
        pc = res["positive_control_rapanui_word_cipher"]
        rr = res["rongorongo_vs_rapanui_words"]
        na = res["neg_control_a_shuffled_rongorongo"]
        nb = res["neg_control_b_permuted_rapanui_matrix"]
        print(f"  [{mname}]")
        print(f"    PosCtrl (Rapa Nui cipher): recov={pc['exact_recovery_30']*100:.1f}% top10={pc['exact_top10_recovery']*100:.1f}% gain_rand={pc['gain_over_random']:+.4f} cons={pc['restart_consensus']:.3f}")
        print(f"    Real RR (holdout all)    : ll={rr['holdout_ll']:.4f} gain_rand={rr['holdout_gain_over_random']:+.4f} gain_freq={rr['holdout_gain_over_freq_rank']:+.4f} cons={rr['restart_consensus']:.3f}")
        print(f"    Real RR (holdout excl I) : ll={rr['holdout_excl_I_ll']:.4f} gain_rand={rr['holdout_excl_I_gain_over_random']:+.4f} gain_freq={rr['holdout_excl_I_gain_over_freq_rank']:+.4f}")
        print(f"    NegCtrl A (Shuffled RR)  : ll={na['holdout_ll']:.4f} gain_rand={na['holdout_gain_over_random']:+.4f} excl_I={na['holdout_excl_I_gain_over_random']:+.4f} cons={na['restart_consensus']:.3f}")
        print(f"    NegCtrl B (Permuted RN)  : ll={nb['holdout_ll']:.4f} gain_rand={nb['holdout_gain_over_random']:+.4f} excl_I={nb['holdout_excl_I_gain_over_random']:+.4f} cons={nb['restart_consensus']:.3f}")


if __name__ == "__main__":
    main()
