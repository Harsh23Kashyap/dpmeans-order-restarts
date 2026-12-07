# Protocol: objective-selected order restarts for DP-means

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`. No evaluation-cohort seed has been run.

## Question

Does picking the lowest-objective partition out of 10 random point orders change DP-means NMI against class labels on the 8 Table 1 sets of Kulis and Jordan (ICML 2012), compared with one random order?

## Hypothesis

Theorem 3.1 says each order converges to a local minimum of the penalized objective (within-cluster squared distance plus lambda per cluster). H1: if lower objective means a partition closer to the classes, best-of-10 raises mean NMI by at least 0.01. H0 (tie): the objective and the labels are unrelated at the farthest-first lambda, and NMI changes by less than 0.01. The development slice (80 units) gave a mean change of -0.0006, so a tie is the expected outcome.

## Data

Wine, Iris, Soybean (small, 47 rows), Car Evaluation, Balance Scale, Breast Cancer (UCI id 14) and Statlog Vehicle from UCI (CC BY 4.0), Pima from OpenML data set 37. Hashes in FEASIBILITY.md. Raw features (no scaling), Car as ordinal codes, Breast Cancer one-hot. The raw-feature choice was made after the development baseline (see BASELINE_FIDELITY.md and results/exposure-ledger.md).

## Evaluation cohort

Split seeds 100 to 119 for each of the 8 sets: 160 units, each a random 70% clustering split. Restart seeds for unit seed s are s*1000 to s*1000+9; the single-order control is the restart with seed s*1000. Development slice used before the seal: split seeds 0 to 9 only. The rule is fixed in `scripts/run_extension.py`.

## Methods

Per unit: lambda from the farthest-first heuristic with k = number of classes and squared distance (Section 6.1); run Algorithm 1 for 10 random orders, max 100 passes each; keep the run with the lowest penalized objective. Labels are never used for selection.

## Control

DP-means with one random order on the same split and lambda (the paper's procedure). This is paired: the control run is one of the 10 restarts, so both arms see the same data and budget for that order. Secondary comparator with the same restart budget: k-means++ best of 10 initializations by inertia.

## Primary endpoint

Mean over the 8 sets of the per-set mean paired difference, NMI(best-of-10) minus NMI(single order). Numerical target for H1: at least +0.01 with the 95% interval above 0.

## Analysis plan

- Independent unit: one split of one set; units are clustered by set. The 8 sets are fixed, not sampled, so inference is over splits within sets: the 95% interval is a percentile bootstrap (10,000 resamples, seed 0) resampling splits within each set and averaging the 8 set means.
- Sample size: development SD of the paired difference was 0.0289 over 80 units. With 20 splits per set (160 units) the standard error is about 0.0023, the 95% half-width about 0.0045 and the minimum detectable effect (80% power, two-sided 5%) about 0.0064. This clears the precision floor (half-width at most half the 0.01 margin); 10 splits per set (half-width 0.0063) does not, so 20 is the smallest cohort considered that does.
- Discordant-pair floor: at least 30 units with a nonzero difference (development: 37 of 80). Below 30 the result is inconclusive.
- Equivalence margin for a tie: plus or minus 0.01 NMI.
- Decision: improvement if the interval is above 0 and the estimate is at least 0.01; harm if below 0 and at most -0.01; tie if the whole interval sits inside plus or minus 0.01; anything else is inconclusive. Implemented in `scripts/analyze_extension.py`.
- Mechanism check: best-of-10 must reach a strictly lower objective than the single order on at least 30% of units (development: 37 of 80, 46%). If it does not, restarts changed nothing and the endpoint is reported as uninformative about the objective.

## Secondary measures

- Per-set paired difference and its sign.
- Number of clusters: best-of-10 versus single order.
- DP-means (single order) versus k-means (one init) NMI ordering on the cohort, as a repeat of the Table 1 comparison on unseen splits.
- Best-of-10 DP-means versus k-means best of 10.

## Costs

Under 5 minutes CPU, no GPU, no network after the inputs are cached.

## Rerun tolerance

The run is deterministic given the seeds and the lock. A clean rerun must reproduce every unit NMI to within 1e-9 and the primary estimate exactly; any larger difference is reported as a failed rerun.

## Failure handling

The runner refuses to start if the seal is broken or the output exists. A crash keeps its receipt and progress file; the fix goes in AMENDMENT-1.md and a new output directory. A unit that fails to converge in 100 passes is kept as is and counted.

## Validation scope

Validates the effect of objective-selected order restarts on these 8 small UCI sets at the farthest-first lambda with raw features only. It does not test other lambda rules, scaled features, the Gibbs sampler, the hard HDP, or large data.

## Unrun

- The extension itself: `cd <root>/toolkit && python3 -m prt heavy -- <package>/.venv/bin/python <package>/scripts/launch.py <package>/results/extension/receipt.json.gz -- <package>/.venv/bin/python <package>/scripts/run_extension.py <package>/results/extension`, then `<package>/.venv/bin/python <package>/scripts/analyze_extension.py <package>/results/extension/extension.json`.
- Gibbs sampler column of Table 1, Figure 2 synthetic run, hard HDP and Photo Tourism experiments.
- Literature search for prior work on order restarts.
