# Rongorongo lead follow-up

Run `python3 followup/lead_checks.py` from a clean checkout. The script prints the comparisons as JSON and leaves the source data intact. Sign numbers below are catalogue labels.

## Does compound order change the sign-200 result?

Compare the upstream `1–5–9` order with Horley's `1–9–5` for the eleven clear occurrences identified in the [serialization audit](../evidence_results/rongorongo_serialization_audit.json). Leave the flagged Ra8 occurrence as a damage boundary, and keep all other compound orders unchanged. Preserve line boundaries, the original development/withheld split, and the H/P/Q grouping. Run the observed exact-flank counts at widths two through four in both strict numeric Barthel and Horley components. This is a retrospective sensitivity check of the observed counts. The original randomization results apply to the original encoding.

| Encoding | Width 2 | Width 3 | Width 4 |
|---|---|---|---|
| Numeric Barthel | 0 → 0 | 0 → 0 | 0 → 0 |
| Horley components | 1 → 1 | 0 → 0 | 0 → 0 |

The eligible slot totals are identical in both arms. Only the width-two Horley comparison changes any matched sign contexts. It loses one context for sign 9 and gains one for sign 6. Both changes involve Ab2 and Er5, lines Horley already discussed as sharing material. Neither change bears on sign 200. The source-motivated order is suitable as a narrow alternative encoding, while the available comparisons still do not establish a general ordering rule. [Horley 2007, Fig. 2 and list discussion](https://doczz.net/doc/2709032/structural-analysis-of-rongorongo-inscriptions)

## Check the `4–522–700–600–59` passage in both directions

Search clear numeric components within each line of the pinned snapshot and preserve the original hyphen units in the output. Flagged tokens, zero, and colon compounds block the scan. Match on base numbers without merging 400 and 600. The reverse lookup explicitly tries both `700–600–59` and `700–400–59`.

- The forward lookup finds seven `4–522` starts. Five continue `700–600–59`, Kr3 continues `700–400–59`, and Aa4 continues `80–4–660`.
- The reverse lookup returns the same six passage lines and no additional one. There are nine clear `700–600` pairs in total, seven separated and two in the same unit. There are three `700–400` pairs, two separated and one in the same unit. The short pair by itself is therefore less specific than the longer passage.
- **Ma2 is a seventh documented witness outside the pinned snapshot.** The published photographic reassessment reports `4–522–700.600–59f`, identifying 522 where the earlier drawings showed 99. The transcription mirror records uncertainty. The photograph, cast and drawings are evidence about one object and do not add separate corpus occurrences. [Ma2 witness records](passage_witnesses.json)
- **Nb3 stays tentative.** Its surviving continuation was proposed as a parallel in the same paper. The pinned line begins with damage and preserves neither anchor. [Horley and Fedorova 2015](https://www.academia.edu/43898397/The_replicas_of_rongorongo_objects_in_the_mus%C3%A9e_du_quai_Branly_Paris_)

Keep the seven documented manifestations together in prediction tests. The localized Ma2 reading removes one apparent `99 ↔ 522` alternation. It gives no basis for merging those codes elsewhere. Kr3's `400` reading belongs to a separate editorial question. For example, Valério's figure adapted from Horley gives a `600` reading in the aligned K witness, which it numbers Kr2, and shows a joined pair for Ev6 where the pinned edition writes separate signs. Preserve these source differences in any collation. [Valério 2024, Fig. 10.6](https://academic.oup.com/book/58672/chapter/485388496)
