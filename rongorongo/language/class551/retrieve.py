import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from class551.census import ROOT
from class551.panel import BASE
from variants.object_test import family


def screen(rows, features):
    bank = [i for i, r in enumerate(rows) if r["code"] == "551"]
    scores = features @ features[bank].T
    for i, r in enumerate(rows):
        for j, b in enumerate(bank):
            if r["item"] == rows[b]["item"]:
                scores[i, j] = -1
    results = [
        {
            "id": r["id"],
            "code": r["code"],
            "nearest": rows[bank[int(np.argmax(scores[i]))]]["id"],
            "score": round(float(scores[i].max()), 6),
        }
        for i, r in enumerate(rows)
    ]
    external = sorted(
        (r for r in results if r["code"] != "551"), key=lambda r: -r["score"]
    )
    return {
        "n": len(external),
        "top": external[:10],
        "held": [results[i] for i in bank],
    }


def study(ed, dest=None):
    from identification.features import downsample_box, extract_single_geometric

    with (BASE / "index.csv").open() as f:
        rows = [
            r
            for r in csv.DictReader(f)
            if r["edition"] == ed
            and r["status"] == "numbered"
            and (r["code"] == "551" or family(r["item"]) != "shared")
        ]
    m = np.memmap(BASE / "alpha.u8", dtype="u1", mode="r").reshape(-1, 192, 192)
    out = screen(
        rows,
        np.stack(
            [extract_single_geometric(downsample_box(m[int(r["row"])])) for r in rows]
        ),
    )
    if dest:
        sheet = Image.new("L", (1200, 240))
        lookup = {r["id"]: int(r["row"]) for r in rows}
        for j, r in enumerate(out["top"]):
            for i, k in enumerate(("id", "nearest")):
                sheet.paste(
                    Image.fromarray(m[lookup[r[k]]]).resize((120, 120)),
                    (120 * j, 120 * i),
                )
        sheet.save(str(Path(dest) / f"top-{ed}.png"))
    return out


if __name__ == "__main__":
    (ROOT / "retrieval.json").write_text(
        json.dumps(
            {e: study(e, *sys.argv[1:]) for e in ("barthel", "fischer")}, indent=2
        )
        + "\n"
    )
