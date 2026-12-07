# Gap

## Demonstrated

Kulis and Jordan (ICML 2012, arXiv 1111.0352v2) derive DP-means as the small-variance limit of a Dirichlet process Gibbs sampler and prove it monotonically lowers a k-means objective plus a penalty of lambda per cluster (Theorem 3.1). Table 1 reports average NMI over 10 random 70% splits on 8 UCI sets: DP-means is within 0.06 of k-means on all 8, higher on 4, equal on 1 and lower on 3 at two decimals. Assumptions: one shared spherical variance, lambda from a farthest-first heuristic, a single starting cluster.

## Reproducible here

All of Table 1 except the Gibbs column runs on a laptop CPU in seconds: 7 sets from UCI (CC BY 4.0) and Pima from OpenML data set 37. No code was released, so DP-means is a fresh implementation of Algorithm 1. The Photo Tourism timing run (312,320 patches) and the hard HDP experiments are not reproduced.

## Weakness

The paper states that DP-means depends on the order in which points are processed and leaves adaptive ordering to future work (Section 3.1). Table 1 uses one order per run, so its NMI values mix the method with one draw of order. The paper does not report whether a lower penalized objective, which Theorem 3.1 says the algorithm descends, goes with higher NMI. Preprocessing, the NMI variant and the Breast Cancer and Soybean variants are also unstated.

## Prior work

The paper itself proposes no fix for order dependence. No literature search was run at quick depth, so we do not know whether later work tested order restarts selected by the DP-means objective. k-means practice already uses best-of-n initializations by inertia (k-means++ with n_init in scikit-learn), which is the analogous move for k-means.

## Outcomes

- Useful: best-of-10 orders raises mean NMI by at least 0.01 with a 95% interval above 0, showing the objective selects better partitions.
- Tie: the 95% interval for the NMI change lies inside plus or minus 0.01, showing order choice by objective does not change agreement with labels, so a single order is enough for Table 1 style claims.
- Failure: NMI drops by at least 0.01 with the interval below 0, showing the penalized objective and the labels disagree.
