# SigLA access and schema checkpoint

`snapshot_serialized.json` preserves the two serialized data strings from https://sigla.phis.me/database.js, retrieved24October2026. It was extracted using Node's JavaScript VM from the downloaded static database file. `source_manifest.json` fingerprints original and extracted bytes.

Data and drawings: ©Ester Salgarella and Simon Castellan, https://sigla.phis.me/, https://sigla.phis.me/about.html, licensed CC BY-NC-SA4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/. JSON serialization and selected-field extraction are transformations made during this investigation; they are not an official SigLA release. The data remains under those terms. No drawings are included.

Run offline with Python3:

```sh
python decode_sigla.py
```

The data-only decoder checks OCaml Marshal header byte length and shared-object count and fails on unsupported codes. Format constants were checked against the official OCaml runtime/caml/intext.h, https://github.com/ocaml/ocaml/blob/trunk/runtime/caml/intext.h. It never executes serialized code.

The downloaded map contains802document entries. The field interpretation is provisional, checked on HT104, HT13 and HT119. Selected records confirm twoA707 annotations onHT104, threeonHT13. Their annotated-sign lists do not include the integer numerals needed to validate arithmetic. A decoded annotation list is not a photograph or a fresh critical edition. `schema_audit.json` records the precise limited checks.

This access adapter is original code; it does not establish any sound value or translated reading. The initial accounting experiments used the separate pinned explorer snapshot. Both snapshots refer back to GORILA, so agreement is corroboration across digital editions, not independent ancient evidence.
