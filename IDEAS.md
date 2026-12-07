# Ideas

## Candidates

1. Objective-selected order restarts: run DP-means with 10 random point orders and keep the partition with the lowest penalized objective. Tests whether the order dependence the paper names (Section 3.1) matters for NMI. Cost: 10 times the baseline, still seconds.
2. Lambda sensitivity: sweep lambda around the farthest-first value (0.5 to 2 times) and measure how often the cluster count equals the class count. Tests the "wide interval" claim of Figure 2c on real data.
3. Farthest-first point order: process points in farthest-first order instead of random order. A deterministic answer to the adaptive-ordering question in Section 3.1.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the chosen paper itself, Kulis and Jordan, "Revisiting k-means: New Algorithms via Bayesian Nonparametrics" (https://arxiv.org/abs/1111.0352), which names order dependence and leaves adaptive ordering as future work. Any novelty claim stays unverified until a search is run.

## Chosen hypothesis

Candidate 1. Mechanism: Theorem 3.1 says each order converges to a local minimum of the penalized objective; different orders reach different minima. If lower objective means a partition closer to the class structure, picking the lowest of 10 orders raises NMI. If the penalized objective and the labels are unrelated at the farthest-first lambda, NMI stays within plus or minus 0.01. The mechanism check is separate from the endpoint: best-of-10 must reach a strictly lower objective than the single order on at least 30% of units, otherwise restarts did nothing and a tie says nothing about the objective. The three outcomes (improvement, tie, harm) and the inconclusive case are defined in PROTOCOL.md.
