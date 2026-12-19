"""Post-selection controls for fixed and competing anchors."""

import json
from collections import Counter, defaultdict
from random import Random

from spellings.compare import ROOT, expand
from transfer import runs
from variants.object_test import family


def intervals(x, width):
    last = {}
    for i in range(len(x) - width + 1):
        k = tuple(x[i : i + width])
        if len(set(k)) < width:
            continue
        if k in last and 1 <= i - last[k] - width <= 12:
            yield k, last[k] + width, i
        last[k] = i


def collect(data, width):
    out = defaultdict(list)
    for n, (t, l, r) in enumerate(data):
        for k, a, b in intervals([v for v, _, _ in r], width):
            out[k].append((n, a, b))
    return out


def common(key, windows, streams):
    possible = None
    for i, a, b in windows:
        counts = Counter(h for z in streams[i][a:b] for h in z)
        found = {h for h, v in counts.items() if v == 1}
        possible = found if possible is None else possible & found
        if not possible:
            return []
    return sorted(possible - {h for x in key for h in expand(x)})


def main(ed, draws=999):
    data = list(runs(ed))
    pool = collect(data, 2)
    pool = {
        k: v
        for k, v in pool.items()
        if len(v) >= 4 and len({data[i][0] for i, _, _ in v}) >= 2
    }
    streams = {
        i: [expand(x) for x, _, _ in data[i][2]]
        for i in sorted({i for v in pool.values() for i, _, _ in v})
    }
    observed = [
        {
            "anchor": k,
            "components": common(k, v, streams),
            "n": len(v),
            "objects": sorted({data[i][0] for i, _, _ in v}),
        }
        for k, v in pool.items()
    ]
    selected = pool[15, 22]
    byrun = defaultdict(list)
    for i, a, b in selected:
        byrun[i].extend(range(a, b))
    rng = Random(1522)
    maxima = Counter()
    shuffled = Counter()
    for _ in range(draws):
        shifted = {}
        for i, z in streams.items():
            q = rng.randrange(len(z))
            shifted[i] = z[q:] + z[:q]
        maxima[
            max((len(v) for k, v in pool.items() if common(k, v, shifted)), default=0)
        ] += 1
        for i, where in byrun.items():
            shifted[i] = streams[i].copy()
            for j, k in zip(where, rng.sample(where, len(where))):
                shifted[i][j] = streams[i][k]
        shuffled[
            sum(
                sum(z.count("h8") for z in shifted[i][a:b]) == 1 for i, a, b in selected
            )
        ] += 1
    single = {}
    for (k,), v in collect(data, 1).items():
        if k not in (15, 22):
            continue
        counts = defaultdict(Counter)
        for i, a, b in v:
            g = family(data[i][0])
            counts[g].update(
                n=1,
                hit=int(sum(expand(x).count("h8") for x, _, _ in data[i][2][a:b]) == 1),
            )
        single[k] = counts
    return {
        "anchors": len(pool),
        "perfect": [r for r in observed if r["components"]],
        "maxima": maxima,
        "shuffled": shuffled,
        "single": single,
    }


if __name__ == "__main__":
    (ROOT / "search.json").write_text(
        json.dumps({e: main(e) for e in ("ceipp", "barthel", "fischer")}, indent=2)
        + "\n"
    )
