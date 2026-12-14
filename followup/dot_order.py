"""Exploratory cross-family dot-order tests, run python3 followup/dot_order.py."""
import json
from math import comb
from collections import Counter, defaultdict
from pathlib import Path

from check import family, parse, read

# Drop entire lines of the seed passages, including truncated Qr1.
DROP = set('Bv12 Gr2 Kr3 Ra5 Ev6 Hv12 Pr1 Hr1 Qr1'.split())
# Types previously matched in the scratch flattened or whole-unit flank scans
# (complete this exclusion below programmatically, even at width one).
D = read('rongorongo/snapshot/ga_lstm/tablets/tablets.json')


def examples():
    for lines in D.values():
        for line, s in lines.items():
            raw = s.split('-')
            parsed = [parse(x) if ':' not in x else () for x in raw]
            flat, off = [], []
            for token in parsed:
                off.append(len(flat))
                flat.extend(token or [None])
            for i, p in enumerate(parsed):
                if len(p) == 2:
                    m, pair = 1, p
                elif len(p) == 1 and i+1 < len(raw) and len(parsed[i+1]) == 1:
                    m, pair = 2, p + parsed[i+1]
                else:
                    continue
                j = off[i]
                yield (line, i, '-'.join(raw[i:i+m]), m, pair,
                       tuple(flat[max(0, j-3):j]), tuple(flat[j+2:j+5]))


rows = list(examples())
seen = defaultdict(set)
for line, i, text, m, pair, left, right in rows:
    if left and right and left[-1] and right[0]:
        seen[tuple(sorted(pair)), left[-1], right[0]].add(m)
familiar = {p for (p, a, b), kinds in seen.items() if len(kinds) == 2}
familiar.update({(1,9), (5,9), (1,5), (600,700), (400,700)})
rows = [x for x in rows if x[0] not in DROP]


def context(k, outside):
    # A masked target must have two adjacent singletons. Only flanks are matched.
    # Collapse contexts and decline ambiguous targets or contradictory donors.
    by_ctx = defaultdict(list)
    for line, i, text, m, pair, left, right in rows:
        flank = left[-k:] + right[:k]
        if len(flank) == 2*k and all(flank):
            by_ctx[flank].append((line, i, text, m, pair))
    output = []
    for flank, hits in by_ctx.items():
        aligned = [(c, s) for c in hits if c[3] == 1 for s in hits if s[3] == 2
                   and c[0] != s[0] and (not outside or family(c[0]) != family(s[0]))]
        if not aligned:
            continue
        pairs = {(c[4], s[4]) for c, s in aligned}
        if len(pairs) > 1:
            result = 'ambiguous'
        else:
            a, b = pairs.pop()
            result = ('tie' if a == b == b[::-1] else 'direct' if a == b else
                      'reverse' if a == b[::-1] else 'other')
        output.append(dict(flank=flank, result=result, hits=aligned))
    return output


def order():
    # Known component membership only. Vote by unordered type, require unanimous
    # directions among eligible witnesses to avoid a repeated formula dominating.
    types = defaultdict(lambda: [defaultdict(Counter), defaultdict(Counter)])
    for line, i, text, m, pair, left, right in rows:
        key = tuple(sorted(pair))
        if key in familiar or key[0] == key[1]:
            continue
        types[key][m-1][family(line)][pair == key] += 1
    result = []
    for key, (compact, split) in sorted(types.items()):
        edges = [(a,b) for a in compact for b in split if a != b]
        if not edges:
            continue
        x = {d for a,b in edges for d in compact[a]}
        y = {d for a,b in edges for d in split[b]}
        label = 'ambiguous' if len(x)>1 or len(y)>1 else (
            'direct' if x == y else 'reverse')
        # All cross-family pairings, equal weight per family edge then per type.
        def ascending(counter):
            return counter[True] / sum(counter.values())
        shares = [(ascending(compact[a]), ascending(split[b])) for a,b in edges]
        rate = sum(a*b+(1-a)*(1-b) for a,b in shares)/len(shares)
        result.append(dict(pair=key, result=label, compact=compact, split=split,
                           agreement=rate, split_ascending=list(y), compact_ascending=list(x)))
    return result


data = {'excluded_lines': sorted(DROP), 'excluded_order_types': sorted(familiar),
        'fresh_order': order()}
for width in (2, 3):
    for outside in (False, True):
        data[f'flank{width}_{"outside" if outside else "other_line"}'] = context(width, outside)
for k, tests in list(data.items())[2:]:
    print(k, len(tests), Counter(r['result'] for r in tests))
# Permute orientation among unambiguous types preserving marginal frequencies.
# Descriptive calibration only as types can share signs and passages.
unanimous = [r for r in data['fresh_order'] if r['result'] != 'ambiguous']
n = len(unanimous)
a = sum(r['compact_ascending'][0] for r in unanimous)
b = sum(r['split_ascending'][0] for r in unanimous)
hits = sum(r['result'] == 'direct' for r in unanimous)
stats = dict(unanimous=n, direct=hits, shuffled_expected=(a*b+(n-a)*(n-b))/n,
             upper_tail=sum(comb(a,x)*comb(n-a,b-x) for x in range(min(a,b)+1)
                            if n-a-b+2*x >= hits)/comb(n,b),
             all_type_agreement=sum(r['agreement'] for r in data['fresh_order'])/len(data['fresh_order']))
print(stats)
data['calibration'] = stats
Path(__file__).with_suffix('.json').write_text(json.dumps(data, indent=1) + '\n')
