# Analysis Environment

## Recommended Python stack

```
python >= 3.11
pandas >= 2.2
numpy >= 1.26
matplotlib >= 3.8
seaborn >= 0.13
scipy >= 1.13
jupyter >= 1.0
jupytext >= 1.16        # for round-tripping notebooks/*.md
```

Install with:

```bash
python -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib seaborn scipy jupyter jupytext
```

## R alternative

```r
install.packages(c("readr", "dplyr", "ggplot2", "tidyr", "meta", "metafor"))
```

## File formats

- `.csv` files use `,` separator, UTF-8, header row.
- `.json` files use 2-space indent.
- `.md` notebooks use [jupytext markdown](https://jupytext.readthedocs.io/) format.

## Determinism

- Set `numpy.random.seed(42)` (or equivalent) at the top of any simulation.
- Pin package versions in your local environment file before publishing results.
