# Findings

Paper: Kulis and Jordan, "Revisiting k-means: New Algorithms via Bayesian Nonparametrics", ICML 2012 (arXiv 1111.0352v2). Question: does keeping the lowest-objective DP-means run out of 10 random point orders change NMI against class labels, compared with one random order?

## Primary result

Tie. Over 160 units (8 UCI sets, 20 random 70% splits each, split seeds 100 to 119), best-of-10 minus single-order NMI averaged +0.0027 across the 8 per-set means, 95% bootstrap interval -0.0006 to +0.0061. The whole interval sits inside the preregistered tie margin of plus or minus 0.01 NMI, so the sealed decision rule returns "tie". The H1 target (at least +0.01 with the interval above 0) was missed. Label: actual local execution.

The control is DP-means with one random order on the same split and lambda, the paper's procedure. Its mean NMI over the 8 sets was 0.3075; best-of-10 was 0.3102.

Precision: the interval half-width is about 0.0034, under the preregistered floor of 0.005 (half the margin). 87 of 160 units had a nonzero paired difference (floor 30). Best-of-10 reached a strictly lower objective than the single order on 87 of 160 units (54%, floor 30%), so the restarts did change the partition; the lower objective did not translate into higher NMI on average.

Per set (best-of-10 minus single order, 20 splits each): Soybean +0.0160, Vehicle +0.0151, Car +0.0105, Balance Scale +0.0023, Wine +0.0018, Pima 0.0000, Breast Cancer -0.0070, Iris -0.0169. Three of 8 sets moved up by more than 0.01 and one moved down by more than 0.01.

## Secondary results

- DP-means (single order) at or above k-means (one k-means++ initialization) on 3 of 8 sets: Car, Balance Scale, Breast Cancer. Soybean was 0.7684 against 0.7687. The paper's text reports 5 of 8 and its printed table gives 4 higher and 1 tie. Our setup differs from the paper's in ways the paper does not pin down (feature scaling, encoding, NMI variant, split draws), so this is a difference in setup, not a refutation.
- With the same budget of 10 restarts each, best-of-10 DP-means was at or above best-of-10 k-means (by inertia) on 4 of 8 sets.
- No run hit the 100-pass cap; the most passes used was 43.

## Baseline

On 10 development splits with z-scored features, our DP-means and k-means fell outside the preregistered tolerance: level within 0.10 on 5 of 8 sets (needed 6), Soybean ordering reversed, DP-means at or above k-means on 3 of 8 (needed 4). A post hoc run with raw features on the same 10 splits met all three conditions (level 8 of 8, DP-means at or above k-means 6 of 8). The extension uses raw features, and that choice was made after seeing the development results. On the 20 unseen splits per set, the raw-feature count fell to 3 of 8.

## What failed

- The first extension attempt crashed after 3.1 seconds with FileNotFoundError because the output directory did not exist. It produced no numbers. AMENDMENT-1.md records the fix (create the directory first); no sealed file changed, and the second attempt ran all 160 of 160 units.
- The first validation record from the independent validator failed: all 29 of 29 data checks passed, but only 6 of 7 planted corruptions were rejected. The missed one swapped the two arms on a unit where they were identical, so it changed nothing. AMENDMENT-2.md fixes the test; the second record passes 29 of 29 checks and rejects 6 of 6 corruptions. The first record is kept.
- scikit-learn 1.6.1 printed 960 RuntimeWarning lines (matmul overflow inside k-means++ seeding on raw features). All runs finished.

## Rerun

A clean rerun in a new output directory reproduced the extension output byte for byte: 640 of 640 NMI values differ by 0, and the analysis is identical. Label: clean rerun.

## Limits

- 8 small UCI sets, the farthest-first lambda and raw features only. Other lambda rules, scaled features, the Gibbs sampler, the hard HDP and large data were not tested.
- The sets are fixed, not sampled; the interval covers split-to-split variation within these 8 sets only.
- Preprocessing details the paper leaves open were chosen by us, and the raw-feature choice was post hoc.
- No literature search for prior work on order restarts was done.

## Unrun

- Gibbs sampler column of Table 1, the Figure 2 synthetic run, the hard HDP and the Photo Tourism experiments.
- Literature search for prior work on order restarts.
