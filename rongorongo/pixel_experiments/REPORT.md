# Five experiments on the Rongorongo atlas, 2026-12-15

Read-only checkout /home/patrick/ancient_languages at 93b1237. Everything generated is in /home/patrick/rongo-five-99ZPt0r4. No publication. **Keep Gv06/0008 unknown.** Best follow-up is a blinded test of pixel plus skeleton retrieval and an independent relief panel. The experiment with local sequence context hurt recognition.

## 1. Registration on a historical photograph

The catalogue G photograph is recto. Local atlas JPEGs cover Keiti verso (1988 × 712) and Great Washington sides A/B (1014/1048 × 256), alongside drawings and derivative records. I found no calibrated G relief or validated groove labels there. The [Small Santiago verso file record](https://commons.wikimedia.org/wiki/File:Rongorongo_G-v_Small_Santiago.jpg) credits an unknown photographer via S.-C. Chauvet, 1935, online translation Ann Altman, 2004. Commons lists CC BY-SA 3.0 and GFDL and explicitly says retouching obscures surface texture. Its date field does not give reliable photographic provenance. I used the [1984 × 824 JPEG](https://upload.wikimedia.org/wikipedia/commons/c/cb/Rongorongo_G-v_Small_Santiago.jpg) locally only, SHA256 2be0ef448e2ea8295932cfbc75ae0183e24310a983e32abb30b58c025f158e74. The atlas identifies G as MNHN Santiago 5497.314. I could not verify an unenhanced accession-matched verso from the museum search. An [MNHN publication photo](https://publicaciones.mnhn.gob.cl/668/articles-66614_archivo_01.pdf#page=10) lacked a sufficiently specific identification in the search result.

This is real 2D registration to a modified photographic reproduction. It cannot independently identify carved grooves. I rotated the image 180°, located the repeated figures in the strip starting y=485 and manually estimated envelopes. reg.py contains all coordinates. For each edition I fitted top and bottom envelope midpoints from native path bounds to image measurements on Gv06/0002, 0004, 0009, 0011, 0015, 0017, 0020. I withheld entire signs 0003, 0005, 0007, 0012, 0016, 0019. The 12 landmarks are paired within six signs. A single observer used both pictures to identify correspondences. No blind second reader, no independent boundary annotations and no fit to 0008.

|Edition|Translation RMSE px|Similarity RMSE|Affine RMSE|Affine median / max|Affine projected 0008 box in original JPEG xy, rounded|
|---|---:|---:|---:|---:|---|
|Barthel|47.10|7.32|7.34|5.92 / 13.99|1525,234 to 1592,313|
|Fischer|97.95|12.59|11.94|10.10 / 18.55|1507,233 to 1563,316|

The extra affine freedom did little. Raw scale differs across panels so similarity is the useful baseline. The box centers differ by about 24 px horizontally. Inspect the wider region x=1485–1615, y=210–340 with neighbors. Lateral projections and interrupted lower contours are visible in the enhanced image. Retouching and differing boundaries make assigning strokes unsafe. No genuine observed/uncertain/missing surface masks can be derived here. See reg.log. The local private folder contains the source, rotated crops and edition references.

The [ERC INSCRIBE Bologna collection](https://www.inscribercproject.com/Rongorongo.php) lists A–D in Rome and Vienna material, with restrictions on reproduction and use. I did not obtain a licensed G mesh or copy these models. The [Échancrée viewer](https://www.inscribercproject.com/%C3%89chancr%C3%A9e_-_Tablet_D.php) and [Lastilla, Ravanelli, Valério and Ferrara](https://doi.org/10.1093/llc/fqab045) are a practical 3D route for D. Next, obtain authorized orthographic relief and normals with scale, register line bends and undamaged extremities using held-out signs, and have two blinded reviewers delineate surviving, uncertain and missing regions separately. Test Da1.7, Da3.2 and Db6.14 under the paper's numbering before mapping any to atlas components. The [Keiti verso archive](https://commons.wikimedia.org/wiki/File:Rongorongo_E-v_Keiti.jpg) is an alternate 2D comparison for Ev06. The catalogue records destruction of the original. No 3D result claimed.

## Common design for experiments 2, 4 and 5

Credits to P. Spaelti after Barthel and Fischer, CEIPP and the atlas compilers. Source URLs and digests are in rongorongo/atlas/sources.json, including [Spaelti](https://www.kohaumotu.org/Rongorongo/svg/index.html). Direct paths, same edition only. Separate scores measure recovery of inherited numeric labels, merging suffix variants. Both editions share history and often the same object. No replication count across them. Slots were checked against index and SQLite read in mode=ro. The supplied neighbors.csv agrees with 8303/13861 and 7691/14057 same-number first neighbors. These use much larger pools and different queries.

Initial split in plan and model.py holds B C D E G H K M N P Q R T together including HPQ and the 4–522 family. A excluded. Donors F I J L O S U V W X Y exclude native I lines 3,4,5,7,8,9 (Horley plus Staff crosswalk) and all S except line 1 each side. Staff contributes 1365/1654 and 1370/1815 numbered training instances. This deliberately difficult shift led to a second exploratory split, keeping settings fixed. In transfer.py train on B E G H K M N P Q R together, test entirely different objects C D T. Exclude C lines 2,3,4,6,7,8,9,10 and D lines 3,4,5 on both faces using the Horley exemplar list. This is conservative by number but line conventions vary and unlisted parallels can remain. In each split no object crosses roles. Do not pool these experiments. Queries require three consecutive unflagged numbered paths in a native line, hiding the center code only. Each triplet is evaluated separately, so context overlaps. No anchors in prediction. No count is a number of independent passages.

Transfer has 7425 numbered donors per edition, 507 test centers each (156/157 distinct numbers, 486/507 supported each). Unknown classes count as misses. Broad test has 7652/7618 centers. Separate per-query CSV, frozen class score NPZ and cluster files at root and transfer/. Logs report n, hits, percentage and unweighted mean recall across test codes. Artificial loss erases rows [64,112) across the entire normalized 192 image, preserving pre-damage scale. This ignores real missing wood and segmentation uncertainty.

## 2. Skeletons

Average to 96², threshold 128, thin with skimage skeletonize. Count 8-neighbor degree-one pixels, connected patches of degree ≥3, enclosed four-connected background regions and 8-connected foreground components. Add skeleton length and 4×4 spatial histograms of ends, branches and centerline. Log counts, normalized histograms, squared distance kernel exp(−d²/8). Retrieve highest same-donor 0.8 pixel cosine + 0.2 skeleton kernel. No geometric realignment. Loops can be holes in the traced outline. Junctions and fragments depend on threshold.

|Transfer, each /507|Pixel|Skeleton|Blend|Pixel → blend macro %|Pixel cosine ≥.75 correct / retained|
|---|---:|---:|---:|---|---|
|Barthel intact|287|238|300|35.45 → 38.65|177/221|
|Fischer intact|251|212|278|30.11 → 34.61|132/170|
|Barthel loss|252|94|257|31.98 → 34.80|82/96|
|Fischer loss|222|81|228|25.40 → 25.15|66/82|

Counts-only blend gave 290/273 intact, spatial centerline only 284/254. Under loss counts alone gave 250/221. Broad intact pixel → blend 3054 → 3444 and 2849 → 3278. Broad loss 2780 → 3021 and 2756 → 3024. Intact improvement merits replication, damaged macro benefit is inconsistent. Abstention discards most damaged cases. Gv06/0005 vs /0008 (ends, junction patches, holes, components) Barthel (0,2,3,2) vs (15,1,0,7), Fischer (0,6,6,1) vs (10,5,1,5). Even the known 002 has different hole counts. Next vary resolution, thin after pruning short spurs, mask real defects and evaluate object-level gains. See ablate.log.

## 3. Ligatures and recurring components

Recompose by inverse native scaling, threshold half coverage, measure minimum foreground pixel-center distance at 2× and 4× native sampling, no rotation. Anchors depend on five-number windows, favor readable sequences and cannot validate their own labels. Among consecutive paths anchored to consecutive CEIPP entries ending 76, gap ≤1 native unit at 2× predicts dot vs hyphen on 518/528 Barthel (449 TP, 2 FP) and 512/522 Fischer (447 TP, 4 FP), versus always-dot 457 and 453. Unit size varies. See *76.csv. Staff 11–76 pairs in CEIPP Ia01/0139–40, Ia04/0128–29, Ia14/0081–82 start at Barthel Ia11/0145, Ia08/0129, Ia12/0083 and Fischer Ia11/0146, Ia08/0132, Ia12/0084. 4× gaps 16.75, 0, 14.75 and 27.25, .25, 26.25. One recurring formula with split, close, split.

|700 plus successor, vector pair|Barthel gap at 4×|Fischer pair|Fischer gap|
|---|---:|---|---:|
|Bv12/0019–20|.25|Bv12/0019–20|0|
|Gr02/0030–31|0|Gr02/0030–31|0|
|Kr03/0012–13|0|Kr03/0013–14|0|
|Hv12/0048–49|19.52|Hv12/0050–51|29.52|
|Ra05/0013–14|6.52|Ra05/0011–12|20.15|
|Ev06/0016–17|15.75|Ev06/0016–17|0|

Ev06 is the material disagreement. This is one family, with no forced M/N correspondences. For Kr03, subtracting all nonzero pixels of the known 700 from the 3× union and normalizing the remainder gives best Barthel 532a Ia04/0051 (.620), 600 Aa04/0082 (.576), 400 Sb07/0026 (.549). Fischer 600 Ia14/0095 (.784) vs 400 Ia13/0091 (.766). Both union searches prefer 410. Library excludes B E G H K M N P Q R and Aa01–02. Smaller balanced sensitivity check uses F I J L O S U V W X Y with 20 examples of 400 vs 20 randomly selected 600 from 75/83, 1000 draws. 600 wins 27.2%/74.7% at Kr03, even losing all Barthel Bv12 draws despite label 600. Sampling is a stability check, not posterior confidence. Leave 400 unchanged.

For the same small donor objects, test CEIPP dot 76 against one other dot per case from the same held-out object, preferring same preceding code then nearest row without replacement. 58/70 and 57/68 positives matched, only 14/15 matched host. 2× union. Predict 76 if nearest numbered path is 76. TP/FP below.

|Method|Barthel 58 + 58|Fischer 57 + 57|
|---|---:|---:|
|Whole pair as one|1/1|1/3|
|Blind valley cut in 45–86% width|25/3|20/2|
|Subtract known left at ≥128|29/28|18/23|
|Subtract known left at >0|52/6|43/5|
|Original right path|49/6|44/6|

Valley search minimizes column mass with mild 2/3-width preference. It assumes a pair crop but sees no internal boundary. At Gv06/0022 it returned 74 and 1. Strict subtraction (post hoc) removes antialias remnants that can expand the residual box, also erasing shared ink. It recovers 77/116 and 64/114 exact numeric labels vs original 75 and 63. These tiny differences do not establish improvement. Only the blind cut tests internal separation without a known left mask. Next fit candidate left templates without using the actual left, and compare with randomized cuts and independent tracings. See extra.log, strict.log, blind.log and corresponding CSVs.

## 4. Unsupervised clustering

Euclidean k-means, 128 clusters on normalized 24² donor vectors including flagged and unknown paths, seed 42, three starts. Label only afterward by donor numbered mode, ties by first occurrence. Broad 1468/7652 and 1579/7618 vs global modes 85 and 86. Staff-free 182/507 and 151/507 vs 29 and 28, macro 15.94% and 14.62%. Far below nearest pixels. Barthel transfer cluster 65 maps to 3 but includes Ca01/0006 and /0008 both 037. Fischer cluster 123 maps to 430 yet includes Ca11/0011 and /0026 both 002. In the broad split the known variant Barthel Ca07/0020 (040) falls in cluster 93 dominated in training by 2, Fischer Ca07/0022 in 30 by 23. Flag such collisions for inspection without relabeling. Next measure cluster stability across seeds and compare variant enrichment within the same line and orientation.

## 5. Masked prediction

Frozen before fusion in each condition. Visual score V is per-code maximum pixel cosine. Sequence proxy G = log(count(left,c)+20p(c)) + log(count(right,c)+20p(c)) − log p(c), with direction-specific counts from complete donor triplets and p from numbered donors. This tests local order only. Joint argmax V/.04 + .5G. No target suffix, join, other edition or CEIPP evidence supplied.

|Transfer|Frequency|Sequence|Pixel|Joint|Fixed / spoiled|
|---|---:|---:|---:|---:|---:|
|Barthel intact|29|34|287|268|19/38|
|Fischer intact|28|31|251|231|19/39|
|Barthel loss|29|34|252|243|28/37|
|Fischer loss|28|31|222|201|22/43|

Broad joint 2821/7652 and 2649/7618 intact, 2435 and 2513 damaged. Sequence alone 192 and 235. Staff-free prior alone added to V/.04 at weight .5 gave 278/240 intact, stripping prior from G gave 276/239. Both trailed pixels. Agreement-only scored 28/32 and 19/22 with very low coverage. On D Barthel 29 → 32 vs Fischer 28 → 27 of 70. Barthel Ca01/0002 changed 87 to correct 9, Ca01/0009 changed correct 45 to 1. Fischer Ca05/0029 changed 5 to correct 700, Ca01/0016 changed correct 1 to 4. Keep channels separate. Next freeze a construction-specific rule on independent passages with explicit abstention. No inference of grammar or translation from these failures.

## Reproduce locally

Use the existing directory with private/G.jpg and lib present. If needed install with uv pip install --python 3.13 --target "$D/lib" -r "$D/requirements.txt" and retrieve the linked JPEG into private/G.jpg. No atlas build or writes. Scripts require repository-root cwd.

    cd /home/patrick/ancient_languages
    export D=/home/patrick/rongo-five-99ZPt0r4
    export PYTHONPATH=$D/lib PATH=$(dirname $(uv python find 3.13)):$PATH
    export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
    python3 $D/base.py
    python3 $D/reg.py >$D/reg.log
    python3 $D/topo.py
    bash $D/run.sh
    for s in extra strict_extra blind audit ablate; do python3 $D/$s.py >$D/${s%_extra}.log; done

extra imports pairs, strict_extra and blind import strict. transfer reuses the model implementation with the split replaced. model.log and transfer.log contain all classification totals. Raw names and per-query addresses are local only. Randomized checks use fixed seeds, BLAS ties may differ.
