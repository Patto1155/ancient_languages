"""Controlled Core-49 <-> Rapa Nui CV-Syllable Decipherment & Identifiability Test.

Tests whether a 1-to-1 phonetic mapping from the top 49 Tier-1 Rongorongo Core
graphemes (with the 129 Tail signs treated as logographic breaks) to the 49 Rapa Nui
CV syllables is statistically detectable and identifiable at current corpus scale.

Includes:
  1. Positive control: Known-answer Rapa Nui CV cipher (60/40 split, scrambled IDs)
     to verify the solver's actual recovery power at this exact corpus size.
  2. Real test: Fit bijection on cluster_01 ({A,B,E,G,H,K,P,Q,R}), evaluate frozen
     on the 17 isolated objects (leak-free holdout).
  3. Negative Control A: Order-shuffled Rongorongo Core tokens.
  4. Negative Control B: Row/column-permuted Rapa Nui transition matrix (destroying
     Rapa Nui phonotactic structure while preserving transition entropy).
  5. Restart consensus (identifiability): fraction of top-49 signs assigned the same
     syllable across independent annealing restarts.

Usage:
    python3 rongorongo/discovery/logosyllabic_control.py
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

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
ATLAS_DB = REPO / 'rongorongo' / 'atlas' / 'local' / 'atlas.sqlite'
GRAPHEME_MAP = REPO / 'rongorongo' / 'taxonomy' / 'grapheme_map.json'
LEXICON_JSON = REPO / 'rongorongo' / 'rapanui' / 'local' / 'rapanui_lexicon.json'
CHANTS_TXT = REPO / 'rongorongo' / 'rapanui' / 'local' / 'rapanui_chants.txt'

VOWELS = set('aeiou')
CONSONANTS = set('ptkmnŋvhrʔ')


def syllabify_rapanui(text: str) -> list[str]:
    s = unicodedata.normalize('NFD', text.lower())
    s = ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')
    s = re.sub(r"['’ʻ`ʔ\ua78c]", 'ʔ', s)
    s = s.replace('ng', 'ŋ').replace('g', 'ŋ')
    syls: list[str] = []
    for word in re.findall(r'[a-zŋʔ]+', s):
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


def load_rapanui_cv_lines() -> list[list[str]]:
    lines: list[list[str]] = []
    if LEXICON_JSON.exists():
        lex = json.loads(LEXICON_JSON.read_text())
        for ex in lex.get('kieviet_examples', []):
            txt = ex.get('vernacular') or ex.get('rapanui') or ex.get('text') or ''
            if txt:
                syls = syllabify_rapanui(txt)
                if len(syls) >= 2:
                    lines.append(syls)
    if CHANTS_TXT.exists():
        for raw in CHANTS_TXT.read_text().splitlines():
            clean = re.sub(r'\[[^\]]*\]', ' ', raw).strip()
            if clean:
                syls = syllabify_rapanui(clean)
                if len(syls) >= 2:
                    lines.append(syls)
    return lines


def load_rongorongo_tier1() -> tuple[list[tuple[str, list[str]]], set[str]]:
    gmap_doc = json.loads(GRAPHEME_MAP.read_text())
    code_to_t1: dict[int, list[str]] = {}
    for entry in gmap_doc['tier1']:
        code_to_t1[int(entry['code'])] = list(entry['graphemes'])

    con = sqlite3.connect(f'file:{ATLAS_DB}?mode=ro', uri=True)
    c01 = {
        r[0]
        for r in con.execute(
            "SELECT item FROM parallel_families WHERE split_role = 'shared_parallel_cluster'"
        ).fetchall()
    }
    rows = con.execute("""
        SELECT l.item, m.line, m.code, m.status
        FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = 'ceipp'
        ORDER BY m.line, m.seq
    """).fetchall()
    con.close()

    by_line: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
    for item, line_id, code, status in rows:
        if status == 'numbered' and code is not None and code not in (0, 999):
            by_line[(item, line_id)].extend(code_to_t1.get(int(code), [f'b{int(code)}']))
    return [(item, seq) for (item, _), seq in sorted(by_line.items()) if seq], c01


def build_bigram_matrix(lines: list[list[str]], vocab: list[str]) -> np.ndarray:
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


def log_prob_matrix(counts: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    K = counts.shape[0]
    smoothed = counts + alpha
    row_sums = smoothed.sum(axis=1, keepdims=True)
    return np.log(smoothed / row_sums)


def score_perm(C: np.ndarray, logP: np.ndarray, perm: np.ndarray) -> float:
    return float(np.sum(C * logP[np.ix_(perm, perm)]))


def anneal_qap(
    C: np.ndarray,
    logP: np.ndarray,
    n_restarts: int = 16,
    n_steps: int = 8000,
    seed: int = 42,
) -> tuple[list[np.ndarray], list[float]]:
    """Simulated annealing over permutations pi mapping cipher i -> target pi[i]."""
    rng = np.random.default_rng(seed)
    K = C.shape[0]
    total_c = max(1.0, float(C.sum()))
    perms: list[np.ndarray] = []
    scores: list[float] = []

    for r in range(n_restarts):
        # Start from frequency-sorted identity on restart 0, random permutations otherwise
        perm = np.arange(K, dtype=np.int64) if r == 0 else rng.permutation(K)
        cur = score_perm(C, logP, perm)
        best_p = perm.copy()
        best_s = cur

        t0 = 0.05 * total_c / K
        t1 = 1e-4 * total_c / K
        # Precompute row/col sums? Fast delta evaluation in O(K) per swap:
        for step in range(n_steps):
            i = int(rng.integers(0, K))
            j = int(rng.integers(0, K - 1))
            if j >= i:
                j += 1
            pi, pj = perm[i], perm[j]
            # Compute exact delta of swapping perm[i] and perm[j]
            # Affected entries: rows i,j and cols i,j
            # Old contribution of rows i,j + cols i,j (avoiding double count of 4 corners)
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


def restart_consensus(perms: list[np.ndarray]) -> float:
    """Mean pairwise exact agreement across independent restarts."""
    if len(perms) < 2:
        return 1.0
    vals = []
    for i in range(len(perms)):
        for j in range(i + 1, len(perms)):
            vals.append(float(np.mean(perms[i] == perms[j])))
    return float(np.mean(vals))


def main() -> None:
    rng = np.random.default_rng(42)

    # 1. Load Rapa Nui CV corpus
    rn_lines = load_rapanui_cv_lines()
    rn_counts = collections.Counter(s for ln in rn_lines for s in ln)
    K = 49
    rn_vocab = [w for w, _ in rn_counts.most_common(K)]
    assert len(rn_vocab) == K, f'Expected {K} Rapa Nui syllables, got {len(rn_vocab)}'

    # Full Rapa Nui log-prob matrix (for Rongorongo test)
    rn_full_C = build_bigram_matrix(rn_lines, rn_vocab)
    rn_full_logP = log_prob_matrix(rn_full_C, alpha=0.5)

    # 2. Positive Control: Known-Answer Rapa Nui CV Cipher (60% train / 40% holdout, scrambled IDs)
    perm_idx = rng.permutation(len(rn_lines))
    split = int(0.6 * len(rn_lines))
    rn_train = [rn_lines[i] for i in perm_idx[:split]]
    rn_eval = [rn_lines[i] for i in perm_idx[split:]]
    rn_ref_logP = log_prob_matrix(build_bigram_matrix(rn_train, rn_vocab), alpha=0.5)

    # Scramble eval syllable IDs with a secret bijection
    secret = rng.permutation(K)
    inv_secret = np.argsort(secret)
    rn_eval_C = build_bigram_matrix(rn_eval, rn_vocab)
    # Cipher matrix: C_cipher[a, b] = rn_eval_C[inv_secret[a], inv_secret[b]]
    C_pos_cipher = rn_eval_C[np.ix_(inv_secret, inv_secret)]
    pos_perms, pos_scores = anneal_qap(C_pos_cipher, rn_ref_logP, n_restarts=12, n_steps=8000, seed=101)
    best_pos_i = int(np.argmax(pos_scores))
    pos_best_perm = pos_perms[best_pos_i]
    # True mapping is cipher a -> original inv_secret[a]
    pos_exact_acc = float(np.mean(pos_best_perm == inv_secret))
    # Top-10 most frequent syllables exact recovery
    top10_orig = set(range(10))
    pos_top10_acc = float(
        np.mean([pos_best_perm[a] == inv_secret[a] for a in range(K) if inv_secret[a] in top10_orig])
    )
    pos_consensus = restart_consensus(pos_perms)
    pos_rand_ll = float(np.mean([score_perm(C_pos_cipher, rn_ref_logP, rng.permutation(K)) / C_pos_cipher.sum() for _ in range(200)]))

    # 3. Load Rongorongo Tier-1 Core-49 (split cluster_01 vs 17 isolated objects)
    rr_lines, c01 = load_rongorongo_tier1()
    rr_counts = collections.Counter(g for _, seq in rr_lines for g in seq)
    rr_vocab = [g for g, _ in rr_counts.most_common(K)]

    rr_train_lines = [seq for item, seq in rr_lines if item in c01]
    rr_eval_lines = [seq for item, seq in rr_lines if item not in c01]
    C_rr_train = build_bigram_matrix(rr_train_lines, rr_vocab)
    C_rr_eval = build_bigram_matrix(rr_eval_lines, rr_vocab)

    rr_perms, rr_train_scores = anneal_qap(C_rr_train, rn_full_logP, n_restarts=16, n_steps=8000, seed=202)
    best_rr_i = int(np.argmax(rr_train_scores))
    rr_best_perm = rr_perms[best_rr_i]
    rr_holdout_ll = score_perm(C_rr_eval, rn_full_logP, rr_best_perm) / C_rr_eval.sum()
    rr_freq_ll = score_perm(C_rr_eval, rn_full_logP, np.arange(K)) / C_rr_eval.sum()
    rr_rand_lls = [score_perm(C_rr_eval, rn_full_logP, rng.permutation(K)) / C_rr_eval.sum() for _ in range(500)]
    rr_rand_mean = float(np.mean(rr_rand_lls))
    rr_rand_sd = float(np.std(rr_rand_lls))
    rr_consensus = restart_consensus(rr_perms)

    # 4. Negative Control A: Order-shuffled Rongorongo Core (preserving line lengths)
    all_tr_toks = [g for seq in rr_train_lines for g in seq]
    all_ev_toks = [g for seq in rr_eval_lines for g in seq]
    rng.shuffle(all_tr_toks)
    rng.shuffle(all_ev_toks)
    shuf_tr, pos = [], 0
    for seq in rr_train_lines:
        shuf_tr.append(all_tr_toks[pos:pos + len(seq)])
        pos += len(seq)
    shuf_ev, pos = [], 0
    for seq in rr_eval_lines:
        shuf_ev.append(all_ev_toks[pos:pos + len(seq)])
        pos += len(seq)
    C_shuf_tr = build_bigram_matrix(shuf_tr, rr_vocab)
    C_shuf_ev = build_bigram_matrix(shuf_ev, rr_vocab)
    shuf_perms, shuf_tr_scores = anneal_qap(C_shuf_tr, rn_full_logP, n_restarts=12, n_steps=8000, seed=303)
    shuf_best_perm = shuf_perms[int(np.argmax(shuf_tr_scores))]
    shuf_holdout_ll = score_perm(C_shuf_ev, rn_full_logP, shuf_best_perm) / C_shuf_ev.sum()
    shuf_rand_mean = float(np.mean([score_perm(C_shuf_ev, rn_full_logP, rng.permutation(K)) / C_shuf_ev.sum() for _ in range(200)]))
    shuf_consensus = restart_consensus(shuf_perms)

    # 5. Negative Control B: Entry-permuted Rapa Nui transition matrix (destroys phonotactics, keeps entropy)
    # Shuffle each row independently so unigram/target structure is destroyed while row entropy is preserved
    fake_C = np.zeros_like(rn_full_C)
    for r in range(K):
        fake_C[r] = rng.permutation(rn_full_C[r])
    fake_logP = log_prob_matrix(fake_C, alpha=0.5)
    fake_perms, fake_tr_scores = anneal_qap(C_rr_train, fake_logP, n_restarts=12, n_steps=8000, seed=404)
    fake_best_perm = fake_perms[int(np.argmax(fake_tr_scores))]
    fake_holdout_ll = score_perm(C_rr_eval, fake_logP, fake_best_perm) / C_rr_eval.sum()
    fake_rand_mean = float(np.mean([score_perm(C_rr_eval, fake_logP, rng.permutation(K)) / C_rr_eval.sum() for _ in range(200)]))
    fake_consensus = restart_consensus(fake_perms)

    out = {
        'corpus': {
            'rapanui_cv_lines': len(rn_lines),
            'rapanui_cv_bigrams': int(rn_full_C.sum()),
            'rongorongo_train_bigrams_core49': int(C_rr_train.sum()),
            'rongorongo_eval_bigrams_core49': int(C_rr_eval.sum()),
            'K': K,
        },
        'positive_control_rapanui_cipher': {
            'eval_bigrams': int(C_pos_cipher.sum()),
            'best_ll': round(float(max(pos_scores)), 4),
            'random_ll': round(pos_rand_ll, 4),
            'gain_over_random': round(float(max(pos_scores)) - pos_rand_ll, 4),
            'exact_syllable_recovery_49': round(pos_exact_acc, 4),
            'exact_top10_recovery': round(pos_top10_acc, 4),
            'restart_consensus': round(pos_consensus, 4),
        },
        'rongorongo_vs_rapanui': {
            'train_best_ll': round(float(max(rr_train_scores)), 4),
            'holdout_ll': round(rr_holdout_ll, 4),
            'freq_rank_holdout_ll': round(rr_freq_ll, 4),
            'random_holdout_ll_mean': round(rr_rand_mean, 4),
            'random_holdout_ll_sd': round(rr_rand_sd, 4),
            'holdout_gain_over_random': round(rr_holdout_ll - rr_rand_mean, 4),
            'holdout_gain_over_freq_rank': round(rr_holdout_ll - rr_freq_ll, 4),
            'restart_consensus': round(rr_consensus, 4),
        },
        'neg_control_a_shuffled_rongorongo': {
            'holdout_ll': round(shuf_holdout_ll, 4),
            'random_holdout_ll': round(shuf_rand_mean, 4),
            'holdout_gain_over_random': round(shuf_holdout_ll - shuf_rand_mean, 4),
            'restart_consensus': round(shuf_consensus, 4),
        },
        'neg_control_b_permuted_rapanui_matrix': {
            'holdout_ll': round(fake_holdout_ll, 4),
            'random_holdout_ll': round(fake_rand_mean, 4),
            'holdout_gain_over_random': round(fake_holdout_ll - fake_rand_mean, 4),
            'restart_consensus': round(fake_consensus, 4),
        },
    }

    local_dir = ROOT / 'local'
    local_dir.mkdir(exist_ok=True)
    (local_dir / 'logosyllabic_control.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
