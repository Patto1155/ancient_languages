"""CLI to identify a Rongorongo glyph from a vector atlas ID or an image crop.

Examples:
  python3 identify.py --vector-id barthel/Gv06/0008
  python3 identify.py --image /path/to/crop.png --edition barthel
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

import numpy as np
import torch
from PIL import Image

from data import LOCAL_DIR, load_pixel_atlas, resize_pad_square
from features import downsample_box, extract_hog_only_batch
from metric_net import GlyphMetricNet, encode_images
from retrieval import compute_class_scores, fuse_retrieval


def load_trained_model(checkpoint: Path) -> GlyphMetricNet:
    ckpt = torch.load(checkpoint, map_location="cpu", weights_only=False)
    model = GlyphMetricNet(in_ch=2, emb_dim=int(ckpt["emb_dim"]))
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model


def identify_crop(
    img64: np.ndarray,
    edition: str = "barthel",
    exclude_item: str | None = None,
    checkpoint: Path | None = None,
    topk: int = 5,
    abstain_threshold: float = 0.28,
) -> Dict:
    atlas = load_pixel_atlas()
    if checkpoint is None:
        checkpoint = LOCAL_DIR / f"metric_net_family_holdout_{edition}.pt"
        if not checkpoint.exists():
            checkpoint = LOCAL_DIR / "metric_net_no_keiti_barthel.pt"
    model = load_trained_model(checkpoint)

    bank_idx = np.array(
        [
            i
            for i, r in enumerate(atlas.rows)
            if r["edition"] == edition and atlas.codes[i] >= 0 and r["item"] != exclude_item
        ],
        dtype=np.int64,
    )
    y_bank = atlas.codes[bank_idx]
    X_bank = np.stack([downsample_box(atlas.masks[i], out_size=64) for i in bank_idx], axis=0)

    E_bank_hog = extract_hog_only_batch(X_bank)
    E_bank_cnn = encode_images(model, X_bank)

    Q = img64[None, :, :]
    E_q_hog = extract_hog_only_batch(Q)
    E_q_cnn = encode_images(model, Q)

    res_hog = compute_class_scores(E_bank_hog, y_bank, E_q_hog, proto_weight=0.25)
    res_cnn = compute_class_scores(E_bank_cnn, y_bank, E_q_cnn, proto_weight=0.35)
    res_hyb = fuse_retrieval(res_hog, res_cnn, weight_b=0.70)

    # Top-k candidates
    scores = res_hyb.class_scores[0]
    order = np.argsort(-scores)[:topk]
    candidates: List[Dict] = []
    for ci in order:
        code = int(res_hyb.classes[ci])
        # Find best exemplar for this code
        c_mask = y_bank == code
        c_bank_indices = bank_idx[c_mask]
        c_sims = (E_q_cnn[0] @ E_bank_cnn[c_mask].T)
        best_local = int(np.argmax(c_sims))
        ex_row = atlas.rows[int(c_bank_indices[best_local])]
        candidates.append(
            {
                "code": code,
                "tier1_grapheme": atlas.tier1_map.get(code, str(code)),
                "fused_zscore": round(float(scores[ci]), 3),
                "cnn_exemplar_cosine": round(float(c_sims[best_local]), 4),
                "nearest_exemplar": ex_row["id"],
                "nearest_raw": ex_row["raw"],
            }
        )

    conf = float(res_cnn.confidence[0])
    return {
        "edition": edition,
        "excluded_item": exclude_item,
        "confidence": round(conf, 4),
        "abstain_recommended": bool(conf < abstain_threshold),
        "candidates": candidates,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Identify a Rongorongo glyph crop or atlas vector ID.")
    parser.add_argument("--vector-id", type=str, help="Atlas vector ID, e.g. barthel/Gv06/0008")
    parser.add_argument("--image", type=Path, help="Path to a grayscale/RGB PNG or JPEG glyph crop")
    parser.add_argument("--edition", type=str, default="barthel", choices=["barthel", "fischer"])
    parser.add_argument("--exclude-item", type=str, default=None, help="Exclude a tablet item from bank")
    parser.add_argument("--topk", type=int, default=5)
    args = parser.parse_args()

    if args.vector_id:
        atlas = load_pixel_atlas()
        matches = [i for i, r in enumerate(atlas.rows) if r["id"] == args.vector_id]
        if not matches:
            raise SystemExit(f"Vector ID not found: {args.vector_id}")
        idx = matches[0]
        row = atlas.rows[idx]
        img64 = downsample_box(atlas.masks[idx], out_size=64)
        out = identify_crop(
            img64,
            edition=row["edition"],
            exclude_item=args.exclude_item or row["item"],
            topk=args.topk,
        )
        out["query_id"] = args.vector_id
        out["query_raw"] = row["raw"]
    elif args.image:
        arr = np.asarray(Image.open(args.image).convert("L"), dtype=np.uint8)
        img64 = resize_pad_square(arr, size=64, pad_frac=0.06)
        out = identify_crop(img64, edition=args.edition, exclude_item=args.exclude_item, topk=args.topk)
        out["query_image"] = str(args.image)
    else:
        raise SystemExit("Provide either --vector-id or --image")

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
