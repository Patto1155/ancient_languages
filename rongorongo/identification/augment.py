"""Synthetic damage simulation and surface-photo domain adaptation for Rongorongo glyphs.

Bridges clean vector tracings (alpha.u8) to:
1. Damaged / eroded glyphs (horizontal/vertical bands, wood-chip polygons, stroke gaps)
2. Real surface photographs (raking-light embossing, wood grain, halftone screens,
   chalk/retouched bright grooves, uneven illumination, and blur/noise)
"""

from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter, shift as ndi_shift, zoom as ndi_zoom


def apply_horizontal_band_loss(mask: np.ndarray, y0_frac: float = 1 / 3, y1_frac: float = 7 / 12) -> np.ndarray:
    """Exact match to pixel_experiments artificial horizontal band erasure (rows 64..112 of 192)."""
    out = mask.copy()
    h = out.shape[0]
    r0 = int(round(h * y0_frac))
    r1 = int(round(h * y1_frac))
    out[r0:r1, :] = 0
    return out


def apply_random_damage(img: np.ndarray, rng: np.random.Generator, severity: float = 0.25) -> np.ndarray:
    """Apply structured wood-loss occlusion (band, corner chip, or random patch)."""
    out = img.copy()
    h, w = out.shape
    mode = int(rng.integers(0, 3))
    if mode == 0:
        # Horizontal or vertical crack/band
        band_w = max(2, int(h * rng.uniform(0.12, severity)))
        if rng.random() < 0.5:
            pos = int(rng.integers(0, max(1, h - band_w)))
            out[pos : pos + band_w, :] = 0.0
        else:
            pos = int(rng.integers(0, max(1, w - band_w)))
            out[:, pos : pos + band_w] = 0.0
    elif mode == 1:
        # Corner chip
        cy = int(h * rng.uniform(0.25, 0.45))
        cx = int(w * rng.uniform(0.25, 0.45))
        corner = int(rng.integers(0, 4))
        if corner == 0:
            out[:cy, :cx] = 0.0
        elif corner == 1:
            out[:cy, w - cx :] = 0.0
        elif corner == 2:
            out[h - cy :, :cx] = 0.0
        else:
            out[h - cy :, w - cx :] = 0.0
    else:
        # 1-2 circular/rectangular erosion blobs
        for _ in range(int(rng.integers(1, 3))):
            bh = max(3, int(h * rng.uniform(0.15, severity + 0.1)))
            bw = max(3, int(w * rng.uniform(0.15, severity + 0.1)))
            y0 = int(rng.integers(0, max(1, h - bh)))
            x0 = int(rng.integers(0, max(1, w - bw)))
            out[y0 : y0 + bh, x0 : x0 + bw] = 0.0
    return out


def geometric_jitter(img: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Aspect-ratio jitter (matching real ligature widening/narrowing) + mild shift."""
    h, w = img.shape
    sy = float(rng.uniform(0.86, 1.16))
    sx = float(rng.uniform(0.80, 1.24))
    zoomed = ndi_zoom(img, (sy, sx), order=1)
    zh, zw = zoomed.shape

    canvas = np.zeros((h, w), dtype=np.float32)
    # Center crop or pad
    src_y0 = max(0, (zh - h) // 2)
    src_x0 = max(0, (zw - w) // 2)
    dst_y0 = max(0, (h - zh) // 2)
    dst_x0 = max(0, (w - zw) // 2)
    ch = min(h, zh)
    cw = min(w, zw)
    canvas[dst_y0 : dst_y0 + ch, dst_x0 : dst_x0 + cw] = zoomed[
        src_y0 : src_y0 + ch, src_x0 : src_x0 + cw
    ]

    dy = float(rng.uniform(-0.07 * h, 0.07 * h))
    dx = float(rng.uniform(-0.07 * w, 0.07 * w))
    return np.clip(ndi_shift(canvas, (dy, dx), order=1, mode="constant", cval=0.0), 0.0, 1.0)


def synthesize_surface_photo(mask01: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Render a clean [0,1] glyph mask into a realistic carved-wood / archival-plate appearance.

    Covers three real photographic regimes found in the Rongorongo corpus:
    - Raking-light carved grooves (embossed directional shadow + highlight)
    - Chalk/bright-retouched grooves on dark wood (e.g., Keiti Ev)
    - Dark incised grooves on light wood / historical halftone plate (e.g., Thomson / Kunstkamera)
    """
    h, w = mask01.shape
    regime = int(rng.integers(0, 3))

    # Slightly blur/erode glyph mask to mimic carving depth & photographic PSF
    sigma = float(rng.uniform(0.4, 1.3))
    groove = gaussian_filter(mask01.astype(np.float32), sigma=sigma)

    # Wood grain: anisotropic blurred noise (predominantly horizontal or slightly tilted)
    grain = rng.normal(0.0, 1.0, size=(h, w)).astype(np.float32)
    grain = gaussian_filter(grain, sigma=(0.6, float(rng.uniform(3.0, 8.0))))
    grain = grain / (np.std(grain) + 1e-6)

    # Low-frequency uneven lighting gradient
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yy = (yy / max(1, h - 1)) - 0.5
    xx = (xx / max(1, w - 1)) - 0.5
    illum = float(rng.uniform(-0.25, 0.25)) * xx + float(rng.uniform(-0.25, 0.25)) * yy

    if regime == 0:
        # Raking-light emboss
        gy, gx = np.gradient(groove)
        angle = float(rng.uniform(0, 2 * np.pi))
        emboss = np.cos(angle) * gx + np.sin(angle) * gy
        base = float(rng.uniform(0.35, 0.65))
        img = base + float(rng.uniform(1.5, 3.0)) * emboss - float(rng.uniform(0.1, 0.3)) * groove
        img = img + float(rng.uniform(0.04, 0.12)) * grain + illum
    elif regime == 1:
        # Bright-marked / chalked grooves on dark wood (Keiti-like)
        bg = float(rng.uniform(0.15, 0.38))
        fg_boost = float(rng.uniform(0.35, 0.65))
        img = bg + fg_boost * groove + float(rng.uniform(0.04, 0.12)) * grain + illum
    else:
        # Dark incised grooves on light wood / archival plate
        bg = float(rng.uniform(0.58, 0.85))
        fg_drop = float(rng.uniform(0.30, 0.60))
        img = bg - fg_drop * groove + float(rng.uniform(0.04, 0.11)) * grain + illum

    # Optional halftone / print-screen pattern (like the 1988 P scan)
    if rng.random() < 0.25:
        freq = float(rng.uniform(0.8, 1.8))
        screen = np.sin(freq * (yy * h + xx * w)) * np.sin(freq * (yy * h - xx * w))
        img = img + float(rng.uniform(0.02, 0.06)) * screen

    # Sensor noise
    img = img + rng.normal(0.0, float(rng.uniform(0.01, 0.045)), size=(h, w)).astype(np.float32)
    return np.clip(img, 0.0, 1.0)


def to_dual_channel(img01: np.ndarray) -> np.ndarray:
    """Convert a 2D [0,1] mask or grayscale photo into a domain-invariant 2-channel tensor (2, H, W).

    Channel 0: contrast-normalized intensity (z-scored & clipped, polarity-aligned when possible)
    Channel 1: normalized Sobel gradient magnitude (invariant to bright-vs-dark polarity & lighting)
    """
    arr = img01.astype(np.float32)
    # Channel 0: local-contrast standardized intensity
    mean = float(arr.mean())
    std = float(arr.std())
    ch0 = (arr - mean) / (std + 1e-5)
    ch0 = np.clip(ch0, -3.0, 3.0) / 3.0

    # Channel 1: Sobel-like gradient magnitude (polarity-invariant!)
    gy, gx = np.gradient(arr)
    mag = np.hypot(gx, gy)
    m_std = float(mag.std())
    ch1 = (mag - float(mag.mean())) / (m_std + 1e-5)
    ch1 = np.clip(ch1, -3.0, 3.0) / 3.0

    return np.stack([ch0, ch1], axis=0).astype(np.float32)
