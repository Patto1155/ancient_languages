"""Closed intervals, open tails and a phase-preserving repeat control."""

import json
from collections import Counter
from math import lcm

from spellings.compare import ROOT, expand
from transfer import runs


def sample(ed, reverse=False):
    frames = []
    tails = []
    controls = Counter()
    periods = []
    pair = [22, 15] if reverse else [15, 22]
    for _, l, r in runs(ed):
        x = [v for v, _, _ in r]
        y = [expand(v).count("h8") for v in x]
        starts = [i for i in range(len(r) - 1) if x[i : i + 2] == pair]
        for i in range(1, len(r) - 2):
            if x[i] == pair[1]:
                k = "anchor" if x[i - 1] == pair[0] else "other"
                controls[k] += 1
                controls[k + "_hit"] += int(bool(sum(y[i + 1 : i + 3])))
        if not starts:
            continue
        ends = starts[1:]
        for i, j in zip(starts, ends):
            frames.append(
                {
                    "line": l,
                    "seq": r[i][2],
                    "gap": x[i + 2 : j],
                    "raw": x[i + 2 : j].count(8),
                    "single": sum(expand(v) == ["h8"] for v in x[i + 2 : j]),
                    "expanded": sum(y[i + 2 : j]),
                }
            )
        i = starts[-1]
        tails.append([l, r[i][2], x[i + 2 : i + 4], sum(y[i + 2 : i + 4])])
        if ends:
            periods.append(
                [
                    sum(
                        sum((y + y)[i + 2 + k : j + k]) == 1
                        for i, j in zip(starts, ends)
                    )
                    for k in range(len(r))
                ]
            )
    observed = sum(v[0] for v in periods)
    period = lcm(*(len(v) for v in periods))
    return {
        "frames": frames,
        "tails": tails,
        "controls": controls,
        "exactly_one": observed,
        "phases": [dict(Counter(v)) for v in periods],
        "common_period": period,
        "common_tail": sum(
            sum(v[k % len(v)] for v in periods) >= observed for k in range(period)
        )
        / period
        if period < 3000000
        else None,
    }


def independent(periods, observed):
    dist = Counter({0: 1})
    for v in periods:
        new = Counter()
        for k, n in dist.items():
            for j, m in v.items():
                new[k + j] += n * m
        dist = new
    return sum(n for k, n in dist.items() if k >= observed) / sum(dist.values())


if __name__ == "__main__":
    result = {}
    for ed in ("ceipp", "barthel", "fischer", "rrtop", "rongopy"):
        result[ed] = {}
        for rev in (False, True):
            d = sample(ed, rev)
            d["independent_tail"] = independent(d["phases"], d["exactly_one"])
            result[ed]["reverse" if rev else "forward"] = d
    (ROOT / "frame.json").write_text(json.dumps(result, indent=2) + "\n")
