# Surface audit and blind review · 15 December 2026

**No dispute has an independent winner.** The 91/108 result in the [discovery report](../../discovery/REPORT.md) measures agreement with the illustrators. The five digital layers share sources to varying degrees. Only two supply the 31,270 vector-derived masks. The new extraction never uses those vectors or code templates. Historical enhancement, segmentation and panel selection can still introduce bias.

## Evidence acquired

[Media register](media.csv) · [local catalogue](local/catalogue.csv) · [local work queue](local/queue.csv) · [measurements](results.json) · [review crops](../local/Blind.html)

The catalogue joins 302 references across all 26 lettered and six supplementary records. These include repeated publications, crops, different resolutions, drawings, links and collection records. The search is bounded by the atlas and the sources below. A reference can be inaccessible, and missing records remain possible. No claim of completeness or authenticity follows from a catalogue entry.

* 66 hash-pinned files for 22 lettered objects include thumbnails and derivatives. U, V, W, Z and the six supplementary records have leads only in this cache. Y's retrieved image is a drawing and J's is a rubbing. The holding list in [objects.json](../objects.json) places J–L in London, M/N in Vienna, O in Berlin, P/Q in St Petersburg, R/S at the Smithsonian, T–W in Honolulu and X in New York.
* [CEIPP photographic bibliography](https://kohaumotu.org/rongorongo_org/biblio/photos.html) provided publication and page leads. The [Smithsonian Thomson collection](https://repository.si.edu/items/fa07b021-297e-46b4-a581-9ce0cdf7df35) is available in the [scanned volume](https://archive.org/details/annualreportofbo1889smith). We extracted plates XXXVI–XLIX, including a Keiti cast on XLVI. The separate Commons Mamari annual-report file reproduces XLV. Count the two scans as one witness. Other cast leads include Fischer p.503 for M and [A129773-1 for R](https://www.si.edu/object/inscribed-wooden-tablet%3Anmnhanthropology_8010183).
* [Commons inscription categories](https://commons.wikimedia.org/wiki/Category:Rongorongo_inscriptions) include photos, annotated plates, replicas and derivative crops. Wikimedia limited original downloads. Smaller renditions are recorded with distinct hashes. Recover the file page from the original filename after removing the thumbnail size prefix. Unknown license or treatment stays unknown. License tags are metadata, with no redistribution implied.
* [INSCRIBE](https://www.inscribercproject.com/Rongorongo.php) lists A–D and M/N, with reduced Vienna geometry and restrictions on reproduction. [Bologna](https://sitiwebondemand.unibo.it/inscribe/en/output/3d-models) describes the Mamari reconstruction. [Échancrée research](https://doi.org/10.1093/llc/fqab045) and the [Berlin photogrammetry figure](https://repozytorium.uw.edu.pl/server/api/core/bitstreams/cb589b93-900e-4db3-865d-4b6c6a5efed3/content#page=6) are additional routes. No mesh, calibrated relief or normal map was acquired. [MNHN](https://publicaciones.mnhn.gob.cl/668/articles-66614_archivo_01.pdf#page=11) did not supply a securely identified G verso for this test.

## What survived a second look

The 252 distinct CEIPP positions include 123 Mamari components, 78 disputes, three 10-position Staff windows, 12 distinct positions recovered by replaying the three parallel substitutions, and 10 Gv06 slots. One position belongs to two groups. Of 328 draft crops, 295 are Keiti units. Broad or tentative regions touch 136 targets (123 Mamari, 10 Gv06, three disputes). **Zero verified registrations.** A panel spanning a line is one review task. It does not establish individual coordinates for all its components.

| Question | Re-evaluation |
|---|---|
| Can the drafts recognise signs? | Among unflagged numbered single-component Keiti units with another-line examples, nearest cosine neighbour retrieved 12/108 CEIPP codes. Always guessing the other lines' most common code retrieved 20/108. Within-line pairs had median cosine 0.3913 for equal labels (126 pairs) and 0.3539 otherwise (2,182). The overlap and poor retrieval rule out using this method for adjudication now. Labels and box selection come from the edition. |
| Ev03 255/760 and Ev05 308/380 | The two Ev03 crops scored 0.4798 on the [bright-marked reproduction](https://commons.wikimedia.org/wiki/File:Rongorongo_E-v_Keiti.jpg) and 0.2452 on tentative plate XXXVII crops. Treatment, position and scale vary. There is no Ev 255 example, and both 760 examples are disputed. The cast scan is too degraded to confirm these strokes. Ev05 is a compound box. No labels changed. |
| Core vs Tail | Median candidate-pixel fractions were 23.35% for 121 standalone Core and 22.35% for 44 standalone Tail units. This one enhanced object provides no positive replication of the larger Tail ink fraction. The 32×32 resized filters measure ridge density, a different statistic from vector area. Frequency and localization remain edition results. Logographic function is open. |
| Joins, particles and Staff order | Median candidate density was 23.64% across 100 compound boxes and 23.10% across 195 single boxes. Box counts already assume boundaries. Density cannot verify contact. Three Staff details lack secure matches to CEIPP Ia01/139, Ia04/128 and Ia14/81 and following 76s. [Source line numbers](../staff-lines.csv) differ. The reported 28/29 ordering and branching asymmetry remain transcription tests. Neither demonstrates grammar or word meanings. |
| Mamari | In [Ca](https://commons.wikimedia.org/wiki/File:Rongorongo_C-a_Mamari.jpg) at 10 and 13 px peak spacing, four selected bands yield 6, 2, 3, 5 peaks in order (Ca07 start, end, Ca08 start, later run). At 6 px they yield 10, 4, 6, 10. At 18 px they yield 4, 2, 2, 5. On the annual-report plate the prefix yields two peaks at 20 and 26 px. The selections were informed by the calendar illustration. This checks visibility and sensitivity only. The [missing prefix](../../mamari/README.md), 26 explicit 40s versus a proposed 27 including a variant, and the [711 orientation shift near 152](../../synthesis/combined/REPORT.md) are separate questions. No full count, phase interpretation or independent 711 series follows. |
| Aa01, Hv04, parallel outliers and Gv06 | Tahua photographs and the [H verso labelled unretouched](https://commons.wikimedia.org/wiki/File:Rongorongo_H-v_Great_Santiago_(unretouched).jpg) lack validated cell coordinates. Keep 2/114 and 200/600 open. B/G/S and H/P/Q panels lack paired registrations for 44/739, 600/606 and 10/540. Keep those merges provisional. [G verso](https://commons.wikimedia.org/wiki/File:Rongorongo_G-v_Small_Santiago.jpg) is retouched. The Englert close-up has uncertain treatment and coverage. Retain Gv06/0008 as unknown. |

## Reproduce and review

Start with the [enriched atlas](../README.md) including the discrepancy view, then run `python3 rongorongo/parallels/align.py` from the repository root. The runner uses Python 3.12, NumPy 1.26.4, SciPy 1.11.4 and Pillow 10.2.0. The optional skeleton comparison needs scikit-image. From this directory run

```sh
python3 fetch.py
python3 fetch.py --plates
python3 build.py
python3 test_surface.py
python3 audit.py | diff - results.json
```

The fetcher needs curl and Poppler (pdftoppm 24.02.0 here). It checks pinned bytes, stops on errors and reuses complete downloads. Render versions can change PNG hashes. Investigate mismatches before changing pins. The builder accepts partial caches, so consult its coverage totals. The full audit needs the named plates. Third-party files and review data stay local. Back up local/surface.sqlite and the media together. The sidecar survives atlas rebuilds and supports SQLite ATTACH. The original atlas is opened read-only.

The Keiti coordinates in [keiti.csv](keiti.csv) are a numeric export of the local Ev.json (SHA-256 abd487ebe15fc26fa0f9ec59d2c1ce04f301a36e7377642b90940b71b9783ecc). We checked each unit against the CEIPP text, incremented zero-based positions, and retained 164 edited and 131 estimated boxes. Ev01 covers only its first 26 units. Coordinates are half-open in native pixels. Even Ev lines rotate 180° after cropping. [Panel entries](panels.json) give box, optional line, inclusive component range, rotation flag and bright-ridge flag. Some include adjacent rows. The filter uses Hessian eigenvalues at three scales. Machine labels start entirely uncertain. It cannot distinguish grain, damage, added pigment or ink from actual grooves.

1. Open [Blind.html](../local/Blind.html) offline. Inspect the grayscale crop with the overlay toggled off. Use green for visible grooves, yellow for uncertainty and red for damage. Skip unreadable crops. Keep reviews, then export before closing. The shuffled priority batch includes 20 comparison crops. Codes and filenames stay out of the page. Familiar images can still reveal identity.
2. Import the download with `python3 build.py --import-review /path/to/reviews.json --reviewer R1`. The import binds each map to a known draft, rejects wrong lengths and invalid classes, and retains distinct revisions. Reviewer blinding is self-reported. Keep code proposals in the readings table after freezing masks.
3. Run `python3 masks_export.py` for native-size alpha, uncertain, damage and valid byte planes plus shape metadata. Always apply both validity planes. Use masks.compare only after geometric registration. It abstains on empty support. No drafts are mixed into the editorial feature bank.

To add new material, put the image in local/media and supply a local/registrations.json array. Example format follows. Only set verified after independently checking landmarks against held-out positions. Use an empty string for unknown retouching, "1" for modified and "0" for documented unmodified. A verified registration and documented source treatment are both needed to enter review_candidates. A candidate still needs independent assessment.

```json
[{"item":"C","side":"a","file":"capture.png","kind":"raking_photo","url":"source record","sha256":"replace with digest","license":"unknown","retouched":"","note":"capture conditions","regions":[{"box":[0,0,100,100],"ids":["ceipp/Ca08/0001"],"verified":false,"rotate":true,"bright":false}]}]
```

## Next evidence to obtain

Prioritise permissioned orthographic A/C relief and an accession-matched H/G/I sequence with scale and lighting. Register bends and neighbouring landmarks before identifying targets. Have two independent reviewers freeze masks and record unknowns before seeing codes. Measure reviewer agreement and held-out recognition against frequency and shuffled controls, grouping scans of one plate together. Only then retest the 711 change point, Staff contact, disputed readings, join predictions and parallel substitutions. Rerun the corpus statistics with ambiguous replacements and missing data separately. Keep sound values and translations out of these visual tests.
