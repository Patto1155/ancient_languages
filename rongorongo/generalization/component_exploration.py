#!/usr/bin/env python3
"""Exploratory development-only segmentation sensitivity. No withheld rule scoring."""
import json, pathlib
import experiment as e
raw=json.loads(e.SOURCE.read_text())
dev=[x for x in e.parse(raw,'components') if x[0] in e.DEV]
contexts,book=e.extract(dev)
candidates,selected=e.train(contexts)
out={'status':'Exploratory development-only representation sensitivity after failed primary selection. No thresholds changed; no evaluation rules scored.','development_contrast_contexts':len(contexts),'same_flattening_bookkeeping_pairs':book,'all_candidates':candidates,'selected':selected}
(e.HERE/'component_discovery.json').write_text(json.dumps(e.serial(out),indent=2))
print('contexts',len(contexts),'candidates',len(candidates),'selected',len(selected))
