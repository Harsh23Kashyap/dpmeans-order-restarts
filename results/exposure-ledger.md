# Exposure ledger

What was seen before the seal, so the evaluation cohort stays unseen.

| Date | What ran | Data and seeds | Seen by | Effect on the design |
|---|---|---|---|---|
| 2026-12-02 | Baseline, z-scored features (`results/baseline-dev/`) | All 8 sets, split seeds 0 to 9, DP-means one order, k-means one init | analyst | Outside tolerance; prompted the raw-feature diagnostic |
| 2026-12-02 | Diagnostic, raw features (`results/baseline-dev-raw/`) | Same sets and seeds | analyst | Raw features chosen for the extension, after seeing results |
| 2026-12-02 | Power check (`results/dev-power/power.txt`) | Same sets and seeds, best-of-10 orders (restart seeds seed*1000 to seed*1000+9) | analyst | Mean paired NMI change -0.0006, SD 0.0289 over 80 units; set cohort at 20 splits per set and margin 0.01 |

Evaluation cohort: split seeds 100 to 119, restart seeds 100000 to 119009. None of these were run before the seal.
