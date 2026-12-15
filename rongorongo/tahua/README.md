# Tahua Aa01–02 and the twelve regularly spaced discrepancies

**The CEIPP web text appears to have lost components during formatting.**
For example, its Aa01 components 34–35 give `5:22by`. The longer rongopy
version has `005:008a-022bfy` at 35–37. Dropping the 8 and the hyphen
after it leaves a colon joining different signs. Treat the CEIPP junctions
below as suspect when counting ligatures or training an order model.

## Scope and addresses

Only two of 301 CEIPP lines have unflagged numeric labels with fewer than
three digits before the suffix. They are Aa01 (63) and Aa02 (59). They
are also the only two of 230 shared lines with exactly six more slots in
rongopy. Other discrepancies exist, including larger differences on R.
The other 14 Tahua lines all agree in length. The two short streams
match the archived HTML character for character after stripping whitespace,
BR tags and the terminal star. The difference predates atlas parsing.

One-based component positions in the [atlas](../atlas/README.md).
The first column after the line gives the CEIPP component **before** the
discrepancy. The last column gives the position in each of Spaelti's Barthel
and Fischer layers and Rongorongo.top, searched separately by the surrounding
numeric triple within the line. Each match is unique there. Aa01 uses
8–5–22 for the stacked group where rongopy serializes 5–8–22. These
related encodings provide a crosswalk, not independent votes.

| CEIPP | After | rongopy line and slot | Extra label | Other three layers |
|---|---:|---|---|---:|
| Aa01 | 18 | Aa1/19 | 260 | 19 |
| Aa01 | 34 | Aa1/36 | 008a | 35 |
| Aa01 | 52 | Aa1/55 | 074fx | 55 |
| Aa01 | 74 | Aa1/78 | 008a | 78 |
| Aa01 | 89 | Aa1/94 | 739ay | 94 |
| Aa01 | 105 | Aa1/111 | 006y | 111 |
| Aa02 | 16 | Aa2/17 | 073 | 17 |
| Aa02 | 33 | Aa2/35 | 246a | 35 |
| Aa02 | 51 | Aa2/54 | 195a? | 54 |
| Aa02 | 67 | Aa2/71 | 070a | 71 |
| Aa02 | 83 | Aa2/88 | 006xy | 88 |
| Aa02 | 101 | Aa2/107 | 660 | 106 |

## Two checks on the alignment

Unit-cost edit distance on numeric labels, retaining flagged slots for
collation, gives costs 9 and 8. Six skips on each line leave three and
two substitutions respectively. Aa01 has one optimal skip set. Aa02
allows skipping either 545 or the flagged 195a? in `007-545-195a?.009`
opposite `7-39x-9`. Removing each skipped label **with the following
separator** reproduces the entire separator stream on both lines if
195a? is skipped. Skipping 545 leaves one mismatch. Removing preceding
separators instead leaves six and three mismatches. All four longer layers
flag the 195 position. This alignment does not settle what 39x depicts.

Count characters from the start of each compact CEIPP line through the
separator at each indicated gap, resetting after each gap. The successive
widths are **64, 66, 63, 66, 62, 66** and **64, 65, 61, 63, 63, 63**.
Among all six distinct internal boundaries chosen uniformly, just
334/2,025,023,364 and 247/1,346,548,665 sets have as small a range of
six widths or smaller. Counting components instead gives 2,117,869 and
10,410 qualifying sets with the same denominators. The script counts
exactly by minimum step and endpoint, ignoring the final remainder.
This is a descriptive baseline. Choices of lines, alignment and statistic
were retrospective. The two lines share editorial history.

**A possible mechanism.** Keep CEIPP spellings, insert the table entries
without leading zeros and count one following separator per component.
Cut at the first component bringing each chunk to at least 67 characters.
All twelve extra labels land at chunk ends. Completed widths are
68/69/68/69/68/69 and 67/70/67/67/67/67. Thresholds 67–68 fit Aa01
and 66–67 fit Aa02. The other Tahua lines have 102 nonfinal whitespace
chunks, all 65–70 characters long. This makes loss of the last field in
an earlier wrapped transcription plausible. The current HTML spaces do
not mark those exact cuts. The hybrid reconstruction uses the discrepancies
themselves. Applying 67 to unpadded rongopy alone recovers all six positions
on Aa02 but only the first on Aa01. No particular software or historical
step is identified.

## Sources and reproduction

[Barthel 1958, Tahua transcription Aa1–2, pp. 43–44](https://kohaumotu.org/Rongorongo/Barthel/Barthel_complete.pdf#page=44)
already includes 260 after 60, 8 with 5, 246 after 393 and 660 before
613. His text also gives 22f where the longer digital series has 74fx
between two 65s, and 745 rather than 739 near 52. The published numeric
text and the modern vector labels must stay separate. No original surface
was checked. No translation, new sign identification or historical
priority is claimed.

Run `python3 rongorongo/tahua/check.py` from the root with the local
atlas built. Inputs are the [CEIPP page](https://kohaumotu.org/rongorongo_org/translit/a.html),
[de Souza's rongopy](../provenance.json) and the overlapping editions in
the [source manifest](../atlas/sources.json). The script checks the HTML
digest and opens SQLite read-only. All third-party rights remain with
their holders. No source streams have been corrected or redistributed.
