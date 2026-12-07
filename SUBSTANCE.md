# Substance

## What an expert learns

On 8 small UCI sets at the farthest-first lambda, picking the lowest-objective DP-means run out of 10 point orders lowered the objective on 87 of 160 units but moved mean NMI by only +0.0027 (95% interval -0.0006 to +0.0061), so the penalized objective and the class labels are close to unrelated at that lambda.

## Strongest objection

NMI against class labels is a weak proxy for clustering quality here: on Pima and Breast Cancer every method scores under 0.08, and the per-set changes (Iris -0.0169, Soybean +0.0160) cancel. The features are raw, a choice made after seeing development results, and the lambda is fixed by one heuristic, so a different lambda rule or scaling could link the objective and the labels more tightly.

## Auditor verdict

Accept. All 9 claims trace to saved outputs that match to the shown precision, the primary is a stated tie with its interval and denominator (160 units), and the rerun and validator back it. The post hoc raw-feature choice is disclosed beside the result. The finding is small but not thin: it is a measured null with a working mechanism check (objective lower on 87 of 160 units).
