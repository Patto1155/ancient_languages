# Linear B masked rows

**No improvement on unseen sites.** Of 5,932 DAMOS records, 13 tablets supplied 14 qualifying runs with 37 interior rows. Each row was hidden in turn. No tablet improved on frequency for either target. No Linear A transfer or ZA evaluation was attempted.

|Held-out site|Tablets|Masks|Label vs frequency (hits)|Numeral vs frequency (hits)|Mean shuffled numeral hits|
|---|---:|---:|---:|---:|---:|
|Knossos|4|13|10 vs 10|9 vs 9|8.85|
|Pylos|8|22|19 vs 19|17 vs 18|17.078|
|Mycenae|1|2|2 vs 2|0 vs 1|0|
|Total|13|37|31 vs 31|26 vs 28|25.928|

Only tablets with at least three consecutively numbered, syntactically simple rows qualified. Each has optional lowercase syllabic words, one uppercase string of two or more letters, an optional single uppercase letter and one positive integer. Interruptions, damage marks and extra quantities break runs. This selects for regularity. All 37 label triples were constant, so their order is uninformative. After seeing that result I added the exploratory numeral task. Numerals are compared literally across units. Neither target measures complete text restoration.

For each site, train only on other sites. The baseline predicts the most frequent interior value. For a candidate y in that training vocabulary, score its training adjacent pair counts with the visible left and right values as (count(left,y)+1) × (count(y,right)+1) / (interior frequency(y)+vocabulary size). Break ties by higher frequency then lexical order. The predictor sees only those two neighboring values in the same column. Eligibility is determined before masking. Six labels and five numerals were outside their training vocabularies and count as misses.

DAMOS provides transcription sequence without independent image coordinates. Physical versus editorial order remains untested. The control randomly permutes each test run 500 times with seed 712, keeping training fixed. This also changes which rows are interior. The control is descriptive, and adjacent masks share rows. Site is a proxy for archive.

## Reproduce

From repository root with Python 3.10+ and internet access, run

```sh
python3 followup/benchmark/benchmark.py > /tmp/linear-b-results.json
diff -u followup/benchmark/results.json /tmp/linear-b-results.json
```

The script fetches the SHA-256 checked [pyaegean DAMOS v2 release](https://github.com/ryanpavlicek/pyaegean/releases/tag/damos-corpus-v2) into temporary storage. The release credits F. Aurora, University of Oslo, [DAMOS](https://damos.hf.uio.no/), Aurora (2015), *Procedia – Social and Behavioral Sciences* 198, 21–31. The source metadata specifies [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Respect attribution, noncommercial use and share-alike terms. This directory includes aggregate results and code only.
