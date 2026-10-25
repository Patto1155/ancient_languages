# Search and alternative log

2026-10-24. No post-result tuning of the protocol or its six assay settings.

- Inspected rongopy README, legacy ga_lstm README, tablets.json, tablets_simple.json, horley_encoding.py, parallels.py, gru/utils.py, horley_parallels.csv. Rejected using exemplar CSV as an aligned parallel corpus. Rejected using translated/LLM decoded text as evidence.
- Considered a calendar-enrichment test, rejected as primary because calendar already identified and the machine representation merges opposing crescent types. Kept descriptive count audit only.
- Considered local repeated-passage optionality: selected exact fixed-context zero-vs-one-component assay, freeze protocol before running. Width3 primary; width2/4, numeric/whole/permissive alternatives all fixed before evaluation.
- Proposed 200 optionality based on published taxogram discussions/upstream README, not discovered in this run. No learned sign-syllable mapping.
- All scored signs retained in results; 15/451 exploratory examples not promoted to readings. Sign15 hits overlap one known repetitive passage family.
- Primary strict, numeric strict and permissive width3 all zero200 contexts. Width2 one repetitive A/C context, no enrichment. Width4/whole zero. Recorded failure; did not relax to width1 or search longer gapped alignments to rescue200.
- Corpus only13artifacts230lines. Did not infer completeness from repository's general canonical-corpus discussion.
- Horley2011 DOI https://doi.org/10.4000/jso.6314: OpenEdition bot wall, not full text inspected here.
- Kohaumotu https://kohaumotu.org/rongorongo_org/corpus/mamari.html and /rosetta/lunar.html: timeouts. Barthel SVG index returned502. No claim these drawings were inspected.
- Valério2024 primary OUP https://academic.oup.com/book/58672/chapter/485388496: failed to fetch; University Murcia abstract accessible. Full author-uploaded text accessible at https://www.researchgate.net/publication/383862124_The_Rongorongo_%27Lunar_Calendar%27_of_Rapa_Nui_Easter_Island_and_the_Type_of_Script . Figure-page captions accessible. Direct /profile figure .png403; figure/profile .ppm404; publication/figure/download .ppm returned web image reference but no local pixel file inspected.
- Valério2024 figure1 https://www.researchgate.net/figure/Drawing-of-lines-Ca5-9-of-Tablet-C-Mamari-containing-the-so-called-list-of-the-nights_fig1_383862124 ; final direct URL https://www.researchgate.net/publication/383862124/figure/download/fig1/AS%3A11431281281382003%401727810176270/Drawing-of-lines-Ca5-9-of-Tablet-C-Mamari-containing-the-so-called-list-of-the-nights.ppm .
- Read chapter argument for polysyllabic morphemes, orientation/passage delimiter distinctions, differing oral calendar lists. Did not validate its individual phonetic readings.
- Parent retrieved Rapanui historian Cristián Moreno Pakarati2023 and current2026 Polynesian-calendar comparison dataset. Parent owns full source synthesis; this experiment does not use oral list frequencies as a phonetic cipher key.

- Offline packaging change after evaluation: experiment.py now prefers its adjacent exact snapshot/ instead of ../sources/rongopy; snapshot hashes are unchanged. Full assay rerun requested from the offline snapshot. No scientific settings changed.
