# Rongorongo sign atlas

[Surface audit and blind review](surface/README.md) · [Local tracing editor](local/Blind.html) · [Priority queue](surface/local/queue.csv)

Open [the local viewer](local/Atlas.html) in a modern browser. It is self-contained. The default search shows the Staff sequence 28 76 11 76. Click a card for nearby signs, then select a suggested match to inspect another edition. Clear filters to browse all objects. Use spaces for numeric sequences, e.g. 1 9 5. This search ignores joins. The visible punctuation in the transcription layers preserves them. Vector layers provide separate path records and do not imply boundaries.

## Object catalogue

Open [Catalogue.html](local/Catalogue.html) for the searchable table of all A–Z and supplementary objects. The table shows the matched visual when available, plus the holding, object details, provenance, edition coverage and source links. Photographs, tracings and publication references are labelled individually. The thumbnails are loaded from their original providers and can fail offline or if a provider rate-limits the request.

Run `python3 catalogue.py` to build just the table from the checked-in records and coverage. The full atlas build also adds `object_catalogue` and `object_evidence` to SQLite and exports the same table beside the sign viewer. Supplementary rows and newly linked witnesses are outside the original sign counts. Échancrée’s 3D-based edition is linked for collation. Horley’s `#A` is recorded as a supplementary object. The Boucher pendant remains a published lead while its sequence awaits verification.

## What is counted

The scope is the 26 lettered objects in the [CEIPP catalogue](https://kohaumotu.org/rongorongo_org/corpus/1.html). Catalogue membership does not settle authenticity. This is a census of source records, not a count of distinct ancient carvings or a determination of linguistic units. See [coverage](coverage.csv) for zeros as well as positive counts. The [manifest](sources.json) records URLs and SHA-256 digests.

* CEIPP has 301 lines, 11,150 units and 15,013 component slots. These comprise 13,662 unflagged numbered signs, 793 flagged, 395 unknown, 97 Staff divider codes and 66 estimated gaps. Neither unknown strings nor spans are expanded to hypothetical marks. The [notation guide](https://kohaumotu.org/rongorongo_org/corpus/digit.html) explains the original conventions.
* [P. Spaelti's vector editions](https://www.kohaumotu.org/Rongorongo/svg/index.html) give 15,428 Barthel paths and 15,842 Fischer paths, including placeholders, editorial marks and unidentified shapes. The Barthel set covers A–X and Fischer A–Y. The sole zero-width path, Barthel Sa07-012, is drawn with a thin stroke to make the vertical line visible. The source coordinates are unmodified.
* The repository's [rongopy](../provenance.json) snapshot contributes 12,001 slots, including two empty fields preserved for lossless indexing. Its 146 parallel exemplars are a separate table. [Rongorongo.top](https://rongorongo.top/api/v1) contributes 14,977 component slots from 11,003 occurrences. Its original records retain modifiers, SVG references and photo URLs. The sources overlap extensively and share editorial ancestry.
* No verified photo-level bounding boxes are asserted. Additional material such as [INSCRIBE 3D models](https://www.inscribercproject.com/Rongorongo.php), alternate scholarly readings, and unpublished or uncatalogued marks needs separate collation. Keep these distinct from digital tracings.

## Uncertainty and regression checks

Rongorongo.top stores uncertainty on the occurrence. Each numbered component of such an occurrence is flagged, including members of a ligature. Zero and unidentified marks remain unknown. On the pinned release this flags 707 previously numbered slots and reduces the CEIPP-to-Rongorongo.top matches from 12,242 to 12,093. Excluding a mark also breaks overlapping five-component windows. The vector match counts are unchanged.

Run `python3 check_registry.py` for the offline catalogue and classification checks. After a full rebuild run `python3 audit_counts.py`, `python3 candidate_check.py` and `python3 ../mamari/compare.py --atlas`. Rebuild the viewer with `python3 export.py` to refresh the Staff crosswalk.

## Database

[SQLite](local/atlas.sqlite) stores sources, items, lines, marks, exemplars and anchors. Each address uses edition, native line label and a one-based sequential component index within that source line. Each vector path also retains its native ID in marks.metadata. For vectors, unit is the source ID number, which may skip positions. For transcripts it is the one-based hyphen unit or API occurrence position. Components retain the preceding delimiter. Never align on the index alone. IDs are relative to the pinned source version.

Each proposed match must occur in a five-number sequence unique on the same object in both editions. Flagged, zero, 999 and unnumbered entries break windows. Variant suffixes and joins are ignored for matching only. Conflicting proposals in either direction abstain. Adjacent overlapping windows are dependent. Of 13,662 unflagged CEIPP numeric entries, 12,130 have a proposed vector match and 1,532 remain unmatched. [Review queue](local/review.csv) includes the latter plus flags, gaps, unknowns and dividers. See the [Staff crosswalk](staff-lines.csv) for the consistent difference in line order. This describes file conventions and does not establish reading direction.

    SELECT c.id, c.raw, t.id, t.raw, a.windows
    FROM anchors a JOIN marks c ON c.id=a.ceipp JOIN marks t ON t.id=a.target
    WHERE c.id='ceipp/Ia01/0139';

## Reproduction

From this directory run Python 3.10+ with the standard library.

    python3 fetch.py
    python3 build.py
    python3 align_editions.py   # additive tiered_anchors + discrepancy_queue (ALIGNMENT_REPORT.md)
    python3 export.py
    python3 verify.py

If rongorongo.top is unreachable (it refused connections on 2026-12-15), run `python3 rebuild_rrtop.py` first. It rebuilds `local/corpus.json` from the pinned public database dump of the platform's source repository (lxgf/rongorongo). `fetch.py` then accepts it only if its canonical content hash equals `api-content.sha256`; that hash matched exactly on 2026-12-15.

The last command requires Playwright and Chromium. It tests search, paging, edition navigation, missing data and SVG geometry. Use the provided local research copy where available. Initial Kohaumotu retrieval encountered expired TLS certificates. Fingerprints lock the retrieved bytes, not their initial authenticity. The fetcher accepts an updated API generation timestamp only if the remaining canonical content matches. Do not update the manifest in place for a different edition.

The local directory is excluded from git. Do not republish third-party content without resolving rights. Credits belong to CEIPP, Thomas Barthel, Steven Fischer, P. Spaelti, Jonas Gregorio de Souza and the Rongorongo Research Platform. No publication or upstream changes were made.

## Beyond A–Z and independent recount

Open **Beyond A–Z** in the [viewer](local/Atlas.html). The [supplement](candidates.json) records six supplementary records under local names. They share authorship across studies and have no implied consensus status. SQLite keeps them in candidates and candidate_marks, outside the main corpus. Four have no imported sign sequence. For Lutz–Terasaki the paper reports a single figure whose code is unresolved. For Raŋitoki the 2019 photograph and tracing (figures 3a–b) support recording nine groups with ten proposed components, including variants and unresolved readings. No image is redistributed. The study's oral provenance is not a direct dating of the marks. The authors also discuss K-T 2149 and Gauguin's painting in notes 105–106 as imitative material, excluded here.

Run `python3 candidate_check.py` to reproduce the reported 46.76 parallel. The only clear CEIPP linked pair is on Staff Ia1, starting at component 107. Raŋitoki has 600–46.76–700, whereas the Staff has 600V–46.76–089. The shared preceding code requires ignoring the variant. The next sign differs. This is a check on an observation in the paper, not authentication or a translation.

Run `python3 audit_counts.py` for the [independent source-order audit](audit_counts.json). The five primary layers contain 73,261 stored slots, 73,259 with nonempty labels. Empty slots in rongopy Ra6 and Sa3 retain their addresses and are labelled empty. Use the nonempty_marks view to omit these. This still includes gaps, placeholders and duplicate witnesses. Sa3's 59f4 and Pv1's ??200 remain flagged without numeric resolution. The API has 47 empty lines and the Barthel pages include 10 empty SVG sections. Do not sort by horizontal position or infer missing signs from gaps in native SVG IDs.

## Development environment

From the repository root, install `python -m pip install -r requirements-dev.txt` and `python -m playwright install chromium` in a virtual environment for the optional browser check. The build, export and independent count audit use the standard library. The next acquisition round is described in [NEXT.md](../NEXT.md).
