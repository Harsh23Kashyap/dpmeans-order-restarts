# Baseline fidelity

Written 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

Table 1 (arXiv 1111.0352v2, page 12): average NMI over 10 runs on a random 70% clustering split, DP-means / k-means.

| Data set | DP-means | k-means | Paper difference |
|---|---|---|---|
| Wine | .41 | .43 | -.02 |
| Iris | .75 | .76 | -.01 |
| Pima | .02 | .03 | -.01 |
| Soybean | .72 | .66 | +.06 |
| Car | .07 | .05 | +.02 |
| Balance Scale | .17 | .11 | +.06 |
| Breast Cancer | .04 | .03 | +.01 |
| Vehicle | .18 | .18 | .00 |

The text (Section 6.2) says DP-means has higher NMI than k-means on 5 of 8 sets. The printed two-decimal table gives 4 strictly higher, 1 tie, 3 lower.

The authors released no code, outputs or logs, so this baseline is a fresh run of the smallest setting that can show the reported ordering, not a replay.

## Ours

- Fresh NumPy implementation of Algorithm 1 (`src/dpmeans.py`), k-means from scikit-learn 1.6.1 (k-means++, one initialization, k = number of classes).
- Development slice: split seeds 0 to 9 (10 runs per set, the paper's count). These seeds are excluded from the evaluation cohort.
- Choices the paper does not state, made by us: z-score scaling fitted on the clustering split; Car features as ordinal codes; Breast Cancer (UCI id 14, 286 rows) one-hot; Soybean is the 47-row small set; Pima from OpenML data set 37; NMI with arithmetic-mean normalization (scikit-learn default); lambda from the farthest-first heuristic with k = number of classes and squared Euclidean distance; DP-means visits points in a random order per run.
- Gibbs column not run (out of scope).

## Tolerance

Stated before running:

1. Level: per set, our mean NMI within 0.10 absolute of the printed value, for both methods, on at least 6 of 8 sets. The 0.10 width allows for the unstated preprocessing and NMI variant.
2. Ordering: on the two sets where the paper's gap is at least 0.05 (Soybean, Balance Scale), DP-means mean NMI is above k-means mean NMI.
3. Count: DP-means at or above k-means on at least 4 of 8 sets (paper: 5 of 8 counting the tie).

All three must hold for "within tolerance". If level fails but ordering holds, the verdict is "ordering reproduced, levels differ" and the extension still runs, since it compares DP-means with itself.

## Verdict

Run 2026-12-02, `results/baseline-dev/` (receipt `receipt.json.gz`, actual local execution), z-score scaling as stated in Ours:

| Data set | DP-means | k-means | Paper DP / k |
|---|---|---|---|
| Wine | .560 | .873 | .41 / .43 |
| Iris | .657 | .652 | .75 / .76 |
| Pima | .090 | .105 | .02 / .03 |
| Soybean | .795 | .941 | .72 / .66 |
| Car | .102 | .109 | .07 / .05 |
| Balance Scale | .144 | .095 | .17 / .11 |
| Breast Cancer | .021 | .028 | .04 / .03 |
| Vehicle | .141 | .105 | .18 / .18 |

Verdict: outside tolerance. Level holds for both methods on 5 of 8 sets (needed 6); ordering fails on Soybean (DP-means .795 below k-means .941); DP-means is at or above k-means on 3 of 8 (needed 4).

Discrepancy decision. The large misses (Wine, Soybean) are where z-scoring changes the geometry most, so we ran one post hoc diagnostic with raw features on the same seeds, `results/baseline-dev-raw/` (authored diagnostic, chosen after seeing the first result):

| Data set | DP-means | k-means |
|---|---|---|
| Wine | .419 | .437 |
| Iris | .764 | .763 |
| Pima | .022 | .036 |
| Soybean | .765 | .732 |
| Car | .072 | .056 |
| Balance Scale | .117 | .116 |
| Breast Cancer | .077 | .055 |
| Vehicle | .192 | .166 |

With raw features, level is within 0.10 on 8 of 8 sets, Soybean and Balance Scale both have DP-means above k-means (Balance Scale by .001 against the paper's .06), and DP-means is at or above k-means on 6 of 8. This suggests the paper used unscaled features, but it is a post hoc fit on 10 development splits, not a confirmed reproduction. The sealed extension uses raw features, and the exposure ledger records that this choice was made after seeing development results.

scikit-learn 1.6.1 printed RuntimeWarning lines from matmul inside k-means on this machine (macOS arm64); all NMI values are finite and the warnings are kept in both receipts.
