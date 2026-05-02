# Paracetamol Research — Reproducible Analysis Workspace

A self-contained workspace for analysing the published evidence on paracetamol (acetaminophen): mechanism of action, pharmacokinetics, clinical efficacy, hepatotoxicity, and population-level safety.

The structured datasets in `data/raw/` are derived from peer-reviewed systematic reviews, regulatory references and StatPearls/NIH chapters. They are deliberately simple (CSV / JSON) so any analysis tool — Python, R, Excel, Julia — can use them.

## Folder layout

```
paracetamol/
├── README.md                      <- this file
├── docs/
│   └── research_outcomes.md       <- narrative summary of findings (start here)
├── data/
│   ├── raw/                       <- immutable extracted datasets (do not edit)
│   │   ├── pharmacokinetics.csv
│   │   ├── population_pk_by_age.csv         (neonate → elderly)
│   │   ├── dosing_recommendations.csv
│   │   ├── pediatric_dosing_by_weight.csv   (NHS age-banded)
│   │   ├── efficacy_systematic_reviews.csv
│   │   ├── adverse_effects.csv
│   │   ├── risk_factors_hepatotoxicity.csv
│   │   ├── mechanism_hypotheses.csv
│   │   ├── behavioral_effects.csv           (empathy / emotion blunting)
│   │   └── metabolic_pathways.json
│   ├── processed/                 <- derived datasets you build
│   └── external/                  <- third-party data you pull in (drug labels, EMA/FDA dumps)
├── notebooks/
│   └── 01_exploratory_overview.ipynb.md   <- starter analysis template
├── src/
│   ├── load_data.py               <- typed loaders for every dataset
│   └── make_figures.py            <- regenerates the 8 standard figures
├── results/
│   ├── figures/                   <- 8 pre-built PNGs (adult & pediatric PK, dosing, behavioural)
│   └── tables/
├── references/
│   └── bibliography.md            <- annotated source list with URLs
└── ENVIRONMENT.md                 <- analysis environment recommendations
```

## How to use

1. **Read** `docs/research_outcomes.md` for the synthesised narrative.
2. **Inspect** `data/raw/` — every numeric claim in the outcomes doc traces back to a row here.
3. **Open** `notebooks/01_exploratory_overview.ipynb.md` for a starter analysis template (markdown notebook — convert to `.ipynb` with jupytext or paste into Jupyter).
4. **Cite** sources from `references/bibliography.md`.

## Reproducibility principles

- `data/raw/` is **immutable**. If you discover an error, write a correction file in `data/processed/` rather than editing raw.
- Any new dataset gets a `source_key` column whose value resolves in `references/bibliography.md`.
- Code in `src/` reads from `data/raw/` and writes only to `data/processed/`, `results/`.
- Use deterministic seeds for any simulation.

## Scope and limitations

This workspace is a **literature-derived secondary dataset**, not patient-level data. It is sufficient for:
- Reproducing summary statistics from cited reviews
- Building dose / pharmacokinetic simulations
- Building risk-factor trees for hepatotoxicity
- Systematic-review-of-reviews style work

It is **not** sufficient for:
- New efficacy estimates (need primary IPD)
- Pharmacovigilance signal detection (need FAERS / EudraVigilance pulls)
- Mechanism research (need wet-lab data)

For those, use `data/external/` to add the appropriate primary data sources.
