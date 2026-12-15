"""Build the additive surface layer. Atlas is always opened read-only."""

import argparse
import base64
import csv
import hashlib
import io
import json
import random
import sqlite3
from pathlib import Path

import numpy as np
from PIL import Image

from masks import planes, ridges
from targets import targets

HERE = Path(__file__).resolve().parent
LOCAL = HERE / "local"
ATLAS = HERE.parent / "local"
MEDIA = LOCAL / "media"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def connect():
    LOCAL.mkdir(exist_ok=True)
    db = sqlite3.connect(LOCAL / "surface.sqlite")
    db.executescript((HERE / "schema.sql").read_text())
    return db


def inventory(atlas):
    with (HERE / "media.csv").open() as f:
        entries = list(csv.DictReader(f))
    with (LOCAL / "catalogue.csv").open("w") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["item", "name", "holding", "kind", "source", "detail"])
        for item, name, holding in atlas.execute(
            "SELECT id,name,holding FROM object_catalogue"
        ):
            rows = atlas.execute(
                "SELECT role,source_url,label FROM object_evidence WHERE object_id=?",
                (item,),
            )
            for row in rows:
                w.writerow([item, name, holding, *row])
            for (photos,) in atlas.execute(
                "SELECT photos FROM items WHERE code=?", (item,)
            ):
                for url in json.loads(photos):
                    w.writerow(
                        [item, name, holding, "rrtop reference", url, "unverified"]
                    )
            for e in entries:
                if e["item"] == item:
                    w.writerow([item, name, holding, e["kind"], e["url"], e["note"]])
    return entries


def regions(name, im, atlas):
    if name == "Rongorongo_E-v_Keiti.jpg":
        with (HERE / "keiti.csv").open() as f:
            for line, u, *coords, edited in list(csv.reader(f))[1:]:
                ids = [
                    m[0]
                    for m in atlas.execute(
                        "SELECT id FROM marks WHERE line=? AND unit=? ORDER BY seq",
                        ("ceipp/" + line, int(u)),
                    )
                ]
                if not ids:
                    raise ValueError((line, u))
                yield (
                    list(map(int, coords)),
                    ids,
                    "edited" if edited == "1" else "estimated",
                    int(line[-1]) % 2 == 0,
                    True,
                )
    for rec in json.loads((HERE / "panels.json").read_text()).get(name, []):
        box, line, start, end, rotate, bright = rec
        ids = [f"ceipp/{line}/{i:04}" for i in range(start, end + 1)] if line else []
        if any(
            not atlas.execute("SELECT 1 FROM marks WHERE id=?", (i,)).fetchone()
            for i in ids
        ):
            raise ValueError(rec)
        yield box, ids, "panel", rotate, bright


def register(db, sid, im, box, ids, status, rotate, bright):
    x, y, r, b = box
    if not (0 <= x < r <= im.width and 0 <= y < b <= im.height):
        raise ValueError(box)
    rid = digest(json.dumps([sid, box, rotate, ids, status]).encode())
    crop = im.crop(box)
    if rotate:
        crop = crop.rotate(180)
    db.execute(
        "INSERT OR IGNORE INTO regions VALUES(?,?,?,?,?,?)",
        (rid, sid, json.dumps(box), json.dumps(ids), status, 180 if rotate else 0),
    )
    author = "hessian-v1-" + ("bright" if bright else "dark")
    tid = digest((rid + author).encode())
    if not db.execute(
        "SELECT 1 FROM blind_tracings WHERE tracing_id=?", (tid,)
    ).fetchone():
        masks = planes(2 * ridges(crop, bright))
        db.execute(
            "INSERT INTO blind_tracings VALUES(?,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
            (tid, rid, "ridge_filter", author, *masks),
        )
    buf = io.BytesIO()
    crop.save(buf, "PNG")
    mask = db.execute(
        "SELECT uncertain_mask FROM blind_tracings WHERE tracing_id=?", (tid,)
    ).fetchone()[0]
    return {
        "id": tid,
        "image": base64.b64encode(buf.getvalue()).decode(),
        "draft": base64.b64encode(mask).decode(),
    }


def build(db):
    atlas = sqlite3.connect((ATLAS / "atlas.sqlite").as_uri() + "?mode=ro", uri=True)
    queue = targets(atlas)
    coverage = {k: [] for k in queue}
    cards = []
    entries = inventory(atlas)
    custom = LOCAL / "registrations.json"
    additions = json.loads(custom.read_text()) if custom.exists() else []
    pinned = {e["sha256"] for e in entries if e["sha256"]}
    for entry in additions:
        if entry["sha256"] in pinned:
            raise ValueError("Do not override pinned source provenance")
        if not (MEDIA / entry["file"]).is_file():
            raise FileNotFoundError(entry["file"])
        if entry["kind"] not in ("photo", "raking_photo", "cast", "plate"):
            raise ValueError(entry["kind"])
        if entry["retouched"] not in ("0", "1", ""):
            raise ValueError("use strings 0, 1 or empty for treatment")
    for e in entries + additions:
        path = MEDIA / e["file"]
        if not e["sha256"] or not path.is_file():
            continue
        sid = digest(path.read_bytes())
        if sid != e["sha256"]:
            raise ValueError(path)
        im = Image.open(path).convert("L")
        ret = int(e["retouched"]) if e["retouched"] else None
        db.execute(
            """INSERT INTO surfaces VALUES(?,?,?,?,?,?,?,?,?,?,?)
                   ON CONFLICT(surface_id) DO UPDATE SET media_type=excluded.media_type,
                   is_retouched=excluded.is_retouched,license=excluded.license,note=excluded.note""",
            (
                sid,
                e["item"],
                e["side"],
                e["kind"],
                ret,
                e["license"],
                sid,
                e["url"],
                *im.size,
                e["note"],
            ),
        )
        crops = [] if "regions" in e else list(regions(path.name, im, atlas))
        for reg in e.get("regions", []):
            ids = reg["ids"]
            if any(
                not atlas.execute(
                    "SELECT 1 FROM marks WHERE id=? AND line LIKE 'ceipp/%'", (i,)
                ).fetchone()
                for i in ids
            ):
                raise ValueError(ids)
            state = "verified" if ids and reg.get("verified") is True else "panel"
            crops.append((reg["box"], ids, state, reg["rotate"], reg["bright"]))
        for box, ids, status, rotate, bright in crops:
            card = register(db, sid, im, box, ids, status, rotate, bright)
            priority = any(i in queue for i in ids)
            for i in ids:
                if i in queue:
                    coverage[i].append([status, card["id"]])
            cards.append((priority, card))
    with (LOCAL / "queue.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["component", "tests", "candidate_regions"])
        for mid, tags in queue.items():
            w.writerow([mid, " ".join(tags), json.dumps(coverage[mid])])
    # Shuffle the priority set with unrelated controls so order cannot reveal the test.
    random.SystemRandom().shuffle(cards)
    front = [c for p, c in cards if p]
    rest = [c for p, c in cards if not p]
    front += rest[:20]
    random.SystemRandom().shuffle(front)
    if not cards:
        raise ValueError(
            "No panels found. Restore the pinned media in local/media first."
        )
    html = (
        (HERE / "review.html")
        .read_text()
        .replace("__CARDS__", json.dumps(front + rest[20:]))
    )
    (ATLAS / "Blind.html").write_text(html)
    print(
        len(cards),
        "crops,",
        sum(bool(v) for v in coverage.values()),
        "of",
        len(queue),
        "targets in tentative regions",
    )


def accept(db, path, reviewer):
    if not reviewer.strip():
        raise ValueError("reviewer required")
    for rec in json.loads(Path(path).read_text()):
        row = db.execute(
            """SELECT region_id,length(groove_mask) FROM blind_tracings
                            WHERE tracing_id=? AND method='ridge_filter'""",
            (rec["id"],),
        ).fetchone()
        raw = base64.b64decode(rec["labels"], validate=True)
        if not row or len(raw) != row[1] or not raw:
            raise ValueError("unknown draft or wrong dimensions")
        masks = planes(np.frombuffer(raw, dtype="uint8").reshape(1, -1))
        tid = digest(json.dumps([rec["id"], reviewer]).encode() + raw)
        db.execute(
            "INSERT OR IGNORE INTO blind_tracings VALUES(?,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
            (tid, row[0], "human_blind", reviewer, *masks),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--import-review")
    p.add_argument("--reviewer", default="")
    args = p.parse_args()
    with connect() as db:
        if args.import_review:
            accept(db, args.import_review, args.reviewer)
        else:
            build(db)
