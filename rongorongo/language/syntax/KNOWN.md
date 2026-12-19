# Can the estimator recognize known Rapanui word order?

Run `python3 -m syntax.known` and `python3 -m unittest syntax.test_known` from
`rongorongo/language`. This retrospective calibration uses the benchmark's
disjoint, line-deduplicated splits. Fit the unchanged edge model on 8,443
within-line singleton triples from the reference chapters alone. In each
test set count each distinct four-word window L A B R once, requiring
distinct A and B with at least five reference centers each. Average first
within ordered pair type, then equally across scored types.

Gains are bits per two flanks over reference side marginals. Forward assigns
L to A and R to B. Reverse swaps the predictors. Delta is forward minus
reverse. The JSON macro_bits array adds A alone and B alone in that order.
Target means either center matches a benchmark target form, without
disambiguating its function. Other means neither matches. Novel excludes
pairs seen in either order anywhere in a reference line, including boundaries.
The full sample may share phrases with training.

| Held set | Pairs | Types | Forward | Reverse | Delta | Mean shuffled delta |
|---|---|---:|---:|---:|---:|---:|
| Chapters | All | 2220 | 0.920 | -3.550 | 4.470 | 0.004 |
| | Target | 1177 | 0.637 | -4.428 | 5.065 | 0.008 |
| | Other | 1043 | 1.239 | -2.559 | 3.798 | 0.000 |
| | Novel | 776 | 0.874 | -2.803 | 3.677 | 0.005 |
| Chants | All | 975 | -1.449 | -3.930 | 2.481 | 0.009 |
| | Target | 608 | -1.814 | -4.710 | 2.896 | 0.011 |
| | Other | 367 | -0.843 | -2.638 | 1.794 | 0.006 |
| | Novel | 389 | -1.477 | -3.064 | 1.588 | 0.002 |

Shuffle held words globally within each split and restore line lengths
(seeds 551 through 649). Pair inventories change, so this checks order
sensitivity descriptively. Coverage is 5,990/8,229 chapter windows and
1,934/4,282 chant windows before the novelty restriction. Even novel
non-target pairs favor forward by 3.245 and 1.084 bits respectively.
Target pairs show larger directional differences despite poorer forward
gains. On chants both orders lose to the marginal. An orientation advantage
alone therefore cannot establish useful flank prediction, identify function
words or validate any glyph reading.
