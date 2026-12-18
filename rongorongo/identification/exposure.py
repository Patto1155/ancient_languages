"""Read-only Keiti replay. Pass the original checkpoint directory as argv[1]."""

import hashlib, json, sqlite3, sys
from collections import Counter
from pathlib import Path
import numpy as np
import torch
from PIL import Image
import data as d
from features import extract_hog_only_batch


def digest(x):
    return hashlib.sha256(x).hexdigest()


def audit(a, root):
    out = {}
    for ed in ["barthel", "fischer"]:
        splits = {
            "transfer_v1": d.get_transfer_v1_split(a, ed),
            "family_holdout": d.get_family_holdout_split(a, ed),
        }
        if ed == "barthel":
            splits["no_keiti"] = d.get_no_keiti_vector_bank(a), []
        for key, (tr, te) in splits.items():
            f = root / f"metric_net_{key}_{ed}.pt"
            state = torch.load(f, map_location="cpu", weights_only=False)

            def ids(idx):
                return digest("\n".join(a.rows[i]["id"] for i in idx).encode())

            masks = {a.rows[i]["sha256"] for i in tr}
            out[f.name] = dict(
                checkpoint=digest(f.read_bytes()),
                fields=sorted(state),
                classes_match=np.array_equal(np.unique(a.codes[tr]), state["classes"]),
                train=ids(tr),
                test=ids(te),
                items=sorted(set(a.items[tr].tolist())),
                n=len(tr),
                test_n=len(te),
                exact_test_overlap=sum(a.rows[i]["sha256"] in masks for i in te),
            )
    return out


def replay():
    k = d.load_keiti_surface_crops()
    db = sqlite3.connect(f"file:{d.SURFACE_LOCAL}/surface.sqlite?mode=ro", uri=True)
    db.execute("attach ? as a", (f"file:{d.ATLAS_DIR}/local/atlas.sqlite?mode=ro",))
    rows = db.execute("""select m.id,m.code,bbox_px from regions join surfaces using(surface_id)
 join blind_tracings using(region_id) join a.marks m on json_extract(ceipp_anchor,'$[0]')=m.id
 where method='ridge_filter' and source_url like '%E-v_Keiti.jpg' and json_array_length(ceipp_anchor)=1
 and status='numbered' and m.code is not null and uncertain_mask!=zeroblob(length(uncertain_mask)) order by region_id""").fetchall()
    assert [(m, int(c)) for m, c, b in rows] == list(zip(k.ids, k.codes))
    old = np.stack(
        [
            np.asarray(
                Image.fromarray(x).resize((32, 32), Image.Resampling.BILINEAR), float
            ).ravel()
            for x in k.ridge_crops
        ]
    )
    old /= np.linalg.norm(old, axis=1)[:, None]
    hog = extract_hog_only_batch(
        np.stack(
            [
                d.resize_pad_square(x, size=64, pad_frac=0.06, bg_val=0.0)
                for x in k.ridge_crops
            ]
        )
    )
    scores = {"hog": hog @ hog.T, "old": old @ old.T}
    records = {}
    for i, (m, c, b) in enumerate(rows):
        bank = np.flatnonzero(k.lines != k.lines[i]).tolist()
        counts = Counter(int(k.codes[j]) for j in bank)
        rec = records[m] = dict(
            line=k.lines[i],
            code=int(c),
            box=json.loads(b),
            support=counts[int(c)],
            ridge=digest(k.ridge_crops[i].tobytes()),
            raw=digest(k.raw_crops[i].tobytes()),
        )
        assert bool(rec["support"]) == k.eligible_mask[i]
        if not rec["support"]:
            continue
        for name, s in scores.items():
            order = sorted(bank, key=lambda j: -s[i, j])
            labels = [int(k.codes[j]) for j in order]
            rec[name] = dict(
                best=k.ids[order[0]],
                pred=labels[0],
                rank=labels.index(int(c)) + 1,
                class_rank=list(dict.fromkeys(labels)).index(int(c)) + 1,
                score=round(float(s[i, order[0]]), 6),
                ties=sum(bool(s[i, j] == s[i, order[0]]) for j in bank),
            )
        rec["freq"] = [x for x, n in counts.most_common()].index(int(c)) + 1
    return records


if __name__ == "__main__":
    r = replay()
    cohort = [m for m, x in r.items() if x["support"]]
    print(len(r), len(cohort), digest("\n".join(cohort).encode()))
    out = dict(
        banks=audit(d.load_pixel_atlas(), Path(sys.argv[1])),
        records=r,
        cohort=digest("\n".join(cohort).encode()),
        numpy=np.__version__,
        torch=torch.__version__,
    )
    Path("exposure.json").write_text(json.dumps(out, indent=1) + "\n")
