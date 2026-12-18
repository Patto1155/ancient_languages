# Rongorongo Character Identification Engine (v2)

Leak-free, damage-aware, and photo-adapted character identification engine for the Rongorongo corpus.

## Architecture

1. **Tier A — Multi-Scale Geometric & Structural Encoder (`features.py`)**
   - Multi-scale unsigned HOG (`8×8` and `16×16` cells) — polarity-invariant across vector tracings and real photographs.
   - Exponential Distance-Transform (Chamfer) pyramid — tolerates 3–6 px stroke shifts and width changes.
   - Silhouette + H/V projections, optionally projected via leak-free **PCA + Shrinkage LDA** fit strictly on the training split.
2. **Tier B — Damage- & Photo-Adapted Metric-Learning CNN (`metric_net.py`)**
   - Compact 4-stage ResNet-SE (`~340K` parameters) taking a 2-channel `64×64` representation `[standardized intensity, Sobel gradient magnitude]`.
   - Trained with **CosFace** cosine-margin loss on leak-free splits with online:
     - Aspect-ratio & shift jitter (matching real ligature widening/narrowing)
     - Structured wood-loss occlusion (horizontal/vertical cracks, corner chips, erosion blobs)
     - Synthetic surface-photo rendering (raking-light emboss, chalk/bright-marked wood, dark incised halftone plates)
3. **Hybrid Retrieval & Calibrated Abstention (`retrieval.py`)**
   - Combines exemplar max-similarity and class-centroid similarity across Tier A and Tier B via z-scored class-score fusion.
   - Produces calibrated confidence scores (`top1_sim + margin`) for selective prediction and abstention on damaged/unknown glyphs.

## Reproduce

```bash
cd rongorongo/identification
./.venv/bin/python test_identification.py
./.venv/bin/python benchmark.py
```

Identify a specific atlas glyph or photo crop:

```bash
./.venv/bin/python identify.py --vector-id barthel/Gv06/0008
./.venv/bin/python identify.py --image /path/to/crop.png --edition barthel
```
