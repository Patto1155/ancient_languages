"""Transfer raw 400/600 drawing categories across objects and suffixes."""

from collections import Counter
import json
import numpy as np
from sklearn.preprocessing import normalize
from identification.data import load_pixel_atlas
from identification.features import downsample_box, extract_hog_only_batch
from variants.object_test import PAIRS, SHARED, ROOT


def compare(scores, labels, tablets, suffixes):
    """Concordance on opposite-class pairs within tablet and suffix."""
    pairs = Counter()
    for i in np.flatnonzero(labels == 4):
        others = (labels == 6) & (tablets == tablets[i]) & (suffixes == suffixes[i])
        for d in scores[i] - scores[others]:
            pairs["correct" if d > 0 else "wrong" if d < 0 else "tie"] += 1
    return pairs


def classify(atlas, ed, region):
    idx = np.flatnonzero(
        (atlas.editions == ed)
        & np.isin(atlas.codes, [b + i for b in (400, 600) for i in [0, *PAIRS]])
    )
    x = np.stack([downsample_box(atlas.masks[i]) for i in idx])
    if region == "upper":
        x[:, 32:] = 0
    if region == "lower":
        x[:, :32] = 0
    z = normalize(extract_hog_only_batch(x))
    t = atlas.items[idx]
    y, suffix = np.divmod(atlas.codes[idx], 100)
    test = np.isin(t, list(SHARED))
    train = ~test & (t != "I") & (suffix == 0)
    hashes = np.array([atlas.rows[i]["sha256"] for i in idx])
    duplicate = np.isin(hashes, hashes[train]) & test
    centers = normalize(np.stack([z[train & (y == a)].mean(0) for a in (4, 6)]))
    margin = z @ (centers[0] - centers[1])
    pred = np.where(margin > 0, 4, 6)
    result = dict(training=Counter(map(int, y[train])), duplicates=int(duplicate.sum()))
    for name, mask in [
        ("base", test & (suffix == 0)),
        ("derived", test & (suffix != 0)),
    ]:
        counts = Counter(f"{a}->{b}" for a, b in zip(y[mask], pred[mask]))
        result[name] = dict(
            confusion=counts,
            balanced=float(
                np.mean([np.mean(pred[mask & (y == a)] == a) for a in (4, 6)])
            ),
            matched=compare(margin[mask], y[mask], t[mask], suffix[mask]),
        )
    result["GK"] = {
        atlas.rows[idx[j]]["id"]: [int(atlas.codes[idx[j]]), int(pred[j])]
        for j in np.flatnonzero(np.isin(t, ["G", "K"]))
    }
    return result


def study():
    atlas = load_pixel_atlas()
    return {
        ed: {
            region: classify(atlas, ed, region)
            for region in ("whole", "upper", "lower")
        }
        for ed in ("barthel", "fischer")
    }


if __name__ == "__main__":
    (ROOT / "shape.json").write_text(json.dumps(study(), indent=2) + "\n")
