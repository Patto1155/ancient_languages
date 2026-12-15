#!/usr/bin/env python3
"""Typological and information-theoretic comparison of Rongorongo and Rapa Nui streams.

Reads (read-only):
  - ../atlas/local/atlas.sqlite (CEIPP unflagged numbered codes)
  - ../rapanui/local/horley_map.json
  - ../rapanui/local/walworth_forms.csv (Rapanui lexical subset)
  - ../rapanui/local/rapanui_chants.txt
  - ../rapanui/local/rongopy_rapanui/*

Computes across 6 streams:
  1) Rongorongo CEIPP raw Barthel codes
  2) Rongorongo CEIPP mapped through horley_map.json
  3) Rapa Nui CV-syllable tokenized chants/texts
  4) Rapa Nui word-tokenized chants/texts
  5) Negative control A: randomly shuffled Rongorongo CEIPP (seed=42, mean over 20 shuffles)
  6) Negative control B: randomly shuffled Rapa Nui CV syllables (seed=42, mean over 20 shuffles)

Outputs:
  - typology_results.json (in this directory, or stdout summary)
"""

from __future__ import annotations

import csv
import json
import math
import random
import re
import sqlite3
import unicodedata
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RR_DIR = BASE_DIR.parent
ATLAS_PATH = RR_DIR / "atlas" / "local" / "atlas.sqlite"
RAPANUI_LOCAL = RR_DIR / "rapanui" / "local"
HORLEY_MAP_PATH = RAPANUI_LOCAL / "horley_map.json"
GRAPHEME_MAP_PATH = RR_DIR / "taxonomy" / "grapheme_map.json"
WALWORTH_PATH = RAPANUI_LOCAL / "walworth_forms.csv"
CHANTS_PATH = RAPANUI_LOCAL / "rapanui_chants.txt"
RONGOPY_DIR = RAPANUI_LOCAL / "rongopy_rapanui"
OUT_JSON = BASE_DIR / "results.json"

VOWELS = set("aeiou")
CONSONANTS = set("ptkmnŋvhrʔ")


def load_ceipp_lines() -> list[list[str]]:
    """Load CEIPP unflagged numbered Barthel codes grouped by line."""
    uri = f"file:{ATLAS_PATH.as_posix()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        rows = con.execute(
            """
            SELECT l.id, m.code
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

    lines: list[list[str]] = []
    cur_id = None
    cur_seq: list[str] = []
    for line_id, code in rows:
        if line_id != cur_id:
            if cur_seq:
                lines.append(cur_seq)
            cur_id = line_id
            cur_seq = []
        cur_seq.append(f"{int(code):03d}")
    if cur_seq:
        lines.append(cur_seq)
    return lines


def apply_grapheme_map(lines: list[list[str]], gmap: dict, splits: bool = True, tier2: str | None = None) -> list[list[str]]:
    """Map CEIPP code lines through taxonomy/grapheme_map.json (Tier 1, optional Tier-2 canonical table).

    ``splits=False`` keeps compound codes unreduced (merge-only); ``tier2`` names the canonical
    mapping key (``tier2_canonical`` or ``tier2_canonical_with_hpq_only``)."""
    rules = {int(r["code"]): r for r in gmap["tier1"]}
    canon = gmap.get(tier2, {}) if tier2 else {}
    out = []
    for line in lines:
        mapped = []
        for tok in line:
            code = int(tok)
            rule = rules.get(code)
            if rule is None or (rule["op"] == "split" and not splits):
                gs = [f"b{code}"]
            else:
                gs = rule["graphemes"]
            mapped.extend(canon.get(g, g) for g in gs)
        out.append(mapped)
    return out


def apply_horley_map(lines: list[list[str]], horley_map: dict) -> tuple[list[list[str]], dict]:
    """Apply horley_map.json ops (precedence: ligatures > splits > merges)."""
    ligatures = {item["barthel"]: list(item["horley"]) for item in horley_map.get("ligatures", [])}
    splits = {item["barthel"]: item for item in horley_map.get("splits", [])}
    merges: dict[str, str] = {}
    for item in horley_map.get("merges", []):
        for b in item["barthel"]:
            merges[b] = item["horley"]

    stats = {"ligature_hits": 0, "split_hits": 0, "merge_hits": 0}
    out_lines: list[list[str]] = []
    for seq in lines:
        out: list[str] = []
        for idx, tok in enumerate(seq):
            if tok in ligatures:
                out.extend(ligatures[tok])
                stats["ligature_hits"] += 1
            elif tok in splits:
                spec = splits[tok]
                prev_tok = seq[idx - 1] if idx > 0 else None
                mapped = spec.get("default", tok)
                for case in spec.get("cases", []):
                    if prev_tok in case.get("prev_in", []):
                        mapped = case["horley"]
                        stats["split_hits"] += 1
                        break
                out.append(mapped)
            elif tok in merges:
                out.append(merges[tok])
                stats["merge_hits"] += 1
            else:
                out.append(tok)
        out_lines.append(out)
    return out_lines, stats


def normalize_rapanui_word(word: str) -> str:
    """Normalize a Rapa Nui word to the 10-consonant + 5-vowel phonemic inventory."""
    # Decompose accents/macrons and drop combining marks
    s = unicodedata.normalize("NFD", word.lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    # Normalize glottal stops
    s = re.sub(r"['’ʻ`ʔ]", "ʔ", s)
    # Normalize velar nasal: 'ng' -> 'ŋ', and Barthel/Polynesian 'g' -> 'ŋ'
    s = s.replace("ng", "ŋ").replace("g", "ŋ")
    # Keep only valid Rapa Nui phonemes
    s = "".join(ch for ch in s if ch in VOWELS or ch in CONSONANTS)
    return s


def syllabify_rapanui_word(word: str) -> list[str]:
    """Segment a normalized Rapa Nui word into (C)V open syllables."""
    s = normalize_rapanui_word(word)
    sylls: list[str] = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch in CONSONANTS:
            if i + 1 < n and s[i + 1] in VOWELS:
                sylls.append(ch + s[i + 1])
                i += 2
            else:
                # Stray consonant (e.g. loanword coda or orthographic artifact): skip
                i += 1
        elif ch in VOWELS:
            sylls.append(ch)
            i += 1
        else:
            i += 1
    return sylls


def load_rapanui_texts() -> tuple[list[list[str]], list[list[str]], dict]:
    """Load Rapa Nui chants & rongopy texts (deduplicated by line), returning word & CV-syllable lines."""
    raw_lines: list[str] = []
    sources_counts: dict[str, int] = {}

    def _read_lines(path: Path) -> list[str]:
        kept: list[str] = []
        for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
            ln = ln.strip()
            if not ln or ln.startswith("["):
                continue
            kept.append(ln)
        return kept

    chants_lines = _read_lines(CHANTS_PATH)
    sources_counts["rapanui_chants.txt"] = len(chants_lines)
    raw_lines.extend(chants_lines)

    for p in sorted(RONGOPY_DIR.glob("*.txt")):
        r_lines = _read_lines(p)
        sources_counts[f"rongopy/{p.name}"] = len(r_lines)
        raw_lines.extend(r_lines)

    # Deduplicate exact normalized lines (rapanui_chants.txt overlaps with rongopy/barthel.txt)
    seen: set[str] = set()
    word_lines: list[list[str]] = []
    cv_lines: list[list[str]] = []
    for ln in raw_lines:
        words = [normalize_rapanui_word(w) for w in re.findall(r"[A-Za-zÀ-ÿŋʔ'’ʻ]+", ln)]
        words = [w for w in words if w]
        if not words:
            continue
        key = " ".join(words)
        if key in seen:
            continue
        seen.add(key)
        word_lines.append(words)
        sylls: list[str] = []
        for w in words:
            sylls.extend(syllabify_rapanui_word(w))
        if sylls:
            cv_lines.append(sylls)

    meta = {
        "source_line_counts": sources_counts,
        "raw_lines_total": len(raw_lines),
        "deduplicated_lines": len(word_lines),
    }
    return word_lines, cv_lines, meta


def load_walworth_rapanui_stats() -> dict:
    """Summarize the Rapanui lexical subset of walworth_forms.csv."""
    forms: list[str] = []
    sylls: list[str] = []
    with open(WALWORTH_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("Language_ID") == "Rapanui":
                form = row.get("Form") or row.get("Value") or ""
                if form:
                    forms.append(form)
                    for w in re.findall(r"[A-Za-zÀ-ÿŋʔ'’ʻ]+", form):
                        sylls.extend(syllabify_rapanui_word(w))
    return {
        "lexical_entries": len(forms),
        "cv_tokens": len(sylls),
        "cv_types": len(set(sylls)),
    }


def _ols_slope(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den if den > 0 else 0.0


def compute_metrics(lines: list[list[str]]) -> dict:
    """Compute information-theoretic, Zipf/Heaps, and structural repetition metrics."""
    flat = [tok for seq in lines for tok in seq]
    n_tok = len(flat)
    counts = Counter(flat)
    n_types = len(counts)

    # Unigram entropy H1 (bits)
    h1 = -sum((c / n_tok) * math.log2(c / n_tok) for c in counts.values()) if n_tok else 0.0

    # Conditional bigram entropy H(X_t | X_{t-1}) within line boundaries
    bigrams: Counter[tuple[str, str]] = Counter()
    prev_counts: Counter[str] = Counter()
    adj_redup = 0
    n_bigrams = 0
    abab_hits = 0
    n_4grams = 0

    for seq in lines:
        L = len(seq)
        for i in range(L - 1):
            a, b = seq[i], seq[i + 1]
            bigrams[(a, b)] += 1
            prev_counts[a] += 1
            n_bigrams += 1
            if a == b:
                adj_redup += 1
        for i in range(L - 3):
            n_4grams += 1
            if seq[i] == seq[i + 2] and seq[i + 1] == seq[i + 3] and seq[i] != seq[i + 1]:
                abab_hits += 1

    h2_cond = 0.0
    if n_bigrams > 0:
        for (a, b), c_ab in bigrams.items():
            p_ab = c_ab / n_bigrams
            p_b_given_a = c_ab / prev_counts[a]
            h2_cond -= p_ab * math.log2(p_b_given_a)

    h2_h1_ratio = h2_cond / h1 if h1 > 0 else 0.0

    # Top-52 coverage
    top52 = sum(c for _, c in counts.most_common(52)) / n_tok if n_tok else 0.0

    # Zipf exponent: -slope of log(freq) vs log(rank)
    freqs = sorted(counts.values(), reverse=True)
    zipf_xs = [math.log(r) for r in range(1, len(freqs) + 1)]
    zipf_ys = [math.log(f) for f in freqs]
    zipf_alpha = -_ols_slope(zipf_xs, zipf_ys)

    # Heaps beta: slope of log(V(N)) vs log(N) at 50 log-spaced checkpoints
    heaps_xs: list[float] = []
    heaps_ys: list[float] = []
    if n_tok >= 20:
        checkpoints = sorted(
            {max(1, int(round(n_tok ** (k / 50.0)))) for k in range(5, 51)}
        )
        seen: set[str] = set()
        cp_idx = 0
        for idx, tok in enumerate(flat, start=1):
            seen.add(tok)
            if cp_idx < len(checkpoints) and idx == checkpoints[cp_idx]:
                heaps_xs.append(math.log(idx))
                heaps_ys.append(math.log(len(seen)))
                cp_idx += 1
    heaps_beta = _ols_slope(heaps_xs, heaps_ys)

    return {
        "tokens": n_tok,
        "types": n_types,
        "h1_bits": h1,
        "h2_cond_bits": h2_cond,
        "h2_h1_ratio": h2_h1_ratio,
        "top52_coverage": top52,
        "zipf_alpha": zipf_alpha,
        "heaps_beta": heaps_beta,
        "adj_redup_rate": adj_redup / n_bigrams if n_bigrams else 0.0,
        "abab_rate": abab_hits / n_4grams if n_4grams else 0.0,
    }


def compute_shuffled_control(lines: list[list[str]], seed: int = 42, n_shuffles: int = 20) -> dict:
    """Shuffle tokens globally while preserving line lengths, averaged over n_shuffles."""
    rng = random.Random(seed)
    lengths = [len(seq) for seq in lines]
    flat = [tok for seq in lines for tok in seq]
    acc: dict[str, list[float]] = {}
    for _ in range(n_shuffles):
        perm = list(flat)
        rng.shuffle(perm)
        shuf_lines: list[list[str]] = []
        pos = 0
        for L in lengths:
            shuf_lines.append(perm[pos : pos + L])
            pos += L
        m = compute_metrics(shuf_lines)
        for k, v in m.items():
            acc.setdefault(k, []).append(float(v))
    return {k: sum(vs) / len(vs) for k, vs in acc.items()}


def main() -> int:
    ceipp_lines = load_ceipp_lines()
    horley_map = json.loads(HORLEY_MAP_PATH.read_text(encoding="utf-8"))
    horley_lines, horley_stats = apply_horley_map(ceipp_lines, horley_map)
    rn_word_lines, rn_cv_lines, rn_meta = load_rapanui_texts()
    walworth_stats = load_walworth_rapanui_stats()

    streams = [
        ("1. Rongorongo CEIPP (raw Barthel)", compute_metrics(ceipp_lines)),
        ("2. Rongorongo CEIPP (horley_map)", compute_metrics(horley_lines)),
        ("3. Rapa Nui CV syllables", compute_metrics(rn_cv_lines)),
        ("4. Rapa Nui words", compute_metrics(rn_word_lines)),
        ("5. Control A: Shuffled CEIPP (20x)", compute_shuffled_control(ceipp_lines, seed=42, n_shuffles=20)),
        ("6. Control B: Shuffled Rapa Nui CV (20x)", compute_shuffled_control(rn_cv_lines, seed=42, n_shuffles=20)),
    ]
    gmap = json.loads(GRAPHEME_MAP_PATH.read_text(encoding="utf-8")) if GRAPHEME_MAP_PATH.exists() else None
    if gmap:
        t1m = apply_grapheme_map(ceipp_lines, gmap, splits=False)
        t1 = apply_grapheme_map(ceipp_lines, gmap)
        t12 = apply_grapheme_map(ceipp_lines, gmap, tier2="tier2_canonical")
        streams += [
            ("7. CEIPP grapheme_map Tier 1 merge-only", compute_metrics(t1m)),
            ("8. CEIPP grapheme_map Tier 1", compute_metrics(t1)),
            ("9. CEIPP grapheme_map Tier 1+2", compute_metrics(t12)),
            ("10. Control C: Shuffled Tier 1 (20x)", compute_shuffled_control(t1, seed=42, n_shuffles=20)),
        ]

    output = {
        "meta": {
            "ceipp_lines": len(ceipp_lines),
            "horley_map_status": horley_map.get("_meta", {}).get("STATUS", "unknown"),
            "horley_op_hits": horley_stats,
            "grapheme_map_version": gmap.get("version") if gmap else None,
            "rapanui_corpus": rn_meta,
            "walworth_rapanui": walworth_stats,
            "shuffle_seed": 42,
            "shuffle_trials": 20,
        },
        "streams": {name: metrics for name, metrics in streams},
    }
    OUT_JSON.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Print formatted table
    header = (
        f"{'Stream':42s} {'Tokens':>6s} {'Types':>5s} {'H1':>6s} {'H2|1':>6s} "
        f"{'H2/H1':>6s} {'Top52':>6s} {'Zipf':>6s} {'Heaps':>6s} {'Redup':>7s} {'ABAB':>7s}"
    )
    print(header)
    print("-" * len(header))
    for name, m in streams:
        print(
            f"{name:42s} {int(round(m['tokens'])):6d} {int(round(m['types'])):5d} "
            f"{m['h1_bits']:6.3f} {m['h2_cond_bits']:6.3f} {m['h2_h1_ratio']:6.3f} "
            f"{m['top52_coverage']*100:5.1f}% {m['zipf_alpha']:6.3f} {m['heaps_beta']:6.3f} "
            f"{m['adj_redup_rate']*100:6.2f}% {m['abab_rate']*100:6.2f}%"
        )
    print()
    print(f"Walworth Rapanui lexical subset: {walworth_stats}")
    print(f"Horley op hits: {horley_stats}")
    print(f"Rapa Nui corpus meta: {rn_meta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
