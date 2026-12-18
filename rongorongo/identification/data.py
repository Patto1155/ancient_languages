"""Read-only loaders and leak-free splits for Rongorongo character identification.

Loads:
- 31,270 192x192 glyph masks from atlas/local/pixels/alpha.u8 and index.csv
- Horley Tier-1 allograph map and parallel_families from atlas/local/atlas.sqlite
- Real Keiti (Ev) surface photograph crops from atlas/surface/local/surface.sqlite
"""

from __future__ import annotations

import csv
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
ATLAS_DIR = REPO_ROOT / "rongorongo" / "atlas"
PIXELS_DIR = ATLAS_DIR / "local" / "pixels"
SURFACE_DIR = ATLAS_DIR / "surface"
SURFACE_LOCAL = SURFACE_DIR / "local"
ID_DIR = Path(__file__).resolve().parent
LOCAL_DIR = ID_DIR / "local"

NUM_GLYPHS = 31270
MASK_SIZE = 192


@dataclass
class PixelAtlas:
    rows: List[Dict[str, str]]
    masks: np.memmap  # (31270, 192, 192) uint8
    codes: np.ndarray  # (31270,) int32, -1 if not numbered
    editions: np.ndarray  # (31270,) str
    items: np.ndarray  # (31270,) str
    labels: np.ndarray  # (31270,) str
    tier1_map: Dict[int, str]
    families: Dict[str, str]


def load_tier1_map(atlas_db: Path = ATLAS_DIR / "local" / "atlas.sqlite") -> Dict[int, str]:
    """Map numeric code -> Horley Tier-1 canonical grapheme string (fallback: str(code))."""
    con = sqlite3.connect(atlas_db.as_uri() + "?mode=ro", uri=True)
    try:
        mapping: Dict[int, str] = {}
        for src, tgt in con.execute(
            "SELECT code, canonical FROM grapheme_map WHERE tier='published_horley' AND canonical IS NOT NULL"
        ):
            try:
                mapping[int(src)] = str(tgt)
            except (TypeError, ValueError):
                continue
        return mapping
    except sqlite3.Error:
        return {}
    finally:
        con.close()


def load_parallel_families(atlas_db: Path = ATLAS_DIR / "local" / "atlas.sqlite") -> Dict[str, str]:
    """Map item letter (A..Z) -> parallel family cluster label."""
    con = sqlite3.connect(atlas_db.as_uri() + "?mode=ro", uri=True)
    try:
        return {
            item: fam
            for item, fam in con.execute("SELECT item, family_label FROM parallel_families")
        }
    finally:
        con.close()


def load_pixel_atlas() -> PixelAtlas:
    """Load index.csv and memmap alpha.u8 read-only."""
    index_path = PIXELS_DIR / "index.csv"
    alpha_path = PIXELS_DIR / "alpha.u8"
    with index_path.open("r", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == NUM_GLYPHS, f"Expected {NUM_GLYPHS} rows, got {len(rows)}"

    masks = np.memmap(alpha_path, dtype=np.uint8, mode="r", shape=(NUM_GLYPHS, MASK_SIZE, MASK_SIZE))
    codes = np.array(
        [int(r["code"]) if r["status"] == "numbered" and r["code"].isdigit() else -1 for r in rows],
        dtype=np.int32,
    )
    editions = np.array([r["edition"] for r in rows])
    items = np.array([r["item"] for r in rows])
    labels = np.array([r["label"] for r in rows])
    return PixelAtlas(
        rows=rows,
        masks=masks,
        codes=codes,
        editions=editions,
        items=items,
        labels=labels,
        tier1_map=load_tier1_map(),
        families=load_parallel_families(),
    )


def _is_triplet_center(atlas: PixelAtlas, idx: int) -> bool:
    if idx <= 0 or idx >= len(atlas.rows) - 1:
        return False
    if atlas.labels[idx - 1] != atlas.labels[idx] or atlas.labels[idx + 1] != atlas.labels[idx]:
        return False
    return bool(atlas.codes[idx - 1] >= 0 and atlas.codes[idx] >= 0 and atlas.codes[idx + 1] >= 0)


def get_transfer_v1_split(atlas: PixelAtlas, edition: str) -> Tuple[np.ndarray, np.ndarray]:
    """Exact apples-to-apples split from rongorongo/pixel_experiments/transfer.py.

    Train: numbered glyphs on B, E, G, H, K, M, N, P, Q, R.
    Test:  numbered triplet-center glyphs on T, C (excl. lines 2,3,4,6,7,8,9,10),
           and D (excl. lines 3,4,5).
    """
    train_items = set("BEGHKMNPQR")
    c_excl = {2, 3, 4, 6, 7, 8, 9, 10}
    d_excl = {3, 4, 5}

    train_idx: List[int] = []
    test_idx: List[int] = []
    for i, r in enumerate(atlas.rows):
        if r["edition"] != edition or atlas.codes[i] < 0:
            continue
        item = r["item"]
        if item in train_items:
            train_idx.append(i)
        else:
            line_num = int(r["label"][2:])
            in_test = (
                item == "T"
                or (item == "C" and line_num not in c_excl)
                or (item == "D" and line_num not in d_excl)
            )
            if in_test and _is_triplet_center(atlas, i):
                test_idx.append(i)
    return np.array(train_idx, dtype=np.int64), np.array(test_idx, dtype=np.int64)


def get_family_holdout_split(atlas: PixelAtlas, edition: str) -> Tuple[np.ndarray, np.ndarray]:
    """Zero-leak parallel_families split.

    Train: all numbered glyphs in cluster_01 ({A, B, E, G, H, K, P, Q, R}).
    Test:  all numbered glyphs on isolated tablets ({C, D, F, I, J, L, M, N, O, S, T, U, V, W, X, Y}).
    """
    train_idx: List[int] = []
    test_idx: List[int] = []
    for i, r in enumerate(atlas.rows):
        if r["edition"] != edition or atlas.codes[i] < 0:
            continue
        fam = atlas.families.get(r["item"], "")
        if fam == "cluster_01":
            train_idx.append(i)
        else:
            test_idx.append(i)
    return np.array(train_idx, dtype=np.int64), np.array(test_idx, dtype=np.int64)


def get_no_keiti_vector_bank(atlas: PixelAtlas, edition: str = "barthel") -> np.ndarray:
    """All numbered glyphs from tablets OTHER than E (Keiti), for zero-shot photo->vector matching."""
    return np.array(
        [
            i
            for i, r in enumerate(atlas.rows)
            if r["edition"] == edition and atlas.codes[i] >= 0 and r["item"] != "E"
        ],
        dtype=np.int64,
    )


@dataclass
class KeitiSurfaceDataset:
    ids: List[str]
    codes: np.ndarray  # int32
    lines: np.ndarray  # str
    raw_crops: List[np.ndarray]  # grayscale uint8 crops (variable HxW, properly oriented)
    ridge_crops: List[np.ndarray]  # Hessian ridge masks uint8 (variable HxW)
    eligible_mask: np.ndarray  # bool mask for other-line test (matches surface/audit.py 108 crops)


def load_keiti_surface_crops() -> KeitiSurfaceDataset:
    """Load real Keiti (Ev) photo crops and Hessian ridge masks matching surface/audit.py."""
    surface_db = SURFACE_LOCAL / "surface.sqlite"
    atlas_db = ATLAS_DIR / "local" / "atlas.sqlite"
    keiti_img_path = SURFACE_LOCAL / "media" / "Rongorongo_E-v_Keiti.jpg"

    sdb = sqlite3.connect(surface_db.as_uri() + "?mode=ro", uri=True)
    adb = sqlite3.connect(atlas_db.as_uri() + "?mode=ro", uri=True)
    keiti_img = np.asarray(Image.open(keiti_img_path).convert("L"), dtype=np.uint8)

    ids: List[str] = []
    codes: List[int] = []
    lines: List[str] = []
    raw_crops: List[np.ndarray] = []
    ridge_crops: List[np.ndarray] = []

    try:
        rows = sdb.execute(
            """SELECT bbox_px, ceipp_anchor, uncertain_mask
               FROM regions
               JOIN surfaces USING(surface_id)
               JOIN blind_tracings USING(region_id)
               WHERE method='ridge_filter' AND source_url LIKE '%E-v_Keiti.jpg'
               ORDER BY region_id"""
        ).fetchall()

        for coords_s, anchors_s, mask_bytes in rows:
            mids = json.loads(anchors_s)
            if len(mids) != 1:
                continue
            x0, y0, x1, y1 = json.loads(coords_s)
            ridge = np.asarray(Image.frombytes("L", (x1 - x0, y1 - y0), mask_bytes), dtype=np.uint8)
            if not ridge.any():
                continue

            mid = mids[0]
            res = adb.execute("SELECT code, status FROM marks WHERE id=?", (mid,)).fetchone()
            if not res:
                continue
            code_str, status = res
            if status != "numbered" or not code_str or not str(code_str).isdigit():
                continue

            line = mid.rsplit("/", 1)[0]
            # Match surface/build.py: even Ev lines rotate 180 degrees after cropping
            line_num = int(line.split("/")[-1][2:])
            crop = keiti_img[y0:y1, x0:x1].copy()
            if line_num % 2 == 0:
                crop = np.rot90(crop, 2).copy()

            ids.append(mid)
            codes.append(int(code_str))
            lines.append(line)
            raw_crops.append(crop)
            ridge_crops.append(ridge)
    finally:
        sdb.close()
        adb.close()

    codes_arr = np.array(codes, dtype=np.int32)
    lines_arr = np.array(lines)
    eligible = np.array(
        [bool(np.any((codes_arr == codes_arr[k]) & (lines_arr != lines_arr[k]))) for k in range(len(ids))],
        dtype=bool,
    )
    return KeitiSurfaceDataset(
        ids=ids,
        codes=codes_arr,
        lines=lines_arr,
        raw_crops=raw_crops,
        ridge_crops=ridge_crops,
        eligible_mask=eligible,
    )


def resize_pad_square(img: np.ndarray, size: int = 64, pad_frac: float = 0.06, bg_val: Optional[float] = None) -> np.ndarray:
    """Aspect-preserving resize into a square canvas of shape (size, size) float32 in [0, 1]."""
    h, w = img.shape[:2]
    if h == 0 or w == 0:
        return np.zeros((size, size), dtype=np.float32)
    inner = max(1, int(round(size * (1.0 - 2.0 * pad_frac))))
    scale = inner / max(h, w)
    nh = max(1, int(round(h * scale)))
    nw = max(1, int(round(w * scale)))
    pil = Image.fromarray(img.astype(np.uint8)).resize((nw, nh), Image.Resampling.BILINEAR)
    arr = np.asarray(pil, dtype=np.float32) / 255.0

    if bg_val is None:
        # Estimate background from border pixels
        border = np.concatenate([arr[0, :], arr[-1, :], arr[:, 0], arr[:, -1]])
        bg_val = float(np.median(border))
    canvas = np.full((size, size), bg_val, dtype=np.float32)
    y0 = (size - nh) // 2
    x0 = (size - nw) // 2
    canvas[y0 : y0 + nh, x0 : x0 + nw] = arr
    return canvas
