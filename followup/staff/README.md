# Santiago Staff and Honolulu 3629

## One specific correspondence

In the CEIPP Staff transcription every clear two-component 028.076 continues with 011 then 076. The latter two signs are linked on Ia4 and separate on Ia1 and Ia14. Each continuation is followed by a different linked group ending in 76. The [published segments](https://garshin.ru/linguistics/scripts/rongo/corpus/i_santiago_staff.htm) show the contrast. Barthel's [catalogue](https://kohaumotu.org/Rongorongo/Barthel/Barthel_complete.pdf#page=120) already lists the three 28.76 locations. The new work here is a comparison and test within this project. No historical priority claimed.

|Line and zero-based start|Sequence|Next|Segment|Blank columns between 11 and 76|
|---|---|---|---|---|
|Ia1 103|028.076-011-076|295s.076|1-8|125–133|
|Ia4 87|028.076-011.076|002.076|4-7|None, continuous ink path|
|Ia14 55|028.076-011-076|071.076|14-5|283–291|

The images are drawings. The measurements are in image pixels, and graphic linkage cannot establish word boundaries. Threshold 128 of 255, eight-neighbour connectivity, manually selected windows in gaps.py. The photo reproductions inspected for [Keiti](https://commons.wikimedia.org/wiki/File:Rongorongo_E-v_Keiti.jpg) and [Great Washington](https://commons.wikimedia.org/wiki/File:Rongorongo_S-a_Great_Washington.jpg) do not show the Staff. No original-surface check of these three examples. The [Staff tracing](https://commons.wikimedia.org/wiki/File:Barthel_I.png) is from the same edition tradition. Treat the three repetitions as one formula.

**Predictive limit.** After seeing these examples, I searched all 351 clear windows starting X.76 (X different from 76) with two subsequent readable numeric components. Punctuation inside that continuation is ignored, suffixes stripped. Of 31 prefixes represented on at least three lines only 28.76 always had the same next two components. Leaving one line out and requiring unanimous donors on two or more other lines gives three hits on the same formula and one miss. On Ia8, 70.76 continues 472–729 despite two other lines suggesting 20.10. This is retrospective, with no unseen confirmation. The observation supports indexing both forms together for retrieval, retaining both originals.

**Controls.** In 20,000 within-line permutations of the two-component continuation, 1 produced any equally consistent prefix. A second control fixes each continuation's second component, positions of 76 and size of its first unit, permuting just the first sign within line and class. 1,271/20,000 produced at least one match. The three target strata have only 2, 4 and 2 slots. Neither procedure simulates whole inscriptions or corrects for the exploratory choice of question. The stricter result counsels against inferring a productive grammatical rule.

## Independent-object checks

The earlier model predicts which component appears first given both identities. It trains on the 13 original objects excluding prior examples and each test pair. Both new objects use related editorial conventions. [CEIPP's encoding guide](https://kohaumotu.org/rongorongo_org/corpus/digit.html) distinguishes linked, separate and stacked signs. Numeric skeletons only, no stacking, damage, dividers or repeated-component pairs. Equal weight per unordered type, half credit for tied predictions.

|Object|Types|Position model|Descending IDs|Fewer partners first|
|---|---:|---:|---:|---:|
|I|200|87.25%|69.25%|83.25%|
|I excluding 76|72|72.22%|68.75%|65.28%|
|T|25|90%|50%|74%|
|T excluding 76|6|66.67%|33.33%|25%|

A fixed orientation of 76 alone is a major confound. The apparent advantage shrinks on I when it is removed. Rechecking the old corpus against CEIPP gives 176 shared clear ordered dot-pair occurrences of 180 CEIPP and 178 old on E, and 110 of 113 and 111 on S (within-line multiset intersections including repeated components). Sb09 is only a damage estimate and absent from the old corpus. This agreement supplies little independent evidence about editorial practices.

## Does a separate 76 count as part of the preceding unit?

See PLAN.md for the initial tests. In I, among 311 intervals between successive clear terminal 76s, 185 span three units, falling to 174 when standalone 76 is folded backward and 181 when folded forward. In the latter arithmetic a free marker immediately before an attached one can coincide with it. Among the 46 ending at a free 76, folding backward lowers three-unit fits from 14 to 3. Intervals stop at line ends, 999, damage, stacked forms and nonterminal/multiple 76. Do not merge all free 76s by default. The Staff's triads have [already been studied](https://github.com/rochal/rongorongo). No translation follows.

The one Honolulu instance of linked-76, other, free-76, linked-76 is Ta7. [Melka and Schoch, 2021, Fig. 5, printed p. 252](https://www.sav.sk/journals/uploads/0528092807_Melka_FINAL.pdf#page=40) propose 720 or possibly 724b instead of the free 76 using Horley's tracing. I checked the figure and [Barthel's Ta drawing](https://commons.wikimedia.org/wiki/File:Barthel_Ta.png). Substituting 720 moves the three-unit score from 5/11 to 6/10, eliminating the apparent replication. The authors compare Ia7. I also located 095f.076–670–720–999 at Ia8 index 71. It is an analogy only. Clear terminal-76 groups before 670 also have 700, 206 or 055b.490 after 670, so this cannot resolve Ta7 by itself. See recurring.json for all four.

## Reproduce

Use Python 3.10+, Pillow for gaps only. Supply a directory of research inputs. Save the raw HTML for [I](https://kohaumotu.org/rongorongo_org/translit/i.html), [T](https://kohaumotu.org/rongorongo_org/translit/t.html), [E](https://kohaumotu.org/rongorongo_org/translit/e.html) and [S](https://kohaumotu.org/rongorongo_org/translit/s.html) as i.html, t.html, e.html and s.html with original line endings. CEIPP certificate was expired at retrieval. The four public pages were read without certificate validation and pinned by SHA-256 for reproducibility, not authentication. Use the Garshin page's original i0108.gif, i0407.gif and i1405.gif. No source editions redistributed. From this directory on this machine:

    python3 staff_test.py /tmp/rr-new
    python3 recurring.py /tmp/rr-new
    python3 gaps.py /tmp/rr-new

The temporary originals may expire. All counts, intervals and exact candidates are preserved in results.json and recurring.json.
