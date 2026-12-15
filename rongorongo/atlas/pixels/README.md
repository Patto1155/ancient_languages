# Rongorongo pixel atlas and decipherment handoff

The [source atlas](../README.md) stores paths, editorial transcriptions and tentative links. This derived layer gives each path its own greyscale coverage mask. It preserves variation within a code, including damaged and unclassified shapes. It measures P. Spaelti’s digital editions after Barthel and Fischer. The two editions share editorial history. Neither is an independent surface measurement. Keep all imagery local under the source atlas rights guidance.

## What is available

* [Coverage by object and edition](../coverage.csv), [catalogue](../objects.json), [supplementary register](../candidates.json), [source fingerprints](../sources.json). The original viewer renders a requested SVG path on demand and can borrow a proposed match for a transcript. Here only a record with its own path has direct pixels.
* Barthel A–X has 15,428 paths (13,861 numbered, 841 flagged, 726 unknown). Fischer A–Y has 15,842 (14,057 numbered, 935 flagged, 850 unknown). Editorial marks and placeholders are included. Z has an estimated gap. Six supplementary records remain separate, including Raŋitoki with proposed components. None has a segmented vector layer in this database. No validated photographic boxes are available.
* CEIPP has 15,013 slots in 11,150 units on 301 lines. Of those slots, 12,130 have at least one proposed vector witness and 2,883 lack one. The rongopy snapshot has 12,001 slots including two empty fields, and Rongorongo.top has 14,977 including components within occurrences. Respect the original delimiters and reading conventions, especially [Staff line order](../staff-lines.csv). The [normalized experiment sequences](../../normalized_lines.tsv) transform damage and grouping, so their token offsets are unsafe as raster IDs.
* Existing links require unique matching five-number windows within an object, discard variant suffixes and joins, break on uncertainty and abstain on conflicts. This inherits transcription assumptions. Among rongopy and Rongorongo.top slots, 10,061 and 11,884 respectively reach a vector via CEIPP. Those indirect links compound uncertainty. Never treat them as independent confirmation, training truth for a proposed reading or evidence of physical boundaries.

## Files in ../local/pixels

* alpha.u8 is a row-major uint8 array (31270,192,192), zero background through 255 solid ink. The 180-pixel long side leaves six pixels of margin. No rotation, mirroring, stretching, denoising, repair or merging. Skia renders antialiased nonzero fills. The source viewer's 0.45-unit stroke exception applies to barthel/Sa07/0012. Resolution is a sampling choice. Use the original path for finer work.
* index.csv gives zero-based row, stable source address within this release, native metadata, transcription, CEIPP proposal, tight original bounds, scale, summed coverage and mask digest. Map pixel centre (u,v) to path coordinates using x=(u+0.5-96)/scale+(left+right)/2 and similarly for y. Preserve these coordinates to recover relative size and placement within a source panel. source.sha256 identifies the input database.
* slots.csv covers all 73,261 main records. Only direct points to the record’s own pixels. Proposed columns are zero-based rows reached through CEIPP. Blank means unavailable. Row 0 is valid. Consult marks and anchors in the database for full context.
* features.npy contains 24×24 area averages flattened and L2 normalized. neighbors.csv lists five highest cosine matches per unflagged numbered query, same edition, different object, numbered candidates only. Compare numeric codes after retrieval. Variants share a number. Ties can change order across BLAS versions.
* Gv06-3.png shows ten consecutive positions per edition. Each path is independently scaled. For other sheets pass native line, first sequence and count to compare.py.

## Checks and a live research question

Every mask has ink and a clear outer border. 31,267 distinct raster hashes occur among 31,270 observations. Retain duplicate records. All 27,918 numbered queries have five eligible neighbours. First neighbour numeric agreement is 8,303/13,861 for Barthel and 7,691/14,057 for Fischer. This is descriptive retrieval agreement on this corpus. Common codes dominate and parallel passages can recur across objects. It cannot establish accuracy on damage.

Gv06 positions 3–12 have matching local label sequences across CEIPP and the two tracings. Position 8 is 000! in all three, so it lacks a formal anchor. Inspect native glyphGv06-008-b and glyphGv06-008-f alongside position 5 (002). The former show lateral projections and a lower curved outline, while 5 has three stacked loops. For 8 the closest other-object Barthel example is Cb08/0006 (760), Fischer Ab02/0118 (280c). The first numeric 2 including variants ranks 235 and 84 respectively. This weakens visual support for an intact 002 at that address. It neither identifies the mark nor rules out damage, a composite, or a segmentation difference. Check the original surface before using the proposed restoration. Keep this slot unknown in tests.

## Reproduce from atlas/

Requires Node 22, Python 3 with NumPy and Pillow, DejaVu Sans and the built local atlas. Use an optimized BLAS for speed.

    npm install --prefix local/pxenv @napi-rs/canvas@1.2.1
    NODE_PATH="$PWD/local/pxenv/node_modules" python3 pixels/build.py
    OPENBLAS_NUM_THREADS=4 python3 pixels/compare.py
    python3 pixels/compare.py Gv06 3 10
    python3 pixels/query.py barthel/Gv06/0008 2

The last command saves the direct mask, shows five neighbours and optionally the first matching requested number beyond those five. Use a vector ID. To load the entire array without copying it into memory use the following.

    import numpy as np
    masks = np.memmap('local/pixels/alpha.u8', dtype='uint8', mode='r', shape=(31270,192,192))

## Highest-value next tests

1. Register a licensed photograph or 3D relief panel to line landmarks, beginning with Gv06. Save separate observed-groove, uncertain and missing-surface masks. Have two reviewers trace independently while blinded to predicted codes. For Z and supplementary objects establish source quality and segmentation first.
2. Reassemble neighbours in native coordinates to test whether apparent extra strokes belong to a joined sign. Compare one-path and grouped hypotheses without changing source IDs. Inspect 400/600 disputes and Staff 76 joins first.
3. Compare the baseline against contour distance and skeleton endpoints under small bounded alignment changes. Hold out entire objects and parallel passage families together, report macro accuracy by code and abstention on simulated damage. Keep sequence predictions separate until blind scoring is complete.
