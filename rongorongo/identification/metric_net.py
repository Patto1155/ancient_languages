"""Tier B: Damage- and Photo-Adapted PyTorch Metric-Learning CNN (ResNet-SE + CosFace).

Trained strictly on leak-free splits with online:
- Geometric jitter (aspect-ratio, shift — mirroring real ligature compression/widening)
- Structured wood-loss occlusion (bands, corner chips, erosion blobs)
- Synthetic surface-photo rendering (raking-light emboss, chalk/bright-marked wood, halftone plates)

Produces 128-D L2-normalized embeddings that work across intact vectors, damaged glyphs,
and real surface photographs.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

from augment import (
    apply_random_damage,
    geometric_jitter,
    synthesize_surface_photo,
    to_dual_channel,
)


class SEBlock(nn.Module):
    def __init__(self, ch: int, reduction: int = 8) -> None:
        super().__init__()
        mid = max(8, ch // reduction)
        self.fc1 = nn.Linear(ch, mid)
        self.fc2 = nn.Linear(mid, ch)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        w = x.mean(dim=(2, 3))
        w = torch.sigmoid(self.fc2(F.silu(self.fc1(w)))).unsqueeze(-1).unsqueeze(-1)
        return x * w


class ResBlock(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, stride: int = 1) -> None:
        super().__init__()
        self.conv1 = nn.Conv2d(in_ch, out_ch, 3, stride=stride, padding=1, bias=False)
        self.bn1 = nn.BatchNorm2d(out_ch)
        self.conv2 = nn.Conv2d(out_ch, out_ch, 3, stride=1, padding=1, bias=False)
        self.bn2 = nn.BatchNorm2d(out_ch)
        self.se = SEBlock(out_ch)
        if stride != 1 or in_ch != out_ch:
            self.shortcut = nn.Sequential(
                nn.Conv2d(in_ch, out_ch, 1, stride=stride, bias=False),
                nn.BatchNorm2d(out_ch),
            )
        else:
            self.shortcut = nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = F.silu(self.bn1(self.conv1(x)))
        h = self.se(self.bn2(self.conv2(h)))
        return F.silu(h + self.shortcut(x))


class GlyphMetricNet(nn.Module):
    """Fast 4-stage ResNet-SE with stride-2 stem (~340K params) -> 128-D L2-normalized embedding."""

    def __init__(self, in_ch: int = 2, emb_dim: int = 128) -> None:
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(in_ch, 32, 3, stride=2, padding=1, bias=False),  # 32x32
            nn.BatchNorm2d(32),
            nn.SiLU(),
        )
        self.stage1 = ResBlock(32, 48, stride=1)   # 32x32
        self.stage2 = ResBlock(48, 80, stride=2)   # 16x16
        self.stage3 = ResBlock(80, 128, stride=2)  # 8x8
        self.stage4 = ResBlock(128, 160, stride=2) # 4x4
        self.head = nn.Sequential(
            nn.Dropout(0.15),
            nn.Linear(160 * 2, emb_dim, bias=False),
            nn.BatchNorm1d(emb_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.stem(x)
        h = self.stage1(h)
        h = self.stage2(h)
        h = self.stage3(h)
        h = self.stage4(h)
        avg_p = h.mean(dim=(2, 3))
        max_p = h.amax(dim=(2, 3))
        emb = self.head(torch.cat([avg_p, max_p], dim=1))
        return F.normalize(emb, p=2, dim=1)


class CosFaceHead(nn.Module):
    """Cosine-margin classifier head for long-tail metric learning."""

    def __init__(self, emb_dim: int, num_classes: int, scale: float = 18.0, margin: float = 0.22) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.empty(num_classes, emb_dim))
        nn.init.xavier_uniform_(self.weight)
        self.scale = scale
        self.margin = margin

    def forward(self, emb: torch.Tensor, targets: Optional[torch.Tensor] = None) -> torch.Tensor:
        w = F.normalize(self.weight, p=2, dim=1)
        cos = F.linear(emb, w)
        if targets is None:
            return cos * self.scale
        one_hot = F.one_hot(targets, num_classes=w.size(0)).float()
        logits = (cos - one_hot * self.margin) * self.scale
        return logits


class GlyphAugDataset(Dataset):
    """Online domain- and damage-augmented dataset for training GlyphMetricNet."""

    def __init__(
        self,
        imgs64: np.ndarray,
        labels: np.ndarray,
        seed: int = 42,
        p_jitter: float = 0.75,
        p_damage: float = 0.30,
        p_photo: float = 0.30,
    ) -> None:
        self.imgs = imgs64
        self.labels = labels
        self.rng = np.random.default_rng(seed)
        self.p_jitter = p_jitter
        self.p_damage = p_damage
        self.p_photo = p_photo

    def __len__(self) -> int:
        return len(self.imgs)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        img = self.imgs[idx]
        if self.rng.random() < self.p_jitter:
            img = geometric_jitter(img, self.rng)
        if self.rng.random() < self.p_damage:
            img = apply_random_damage(img, self.rng, severity=0.28)
        if self.rng.random() < self.p_photo:
            img = synthesize_surface_photo(img, self.rng)
        dual = to_dual_channel(img)
        return torch.from_numpy(dual), int(self.labels[idx])


@dataclass
class TrainConfig:
    epochs: int = 12
    batch_size: int = 192
    lr: float = 4.0e-3
    weight_decay: float = 1e-4
    emb_dim: int = 128
    seed: int = 42
    p_damage: float = 0.30
    p_photo: float = 0.30
    num_threads: int = 8
    num_workers: int = 2


def train_metric_net(
    imgs64_train: np.ndarray,
    y_train: np.ndarray,
    cfg: TrainConfig = TrainConfig(),
    save_path: Optional[Path] = None,
) -> Tuple[GlyphMetricNet, np.ndarray]:
    """Train GlyphMetricNet with CosFace loss on CPU and return (model, sorted_classes)."""
    torch.manual_seed(cfg.seed)
    np.random.seed(cfg.seed)
    torch.set_num_threads(cfg.num_threads)

    classes = np.unique(y_train)
    cls_to_idx = {int(c): i for i, c in enumerate(classes)}
    y_idx = np.array([cls_to_idx[int(c)] for c in y_train], dtype=np.int64)

    ds = GlyphAugDataset(
        imgs64_train,
        y_idx,
        seed=cfg.seed,
        p_damage=cfg.p_damage,
        p_photo=cfg.p_photo,
    )
    loader = DataLoader(
        ds,
        batch_size=cfg.batch_size,
        shuffle=True,
        drop_last=True,
        num_workers=cfg.num_workers,
        persistent_workers=cfg.num_workers > 0,
    )

    model = GlyphMetricNet(in_ch=2, emb_dim=cfg.emb_dim)
    head = CosFaceHead(cfg.emb_dim, len(classes), scale=18.0, margin=0.22)

    opt = torch.optim.AdamW(
        list(model.parameters()) + list(head.parameters()),
        lr=cfg.lr,
        weight_decay=cfg.weight_decay,
    )
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt,
        max_lr=cfg.lr,
        epochs=cfg.epochs,
        steps_per_epoch=max(1, len(loader)),
        pct_start=0.2,
    )
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)

    model.train()
    head.train()
    for epoch in range(1, cfg.epochs + 1):
        total_loss = 0.0
        n_batches = 0
        for bx, by in loader:
            opt.zero_grad(set_to_none=True)
            emb = model(bx)
            logits = head(emb, by)
            loss = criterion(logits, by)
            loss.backward()
            opt.step()
            sched.step()
            total_loss += float(loss.item())
            n_batches += 1
        if epoch in (1, 4, 8, cfg.epochs):
            print(f"    [MetricNet] epoch {epoch:02d}/{cfg.epochs} loss={total_loss / max(1, n_batches):.4f}", flush=True)

    model.eval()
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        torch.save({"state_dict": model.state_dict(), "classes": classes, "emb_dim": cfg.emb_dim}, save_path)
    return model, classes


@torch.no_grad()
def encode_images(model: GlyphMetricNet, imgs64: np.ndarray, batch_size: int = 256) -> np.ndarray:
    """Encode (N, 64, 64) float32 [0,1] images (vectors OR photos) into (N, D) L2-normalized embeddings."""
    model.eval()
    out = []
    for start in range(0, len(imgs64), batch_size):
        chunk = imgs64[start : start + batch_size]
        dual = np.stack([to_dual_channel(chunk[i]) for i in range(len(chunk))], axis=0)
        t = torch.from_numpy(dual)
        emb = model(t).cpu().numpy()
        out.append(emb)
    return np.vstack(out).astype(np.float32)
