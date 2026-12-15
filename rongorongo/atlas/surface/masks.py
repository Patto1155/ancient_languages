"""Single-channel, row-major bytes. No code or template inputs."""

import numpy as np
from scipy.ndimage import gaussian_filter


def ridges(image, bright=False):
    # Positive across-valley second derivative, suppress isotropic spots.
    a = np.asarray(image, dtype=float) * (-1 if bright else 1)
    response = np.zeros_like(a)
    for s in (0.9, 1.6, 2.5):
        yy, xy, xx = [
            gaussian_filter(a, s, order=o) * s * s for o in [(2, 0), (1, 1), (0, 2)]
        ]
        delta = np.hypot(xx - yy, 2 * xy)
        across = (xx + yy + delta) / 2
        along = (xx + yy - delta) / 2
        response = np.maximum(response, across - abs(along))
    return response > max(1.0, np.percentile(response, 85) * 0.75)


def planes(labels):
    a = np.asarray(labels)
    if a.ndim != 2 or not np.isin(a, [0, 1, 2, 3]).all():
        raise ValueError("invalid label map")
    return tuple((255 * (a == n)).astype("uint8").tobytes() for n in (1, 2, 3))


def cosine(left, right):
    """Aligned, equal-sized masks only. Abstain when either has no usable ink."""

    def unpack(m):
        g, u, d = [np.frombuffer(b, dtype="uint8") > 0 for b in m]
        return g, ~(u | d)

    a, va = unpack(left)
    b, vb = unpack(right)
    if a.shape != b.shape:
        raise ValueError("register both crops first")
    valid = va & vb
    denom = np.sqrt((a & valid).sum() * (b & valid).sum())
    return float((a & b & valid).sum() / denom) if denom else None


def compare(left, right, shape, skeleton=False):
    """Intersect both validity masks before and after optional skeletonization."""
    if any(len(b) != np.prod(shape) for b in (*left, *right)):
        raise ValueError("unequal mask geometry")
    if not skeleton:
        return cosine(left, right)
    from skimage.morphology import skeletonize

    a, b = [
        np.frombuffer(m[0], dtype=np.uint8).reshape(shape) > 0 for m in (left, right)
    ]
    valid = np.logical_and.reduce(
        [
            np.frombuffer(buf, dtype=np.uint8).reshape(shape) == 0
            for m in (left, right)
            for buf in m[1:]
        ]
    )
    return cosine(*(planes(skeletonize(image & valid)) for image in (a, b)))
