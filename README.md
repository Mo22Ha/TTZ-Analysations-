# Pairwise comparisons: data quality and ranking

**Personal methods portfolio by Mounir Belboualia.** This repository documents exploratory work with pairwise image comparisons during an applied research project at TTZ Landsberg and a separate, runnable illustration using invented data. It is not an official TH Augsburg or partner release.

## Research question

What can we learn from uneven pairwise preferences when some recorded outcomes are ambiguous, comparisons are sparse, and several items are tested at once? The methodological difficulty is that cleaning rules can change the comparison graph and therefore the apparent winners.

The [original manuscript (PDF, 16 pages)](On_Informational_Conservatism.pdf) is available alongside [the research note](ON_INFORMATIONAL_CONSERVATISM.md). The manuscript is a personal statistical case study: its Bradley–Terry fit used maximum likelihood, **not a Bayesian posterior**. It contains project-specific identifiers and acknowledgements, and is not an official institutional publication or a release of the underlying data.

## Run the synthetic illustration

Use Python 3.10 or newer. From the repository root:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m examples.synthetic_demo
```

The analysis itself requires no database, credentials, network access, or project data; installing dependencies may require a connection. `examples/synthetic_demo.py` generates a fixed-seed, uneven comparison schedule, adds four intentionally ambiguous or invalid records, and compares strict exclusion against an explicit repair rule. Items 1 and 3 never meet in a usable comparison; the Bradley–Terry model estimates their matchup indirectly through item 2. The printed probabilities are **in-sample model outputs**, not calibrated confidence statements or validated findings.

| File | Role |
|---|---|
| [`pairwise_methods.py`](pairwise_methods.py) | Auditable vote classification, itemwise exact tests, Benjamini–Hochberg adjusted p-values, and a centered, L2-penalized Bradley–Terry example. |
| [`examples/synthetic_demo.py`](examples/synthetic_demo.py) | Reproducible toy example and a keep-versus-repair sensitivity comparison. |
| [`tests/test_pairwise_methods.py`](tests/test_pairwise_methods.py) | Checks for fractional p-value preservation, correct BH adjustment, duplicate-vote counting, graph connectivity, and indirect prediction. |
| [`requirements.txt`](requirements.txt) | Minimal numerical dependencies for the demonstration. |

**Differences from the manuscript:** The demo counts each record once even if a winner ID is duplicated. This is a deliberate alternative to the manuscript's proposed double-weighting and does not reproduce its rankings. It also uses an L2-penalized Bradley–Terry fit to keep separated toy examples finite; the original case study reported an unpenalized maximum-likelihood GLM. Neither code path computes a posterior distribution or uncertainty interval.

Itemwise binomial tests ignore opponent strength and assume a suitable trial model. BH adjustment controls false discoveries only under its statistical assumptions; it does not resolve dependence between votes, selection bias, or questionable repairs. The synthetic results must not be presented as measurements of a real client system.

## Historical notebooks

The following files are exploratory development records and were **not** used as the input for the runnable demonstration:

| Notebook | Content and status |
|---|---|
| [TTZ.ipynb](TTZ.ipynb) | Early inspection and classification of inconsistent outcomes. |
| [TTZ3 (3) (3).ipynb](TTZ3%20%283%29%20%283%29.ipynb) | Image grouping and reshaping experiments. |
| [Statistics and Analysis (3).ipynb](Statistics%20and%20Analysis%20%283%29.ipynb) | Early win rates, tests, and comparison matrices. |

These notebooks include database-specific assumptions and stored outputs. Some reference files and data needed to rerun them are absent. The newer demo is a **clean methodological illustration**, not a reproduction of their numerical conclusions. Source-data permissions, stored outputs, and reuse rights require separate review before treating archival material as a distributable dataset or software package.

## Provenance and contact

The demonstration was prepared with AI assistance from methods explored in supplied exploratory scripts and notebooks. Its new tests and synthetic outputs should be interpreted on their own terms; they do not establish individual authorship of every earlier project artifact or institutional approval.

Research discussion: [belboualia.mounir@tha.de](mailto:belboualia.mounir@tha.de).
