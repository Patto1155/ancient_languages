"""Cross-family substitutions and B/N expanded contexts."""

import json
from collections import defaultdict
from itertools import combinations

from spellings.compare import expand
from syntax.edges import ROOT
from transfer import runs
from variants.object_test import MAP, family


def event(t, l, r, i):
    x, _u, q = r[i]
    return {
        "line": l,
        "family": family(t),
        "seq": q,
        "code": x,
        "labels": expand(x),
        "context": r[max(0, i - 5) : i + 6],
    }


def search(data):
    windows = defaultdict(list)
    near = []
    patterns = []
    added = []
    for t, l, r in data:
        codes = [x for x, u, q in r]
        for i, x in enumerate(codes):
            if 2 <= i < len(r) - 2:
                windows[tuple(codes[i - 2 : i] + codes[i + 1 : i + 3])].append(
                    event(t, l, r, i)
                )
            if i and codes[i - 1] == 22 and x in (205, 215):
                near.append(event(t, l, r, i))
            if (
                i >= 3
                and i + 2 < len(r)
                and codes[i - 1] == 22
                and codes[i + 2] == 9
                and (codes[i - 3 : i - 1] == [4, 64] or codes[i - 4 : i - 2] == [4, 64])
            ):
                patterns.append(event(t, l, r, i))
            if (
                i
                and expand(codes[i - 1]) == ["h10"]
                and expand(x)
                and ["h10", *expand(x)] in expansions
            ):
                added.append(event(t, l, r, i))
    hits = []
    for key, sites in windows.items():
        for a, b in combinations(sites, 2):
            if a["family"] == b["family"] or a["code"] == b["code"]:
                continue
            hits.append(
                {
                    "flanks": key,
                    "a": a,
                    "b": b,
                    "common": sorted(set(a["labels"]) & set(b["labels"])),
                }
            )
    return {"hits": hits, "after22": near, "pattern": patterns, "prefixed": added}


expansions = list(MAP.values())
if __name__ == "__main__":
    (ROOT / "slots.json").write_text(
        json.dumps(
            {
                e: search(runs(e))
                for e in ("ceipp", "barthel", "fischer", "rongopy", "rrtop")
            },
            separators=(",", ":"),
        )
        + "\n"
    )
