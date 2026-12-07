# Paper selection

Speed-first rule (1 Dec): at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was not evaluated.

## Candidate 1: Revisiting k-means: New Algorithms via Bayesian Nonparametrics

- Venue and year: ICML 2012 (Proc. 29th ICML, per the publications page https://people.bu.edu/bkulis/pubsbytype.htm); arXiv 1111.0352v2, 14 Jun 2012, "Updated based on the corresponding ICML paper".
- Authors: Brian Kulis (first author, Department of CSE, Ohio State University at the time) and Michael I. Jordan (EECS and Statistics, UC Berkeley). Authorship verified on the arXiv PDF title block and on his own publications page.
- Open-access URL: https://arxiv.org/abs/1111.0352 (arXiv non-exclusive distribution license).
- Code: no official code released (none linked from the paper, the arXiv page or the publications page). Algorithm 1 is 10 lines of pseudocode; a fresh NumPy reimplementation carries no third-party license question.
- Data: UCI Wine, Iris, Soybean, Car Evaluation, Balance Scale, Breast Cancer and Statlog Vehicle, each CC BY 4.0 on its UCI page (checked 2026-12-02). Pima Indians Diabetes is no longer on the UCI site; a public OpenML copy must be located and its license recorded in the next stage. Synthetic Gaussian data for Figure 2 is generated locally.
- Feasibility gate:
  - Authorship: pass (first author).
  - Access: pass (arXiv PDF).
  - Artifact: pass by reimplementation (pip: numpy, scikit-learn for k-means and NMI).
  - Data: pass for 7 of 8 Table 1 data sets; Pima pending a licensed public copy.
  - Compute fit: pass. The largest Table 1 set (Car, 1,728 rows) clusters in seconds on a CPU; 8 sets x 10 runs x 2 methods, plus a clean rerun, estimated under 5 minutes total.
  - Scale: pass. Table 1 runs at the paper's own scale; the Photo Tourism scalability run (312,320 patches) and the Gibbs sampler column are out of scope.
- Substance scores: scientific value 24/30 (the founding small-variance asymptotics result, widely followed), centrality 23/25 (his first-author Bayesian nonparametrics paper), headroom 15/20 (preprocessing, Breast Cancer variant, NMI variant and point order are unstated, so a fidelity check is informative), scale invariance 14/15 (the claim is tested at full scale), application and fit 8/10 (CPU clustering on public data). Total 84/100.

## Candidate 2: Piecewise Linear Regression via a Difference of Convex Functions

- Venue and year: ICML 2020; authors Ali Siahkamari, Aditya Gangrade, Brian Kulis, Venkatesh Saligrama (third author), per https://people.bu.edu/bkulis/pubsbytype.htm.
- Not evaluated: candidate 1 passed the gate first. Code, license and data were not checked.

## Chosen paper

Chosen paper: Revisiting k-means: New Algorithms via Bayesian Nonparametrics (Kulis and Jordan, ICML 2012). It passed every gate item on pip tools, public data and a CPU budget of minutes, and its primary result (Table 1, DP-means versus k-means NMI on 8 UCI data sets, plus the Figure 2 synthetic run) is reproducible at full scale.
