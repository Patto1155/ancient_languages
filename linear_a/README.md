# Linear A reproducibility checkpoint

Read `REPORT.md` first. Primary frozen experiment is `experiment.py` / `PREREGISTRATION.md`. Posthoc analyses are explicitly separate (`posthoc_quantity_audit.py`, `wi_followup.py`).

Run with Python3 stdlib only:

    python experiment.py
    python posthoc_quantity_audit.py
    python wi_followup.py

`corpus_snapshot.json` is a filtered research snapshot from the pinned explorer source described in `source_manifest.json`. Source suggested-translation fields were omitted. Snapshot representations are not independent document counts. `audit.csv` logs every KU-RO record in each primary sensitivity. `posthoc_results.json` adds raw uncertainty-position records and comparator details. `wi_results.json` records failed independent coverage for a tempting interpretation.

Own new experiment code may be reused under MIT terms. Upstream data, commentaries and images retain their original rights; we do not grant a new licence over them. No original photograph is included in this subdirectory. Full commentary copies are omitted from the delivered archive; source links and provenance preserve ©John Younger attribution.
