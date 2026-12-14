# Three predictive checks and independent review

The agents excluded S and ZA respectively from development. Earlier project work had already seen both. These are internal tests, not blind discoveries. Original inputs remain unchanged.

1. [Rongorongo](grammar/README.md). Predict the order of two specified signs in a dot transcription, excluding the test pair from training. Other families averaged 78.80%. On S the model scored 77.51% against 71.80% for descending catalogue number. It beat that baseline for 14 types and lost for 11. An independent implementation reproduced the model score. Among 42 types absent from the eligible training inventory the baseline narrowly led, 78.57% versus 77.38%. Applying the same trained preference to 183 separate adjacent pairs gave 49.59%. The two inventories differ. Treat this as a transcription regularity. The randomization test compares to random flips, and cannot establish superiority to catalogue order. This also differs from the previous 54.2% test, which compared a given pair's joined and split orders directly. [Earlier research on the sign inventory](https://academic.oup.com/book/58672/chapter/485388496) explains why normalization matters.
2. [Linear A](morphology/README.md). On the ZA reserve 38/64 correct versus 46/64 predicting immediate amounts. Across 56 distinct stems, 56.55% versus 71.13%. This tests only a particular accounting prediction. [Previous morphology research](https://www.cambridge.org/core/books/abs/undeciphered-aegean-scripts/linear-a-morphology/7E1FCC59D897E6D04129FFEA0B3CA342) considers other functions.
3. [Linear B](benchmark/README.md). The 37 masks on 13 tablets gave no advantage over frequency. The experiment uses label identities as categories. It cannot recover meanings or verify physical order.

## Exploratory follow-up

I tested relative order of different labels after seeing the homogeneous Linear B runs. In [DAMOS via pyaegean](https://github.com/ryanpavlicek/pyaegean/releases/tag/damos-corpus-v2) I paired uppercase labels with clear positive integer amounts on the same transcribed line. Count one direction per document and pair, discarding contradictions. Predict using at least two other-site documents and a strict majority. 11/44 matched. A single pair explained 31 misses. MUL precedes TA on 29 eligible Pylos records, with the opposite order on two Knossos records. These could be different list formats. Other pairs scored 11/13. The strict spacing and integer filter misses partial entries. This comparison is sensitive to archive composition.

For Linear A I used six conventional labels with decimal integers on the same segmented face, since newlines here often separate entries. Five of six predictions matched but four trials come from ARKH3 alone, the others from KH5 and KH11. No eligible ZA trials. This is a feasibility check with different segmentation and vocabulary. No validation of a universal ordering rule. DAMOS credit F. Aurora, University of Oslo, CC BY-NC-SA 4.0, see benchmark notes.

Run from repository root. The final two scripts require network access for the pinned data.

    python3 followup/grammar/position.py
    python3 followup/grammar/position.py --reserve
    python3 followup/adjudicate.py
    python3 followup/morphology/test_position.py
    python3 followup/morphology/test_position.py --za
    python3 followup/benchmark/benchmark.py
    python3 followup/precedence.py
