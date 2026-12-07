# Claims

Every sentence and number intended for the site or the email, with its evidence. Paths are relative to the package root.

## C1 (actual local execution)

Keeping the lowest-objective DP-means run out of 10 random point orders changed NMI by +0.0027 on average across 8 UCI sets (160 units), 95% interval -0.0006 to +0.0061: a tie within the preregistered margin of plus or minus 0.01.

Evidence: results/extension-a1/analysis.json#/estimate, results/extension-a1/analysis.json#/ci95, results/extension-a1/analysis.json#/units, results/extension-a1/analysis.json#/verdict, PROTOCOL.md

Display values: 10, 8, 160, 0.0027, -0.0006, 0.0061, 0.01

## C2 (actual local execution)

The single-order control, the paper's procedure, averaged 0.3075 NMI over the 8 sets; best-of-10 averaged 0.3102.

Evidence: results/secondary-summary.json#/dp_single_nmi_mean_of_sets, results/secondary-summary.json#/dp_best10_nmi_mean_of_sets

Display values: 0.3075, 8, 0.3102, 10

## C3 (actual local execution)

Best-of-10 reached a strictly lower objective than the single order on 87 of 160 units (54%), so restarts changed the partition without raising NMI on average.

Evidence: results/extension-a1/analysis.json#/mechanism_objective_lower, results/extension-a1/analysis.json#/discordant

Display values: 10, 87, 160, 54

## C4 (actual local execution)

Per set, the change was Soybean +0.0160, Vehicle +0.0151, Car +0.0105, Balance Scale +0.0023, Wine +0.0018, Pima 0.0000, Breast Cancer -0.0070 and Iris -0.0169, over 20 splits each.

Evidence: results/extension-a1/analysis.json#/per_set

Display values: 0.0160, 0.0151, 0.0105, 0.0023, 0.0018, 0.0000, -0.0070, -0.0169, 20

## C5 (actual local execution)

On 20 unseen splits per set, single-order DP-means was at or above one-init k-means on 3 of 8 sets, against 5 of 8 in the paper's text; preprocessing the paper leaves open was chosen by us, so this is a difference in setup.

Evidence: results/secondary-summary.json#/dp_single_at_or_above_km_one_init_sets, BASELINE_FIDELITY.md

Display values: 20, 3, 8, 5

## C6 (clean rerun)

A clean rerun reproduced the extension output byte for byte: 640 of 640 NMI values matched.

Evidence: results/rerun.json

Display values: 640

## C7 (separately implemented local validation)

An independent validator passed 29 of 29 checks and rejected 6 of 6 planted corruptions after a first record failed on a corruption test that changed nothing.

Evidence: results/amendment-2-validation.json#/passed, results/extension-validation.json#/passed, AMENDMENT-2.md

Display values: 29, 6

## C8 (actual local execution)

The first extension attempt crashed in 3.1 seconds on a missing output directory and produced no numbers; the fix changed no sealed file.

Evidence: AMENDMENT-1.md, results/extension-run.json

Display values: 3.1

## C9 (unrun)

Not run: the Gibbs sampler column of Table 1, the Figure 2 synthetic run, the hard HDP and Photo Tourism experiments, and a literature search on order restarts.

Evidence: PROTOCOL.md

Display values: 1, 2
