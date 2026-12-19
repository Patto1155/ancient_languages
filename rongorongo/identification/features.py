"""Tier A: Multi-modal geometric & structural feature extraction + metric projection.

Extracts polarity-tolerant, shift-tolerant shape descriptors from 64x64 glyph images:
- Multi-scale Histogram of Oriented Gradients (HOG, unsigned 8 bins at 8x8 and 16x16 cells)
- Distance-transform chamfer pyramid (smooth spatial overlap under stroke shifts)
- Downsampled silhouette + horizontal/vertical projection profiles + ink/moment statistics

Plus leak-free supervised metric projection (PCA + Regularized LDA) fit strictly on train.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.feature import hog
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis


def downsample_box(img: np.ndarray, out_size: int = 64) -> np.ndarray:
    """Fast box-filter downsample from (192, 192) -> (64, 64) float32 in [0, 1]."""
    h, w = img.shape
    if h == out_size and w == out_size:
        return img.astype(np.float32) / (255.0 if img.dtype == np.uint8 else 1.0)
    if h % out_size == 0 and w % out_size == 0:
        fy = h // out_size
        fx = w // out_size
        arr = img.astype(np.float32)
        if img.dtype == np.uint8:
            arr = arr / 255.0
        return arr.reshape(out_size, fy, out_size, fx).mean(axis=(1, 3))
    # Fallback via PIL
    from PIL import Image

    arr_u8 = img if img.dtype == np.uint8 else np.clip(img * 255.0, 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(arr_u8).resize((out_size, out_size), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0


def extract_single_geometric(img64: np.ndarray, is_photo: bool = False) -> np.ndarray:
    """Extract a rich L2-normalized geometric feature vector from a 64x64 float32 [0,1] image."""
    # 1. Multi-scale HOG (polarity-invariant unsigned gradients: works on vectors AND photos!)
    hog_coarse = hog(
        img64,
        orientations=8,
        pixels_per_cell=(16, 16),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        feature_vector=True,
    ).astype(np.float32)  # 3*3*2*2*8 = 288

    hog_fine = hog(
        img64,
        orientations=8,
        pixels_per_cell=(8, 8),
        cells_per_block=(2, 2),
        block_norm="L2-Hys",
        feature_vector=True,
    ).astype(np.float32)  # 7*7*2*2*8 = 1568

    # Normalize each block separately so scales balance cleanly
    hog_coarse = hog_coarse / (np.linalg.norm(hog_coarse) + 1e-7)
    hog_fine = hog_fine / (np.linalg.norm(hog_fine) + 1e-7)

    if is_photo:
        # For raw photos without binary masks, rely on polarity-invariant HOG + gradient magnitude pyramid
        gy, gx = np.gradient(img64)
        mag = np.hypot(gx, gy).astype(np.float32)
        mag_16 = mag.reshape(16, 4, 16, 4).mean(axis=(1, 3)).ravel()
        mag_16 = mag_16 / (np.linalg.norm(mag_16) + 1e-7)
        feat = np.concatenate([hog_coarse * 0.9, hog_fine * 1.2, mag_16 * 0.6])
        return feat / (np.linalg.norm(feat) + 1e-7)

    # 2. Chamfer / Distance-Transform field (tolerates 3-6px stroke translations & width shifts)
    binary = img64 > 0.25
    if binary.any():
        dt = distance_transform_edt(~binary).astype(np.float32)
        chamfer = np.exp(-dt / 4.0)
    else:
        chamfer = np.zeros_like(img64, dtype=np.float32)
    chamfer_16 = chamfer.reshape(16, 4, 16, 4).mean(axis=(1, 3)).ravel()
    chamfer_16 = chamfer_16 / (np.linalg.norm(chamfer_16) + 1e-7)

    # 3. 16x16 silhouette + 16-bin H/V projections
    sil_16 = img64.reshape(16, 4, 16, 4).mean(axis=(1, 3)).ravel()
    sil_16 = sil_16 / (np.linalg.norm(sil_16) + 1e-7)

    proj_h = img64.mean(axis=1).reshape(16, 4).mean(axis=1)
    proj_v = img64.mean(axis=0).reshape(16, 4).mean(axis=1)
    proj = np.concatenate([proj_h, proj_v]).astype(np.float32)
    proj = proj / (np.linalg.norm(proj) + 1e-7)

    feat = np.concatenate([
        hog_coarse * 0.85,
        hog_fine * 1.15,
        chamfer_16 * 1.0,
        sil_16 * 0.8,
        proj * 0.4,
    ]).astype(np.float32)
    return feat / (np.linalg.norm(feat) + 1e-7)


def extract_batch_geometric(imgs64: np.ndarray, is_photo: bool = False) -> np.ndarray:
    """Extract geometric features for a batch (N, 64, 64) float32."""
    out = [extract_single_geometric(imgs64[i], is_photo=is_photo) for i in range(len(imgs64))]
    return np.vstack(out).astype(np.float32)


def extract_hog_only_batch(imgs64: np.ndarray) -> np.ndarray:
    """Polarity-invariant HOG-only descriptor (shared space for vector masks AND raw photos)."""
    out = [extract_single_geometric(imgs64[i], is_photo=True) for i in range(len(imgs64))]
    return np.vstack(out).astype(np.float32)


@dataclass
class GeometricMetricProjector:
    """Leak-free PCA + Shrinkage LDA metric projector trained strictly on training split."""

    pca: PCA
    lda: LinearDiscriminantAnalysis
    dim: int

    @classmethod
    def fit(cls, X_train: np.ndarray, y_train: np.ndarray, pca_dim: int = 256, lda_dim: int = 128) -> "GeometricMetricProjector":
        # Filter to classes with >= 2 samples for LDA stability
        uniq, counts = np.unique(y_train, return_counts=True)
        valid_classes = set(uniq[counts >= 2].tolist())
        mask = np.array([y in valid_classes for y in y_train], dtype=bool)

        n_pca = min(pca_dim, X_train.shape[1], int(mask.sum()) - 1)
        pca = PCA(n_components=n_pca, whiten=False, random_state=42)
        Z = pca.fit_transform(X_train[mask])

        n_classes = len(valid_classes)
        n_lda = min(lda_dim, n_classes - 1, n_pca)
        lda = LinearDiscriminantAnalysis(solver="eigen", shrinkage="auto", n_components=n_lda)
        lda.fit(Z, y_train[mask])
        return cls(pca=pca, lda=lda, dim=n_lda)

    def transform(self, X: np.ndarray) -> np.ndarray:
        Z = self.pca.transform(X)
        E = self.lda.transform(Z).astype(np.float32)
        norms = np.linalg.norm(E, axis=1, keepdims=True)
        return E / np.maximum(norms, 1e-7)
