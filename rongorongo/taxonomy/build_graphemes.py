"""Build the audited, versioned allograph-reduction table rongorongo/taxonomy/grapheme_map.json.

Raw Barthel codes are never modified: the map is an additive layer keyed by the integer
Barthel base code (``marks.code``).

Tier 1 ``published_horley``
    Deterministic equivalences from rongopy's ``horley_encoding.py`` (Horley's grapheme
    encoding as transcribed by J. G. Gregorio de Souza; GPL-3.0). The file is parsed as data
    with ``ast.literal_eval``; it is never imported or executed. Each base-code key yields one
    rule:
      identity    value == key                     -> grapheme ``h<key>``
      merge       single other value               -> grapheme ``h<value>``
      split       several values, all resolved     -> grapheme sequence ``h<v1> h<v2> ...``
      unresolved  value contains ``?`` or is empty -> keep ``b<code>`` (no reduction)
    Barthel codes that occur in CEIPP but are absent from the encoding are ``unlisted`` and also
    keep ``b<code>``. Keys carrying a letter suffix (``1v``, ``2a``...) cannot be addressed from
    ``marks.code`` and are listed under ``suffix_keys_not_applied``.

Tier 2 ``empirical_parallel``
    Flanked 1-to-1 substitutions (``M [X/Y] M``) from ``rongorongo/parallels/align.py``
    with ``count >= 2`` over ``>= 2`` distinct object pairs, applied *after* Tier 1 to
    single-grapheme outcomes by union-find. Rules whose object pairs all lie inside
    ``{H, P, Q}`` (one witness family) are kept but flagged ``hpq_only`` and are excluded
    from the default Tier 1+2 stream.

Usage:
    python3 rongorongo/parallels/align.py      # writes parallels/local/alignments.json
    python3 rongorongo/taxonomy/build_graphemes.py
"""
from __future__ import annotations

import ast
import collections
import hashlib
import json
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RR = ROOT.parent
HORLEY_PATH = RR / 'rapanui' / 'local' / 'horley_encoding.py'
HORLEY_SNAPSHOT = RR / 'snapshot' / 'horley_encoding.py'
HORLEY_URL = 'https://raw.githubusercontent.com/jgregoriods/rongopy/master/horley_encoding.py'
ALIGNMENTS = RR / 'parallels' / 'local' / 'alignments.json'
ATLAS = RR / 'atlas' / 'local' / 'atlas.sqlite'
OUT = ROOT / 'grapheme_map.json'
VERSION = '1.0.0'
HPQ = {'H', 'P', 'Q'}
MIN_COUNT = 2
MIN_OBJECT_PAIRS = 2


def parse_horley(src: str) -> dict[str, str]:
    """Return the ``horley_encoding`` dict from source text without executing it."""
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', None) == 'horley_encoding' for t in node.targets):
            value = ast.literal_eval(node.value)
            if not isinstance(value, dict):
                raise ValueError('horley_encoding is not a dict')
            return {str(k): str(v) for k, v in value.items()}
    raise ValueError('horley_encoding assignment not found')


def tier1_rules(encoding: dict[str, str]) -> tuple[dict[int, dict], list[str]]:
    """Classify every purely numeric key into identity/merge/split/unresolved rules."""
    rules: dict[int, dict] = {}
    suffix_keys = []
    for key, value in encoding.items():
        if not key.isdigit():
            suffix_keys.append(key)
            continue
        code = int(key)
        parts = value.split()
        if not parts or any('?' in p for p in parts):
            op, graphemes = 'unresolved', [f'b{code}']
        elif len(parts) == 1 and parts[0] == key:
            op, graphemes = 'identity', [f'h{key}']
        elif len(parts) == 1:
            op, graphemes = 'merge', [f'h{parts[0]}']
        else:
            op, graphemes = 'split', [f'h{p}' for p in parts]
        rules[code] = {
            'code': code,
            'tier': 'published_horley',
            'op': op,
            'graphemes': graphemes,
            'horley_value': value,
            'provenance': f"rongopy horley_encoding.py key '{key}' -> '{value}'",
        }
    return rules, sorted(suffix_keys, key=lambda k: (int(re.match(r'\d+', k)[0]), k))


def map_tier1(code: int, rules: dict[int, dict], splits: bool = True) -> list[str]:
    rule = rules.get(code)
    if not rule or (rule['op'] == 'split' and not splits):
        return [f'b{code}']
    return list(rule['graphemes'])


def apply_lines(lines: list[list[int]], rules: dict[int, dict], tier2: dict[str, str] | None = None,
                splits: bool = True) -> list[list[str]]:
    """Map lines of integer codes to grapheme labels (Tier 1, then optional Tier-2 canonicalisation).

    ``splits=False`` gives the merge-only variant: compound decompositions are not applied."""
    out = []
    for line in lines:
        mapped = []
        for code in line:
            for g in map_tier1(code, rules, splits):
                mapped.append(tier2.get(g, g) if tier2 else g)
        out.append(mapped)
    return out


def tier2_rules(substitutions: list[dict], rules: dict[int, dict], freq: collections.Counter) -> list[dict]:
    """Select flanked substitutions meeting the support threshold; tag HPQ-only pairs."""
    selected = []
    for s in substitutions:
        pairs = s['object_pairs']
        if s['count'] < MIN_COUNT or len(pairs) < MIN_OBJECT_PAIRS:
            continue
        ga, gb = map_tier1(s['code_a'], rules), map_tier1(s['code_b'], rules)
        objects = {o for p in pairs for o in p.split('-')}
        status = 'applied'
        if len(ga) != 1 or len(gb) != 1:
            status = 'skipped_split'
        elif ga == gb:
            status = 'already_merged_by_tier1'
        selected.append({
            'code_a': s['code_a'], 'code_b': s['code_b'],
            'grapheme_a': '+'.join(ga), 'grapheme_b': '+'.join(gb),
            'tier': 'empirical_parallel',
            'count': s['count'], 'object_pairs': pairs,
            'hpq_only': objects <= HPQ,
            'barthel_visual_cosine': s.get('barthel_visual_cosine'),
            'status': status,
            'provenance': f"parallels/align.py flanked substitution {s['code_a']}/{s['code_b']} "
                          f"x{s['count']} over {', '.join(pairs)}",
        })
    return selected


def canonicalise(rules2: list[dict], freq: collections.Counter, include_hpq: bool) -> dict[str, str]:
    """Union-find over applicable Tier-2 rules; representative = most frequent grapheme (then label)."""
    parent: dict[str, str] = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r in rules2:
        if r['status'] != 'applied' or (r['hpq_only'] and not include_hpq):
            continue
        a, b = find(r['grapheme_a']), find(r['grapheme_b'])
        if a != b:
            parent[a] = b
    groups = collections.defaultdict(list)
    for g in list(parent):
        groups[find(g)].append(g)
    mapping = {}
    for members in groups.values():
        rep = min(members, key=lambda g: (-freq[g], g))
        for g in members:
            if g != rep:
                mapping[g] = rep
    return mapping


def load_ceipp_lines(path: Path = ATLAS) -> list[list[int]]:
    """Same selection as typology/analyze.py stream 1 (CEIPP numbered, code <> 0)."""
    con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    rows = con.execute("""SELECT l.id, m.code FROM marks m JOIN lines l ON m.line = l.id
        WHERE l.edition = 'ceipp' AND m.status = 'numbered' AND m.code IS NOT NULL AND m.code <> 0
        ORDER BY l.item, l.label, m.seq""").fetchall()
    con.close()
    lines = collections.OrderedDict()
    for line_id, code in rows:
        lines.setdefault(line_id, []).append(int(code))
    return list(lines.values())


def inventory(lines: list[list]) -> dict:
    c = collections.Counter(x for line in lines for x in line)
    total = sum(c.values())
    return {'tokens': total, 'types': len(c),
            'top52_coverage': round(sum(n for _, n in c.most_common(52)) / total, 4) if total else 0.0}


def main() -> None:
    src_path = HORLEY_PATH if HORLEY_PATH.exists() else HORLEY_SNAPSHOT
    blob = src_path.read_bytes()
    encoding = parse_horley(blob.decode('utf-8'))
    rules, suffix_keys = tier1_rules(encoding)

    lines = load_ceipp_lines()
    raw_freq = collections.Counter(c for line in lines for c in line)
    for code in sorted(raw_freq):
        if code not in rules:
            rules[code] = {'code': code, 'tier': 'published_horley', 'op': 'unlisted',
                           'graphemes': [f'b{code}'], 'horley_value': None,
                           'provenance': 'Barthel code absent from horley_encoding.py; kept unreduced'}
    t1_lines = apply_lines(lines, rules)
    g_freq = collections.Counter(g for line in t1_lines for g in line)

    align = json.loads(ALIGNMENTS.read_text())
    if 'all_substitutions' not in align:
        raise SystemExit('Re-run rongorongo/parallels/align.py (all_substitutions missing)')
    rules2 = tier2_rules(align['all_substitutions'], rules, g_freq)
    canon_strict = canonicalise(rules2, g_freq, include_hpq=False)
    canon_all = canonicalise(rules2, g_freq, include_hpq=True)

    ops = collections.Counter(r['op'] for r in rules.values())
    ops_attested = collections.Counter(rules[c]['op'] for c in raw_freq)
    tok_attested = collections.Counter()
    for c, n in raw_freq.items():
        tok_attested[rules[c]['op']] += n
    raw_inv = inventory(lines)
    t1_inv = inventory(t1_lines)
    t1m_inv = inventory(apply_lines(lines, rules, splits=False))
    t12_inv = inventory(apply_lines(lines, rules, canon_strict))
    t12h_inv = inventory(apply_lines(lines, rules, canon_all))

    doc = {
        'version': VERSION,
        'description': 'Additive allograph-reduction layer over integer Barthel base codes (marks.code). '
                       'Raw codes are never modified. Labels: h<N> = Horley grapheme, b<N> = unreduced Barthel code.',
        'sources': {
            'published_horley': {
                'file': str(src_path.relative_to(RR.parent)), 'url': HORLEY_URL,
                'sha256': hashlib.sha256(blob).hexdigest(),
                'license': 'GPL-3.0 (jgregoriods/rongopy); parsed as data via ast.literal_eval',
                'keys': len(encoding),
            },
            'empirical_parallel': {
                'file': 'rongorongo/parallels/local/alignments.json (generated by parallels/align.py)',
                'aligned_line_pairs': align['aligned_line_pairs'],
                'flanked_substitutions': align['total_flanked_substitutions'],
                'distinct_pairs': align['distinct_substitution_pairs'],
                'threshold': f'count >= {MIN_COUNT} and >= {MIN_OBJECT_PAIRS} distinct object pairs',
            },
        },
        'summary': {
            'tier1_rules_by_op': dict(sorted(ops.items())),
            'ceipp_codes_by_op': dict(sorted(ops_attested.items())),
            'ceipp_tokens_by_op': dict(sorted(tok_attested.items())),
            'suffix_keys_not_applied': suffix_keys,
            'tier2_rules': len(rules2),
            'tier2_status': dict(sorted(collections.Counter(
                r['status'] + ('_hpq_only' if r['hpq_only'] else '') for r in rules2).items())),
            'ceipp_raw': raw_inv,
            'ceipp_tier1_merge_only': t1m_inv,
            'ceipp_tier1': t1_inv,
            'ceipp_tier1_2': t12_inv,
            'ceipp_tier1_2_with_hpq_only': t12h_inv,
        },
        'tier1': [rules[c] for c in sorted(rules)],
        'tier2': rules2,
        'tier2_canonical': canon_strict,
        'tier2_canonical_with_hpq_only': canon_all,
    }
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Wrote {OUT.relative_to(RR.parent)} ({OUT.stat().st_size} bytes)')
    for k in ('ceipp_raw', 'ceipp_tier1_merge_only', 'ceipp_tier1', 'ceipp_tier1_2', 'ceipp_tier1_2_with_hpq_only'):
        print(f'  {k:28s} {doc["summary"][k]}')
    print('  tier1 ops (all keys):', doc['summary']['tier1_rules_by_op'])
    print('  tier1 ops (CEIPP codes):', doc['summary']['ceipp_codes_by_op'])
    print('  tier2:', doc['summary']['tier2_status'])


if __name__ == '__main__':
    main()
