"""Exploratory diagnostics. Labels only enter AFTER crop extraction."""

import json
import sqlite3
import sys
from collections import Counter, defaultdict

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

from build import ATLAS, MEDIA, connect, digest
from targets import ROOT

sys.path.insert(0, str(ROOT / "discovery"))
from core_vs_tail import load_ceipp_tokens, load_tier1_rules


def mamari():
    # Fixed central bands in two different plate reproductions. Count projected
    # intensity maxima, which can include multiple edges of the same groove.
    result = {}
    for name, polarity, boxes, distances in [
        (
            "1280px-Rongorongo_C-a_Mamari.jpg",
            1,
            [
                (51, 409, 142, 435),
                (1200, 466, 1243, 489),
                (1185, 401, 1237, 425),
                (417, 410, 520, 439),
            ],
            [6, 10, 13, 18],
        ),
        (
            "Annual_report_of_the_Board_of_Regents_of_the_Smithsonian_Institution_(1889)_(18247559928).jpg",
            -1,
            [None, (0, 724, 63, 765), (12, 849, 111, 893), (1484, 829, 1690, 878)],
            [12, 20, 26, 36],
        ),
    ]:
        a = np.asarray(Image.open(MEDIA / name).convert("L"), float)
        counts = []
        for box in boxes:
            if not box:
                counts.append(None)
                continue
            x, y, r, b = box
            z = gaussian_filter1d(a[y:b, x:r].mean(0) * polarity, 1)
            counts.append(
                [len(find_peaks(z, distance=d, prominence=10)[0]) for d in distances]
            )
        result[name] = {"spacing_px": distances, "peaks": counts}
    return result


def keiti(db):
    atlas = sqlite3.connect((ATLAS / "atlas.sqlite").as_uri() + "?mode=ro", uri=True)
    tokens, _ = load_ceipp_tokens(load_tier1_rules())
    freq = Counter(t["grapheme"] for t in tokens)
    core = set(sorted(freq, key=lambda g: (-freq[g], g))[:52])
    single = {(t["line_id"], t["seq"]): t for t in tokens if t["standalone"]}
    density = defaultdict(list)
    features, codes, lines, ids = [], [], [], []
    rows = db.execute("""SELECT bbox_px,ceipp_anchor,uncertain_mask FROM regions
      JOIN surfaces USING(surface_id) JOIN blind_tracings USING(region_id)
      WHERE method='ridge_filter' AND source_url LIKE '%E-v_Keiti.jpg' ORDER BY region_id""")
    for coords, anchors, mask in rows:
        mids = json.loads(anchors)
        x, y, r, b = json.loads(coords)
        image = Image.frombytes("L", (r - x, b - y), mask)
        a = np.asarray(image.resize((32, 32), Image.Resampling.BILINEAR), float)
        if not a.any():
            continue
        density["compound" if len(mids) > 1 else "single"].append(float(a.mean() / 255))
        if len(mids) != 1:
            continue
        mid = mids[0]
        line, num = mid.rsplit("/", 1)
        t = single.get((line, int(num)))
        if t:
            density["core" if t["grapheme"] in core else "tail"].append(
                float(a.mean() / 255)
            )
        code, status = atlas.execute(
            "SELECT code,status FROM marks WHERE id=?", (mid,)
        ).fetchone()
        if status != "numbered" or not code:
            continue
        ids.append(mid)
        codes.append(code)
        lines.append(line)
        features.append(a.ravel() / np.linalg.norm(a))
    sim = np.array(features) @ np.array(features).T
    codes, lines = np.array(codes), np.array(lines)
    # Compare repeat occurrences with all different-label pairs on the same line.
    # Evaluation uses edition labels and segmentation, never ground truth.
    i, j = np.triu_indices(len(ids), 1)
    same_line = lines[i] == lines[j]
    equal = codes[i] == codes[j]
    a, b = [ids.index("ceipp/Ev03/" + n) for n in ("0054", "0057")]
    result = {
        "density": {
            k: [len(v), round(float(np.median(v)), 4)] for k, v in density.items()
        },
        "ev03_pair_cosine": round(float(sim[a, b]), 4),
    }
    for name, select in [
        ("same", same_line & equal),
        ("different", same_line & ~equal),
    ]:
        values = sim[i[select], j[select]]
        result[name] = [len(values), round(float(np.median(values)), 4)]
    test = [
        k for k in range(len(ids)) if np.any((codes == codes[k]) & (lines != lines[k]))
    ]
    pred = np.where(lines[:, None] != lines[None, :], sim, -1).argmax(axis=1)
    result["other_line_top1"] = [
        int((codes[pred[test]] == codes[test]).sum()),
        len(test),
    ]
    result["commonest_baseline"] = sum(
        int(Counter(codes[lines != lines[k]]).most_common(1)[0][0] == codes[k])
        for k in test
    )
    return result


def plate_pair(db):
    # A second reproduction check, without fitting to either candidate code.
    images = db.execute("""SELECT bbox_px,uncertain_mask FROM regions JOIN surfaces USING(surface_id)
        JOIN blind_tracings USING(region_id) WHERE method='ridge_filter'
        AND source_url LIKE '%#page=617' ORDER BY ceipp_anchor""").fetchall()
    features = []
    for box, mask in images:
        x, y, r, b = json.loads(box)
        im = Image.frombytes("L", (r - x, b - y), mask)
        a = np.asarray(im.resize((32, 32), Image.Resampling.BILINEAR), float)
        features.append(a.ravel() / np.linalg.norm(a))
    return round(float(features[0] @ features[1]), 4) if len(features) == 2 else None


if __name__ == "__main__":
    with connect() as db:
        for name in (
            "1280px-Rongorongo_C-a_Mamari.jpg",
            "Rongorongo_E-v_Keiti.jpg",
            next(MEDIA.glob("Annual*")).name,
        ):
            if not db.execute(
                "SELECT 1 FROM surfaces WHERE sha256=?",
                (digest((MEDIA / name).read_bytes()),),
            ).fetchone():
                raise ValueError(name)
        results = {
            "keiti": keiti(db),
            "mamari": mamari(),
            "thomson_ev03_cosine": plate_pair(db),
        }
        print(json.dumps(results, indent=2))
