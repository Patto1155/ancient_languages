# A displaced join in the pinned Rongorongo.top data

**Main result.** To predict whether CEIPP joins components i−1 and i, inspect the Rongorongo.top occurrence boundary **between the aligned i and i+1**. This works across objects and away from 76. A systematic one-edge displacement plus smaller editorial differences explains the observations. The evidence locates the discrepancy in the stored source groupings, without identifying who introduced it or why. Do not replace any originals or extrapolate to the live site.

## Prior work and scope

At 5ec3fa6 the optional-200 assay failed even after the narrow 1–9–5 correction. HPQ equivalences lacked qualifying support. Compound order was predictable in part from catalogue order and 76, with weak transfer to separate signs. The seven 4–522 passage witnesses belong together, Ma2 corrects an apparent substitution and Nb3 is tentative. The Tahua Aa01–02 omissions can create spurious joins. Restoring Mamari Ca08 restores a divider and the pure five after the six, leaving 26 explicit 40s, no resolution of the 27th and no validated name assignment. Existing Staff work documents triads, variable linkage after 28.76, the failure of blanket backward folding and the disputed Ta07 replication. Raŋitoki and supplementary objects remain outside training. These points come from the requested local reports and evidence audit. The new claims below concern these files only. No historical priority, oral identification or external semantic claim is made.

## How the offset was found and checked

I explored Staff intervals, lagged echoes (no compelling simple chain), then noticed 76 joins mostly left in CEIPP and right in the API. CEIPP Ia11 begins 430.076-021t, API Ia01 begins 430-076.021. A second possible explanation was a 76-specific convention. I scanned offsets −2 through +2 and then tested its scope. All results are retrospective.

Match exact numeric seven-component windows unique within each object in both layers, ignoring suffixes and joins for matching. Only numbered slots, no line crossing, no uncertain marks or dividers. Native labels can differ. A join means same unit, including stacks. Predict the CEIPP edge before the center from the API, without using CEIPP punctuation to align. Scores are positive-class F1. A constant split gives zero.

|Sample|Edges|−2|−1|same|+1|+2|
|---|---:|---:|---:|---:|---:|---:|
|All|8443|.257|.346|.133|.958|.140|
|Staff|1049|.234|.252|.054|.970|.070|
|Restricted|3731|.228|.398|.132|.951|.137|
|Restricted nonoverlap|658|.205|.402|.139|.964|.131|

Restricted drops repeated matched seven-grams across objects, I, HPQ, G/K, Aa01–02 and windows containing 76, 522 or 59. The last filter removes passage anchors, not every possible related continuation. Greedy thinning uses disjoint spans in both editions. At +1 the thinned set gives 172 hits, 9 misses and 4 false joins versus 24, 157 and 141 at zero. All data give 2222 hits, 72 misses and 121 false joins. This is not a blind split or a count of independent carvings. T is weaker at .783 on 46 edges.

Two further checks support displacement.

* Raw ligature_glyphs and singleton fields from the pinned API corpus (SHA-256 starts 69ae8b0d) reproduce the atlas units. Direct strict normalized_lines.tsv Barthel molecules versus that JSON, excluding stacks and using globally unique same-object windows, give .133 at zero and .956 at +1. All five comparable edges agree after shifting in 5928/6586 windows. Related transcriptions, separate code path.
* A right shift predicts a shortage of joined first units. Among lines longer than five units, API first and second units are multi-component on 5 and 66 of 273 lines, CEIPP on 62 and 65 of 272, rongopy on 52 and 53 of 227. Different denominators, descriptive only. API exceptions are Bb12, Ca14, Ia07, Kb01 and Sa01. No assumption of wraparound or recovery of the final edge.

## Which side tracks drawn contact?

Re-match windows uniquely in each Spaelti vector layer. Count adjacent paths sharing at least one SVG endpoint rounded to .01 drawing units, excluding Bézier control points. Among edges where CEIPP joins, API splits and +1 restores the join, Barthel paths share endpoints on **1772/1823**. For the converse, CEIPP splits, API joins and +1 restores a split, only **7/1857** share endpoints. Fischer gives 1771/1796 and 7/1826. Shared digital vertices measure tracing contact. They cannot establish ancient spacing or words.

Mamari Ca08 components 14–18 show the consequence. CEIPP has 003.040-390.041-378y. API groups 003-040.390-041.378. At centers 15,16,17 the Barthel shared vertex counts are 3,0,4 and Fischer 3,0,5. Shifting recovers the 390.041 head here without changing any crescent count.

**Residual differences are informative.** On 7756 edges matched in both vector layers, 156 disagree between CEIPP and shifted API. In 63 of these the drawings also disagree. In 57/63 CEIPP tracks Barthel and shifted API tracks Fischer, across 36 lines on 12 objects. The reverse occurs six times, e.g. CEIPP Kv04 center 22 versus API Kb04 center 22. Dropping I, HPQ and G/K leaves 33/35. Of the other 93, both drawings favor CEIPP on 49 and shifted API on 44. At Aa05 centers 35,37,39 CEIPP separates 1 and 58, Barthel agrees, Fischer centers 36,38,40 have contact, and shifting the API back reconstructs 1.58 three times. Count this as one repeated series. This suggests an edition affinity, not proof of direct copying.

## Secondary Staff result

CEIPP only. Between terminal 76 and the next terminal 76 or 999, stop at line ends, damage, colon stacks or nonterminal 76. Retain free 76. For two interior units B,C, mask their order. Score each by frequency in C minus frequency in B on other Staff lines excluding the same unordered pair. Place the higher score last. Of 232 trials, 149 correct, 51 wrong, 32 tied (71.1% half credit) versus 62.7% for smaller first base code first. Unique pairs only give 130/48/32 on 210. Closing at 999 gives 30/12/5, closing at 76 gives 119/39/27. Removing test pairs containing singleton 11,71,70,530,532 or 90 gives **62.7% versus 63.7%**. T gives 4/0/1, G gives 1/3/2. All three G misses are one Gv06 family at units 8,11,14 repeating the opening base after 200. No universal grammar.

The same score orders first versus last of three interiors 18/2/8 versus catalogue 17/11/0. Nine of 28 start with standalone 21 or 22 versus zero of 232 regular interiors. Seven of 28 end in an exact numeric unit double versus none starting with a double and one double among 232 regular interiors. Examples include Ia03 unit 74 (23.76 | 22 530 451) and Ia14 unit 24 (376.76 | 211 48 48). Ia08 unit 24 shows both tendencies. These suggest asymmetric extensions to a local template. They were selected after looking at the data. Do not delete these units or assign them sounds.

## Falsification and reproduction

Freeze +1 before checking untested short contexts. Use unique clear **five**-component matches not covered by any eligible seven-window, exclude Staff, HPQ, G/K and passage anchors, thin overlaps and score by object. Reject generalization if +1 fails to beat zero in most objects with at least 20 trials or pooled F1 falls below .80. Separately have a reader blind to the predictions mark contact on original-surface images at Ca08 14–18, Aa05 34–39 and the Kv04 reversal. A contrary reading challenges physical interpretation even if digital displacement persists.

Run `bash rongorongo/synthesis/run.sh` with the pinned local inputs. Python standard library, SQLite mode=ro. joins.tsv and vertices.tsv use one-based native components, edges before the center, API six bits in left-to-right order. staff.tsv uses one-based CEIPP units. audit.txt reports (hits, misses, false positives, F1) at each offset. paths.txt columns are CEIPP, API, API next, contact count, no-contact count. residual.txt keys indicate CEIPP agrees with shifted API, Barthel agrees with CEIPP, Fischer agrees with CEIPP. staff.txt gives correct (+1), wrong (−1), ties (0) for model then catalogue in script order. look.py, model.py and check.py preserve preliminary exploration only. Source provenance and rights are in rongorongo/atlas/sources.json and the atlas README.

**Short-context test executed after writing the rule above.** short.py excludes even partial overlap with eligible seven-windows in either layer, as well as Aa01–02 and 76. Only 32 disjoint trials survive. Zero offset gives 0 hits, 7 misses and 8 false joins. +1 gives 7 hits, no misses and one false join (F1 .933). The pooled criterion passes, but no object has 20 trials. The object criterion remains untested. See short.txt for addresses. This is an internal check on previously explored objects. The next independent test is the blinded image collation above.
