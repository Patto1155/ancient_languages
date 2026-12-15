# Graphic attachment and position on the Staff

Exploratory local reanalysis of ancient_languages 93b1237. P. Spaelti's vector editions after Barthel and Fischer (B/F below) share editorial history and a surface. CEIPP unit boundaries are editorial targets. Nothing here establishes physical grooves, a word division, sound or meaning. The most defensible reading remains a recurring frame ending in 76 with a preference for certain signs in one interior position. A separate 76 can keep its separate status. Attachment changes the drawn proportions of 76. I found no reliable extra position information in the shapes.

## Reproduction and separation

From /home/patrick/ancient_languages verify git rev-parse --short HEAD, then run in the output directory with system Python 3, NumPy and Pillow.

    cd /home/patrick/rongo-composition-cqokiEep
    export OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
    python3 sequence.py
    python3 visual.py
    sha256sum -c frozen.sha256
    python3 combine.py > results.txt
    python3 matched.py > matched.txt
    python3 aspect.py > aspect.txt
    python3 shuffle.py > shuffle.txt
    python3 controls.py > controls.txt
    python3 crop.py > crop.txt

Only sequence.py reads SQLite (mode=ro). It freezes the Staff sequence scores before access to visual results. visual.py scores every I path without consulting CEIPP links, unit boundaries, sign identities or sequence scores for its Staff features. It knows native adjacency for contact only. The G retrieval uses candidate codes for scoring ranks and query codes for controls. Staff JSON files were hashed before combining. The G run is separate and finished later. These are separate computations after reading prior work, not a blinded prospective study. The width vote and strict contact rule were specified in visual.py. Additional diagnostic features, combinations, aspect ratios and shuffles are exploratory. JSON and CSV outputs preserve one-based addresses. No images exported.

## Attachment

Use numbered CEIPP I units excluding stacks, nonfinal or repeated 76, uncertainty and dividers. Break adjacency at exclusions and line ends. Of 1,843 candidate adjacent component edges, retain 1,631/1,625 with two same-code proposed paths consecutive within their own native line. Recompose the two separately segmented alpha masks by inverse scaling each into the union of their original bounds at four samples per native unit, bilinear interpolation, threshold 128. Count second-path ink within one or four grid pixels (square dilation) of first-path ink. This decomposes existing editorial ligatures into their supplied components. It cannot split a fused single path or prove the split correct.

Strict contact predicts CEIPP joining on 1,609/1,631 and 1,601/1,625. Always separate gives 1,112 and 1,108. Sequence gives 1,388 and 1,383 (average Laplace-smoothed join rates for that left and that right numeric sign in their respective positions, threshold 0.5, exclude test line and unordered pair). Relaxed contact gives 1,610 and 1,603. Using sequence to break strict/relaxed disagreements gives exactly the relaxed totals. Without either sign being 76, strict gives 805/816 and 799/815.

The strongest control uses only ordered numeric pairs that occur both joined and separate. Across 24 such types, strict contact scores 195/200 and 191/199 versus sequence 118 and 117. Even excluding 76, eight types give 20/20 and 19/20 versus 11 each. These scores quantify editorial agreement and may reflect how the tracings were segmented. In *-edges.csv the 11 to 76 edges at CEIPP Ia01/139, Ia04/128 and Ia14/81 start at B Ia11/145, Ia08/129, Ia12/83 and F Ia11/146, Ia08/132, Ia12/84. Strict counts 0,32,0 and 0,47,0 recover the contrast. Count this as one formula.

## Shape without touching the neighbour

Among clear units, proposed B/F paths cover 55/54 of 60 standalone 76s and 379/378 of 430 grouped 76s. Restrict to whole singleton versus two-part units with usable incoming edges and exact CEIPP raw 076. In *-aspect.csv the joined/free width-to-height ratio (median over cross-pairs) is 1.58/1.34 for 359 vs 47 and 357 vs 46. Giving each matched line one vote, 11/12 and 10/12 favor a broader joined 76. Match preceding raw sign too and 9/11 and 8/11 strata favor it, median ratios 1.45/1.07. CEIPP Ia02 after raw 011 (native B Ia10/0060 vs /0165 and F /0059 vs /0164 for 76) gives 1.46/1.53. Two reversals on CEIPP Ia10 survive both tracings. Joined /21 vs free /126 after 005 gives 0.80/0.63, /41 vs /107 after 001V gives 0.76/0.79. Both editions locate these at Ia02/21 vs /128 and /41 vs /109. Even here contact correctly separates the conditions. These strata share lines and hosts. Shape is a fallible attachment cue.

For raw 090 as first component versus standalone, median aspect ratios are near unity (1.04 B, 1.01 F). Coverage by numeric code for free/grouped 90 is 31/38 and 56/65 in each edition. For 530 it is 15/22 and 2/3, for 532 16/19 and 1/1. Too few attached examples to infer a transformation. Cross-object nearest numeric matches from neighbors.csv for free 530 and 532 combined are only 0/31 and 1/31, versus 20/31 and 31/31 for free 90. These frequency-sensitive figures are a diagnostic only.

## Interior order

Require two unequal whole units between terminal 76 units on the same line. Of 184 trials, 141 have two singleton interiors and 136 have both links per edition. This excludes 43 composite trials and five unlinked trials. Use absolute native width, height and ink coverage divided by scale squared, never horizontal location. Predict larger first. Sequence uses higher early minus late count first across all eligible unequal trials on other lines excluding the test unordered pair. Ties half. Combined breaks sequence ties by width. Exact opening units, signed differences and paths in *-pairs.csv.

On 136 trials ascending gives 80, more frequent first on other lines 83, sequence 97.5, width 60/63, height 69/70, ink 67/67 and combined 97/98. Equal weighting of 126 unordered types yields sequence 70.9%, combined 70.5/71.3%. Among 25 codes seen both early and late, mean within-code early-greater fractions for width are .461/.531, height .332/.583 and ink .481/.448. No stable benefit.

The previously selected 28/29 ordering is conditional on either sign being a singleton 530, 532 or 90. It does not require co-occurrence. Of those 29 trials, 23 survive here, 19 unordered types. Sequence gets 22, ascending 9, frequency 15, width 17 and ink 21/20. The exception Ia07 opening unit 93 has 70 before 532. Only 532 appears on both sides among those three signs (8 early, 1 late). Outside this selection ink falls to 46/113 and 47/113. In 10,000 shuffles of ink within numeric code across the 136 trials, selected scores average 19.17/19.70, reaching observed or higher 13.23%/61.28%. Overall means 66.28/66.63. Sign identity alone reproduces most of the apparent effect. These are sensitivity checks, not independent sampling probabilities. Same-object scribal style and formula families can persist across lines. No transfer claim.

## Gv06 component 8 stays unknown

Compare 24² normalized masks to same-edition numbered paths excluding G and the related K, and omit Aa01–02. Other copied families may remain in the gallery, so ranks count paths, not independent witnesses. Base cosine puts the first numeric 2 at rank 226/83 (the full atlas used 235/84). Partial matching maximizes over full or one outer third masked on both sides and translations of 0 or ±2 grid pixels on each axis with zero padding. Require query norm ≥.61 and floor retained candidate norm at .61. This is deliberately generous. No orientation changes or rescaling after damage.

Partial rank improves to **211 B and 13 F**. The nearest of any code is B Cb06/0023 (760), F Ab01/0074 (20). The best 2s B Ia14/0111 and F Ia03/0154 need incompatible masks (right vs bottom removed) and opposite vertical shifts at the search limits. Their scores .542/.624 trail .647/.673 for the winners. The local clear 002 at Gv06/5 instead ranks first in both with zero shift and the same top-third exclusion (.831/.951). See crop.txt for individual comparisons. Neither the partial Fischer resemblance nor the echo hypothesis supplies a restoration.

Damage controls in controls.txt exclude the entire test line. Use all 12 other numbered G 2s per edition and 57 other G signs from a seeded sample of distinct non-2 codes per edition. Simulate losing one outer third cycling through four edges by query index. Of 12 positives the nearest 2 falls within ten on 10/10 intact B/F base, 12/11 intact partial, 10/10 damaged base and 12/10 damaged partial. False positives among 57 are respectively 4/3, 3/1, 6/3 and 5/3. A damaged F positive falls to partial rank 307. Thus even a large miss cannot exclude damage. The detector is a sensitivity analysis, with no calibrated likelihood or independently known missing region. Edition CSVs include extra Gv06 probes omitted from these controls. Require independent surface registration and blinded marking before revisiting component identity.
