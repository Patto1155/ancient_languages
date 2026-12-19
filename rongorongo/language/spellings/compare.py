"""Compare one compound against two adjacent components in matched windows."""

import json
from collections import Counter, defaultdict
from pathlib import Path

from transfer import runs
from variants.object_test import MAP, family

ROOT = Path(__file__).parent


def index(data, k, n):
    out = defaultdict(lambda: defaultdict(list))
    for t, l, r in data:
        codes = tuple(a for a, _, _ in r)
        for i in range(k, len(r) - k - n + 1):
            key = codes[i - k : i] + codes[i + n : i + n + k]
            out[key][t].append((l, r[i : i + n]))
    return {
        key: {t: v[0] for t, v in by.items() if len(v) == 1} for key, by in out.items()
    }


def expand(x):
    z = MAP.get(x, [])
    return [] if "h999" in z else z


def evaluate(data, k, n, details):
    one = index(data, k, 1)
    other = one if n == 1 else index(data, k, n)
    counts = defaultdict(Counter)
    examples = []
    for key, sites in one.items():
        for t, (l, [(x, u, q)]) in sites.items():
            pred = expand(x)
            if len(pred) != 2:
                continue
            for b, (line, r) in other.get(key, {}).items():
                if t == b:
                    continue
                parts = [expand(a) for a, _, _ in r]
                if not all(len(z) == 1 for z in parts):
                    continue
                obs = [z[0] for z in parts]
                if n == 2:
                    call = (
                        "repeat"
                        if pred == obs == obs[::-1]
                        else "forward"
                        if pred == obs
                        else "reverse"
                        if pred == obs[::-1]
                        else "miss"
                    )
                else:
                    call = (
                        "repeat"
                        if pred == obs * 2
                        else "first"
                        if pred[:1] == obs
                        else "last"
                        if pred[1:] == obs
                        else "miss"
                    )
                group = "external" if family(t) != family(b) else "shared"
                counts[group][call] += 1
                if details or call != "miss" and n == 2:
                    examples.append(
                        {
                            "source": [l, q, x],
                            "target": [line, r[0][2], [a for a, _, _ in r]],
                            "flanks": key,
                            "pred": pred,
                            "obs": obs,
                            "call": call,
                            "group": group,
                            "same_unit": len({u for _, u, _ in r}) == 1,
                        }
                    )
    return {"counts": counts, "examples": examples}


def study(ed):
    data = list(runs(ed))
    return {f"{k}_{n}": evaluate(data, k, n, k == 2) for k in (1, 2, 3) for n in (2, 1)}


if __name__ == "__main__":
    (ROOT / "windows.json").write_text(
        json.dumps({e: study(e) for e in ("ceipp", "barthel", "fischer")}, indent=2)
        + "\n"
    )
