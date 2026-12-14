# Ancient languages research

The active project is **Rongorongo**. Start with the [next-session brief](rongorongo/NEXT.md), [sign atlas](rongorongo/atlas/README.md) and [latest controlled comparisons](followup/ROUND.md). No new phonetic reading or translation has been established.

The merged Linear A work includes the [KO Za 1 source check](linear_a/source_crosswalk/README.md) and [cross-site restoration benchmark](linear_a/restoration/README.md). The [original handover](HANDOVER.md) and [evidence packs](evidence_packs) describe the earlier checkpoint.

## Reproduce the current checks

Run `python3 verify_research.py` from a clean checkout with Python 3.12 and Git. This offline command reruns the ownership audit, Linear A restoration and morphology, and Rongorongo context and ordering tests. It checks tracked results and regenerates four detailed event ledgers listed in [generated.sha256](generated.sha256). Those ledgers stay local. The independent atlas checks below require the research inputs. The original `run_all.py` covers the earlier checkpoint.

For the browser test, use a virtual environment and run `python -m pip install -r requirements-dev.txt` followed by `python -m playwright install chromium`. Follow the [atlas rebuild instructions](rongorongo/atlas/README.md) before running `python rongorongo/atlas/verify.py`. The generated viewer, source downloads and database remain local. Run the [Linear B benchmark](followup/benchmark/README.md) separately with network access.

Open a pull request for new research or catalogue changes. Include the source and rights information, checks run, uncertainties and any changed results. The offline workflow runs on pull requests and on pushes to main.

# Decipherment research checkpoint

Read `Decipherment_Report.md`. Detailed methods and limitations are in each target's `REPORT.md`.

This is an initial computational investigation, not a decipherment. It includes negative and uninformative tests, explicitly posthoc analyses, exact input snapshots and provenance. No proposed new phonetic reading is validated.

Run offline with Python 3.10+ standard library:

```sh
python run_all.py
```

This regenerates JSON/CSV/TSV results and logs. Allow a few minutes for permutations and parallel-family controls, depending on hardware. No model downloads, credentials or paid services are needed. Node is only needed to regenerate the Linear A filtered snapshot from its pinned upstream JS source; the snapshot is included.

- `rongorongo/protocol.json`: original fixed assay including a disclosed wording discrepancy.
- `rongorongo/snapshot/`: exact upstream inputs and GPL notice.
- `linear_a/PREREGISTRATION.md`: fixed primary experiment; posthoc work is separate.
- `linear_a/corpus_snapshot.json`: ancient inscription data/metadata; suggested translations excluded.
- `lead_verify.py` / `lead_verification.json`: independent arithmetic and encoding checks.
- `image_checks.json`: scoped observations and source paths for pictures actually inspected.
- `sources.json`: sources, access limits and resource roles.
- `MANIFEST_SHA256.json`: delivered-file fingerprints, excluding itself and rerun logs.
- `rongorongo/generalization/`: learned-equivalence follow-up and complete candidate catalogue.
- `linear_a/fractions/`: raw-glyph equations, representation sensitivity and grand-total check.
- `sigla_access/`: scholarly data decoder, attributed snapshot and limited schema checks.
- `lead_followup_verify.py`: independent raw-fraction coefficient verification.
- `CHECKPOINT.md`: next-session instructions.

New experiment code may be reused under MIT terms; third-party data, editions and mappings retain their own rights. The included corpus snapshots are research inputs, not newly authoritative or openly relicensed editions. The archive omits source commentary copies, photographs and full papers. See target provenance files for licensing cautions and source credits.


Latest evidence round (25 October): read `evidence_results/REVIEW.md`. The positive results are two Linear A record-ownership repairs and a Rongorongo delimiter-order implementation mismatch relative to Horley 2007. Neither is a new ancient reading. Run `python lead_evidence_audit.py` for the fast independent check, and `python build_evidence_pdfs.py /chosen/output` to rebuild the two evidence packs. The archive now includes only the small attributed source crops actually used in the packs, with their provenance; complete source editions remain omitted.
