import json

from class551.census import ROOT
from class551.panel import order


def decode(data):
    sites = {}
    for seed in (818, 339):
        for i, (r, call) in enumerate(
            zip(order(seed), data[str(seed)].split(), strict=True), 1
        ):
            if len(call) != 4 or any(
                c not in (f, "?", "N") for c, f in zip(call, "HRTF")
            ):
                raise ValueError(call)
            site = sites.setdefault(
                r["id"], {"raw": r["raw"], "code": int(r["code"]), "calls": []}
            )
            site["calls"].append([i, call])
    for site in sites.values():
        a, b = site["calls"]
        site["joint"] = "".join(c if c == d else "?" for c, d in zip(a[1], b[1]))
    return dict(sorted(sites.items()))


if __name__ == "__main__":
    sites = decode(json.loads((ROOT / "calls.json").read_text()))
    (ROOT / "sites.json").write_text(json.dumps(sites, indent=2) + "\n")
