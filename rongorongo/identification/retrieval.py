"""Calibrated retrieval, hybrid class scoring, and abstention metrics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
from sklearn.metrics import roc_auc_score


@dataclass
class RetrievalResult:
    classes: np.ndarray        # (C,) sorted unique class codes in bank
    class_scores: np.ndarray   # (N_q, C) class similarity scores
    top1_pred: np.ndarray      # (N_q,) int32 predicted class
    top5_pred: np.ndarray      # (N_q, 5) int32 top-5 predicted classes
    confidence: np.ndarray     # (N_q,) float32 calibrated confidence for abstention
    nn_bank_idx: np.ndarray    # (N_q,) int64 index into bank of closest exemplar


def compute_class_scores(
    E_bank: np.ndarray,
    y_bank: np.ndarray,
    E_query: np.ndarray,
    proto_weight: float = 0.35,
    topk_per_class: int = 1,
) -> RetrievalResult:
    """Compute per-class similarity combining exemplar max-sim and class centroid similarity."""
    classes = np.unique(y_bank)
    order = np.argsort(y_bank)
    y_sorted = y_bank[order]
    E_sorted = E_bank[order]
    starts = np.searchsorted(y_sorted, classes)
    ends = np.append(starts[1:], len(y_sorted))

    # Build L2-normalized class prototypes
    protos = np.zeros((len(classes), E_bank.shape[1]), dtype=np.float32)
    for ci, (s, e) in enumerate(zip(starts, ends)):
        mean_v = E_sorted[s:e].mean(axis=0)
        protos[ci] = mean_v / max(float(np.linalg.norm(mean_v)), 1e-7)

    n_q = len(E_query)
    class_scores = np.zeros((n_q, len(classes)), dtype=np.float32)
    nn_bank_idx = np.zeros(n_q, dtype=np.int64)

    chunk = 512
    for start in range(0, n_q, chunk):
        end = min(n_q, start + chunk)
        Q = E_query[start:end]
        sim_all = Q @ E_sorted.T  # (B, N_bank)
        nn_local = sim_all.argmax(axis=1)
        nn_bank_idx[start:end] = order[nn_local]

        # Per-class max similarity (fast vectorized reduceat)
        max_sim = np.maximum.reduceat(sim_all, starts, axis=1)
        proto_sim = Q @ protos.T
        class_scores[start:end] = (1.0 - proto_weight) * max_sim + proto_weight * proto_sim

    # Top-5 predictions and margin-based confidence
    k = min(5, len(classes))
    top_idx = np.argpartition(-class_scores, kth=k - 1, axis=1)[:, :k]
    row_arange = np.arange(n_q)[:, None]
    top_vals = class_scores[row_arange, top_idx]
    sort_order = np.argsort(-top_vals, axis=1)
    top_idx = top_idx[row_arange, sort_order]
    top_vals = top_vals[row_arange, sort_order]

    top1_pred = classes[top_idx[:, 0]].astype(np.int32)
    top5_pred = classes[top_idx].astype(np.int32)
    # Confidence = top1 similarity + 0.5 * margin(top1 - top2)
    margin = top_vals[:, 0] - top_vals[:, 1] if k >= 2 else top_vals[:, 0]
    confidence = (0.5 * top_vals[:, 0] + 0.5 * margin).astype(np.float32)

    return RetrievalResult(
        classes=classes,
        class_scores=class_scores,
        top1_pred=top1_pred,
        top5_pred=top5_pred,
        confidence=confidence,
        nn_bank_idx=nn_bank_idx,
    )


def fuse_retrieval(
    res_a: RetrievalResult,
    res_b: RetrievalResult,
    weight_b: float = 0.65,
) -> RetrievalResult:
    """Fuse two RetrievalResults sharing the same sorted classes via z-scored class similarities."""
    assert np.array_equal(res_a.classes, res_b.classes)

    def _row_z(s: np.ndarray) -> np.ndarray:
        mu = s.mean(axis=1, keepdims=True)
        sd = s.std(axis=1, keepdims=True) + 1e-6
        return (s - mu) / sd

    fused = (1.0 - weight_b) * _row_z(res_a.class_scores) + weight_b * _row_z(res_b.class_scores)
    n_q = len(fused)
    k = min(5, len(res_a.classes))
    top_idx = np.argpartition(-fused, kth=k - 1, axis=1)[:, :k]
    row_arange = np.arange(n_q)[:, None]
    top_vals = fused[row_arange, top_idx]
    sort_order = np.argsort(-top_vals, axis=1)
    top_idx = top_idx[row_arange, sort_order]
    top_vals = top_vals[row_arange, sort_order]

    top1_pred = res_a.classes[top_idx[:, 0]].astype(np.int32)
    top5_pred = res_a.classes[top_idx].astype(np.int32)
    margin = top_vals[:, 0] - top_vals[:, 1] if k >= 2 else top_vals[:, 0]
    confidence = (0.35 * res_b.confidence + 0.35 * res_a.confidence + 0.30 * (margin / 4.0)).astype(np.float32)

    return RetrievalResult(
        classes=res_a.classes,
        class_scores=fused.astype(np.float32),
        top1_pred=top1_pred,
        top5_pred=top5_pred,
        confidence=confidence,
        nn_bank_idx=res_b.nn_bank_idx,
    )


def evaluate_predictions(
    y_true: np.ndarray,
    res: RetrievalResult,
    tier1_map: Optional[Dict[int, str]] = None,
) -> Dict[str, float]:
    """Compute exact Top-1, Top-5, Macro Recall, Horley Tier-1 Top-1, Selective@70%, and Abstention AUROC."""
    ok1 = y_true == res.top1_pred
    ok5 = np.any(res.top5_pred == y_true[:, None], axis=1)
    macro = float(np.mean([ok1[y_true == c].mean() for c in np.unique(y_true)]))

    metrics: Dict[str, float] = {
        "n": int(len(y_true)),
        "top1_hits": int(ok1.sum()),
        "top1_pct": round(float(ok1.mean()) * 100.0, 2),
        "top5_pct": round(float(ok5.mean()) * 100.0, 2),
        "macro_recall_pct": round(macro * 100.0, 2),
    }

    if tier1_map:
        t_true = np.array([tier1_map.get(int(c), str(int(c))) for c in y_true])
        t_pred = np.array([tier1_map.get(int(c), str(int(c))) for c in res.top1_pred])
        metrics["tier1_top1_pct"] = round(float((t_true == t_pred).mean()) * 100.0, 2)

    # Selective accuracy at 70% coverage (abstaining on lowest 30% confidence)
    if len(y_true) >= 10:
        thresh70 = float(np.quantile(res.confidence, 0.30))
        keep70 = res.confidence >= thresh70
        metrics["selective_70_pct"] = round(float(ok1[keep70].mean()) * 100.0, 2)
        if 0 < ok1.sum() < len(ok1):
            metrics["abstention_auroc"] = round(float(roc_auc_score(ok1.astype(int), res.confidence)), 4)
        else:
            metrics["abstention_auroc"] = 0.0

    return metrics
