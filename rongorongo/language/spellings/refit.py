"""How often can an arbitrary small class be fitted after shuffling?"""

import json
from collections import Counter, defaultdict
from random import Random

from spellings.compare import ROOT
from spellings.cover import covers, hits


def shuffle(rows, draws=999):
    rng = Random(551)
    lines = defaultdict(list)
    for r in rows:
        lines[r["line"]].append(r["gap"])
    counts = Counter()
    fixed = 0
    for _ in range(draws):
        gaps = []
        for line in lines.values():
            values = [x for gap in line for x in gap]
            rng.shuffle(values)
            it = iter(values)
            gaps.extend([[next(it) for _ in g] for g in line])
        counts[min(map(len, covers(gaps)), default="none")] += 1
        fixed += int(hits(gaps, {8, 81, 82, 551, 553}) == len(gaps))
    return {"draws": draws, "minimum": counts, "fixed": fixed}


if __name__ == "__main__":
    rows = json.loads((ROOT / "frame.json").read_text())["ceipp"]["forward"]["frames"]
    (ROOT / "refit.json").write_text(json.dumps(shuffle(rows), indent=2) + "\n")
