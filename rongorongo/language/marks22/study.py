"""Check alternating series against raw variants, heights and unit boundaries."""

from collections import Counter, defaultdict
import csv, json, sqlite3
from pathlib import Path
from itertools import combinations, groupby
from transfer import ATLAS_DB
from variants.object_test import MAP, family, SHARED

ROOT = Path(__file__).parent
TARGET = {"Hr08", "Pr08", "Qr08", "Hr8", "Pr8", "Qr8", "Ha08", "Pa08", "Qa08"}


def records(ed):
    with sqlite3.connect(f"file:{ATLAS_DB}?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        return list(
            db.execute(
                """SELECT item,label,seq,code,raw,unit,status FROM lines JOIN marks
            ON lines.id=marks.line WHERE edition=? ORDER BY label,seq""",
                (ed,),
            )
        )


def valid(r):
    return r["status"] == "numbered" and r["code"] not in (None, 0, 999)


def groups(rows, isolated):
    counts = defaultdict(Counter)
    for a, b, c in zip(rows, rows[1:], rows[2:]):
        if (
            b["code"] != 22
            or b["label"] in TARGET
            or a["label"] != c["label"]
            or not all(map(valid, [a, b, c]))
        ):
            continue
        if isolated and b["item"] in SHARED | {"I"}:
            continue
        raw = b["raw"].lstrip("0")
        for name in [
            "bf" if raw == "22bf" else "other",
            "f_series" if "f" in raw else "no_f",
            raw,
        ]:
            counts[name].update(
                n=1,
                left=int(a["unit"] == b["unit"]),
                right=int(c["unit"] == b["unit"]),
                h256=int(MAP.get(c["code"]) == ["h256"]),
            )
    return counts


def scan(rows, heights, mode):
    n = {"five": 5, "five_raw": 5, "before": 6}.get(mode, 6)
    by = defaultdict(list)
    for _, group in groupby(rows, key=lambda r: r["label"]):
        g = list(group)
        for i in range(len(g) - n + 1):
            w = g[i : i + n]
            if not all(map(valid, w)):
                continue
            phase = int(mode == "before")
            args = tuple(r["code"] for r in w[phase::2])
            sep = w[1 - phase :: 2]
            x = sep[0]["code"]
            if len(set(args + (x,))) != 4 or any(r["code"] != x for r in sep):
                continue
            if mode in ("raw", "five_raw") and len({r["raw"] for r in sep}) != 1:
                continue
            if (
                mode == "height"
                and len({heights[r["label"], r["seq"]] < 45 for r in sep}) != 1
            ):
                continue
            by[args].append((w[0]["label"], w[0]["seq"], x))
    hits = [
        (args, a, b)
        for args, v in by.items()
        for a, b in combinations(v, 2)
        if family(a[0][0]) != family(b[0][0]) and a[2] != b[2]
    ]
    return dict(n=sum(map(len, by.values())), pairs=hits)


def study():
    with (ATLAS_DB.parent / "pixels/index.csv").open() as f:
        sizes = defaultdict(dict)
        for r in csv.DictReader(f):
            if r["status"] == "numbered":
                sizes[r["edition"]][r["label"], int(r["seq"])] = float(
                    r["bottom"]
                ) - float(r["top"])
    out = {}
    for ed in ["ceipp", "rongopy", "rrtop", "barthel", "fischer"]:
        rows = records(ed)
        out[ed] = dict(
            all=groups(rows, False),
            isolated=groups(rows, True),
            targets=[
                (
                    r["label"],
                    r["seq"],
                    r["raw"],
                    r["unit"],
                    r["status"],
                    sizes[ed].get((r["label"], r["seq"])),
                )
                for r in rows
                if r["label"] in TARGET and r["code"] in (22, 240, 244, 246)
            ],
            scans={
                m: scan(rows, sizes[ed], m)
                for m in ["base", "five", "five_raw", "before", "raw"]
                + (["height"] if ed in ("barthel", "fischer") else [])
            },
        )
    return out


if __name__ == "__main__":
    (ROOT / "study.json").write_text(json.dumps(study(), indent=2) + "\n")
