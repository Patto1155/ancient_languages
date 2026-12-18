"""Unified leak-free benchmark suite for Rongorongo Character Identification v2.

Evaluates:
1. transfer_v1 (Barthel & Fischer) — exact apples-to-apples vs pixel_experiments/transfer.py
   across Intact, Horizontal Band Loss, and Random Wood-Loss Damage
2. family_holdout (Barthel & Fischer) — zero-leak parallel_families split (cluster_01 -> isolated)
3. Real Surface Photographs (Keiti Ev 108 crops) — photo-to-photo (other-line, vs 12/108 baseline)
   and zero-shot photo-to-vector-bank (matching real photos against other tablets' vector glyphs!)
"""

from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path
from typing import Dict, List

import numpy as np

from augment import apply_horizontal_band_loss, apply_random_damage
from data import (
    ID_DIR,
    LOCAL_DIR,
    get_family_holdout_split,
    get_no_keiti_vector_bank,
    get_transfer_v1_split,
    load_keiti_surface_crops,
    load_pixel_atlas,
    resize_pad_square,
)
from features import (
    GeometricMetricProjector,
    downsample_box,
    extract_batch_geometric,
    extract_hog_only_batch,
)
from metric_net import TrainConfig, encode_images, train_metric_net
from retrieval import compute_class_scores, evaluate_predictions, fuse_retrieval


def prepare_masks_64(masks: np.memmap, indices: np.ndarray) -> np.ndarray:
    """Downsample selected 192x192 masks to (N, 64, 64) float32 in [0, 1]."""
    out = np.empty((len(indices), 64, 64), dtype=np.float32)
    for k, idx in enumerate(indices):
        out[k] = downsample_box(masks[idx], out_size=64)
    return out


def baseline_24x24_embeddings(imgs64: np.ndarray) -> np.ndarray:
    """Reproduce the 24x24 L2-normalized pixel baseline."""
    from PIL import Image

    out = np.empty((len(imgs64), 24 * 24), dtype=np.float32)
    for i in range(len(imgs64)):
        u8 = np.clip(imgs64[i] * 255.0, 0, 255).astype(np.uint8)
        a = np.asarray(Image.fromarray(u8).resize((24, 24), Image.Resampling.BILINEAR), dtype=np.float32).ravel()
        out[i] = a / max(float(np.linalg.norm(a)), 1e-7)
    return out


def run_vector_split(
    split_name: str,
    edition: str,
    atlas,
    train_idx: np.ndarray,
    test_idx: np.ndarray,
    epochs: int = 18,
    save_model: bool = False,
) -> Dict:
    t0 = time.time()
    print(f"\n=== [{split_name} | {edition}] train={len(train_idx)} test={len(test_idx)} ===", flush=True)

    y_train = atlas.codes[train_idx]
    y_test = atlas.codes[test_idx]

    X_tr_img = prepare_masks_64(atlas.masks, train_idx)
    X_te_intact = prepare_masks_64(atlas.masks, test_idx)
    X_te_band = np.stack([apply_horizontal_band_loss(X_te_intact[i]) for i in range(len(X_te_intact))], axis=0)
    rng = np.random.default_rng(1337)
    X_te_dmg = np.stack([apply_random_damage(X_te_intact[i], rng, severity=0.28) for i in range(len(X_te_intact))], axis=0)

    # 1. Baseline 24x24 pixel cosine
    B_pix = baseline_24x24_embeddings(X_tr_img)

    # 2. Tier A: Geometric (HOG + Chamfer + Silhouette) + Leak-free LDA Metric Projection
    print("  Extracting Tier A geometric features...", flush=True)
    F_tr_geo = extract_batch_geometric(X_tr_img, is_photo=False)
    proj = GeometricMetricProjector.fit(F_tr_geo, y_train, pca_dim=256, lda_dim=128)
    B_lda = proj.transform(F_tr_geo)

    # 3. Tier B: Damage- & Photo-Adapted Metric-Learning CNN (ResNet-SE + CosFace)
    print(f"  Training Tier B MetricNet ({epochs} epochs)...", flush=True)
    save_path = (LOCAL_DIR / f"metric_net_{split_name}_{edition}.pt") if save_model else None
    model, _ = train_metric_net(
        X_tr_img,
        y_train,
        cfg=TrainConfig(epochs=epochs, batch_size=192, seed=42),
        save_path=save_path,
    )
    B_cnn = encode_images(model, X_tr_img)

    conditions = {
        "intact": X_te_intact,
        "band_loss": X_te_band,
        "random_damage": X_te_dmg,
    }
    out: Dict[str, Dict] = {"train_n": int(len(train_idx)), "test_n": int(len(test_idx)), "conditions": {}}

    for cname, X_q in conditions.items():
        Q_pix = baseline_24x24_embeddings(X_q)
        F_q_geo = extract_batch_geometric(X_q, is_photo=False)
        Q_lda = proj.transform(F_q_geo)
        Q_cnn = encode_images(model, X_q)

        res_pix = compute_class_scores(B_pix, y_train, Q_pix, proto_weight=0.0)
        res_geo = compute_class_scores(F_tr_geo, y_train, F_q_geo, proto_weight=0.25)
        res_lda = compute_class_scores(B_lda, y_train, Q_lda, proto_weight=0.35)
        res_cnn = compute_class_scores(B_cnn, y_train, Q_cnn, proto_weight=0.35)
        res_hyb = fuse_retrieval(res_lda, res_cnn, weight_b=0.65)

        cond_res = {
            "baseline_24x24": evaluate_predictions(y_test, res_pix, atlas.tier1_map),
            "tierA_geometric": evaluate_predictions(y_test, res_geo, atlas.tier1_map),
            "tierA_lda": evaluate_predictions(y_test, res_lda, atlas.tier1_map),
            "tierB_metric_net": evaluate_predictions(y_test, res_cnn, atlas.tier1_map),
            "hybrid_v2": evaluate_predictions(y_test, res_hyb, atlas.tier1_map),
        }
        out["conditions"][cname] = cond_res
        print(
            f"  [{cname:13s}] 24x24={cond_res['baseline_24x24']['top1_pct']:5.2f}% | "
            f"Geo={cond_res['tierA_geometric']['top1_pct']:5.2f}% | "
            f"LDA={cond_res['tierA_lda']['top1_pct']:5.2f}% | "
            f"CNN={cond_res['tierB_metric_net']['top1_pct']:5.2f}% | "
            f"Hybrid={cond_res['hybrid_v2']['top1_pct']:5.2f}% "
            f"(Top5={cond_res['hybrid_v2']['top5_pct']:5.2f}%, "
            f"Macro={cond_res['hybrid_v2']['macro_recall_pct']:5.2f}%, "
            f"Sel@70%={cond_res['hybrid_v2']['selective_70_pct']:5.2f}%, "
            f"AUROC={cond_res['hybrid_v2']['abstention_auroc']:.3f})",
            flush=True,
        )

    out["elapsed_sec"] = round(time.time() - t0, 1)
    return out, model


def run_keiti_photo_benchmark(atlas, epochs: int = 18) -> Dict:
    """Real surface photograph benchmark on Keiti (Ev) 108 eligible crops.

    1. Photo-to-Photo (other-line) retrieval — direct apples-to-apples vs surface/audit.py (12/108)
    2. Zero-Shot Photo-to-Vector-Bank retrieval — matching real Keiti photos against vector glyphs
       of OTHER tablets (tablet E completely excluded from training & bank!).
    """
    print("\n=== [Keiti Ev Real Surface Photograph Benchmark] ===", flush=True)
    keiti = load_keiti_surface_crops()
    elig = np.where(keiti.eligible_mask)[0]
    print(f"  Loaded {len(keiti.ids)} single-component numbered Keiti crops ({len(elig)} other-line eligible)", flush=True)

    # Prepare 64x64 aspect-preserving crops for raw photo AND ridge mask
    raw64 = np.stack([resize_pad_square(c, size=64, pad_frac=0.06) for c in keiti.raw_crops], axis=0)
    ridge64 = np.stack([resize_pad_square(c, size=64, pad_frac=0.06, bg_val=0.0) for c in keiti.ridge_crops], axis=0)

    # Train a clean zero-Keiti MetricNet on all Barthel glyphs EXCEPT tablet E
    bank_idx = get_no_keiti_vector_bank(atlas, edition="barthel")
    y_bank = atlas.codes[bank_idx]
    X_bank = prepare_masks_64(atlas.masks, bank_idx)
    print(f"  Training zero-Keiti MetricNet on {len(bank_idx)} Barthel glyphs (tablet E excluded)...", flush=True)
    save_path = LOCAL_DIR / "metric_net_no_keiti_barthel.pt"
    model, _ = train_metric_net(
        X_bank,
        y_bank,
        cfg=TrainConfig(epochs=epochs, batch_size=192, seed=42, p_damage=0.30, p_photo=0.45),
        save_path=save_path,
    )

    # Embeddings for Keiti photos
    E_photo_hog = extract_hog_only_batch(raw64)
    E_ridge_hog = extract_hog_only_batch(ridge64)
    E_photo_cnn = encode_images(model, raw64)
    E_ridge_cnn = encode_images(model, ridge64)

    # Frequency baseline (matching surface/audit.py)
    commonest_hits = sum(
        int(Counter(keiti.codes[keiti.lines != keiti.lines[k]]).most_common(1)[0][0] == keiti.codes[k])
        for k in elig
    )

    def _other_line_top1(E: np.ndarray) -> Dict[str, float]:
        sim = E @ E.T
        masked = np.where(keiti.lines[:, None] != keiti.lines[None, :], sim, -2.0)
        pred_idx = masked.argmax(axis=1)
        pred_codes = keiti.codes[pred_idx[elig]]
        true_codes = keiti.codes[elig]
        hits = int((pred_codes == true_codes).sum())
        # Also compute Top-5
        top5_idx = np.argsort(-masked[elig], axis=1)[:, :5]
        top5_hits = int(np.any(keiti.codes[top5_idx] == true_codes[:, None], axis=1).sum())
        return {
            "hits": hits,
            "n": int(len(elig)),
            "top1_pct": round(hits / len(elig) * 100.0, 2),
            "top5_pct": round(top5_hits / len(elig) * 100.0, 2),
        }

    p2p = {
        "previous_ridge_32x32_cosine": {"hits": 12, "n": int(len(elig)), "top1_pct": round(12 / len(elig) * 100.0, 2)},
        "commonest_frequency_baseline": {"hits": commonest_hits, "n": int(len(elig)), "top1_pct": round(commonest_hits / len(elig) * 100.0, 2)},
        "raw_photo_hog": _other_line_top1(E_photo_hog),
        "ridge_hog": _other_line_top1(E_ridge_hog),
        "raw_photo_metric_net": _other_line_top1(E_photo_cnn),
        "ridge_metric_net": _other_line_top1(E_ridge_cnn),
        "photo_hog_plus_metric_net": _other_line_top1(
            (lambda a, b: (a + b) / np.maximum(np.linalg.norm(a + b, axis=1, keepdims=True), 1e-7))(
                0.4 * E_photo_hog[:, :128] if E_photo_hog.shape[1] == 128 else E_photo_cnn,
                E_photo_cnn,
            )
        ),
    }
    # Clean fused similarity for photo-to-photo (HOG + MetricNet)
    sim_fused = 0.35 * (E_photo_hog @ E_photo_hog.T) + 0.65 * (E_photo_cnn @ E_photo_cnn.T)
    masked_f = np.where(keiti.lines[:, None] != keiti.lines[None, :], sim_fused, -2.0)
    pred_f = keiti.codes[masked_f.argmax(axis=1)[elig]]
    top5_f = np.argsort(-masked_f[elig], axis=1)[:, :5]
    p2p["photo_hog_plus_metric_net"] = {
        "hits": int((pred_f == keiti.codes[elig]).sum()),
        "n": int(len(elig)),
        "top1_pct": round(float((pred_f == keiti.codes[elig]).mean()) * 100.0, 2),
        "top5_pct": round(float(np.any(keiti.codes[top5_f] == keiti.codes[elig][:, None], axis=1).mean()) * 100.0, 2),
    }

    print("  Photo-to-Photo (other-line, n={}):".format(len(elig)), flush=True)
    for name, m in p2p.items():
        print(f"    {name:30s}: {m['hits']:3d}/{m['n']} ({m['top1_pct']:5.2f}%)" + (f" | Top-5={m['top5_pct']:5.2f}%" if "top5_pct" in m else ""), flush=True)

    # Zero-shot Photo -> Vector Bank (other tablets, excluding E!)
    E_bank_hog = extract_hog_only_batch(X_bank)
    E_bank_cnn = encode_images(model, X_bank)

    res_p2v_hog = compute_class_scores(E_bank_hog, y_bank, E_photo_hog, proto_weight=0.25)
    res_p2v_cnn = compute_class_scores(E_bank_cnn, y_bank, E_photo_cnn, proto_weight=0.35)
    res_p2v_hyb = fuse_retrieval(res_p2v_hog, res_p2v_cnn, weight_b=0.70)

    p2v = {
        "raw_photo_to_vector_hog": evaluate_predictions(keiti.codes, res_p2v_hog, atlas.tier1_map),
        "raw_photo_to_vector_metric_net": evaluate_predictions(keiti.codes, res_p2v_cnn, atlas.tier1_map),
        "raw_photo_to_vector_hybrid": evaluate_predictions(keiti.codes, res_p2v_hyb, atlas.tier1_map),
    }
    print(f"  Zero-Shot Photo -> Other-Tablet Vector Bank (all {len(keiti.codes)} single-component crops):", flush=True)
    for name, m in p2v.items():
        print(
            f"    {name:30s}: Top-1={m['top1_hits']:3d}/{m['n']} ({m['top1_pct']:5.2f}%) | "
            f"Top-5={m['top5_pct']:5.2f}% | Tier1={m.get('tier1_top1_pct', 0):5.2f}% | "
            f"Sel@70%={m.get('selective_70_pct', 0):5.2f}% | AUROC={m.get('abstention_auroc', 0):.3f}",
            flush=True,
        )

    return {"photo_to_photo": p2p, "zero_shot_photo_to_vector": p2v}


def main() -> None:
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    atlas = load_pixel_atlas()
    results: Dict = {"transfer_v1": {}, "family_holdout": {}}

    # 1. Exact apples-to-apples transfer_v1 (Barthel & Fischer)
    for ed in ("barthel", "fischer"):
        tr, te = get_transfer_v1_split(atlas, ed)
        res, _ = run_vector_split("transfer_v1", ed, atlas, tr, te, epochs=12, save_model=True)
        results["transfer_v1"][ed] = res

    # 2. Strict zero-leak parallel_families holdout (Barthel & Fischer)
    for ed in ("barthel", "fischer"):
        tr, te = get_family_holdout_split(atlas, ed)
        res, _ = run_vector_split("family_holdout", ed, atlas, tr, te, epochs=12, save_model=True)
        results["family_holdout"][ed] = res

    # 3. Real Surface Photograph Benchmark (Keiti Ev)
    results["keiti_surface_photo"] = run_keiti_photo_benchmark(atlas, epochs=12)

    out_path = ID_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"\nSaved full benchmark results to {out_path}", flush=True)


if __name__ == "__main__":
    main()
