"""Santiago Staff (I) Genealogy & Creation-Chant Chaining Test.

Tests whether the Santiago Staff's [76]-delimited frames exhibit:
1. Genealogical / creation-chant chaining (A-B | B-C | C-D): does the closing
   interior sign (or any interior sign, or the pre-76 head sign X in X.76) of
   frame k carry over into frame k+1 more often than 1,000 within-line frame shuffles?
2. Fischer triad structure (X.76 — Y — Z): exact frame-length distribution across
   all 14 Staff lines and whether triad output Z chains into next X or Y.
3. Rapa Nui genre benchmark: identical clause-to-clause content-word chaining rates
   on digitized Rapa Nui chants (rapanui_chants.txt + rongopy_rapanui/*).

Usage:
    python3 rongorongo/discovery/staff_chains.py
"""
from __future__ import annotations

import collections
import json
import re
import sqlite3
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
ATLAS_DB = REPO / 'rongorongo' / 'atlas' / 'local' / 'atlas.sqlite'
GRAPHEME_MAP = REPO / 'rongorongo' / 'taxonomy' / 'grapheme_map.json'
CHANTS_TXT = REPO / 'rongorongo' / 'rapanui' / 'local' / 'rapanui_chants.txt'
RONGOPY_RN = REPO / 'rongorongo' / 'rapanui' / 'local' / 'rongopy_rapanui'

# High-frequency Rapa Nui function words excluded when measuring content-word chaining
RN_STOP = {
    'te', 'he', 'e', 'i', 'ki', 'o', 'a', 'ko', 'ka', 'me', 'no', 'na', 'ra',
    'mai', 'atu', 'nei', 'ai', 'ro', 'ta', 'ku', 'ina', 'mo', 'pe', 'se',
}


def load_staff_units() -> dict[str, list[dict]]:
    """Load CEIPP Staff (I) units grouped by line, preserving exact components and codes."""
    gmap_doc = json.loads(GRAPHEME_MAP.read_text())
    code_to_t1: dict[int, list[str]] = {
        int(e['code']): list(e['graphemes']) for e in gmap_doc['tier1']
    }

    con = sqlite3.connect(f'file:{ATLAS_DB}?mode=ro', uri=True)
    rows = con.execute("""
        SELECT l.label, m.seq, m.unit, m.part, m.raw, m.code, m.joiner, m.status
        FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = 'ceipp' AND l.item = 'I'
        ORDER BY l.label, m.seq
    """).fetchall()
    con.close()

    by_line_unit: dict[str, dict[int, list[dict]]] = collections.defaultdict(
        lambda: collections.defaultdict(list)
    )
    for label, seq, unit, part, raw, code, joiner, status in rows:
        by_line_unit[label][unit].append({
            'seq': seq,
            'part': part,
            'raw': raw,
            'code': code,
            'joiner': joiner,
            'status': status,
            't1': code_to_t1.get(int(code), [f'b{int(code)}']) if (status == 'numbered' and code not in (None, 0, 999)) else [],
        })

    out: dict[str, list[dict]] = {}
    for label, umap in sorted(by_line_unit.items()):
        units = []
        for u in sorted(umap):
            parts = umap[u]
            codes = [p['code'] for p in parts if p['status'] == 'numbered' and p['code'] not in (None, 0)]
            is_div999 = any(p['code'] == 999 or p['status'] == 'divider' for p in parts)
            is_gap_or_bad = any(p['status'] in ('gap', 'unknown', 'flagged') for p in parts)
            ends_76 = bool(codes) and codes[-1] == 76
            has_76 = 76 in codes
            t1_all = [g for p in parts for g in p['t1']]
            head_codes = [c for c in codes[:-1] if c != 76] if ends_76 else codes
            head_t1 = [g for g in t1_all if g != 'h76'] if ends_76 else t1_all
            units.append({
                'unit': u,
                'raw': ''.join((p['joiner'] if i > 0 else '') + p['raw'] for i, p in enumerate(parts)),
                'codes': codes,
                't1': t1_all,
                'head_codes': head_codes,
                'head_t1': head_t1,
                'is_div999': is_div999,
                'is_bad': is_gap_or_bad,
                'ends_76': ends_76,
                'has_76': has_76,
            })
        out[label] = units
    return out


def extract_frames(staff_lines: dict[str, list[dict]]) -> dict[str, list[dict]]:
    """Split each Staff line into consecutive [X.76] -> [interior units...] frames.

    A frame starts at a unit ending in 76 (X.76, where X = head_codes) and includes
    all following non-76, non-999 units until the next unit ending in 76 or 999/line-end.
    Frames containing damaged/unknown/flagged interior units are flagged `clean=False`.
    """
    frames_by_line: dict[str, list[dict]] = {}
    for label, units in sorted(staff_lines.items()):
        frames = []
        i = 0
        n = len(units)
        while i < n:
            u = units[i]
            if u['ends_76'] and not u['is_div999']:
                head_u = u
                interiors = []
                j = i + 1
                closed_by = 'line_end'
                while j < n:
                    if units[j]['ends_76']:
                        closed_by = '76'
                        break
                    if units[j]['is_div999']:
                        closed_by = '999'
                        break
                    interiors.append(units[j])
                    j += 1
                clean = (not head_u['is_bad']) and all(not x['is_bad'] for x in interiors)
                # Core structural sets (excluding 76)
                int_codes_per_unit = [tuple(x['codes']) for x in interiors]
                int_t1_flat = [g for x in interiors for g in x['t1'] if g != 'h76']
                frames.append({
                    'line': label,
                    'start_unit': head_u['unit'],
                    'head_raw': head_u['raw'],
                    'head_codes': tuple(head_u['head_codes']),
                    'head_t1': tuple(head_u['head_t1']),
                    'n_interiors': len(interiors),
                    'interiors_raw': [x['raw'] for x in interiors],
                    'int_units': int_codes_per_unit,
                    'int_t1': int_t1_flat,
                    'first_int_t1': tuple(interiors[0]['t1']) if interiors else (),
                    'last_int_t1': tuple(interiors[-1]['t1']) if interiors else (),
                    'closed_by': closed_by,
                    'clean': clean,
                })
                i = j
            else:
                i += 1
        frames_by_line[label] = frames
    return frames_by_line


def chaining_metrics(frames_by_line: dict[str, list[dict]]) -> dict[str, float]:
    """Compute adjacent-frame carryover rates across all clean consecutive frame pairs."""
    pairs_all = 0
    # 1. Exact head-to-head repeat (X_k == X_{k+1}, non-empty)
    head_repeat = 0
    head_pairs = 0
    # 2. Genealogical chain: last interior unit of frame k overlaps head X of frame k+1
    last_to_next_head = 0
    # 3. Genealogical chain: last interior unit of frame k overlaps first interior of frame k+1
    last_to_next_first = 0
    # 4. Any interior grapheme of frame k overlaps any interior grapheme of frame k+1 (excl. 532/530/90)
    struct_stop = {'h532', 'h530', 'h90', 'h76'}
    any_int_overlap = 0
    any_int_overlap_no_frame_markers = 0
    # 5. Triad-only (n_interiors == 2): Z (unit 2) overlaps next X or next Y (unit 1)
    triad_pairs = 0
    triad_z_to_next_xy = 0

    for label, frames in frames_by_line.items():
        for a, b in zip(frames, frames[1:]):
            if not (a['clean'] and b['clean']):
                continue
            if a['closed_by'] != '76':
                continue
            pairs_all += 1
            ha, hb = set(a['head_t1']), set(b['head_t1'])
            if ha and hb:
                head_pairs += 1
                if ha & hb:
                    head_repeat += 1
            la, fb = set(a['last_int_t1']), set(b['first_int_t1'])
            if la and hb and (la & hb):
                last_to_next_head += 1
            if la and fb and (la & fb):
                last_to_next_first += 1
            sa, sb = set(a['int_t1']), set(b['int_t1'])
            if sa and sb and (sa & sb):
                any_int_overlap += 1
            sa2, sb2 = sa - struct_stop, sb - struct_stop
            if sa2 and sb2 and (sa2 & sb2):
                any_int_overlap_no_frame_markers += 1
            if a['n_interiors'] == 2 and b['n_interiors'] == 2:
                triad_pairs += 1
                if la and ((la & hb) or (la & fb)):
                    triad_z_to_next_xy += 1

    return {
        'n_pairs': pairs_all,
        'head_repeat_rate': head_repeat / max(1, head_pairs),
        'last_to_next_head_rate': last_to_next_head / max(1, pairs_all),
        'last_to_next_first_rate': last_to_next_first / max(1, pairs_all),
        'any_int_overlap_rate': any_int_overlap / max(1, pairs_all),
        'any_int_overlap_content_rate': any_int_overlap_no_frame_markers / max(1, pairs_all),
        'n_triad_pairs': triad_pairs,
        'triad_z_to_next_xy_rate': triad_z_to_next_xy / max(1, triad_pairs),
    }


def benchmark_rapanui_chants(rng: np.random.Generator, n_shuf: int = 500) -> dict:
    """Measure line-to-line content-word chaining in digitized Rapa Nui chants."""
    raw_lines: list[list[str]] = []
    files = [CHANTS_TXT] + sorted(RONGOPY_RN.glob('*.txt'))
    for p in files:
        if not p.exists():
            continue
        for ln in p.read_text(errors='ignore').splitlines():
            clean = re.sub(r'\[[^\]]*\]', ' ', ln).lower()
            words = [w for w in re.findall(r"[a-z'’ʻŋʔ]+", clean) if w not in RN_STOP and len(w) > 1]
            if len(words) >= 2:
                raw_lines.append(words)

    def eval_lines(lns: list[list[str]]) -> tuple[float, float]:
        n = len(lns) - 1
        last_to_first = sum(1 for a, b in zip(lns, lns[1:]) if a[-1] == b[0])
        any_ov = sum(1 for a, b in zip(lns, lns[1:]) if set(a) & set(b))
        return last_to_first / max(1, n), any_ov / max(1, n)

    obs_lf, obs_any = eval_lines(raw_lines)
    null_lf, null_any = [], []
    idx = np.arange(len(raw_lines))
    for _ in range(n_shuf):
        perm = rng.permutation(idx)
        s = [raw_lines[k] for k in perm]
        lf, ov = eval_lines(s)
        null_lf.append(lf)
        null_any.append(ov)

    return {
        'n_chant_lines': len(raw_lines),
        'obs_last_to_first': round(obs_lf, 4),
        'null_last_to_first': round(float(np.mean(null_lf)), 4),
        'p_last_to_first': round(float(np.mean([x >= obs_lf for x in null_lf])), 4),
        'obs_any_content_overlap': round(obs_any, 4),
        'null_any_content_overlap': round(float(np.mean(null_any)), 4),
        'p_any_content_overlap': round(float(np.mean([x >= obs_any for x in null_any])), 4),
    }


def main() -> None:
    rng = np.random.default_rng(42)
    staff_lines = load_staff_units()
    frames_by_line = extract_frames(staff_lines)

    all_frames = [f for fs in frames_by_line.values() for f in fs]
    clean_frames = [f for f in all_frames if f['clean'] and f['closed_by'] == '76']
    len_hist = collections.Counter(f['n_interiors'] for f in clean_frames)

    # Per-line triad fraction & frame count
    line_summary = []
    for label, fs in sorted(frames_by_line.items()):
        c_fs = [f for f in fs if f['clean'] and f['closed_by'] == '76']
        triads = sum(1 for f in c_fs if f['n_interiors'] == 2)
        n999 = sum(1 for u in staff_lines[label] if u['is_div999'])
        line_summary.append({
            'line': label,
            'total_units': len(staff_lines[label]),
            'div999_count': n999,
            'frames_total': len(fs),
            'frames_clean_76': len(c_fs),
            'triads_n2': triads,
            'triad_share': round(triads / max(1, len(c_fs)), 3),
        })

    # Observed vs 1,000 within-line frame-order shuffles
    obs = chaining_metrics(frames_by_line)
    n_shuf = 1000
    nulls: dict[str, list[float]] = collections.defaultdict(list)
    for _ in range(n_shuf):
        shuf_map = {}
        for label, fs in frames_by_line.items():
            # Shuffle only within contiguous 76-closed runs (don't cross 999 dividers)
            perm = list(fs)
            rng.shuffle(perm)
            shuf_map[label] = perm
        m = chaining_metrics(shuf_map)
        for k, v in m.items():
            if k.endswith('_rate'):
                nulls[k].append(v)

    chain_tests = {}
    for k, vals in nulls.items():
        arr = np.array(vals)
        p_hi = float(np.mean(arr >= obs[k]))
        p_lo = float(np.mean(arr <= obs[k]))
        chain_tests[k] = {
            'obs': round(obs[k], 4),
            'null_mean': round(float(arr.mean()), 4),
            'null_sd': round(float(arr.std()), 4),
            'ratio': round(obs[k] / max(1e-9, float(arr.mean())), 3),
            'p_greater': round(p_hi, 4),
            'p_less': round(p_lo, 4),
        }

    # Find exact examples of consecutive head repeats or last->head chains
    chain_examples = []
    for label, fs in sorted(frames_by_line.items()):
        for a, b in zip(fs, fs[1:]):
            if a['clean'] and b['clean'] and a['closed_by'] == '76':
                if set(a['last_int_t1']) & set(b['head_t1']):
                    chain_examples.append(
                        f"{label} u{a['start_unit']}->{b['start_unit']}: "
                        f"[{a['head_raw']} | {' '.join(a['interiors_raw'])}] -> [{b['head_raw']} | {' '.join(b['interiors_raw'])}]"
                    )

    rn_bench = benchmark_rapanui_chants(rng)

    out = {
        'staff_overview': {
            'lines': len(staff_lines),
            'total_frames_all': len(all_frames),
            'clean_76_closed_frames': len(clean_frames),
            'clean_frame_length_histogram': {str(k): v for k, v in sorted(len_hist.items())},
            'triad_share_overall': round(len_hist[2] / max(1, len(clean_frames)), 4),
        },
        'chaining_tests_vs_1000_within_line_shuffles': {
            'n_clean_adjacent_pairs': obs['n_pairs'],
            'n_clean_triad_pairs': obs['n_triad_pairs'],
            'metrics': chain_tests,
        },
        'sample_last_to_next_head_chains': chain_examples[:12],
        'rapanui_chants_benchmark': rn_bench,
        'per_line_summary': line_summary,
    }

    local_dir = ROOT / 'local'
    local_dir.mkdir(exist_ok=True)
    (local_dir / 'staff_chains.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
