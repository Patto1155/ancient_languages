"""Export only human masks with an explicit validity plane, at native resolution."""

import json

import numpy as np

from build import LOCAL, connect


def export(db, destination):
    for tid, rid, box, g, u, d in db.execute("""SELECT tracing_id,region_id,bbox_px,
            groove_mask,uncertain_mask,damage_mask FROM blind_tracings JOIN regions USING(region_id)
            WHERE method='human_blind'"""):
        x, y, r, b = json.loads(box)
        folder = destination / tid
        folder.mkdir(parents=True, exist_ok=True)
        valid = ((np.frombuffer(u, "u1") | np.frombuffer(d, "u1")) == 0).astype(
            "u1"
        ) * 255
        for name, data in [
            ("alpha", g),
            ("uncertain", u),
            ("damage", d),
            ("valid", valid.tobytes()),
        ]:
            (folder / (name + ".u8")).write_bytes(data)
        (folder / "shape.json").write_text(
            json.dumps({"width": r - x, "height": b - y, "region": rid})
        )


if __name__ == "__main__":
    with connect() as db:
        export(db, LOCAL / "reviewed")
