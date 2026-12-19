"""Unit tests for leak-free splits, damage/photo augmentations, and retrieval calibration."""

from __future__ import annotations

import numpy as np

from augment import (
    apply_horizontal_band_loss,
    apply_random_damage,
    geometric_jitter,
    synthesize_surface_photo,
    to_dual_channel,
)
from data import (
    get_family_holdout_split,
    get_transfer_v1_split,
    load_keiti_surface_crops,
    load_pixel_atlas,
    resize_pad_square,
)
from features import downsample_box, extract_single_geometric
from retrieval import compute_class_scores, evaluate_predictions, fuse_retrieval


def test_leak_free_splits() -> None:
    atlas = load_pixel_atlas()

    for ed in ("barthel", "fischer"):
        tr, te = get_transfer_v1_split(atlas, ed)
        assert len(tr) == 7425, f"Expected 7425 train for {ed}, got {len(tr)}"
        assert len(te) == 507, f"Expected 507 test for {ed}, got {len(te)}"
        assert set(atlas.items[tr]).isdisjoint(set(atlas.items[te])), "Item leak in transfer_v1"

        tr_f, te_f = get_family_holdout_split(atlas, ed)
        tr_fams = {atlas.families[it] for it in atlas.items[tr_f]}
        te_fams = {atlas.families[it] for it in atlas.items[te_f]}
        assert tr_fams == {"cluster_01"}
        assert tr_fams.isdisjoint(te_fams), "Parallel family leak in family_holdout"


def test_keiti_surface_counts() -> None:
    keiti = load_keiti_surface_crops()
    assert int(keiti.eligible_mask.sum()) == 108, f"Expected 108 eligible Keiti crops, got {keiti.eligible_mask.sum()}"
    c64 = resize_pad_square(keiti.raw_crops[0], size=64)
    assert c64.shape == (64, 64) and c64.dtype == np.float32


def test_augment_and_features() -> None:
    rng = np.random.default_rng(7)
    mask = np.zeros((64, 64), dtype=np.float32)
    mask[16:48, 20:44] = 1.0

    band = apply_horizontal_band_loss(mask)
    assert band[24:36, :].sum() == 0.0

    dmg = apply_random_damage(mask, rng)
    assert dmg.shape == (64, 64)

    jit = geometric_jitter(mask, rng)
    assert jit.shape == (64, 64) and 0.0 <= jit.min() and jit.max() <= 1.0

    photo = synthesize_surface_photo(mask, rng)
    assert photo.shape == (64, 64) and 0.0 <= photo.min() and photo.max() <= 1.0

    dual = to_dual_channel(photo)
    assert dual.shape == (2, 64, 64) and np.isfinite(dual).all()

    f_vec = extract_single_geometric(mask, is_photo=False)
    f_pho = extract_single_geometric(photo, is_photo=True)
    assert np.isclose(np.linalg.norm(f_vec), 1.0, atol=1e-4)
    assert np.isclose(np.linalg.norm(f_pho), 1.0, atol=1e-4)


def test_retrieval_and_fusion() -> None:
    rng = np.random.default_rng(123)
    E_bank = rng.normal(size=(60, 16)).astype(np.float32)
    E_bank /= np.linalg.norm(E_bank, axis=1, keepdims=True)
    y_bank = np.repeat(np.arange(1, 11, dtype=np.int32), 6)

    # Queries close to bank items
    E_q = E_bank[:20] + 0.05 * rng.normal(size=(20, 16)).astype(np.float32)
    E_q /= np.linalg.norm(E_q, axis=1, keepdims=True)
    y_q = y_bank[:20]

    r1 = compute_class_scores(E_bank, y_bank, E_q)
    r2 = compute_class_scores(E_bank, y_bank, E_q)
    rf = fuse_retrieval(r1, r2, weight_b=0.5)
    m = evaluate_predictions(y_q, rf)
    assert m["top1_pct"] == 100.0


if __name__ == "__main__":
    test_leak_free_splits()
    test_keiti_surface_counts()
    test_augment_and_features()
    test_retrieval_and_fusion()
    print("All identification unit tests passed!")
