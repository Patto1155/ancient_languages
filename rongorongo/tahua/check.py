"""Offline Tahua comparison. No changes to source editions."""
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path
import json
import re
import sqlite3

ATLAS = Path(__file__).resolve().parents[1] / 'atlas'


def gaps(a, b):
    """All distinct longer-side skips on optimal unit-cost edit paths.

    A pair (i,j) skips b[j-1] after consuming i components of a.
    """
    @cache
    def solve(i, j):
        if not i:
            return j, {tuple((0, k) for k in range(1, j+1))}
        if not j:
            return i, {()}
        x, y, z = solve(i-1, j), solve(i, j-1), solve(i-1, j-1)
        costs = x[0]+1, y[0]+1, z[0]+(a[i-1] != b[j-1])
        best = min(costs)
        paths = set()
        if best == costs[0]:
            paths.update(x[1])
        if best == costs[1]:
            paths.update(p + ((i, j),) for p in y[1])
        if best == costs[2]:
            paths.update(z[1])
        return best, paths

    return solve(len(a), len(b))


def baseline(positions, count, spread):
    """Count subsets whose successive distances from zero have range <= spread."""
    # Condition on the minimum step, requiring it to occur at least once.
    total = 0
    for low in range(1, max(positions)//count + 1):
        states = Counter({(0, False): 1})
        for _ in range(count):
            nxt = Counter()
            for (x, seen), n in states.items():
                for step in range(low, low+spread+1):
                    if x+step in positions:
                        nxt[x+step, seen or step == low] += n
            states = nxt
        total += sum(n for (_, seen), n in states.items() if seen)
    return total, comb(len(positions), count)


def main():
    source = next(s for s in json.loads((ATLAS/'sources.json').read_text())
                  if s['id'] == 'ceipp-A')
    data = (ATLAS/'local/a.html').read_bytes()
    assert sha256(data).hexdigest() == source['sha256']
    db = sqlite3.connect((ATLAS/'local/atlas.sqlite').as_uri()+'?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    lines = defaultdict(list)
    for row in db.execute('SELECT line,seq,raw,joiner,code,status FROM marks ORDER BY line,seq'):
        lines[row['line']].append(row)
    ce = {l.split('/')[1]: a for l, a in lines.items() if l.startswith('ceipp/')}
    assert len(ce) == 301
    short = Counter()
    diffs = Counter()
    for label, a in ce.items():
        for r in a:
            if r['status'] == 'numbered' and len(re.match(r'\d+', r['raw'])[0]) < 3:
                short[label] += 1
        name = 'rongopy/'+label[:2]+str(int(label[2:]))
        if name in lines:
            diffs[len(lines[name])-len(a)] += 1
    print('Unpadded', short, 'length deltas', sorted(diffs.items()))
    assert short == {'Aa01': 63, 'Aa02': 59}
    # Non-final whitespace chunks in the rest of Tahua, as displayed by CEIPP.
    wraps = [len(chunk) for row in db.execute("SELECT * FROM lines WHERE edition='ceipp'")
             if row['item'] == 'A'
             and row['label'] not in short for chunk in row['original'].split()[:-1]]
    print('Other Tahua wraps', sorted(Counter(wraps).items()))
    print('Other Tahua lengths', [(l,len(a),len(lines['rongopy/'+l.replace('0','')]))
          for l,a in ce.items() if l.startswith('A') and l not in short])
    for label in sorted(short):
        a = ce[label]
        b = lines['rongopy/'+label.replace('0', '')]
        body = data.decode('ascii').split('>'+label+'</A><BR>')[1].split('*')[0]
        clean = ''.join(body.replace('<BR>', '').split())
        assert clean == ''.join(r['joiner']+r['raw'] for r in a)
        cost, paths = gaps(*([r['code'] for r in rows] for rows in (a,b)))
        print(label, len(a), len(b), 'cost', cost, 'paths', sorted(paths))
        # Remove the separator before (0) or after (1) each skipped component.
        def misses(path, side):
            omit = {j+side for _,j in path}
            kept = [r['joiner'] for r in b if r['seq'] not in omit]
            assert len(kept) == len(a)
            return sum(x != r['joiner'] for x,r in zip(kept,a))

        for candidate in sorted(paths):
            print('before / after mismatches', misses(candidate,0), misses(candidate,1))
        path, = [p for p in paths if misses(p,1) == 0]
        assert len(path) == 6
        offsets = [0, *accumulate(len(r['raw'])+1 for r in a)]
        for axis in (offsets, list(range(len(a)+1))):
            ends = [0]+[axis[i] for i,j in path]
            steps = [y-x for x,y in zip(ends, ends[1:])]
            print(steps, baseline(set(axis[1:-1]), 6, max(steps)-min(steps)))
        # Counterfactual spelling: CEIPP survivors and unpadded rongopy skips.
        lengths = [len(r['raw'])+1 for r in a]
        for _,j in path:
            lengths.insert(j-1, len(b[j-1]['raw'].lstrip('0'))+1)
        def cuts(widths, threshold):
            total = 0
            result = []
            for index, width in enumerate(widths, 1):
                total += width
                if total >= threshold:
                    result.append((index,total))
                    total = 0
            return result

        expected = [j for _,j in path]
        print('hybrid', cuts(lengths,67), 'fitting thresholds',
              [t for t in range(1,sum(lengths)+1)
               if [i for i,_ in cuts(lengths,t)] == expected])
        unpadded = [len(r['raw'].lstrip('0') or '0')+1 for r in b]
        print('rongopy alone', cuts(unpadded,67))
        assert [i for i,_ in cuts(lengths,67)] == expected
        for i,j in path:
            # Search the three remaining layers by a unique local triple,
            # allowing the one colon inversion to be tested separately.
            triple = [r['code'] for r in b[j-2:j+1]]
            k = 1
            if b[j-1]['joiner'] == ':':
                triple[0], triple[1] = triple[1], triple[0]
                k = 0
            hits = []
            for edition in ('barthel','fischer','rrtop'):
                rows = lines[edition+'/'+label]
                codes = [r['code'] for r in rows]
                hits.append([(p+k+1,rows[p+k]['status']) for p in range(len(rows)-2)
                             if codes[p:p+3] == triple])
            assert all(len(h) == 1 and h[0][1] == b[j-1]['status'] for h in hits)
            print(i, j, b[j-1]['raw'], b[j-1]['status'], a[i]['joiner'], b[j-1]['joiner'],
                  b[j]['joiner'], hits)


if __name__ == '__main__':
    main()
