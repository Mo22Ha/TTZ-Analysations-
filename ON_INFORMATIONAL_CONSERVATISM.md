# On Informational Conservatism

**Mounir Belboualia · personal research note · August 2025**

## Research question

How should incomplete and uneven pairwise votes be analysed when some outcome records are inconsistent? The practical concern is that discarding every imperfect observation can reduce the comparison network, while repairing records without a defensible rule can create artificial evidence.

## Approach in the manuscript

The case study distinguishes three situations: draw-like records, lists with one valid participant and an unrelated identifier, and outcomes that cannot be assigned to either participant. For a no-tie analysis it excludes the first group, conditionally corrects the second, and removes the third. It then compares itemwise win rates and exact binomial tests with a global Bradley--Terry model fitted as a weighted binomial GLM by **maximum likelihood**. The paper applies Benjamini--Hochberg false-discovery control to multiple itemwise tests.

The original manuscript uses an alternative subtitle referring to a Bayesian approach. **The fitted Bradley--Terry analysis presented there is not Bayesian inference:** it does not specify a prior or estimate a posterior distribution. A robust or Bayesian extension is a research direction, not a completed result of this study.

## What this work demonstrates

- Converting ambiguous observations into explicit, auditable handling rules before interpreting a ranking.
- Accounting for uneven opponents and missing pairwise comparisons with a global likelihood model.
- Reporting multiplicity and the instability that can arise from sparse or nearly separated comparisons.
- Keeping the distinction between a model's fitted probabilities and validated decision confidence.

## Limits and publication status

Some handling choices are consequential. In particular, interpreting repeated winners as additional votes is a modeling assumption; it should be tested against alternatives rather than treated as a fact about the voting process. Corrections, exclusions and the fitted ranking also need sensitivity checks, independent validation, and an audit of source-data permissions before they are reused as evidence for an external application.

This page is a **portfolio-level description of a personal paper**, not an independently reproduced benchmark, a peer-reviewed publication, or an official release by TTZ Landsberg or the TH Augsburg. The author's [original manuscript (PDF)](On_Informational_Conservatism.pdf) is included here at his request. It contains project-specific identifiers and named acknowledgements. Its availability does not imply permission to redistribute the underlying data or that the work has been independently validated. The three older notebooks in this repository are exploratory work, contain database-specific assumptions and stored outputs, and are not a documented reusable software package. This note does not claim that they reproduce the entire manuscript.

A [runnable example using invented pairwise comparisons](examples/synthetic_demo.py), the [method implementation](pairwise_methods.py), and [focused tests](tests/test_pairwise_methods.py) now illustrate the cleaning, exact-test, multiplicity, and ranking ideas without a database or original records. The demo counts repeated winner IDs as **one** comparison per row and fits an **L2-penalized** Bradley–Terry model; the manuscript proposed double-weighting such entries and reported an unpenalized maximum-likelihood fit. Its numerical results are therefore **not a reproduction** of the manuscript. See the [repository guide](README.md) for the run commands and scientific limitations.

**Contact:** [belboualia.mounir@tha.de](mailto:belboualia.mounir@tha.de)
