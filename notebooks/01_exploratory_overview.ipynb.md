---
jupyter:
  jupytext:
    text_representation:
      format_name: markdown
      format_version: '1.3'
  kernelspec:
    display_name: Python 3
    language: python
    name: python3
---

# 01 — Exploratory Overview of the Paracetamol Datasets

This notebook is a starter template. Convert to `.ipynb` with:

```bash
jupytext --to notebook 01_exploratory_overview.ipynb.md
```

## Setup

```python
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA = Path("../data/raw")
RESULTS = Path("../results")

np.random.seed(42)
```

## 1. Inspect the raw datasets

```python
for f in sorted(DATA.glob("*")):
    print(f.name)
```

```python
pk = pd.read_csv(DATA / "pharmacokinetics.csv")
dosing = pd.read_csv(DATA / "dosing_recommendations.csv")
efficacy = pd.read_csv(DATA / "efficacy_systematic_reviews.csv")
ae = pd.read_csv(DATA / "adverse_effects.csv")
rf = pd.read_csv(DATA / "risk_factors_hepatotoxicity.csv")
mech = pd.read_csv(DATA / "mechanism_hypotheses.csv")
with open(DATA / "metabolic_pathways.json") as fh:
    pathways = json.load(fh)
```

## 2. Efficacy: where is the evidence strongest?

```python
quality_order = ["high", "moderate", "low", "insufficient"]
efficacy["evidence_quality"] = pd.Categorical(
    efficacy["evidence_quality"], categories=quality_order, ordered=True
)
summary = (
    efficacy.groupby(["evidence_quality", "direction_of_effect"])
    .size()
    .unstack(fill_value=0)
)
print(summary)
```

## 3. Pharmacokinetic profile by population

```python
hl = pk[pk["parameter"] == "elimination_half_life"]
print(hl[["population", "value_low", "value_high", "unit"]])
```

## 4. Single-dose simulation: paracetamol concentration over time

A simple one-compartment model with first-order absorption.

```python
def conc_time(dose_mg, ka=2.0, ke=0.28, V_L=42.0, F=0.8, t_max_h=12, dt=0.05):
    """Plasma concentration (mg/L) for an oral dose. Defaults: 70 kg adult."""
    t = np.arange(0, t_max_h, dt)
    C = (F * dose_mg * ka) / (V_L * (ka - ke)) * (np.exp(-ke * t) - np.exp(-ka * t))
    return t, C

fig, ax = plt.subplots(figsize=(7, 4))
for dose in [500, 1000, 2000]:
    t, C = conc_time(dose)
    ax.plot(t, C, label=f"{dose} mg")
ax.set_xlabel("Time (h)")
ax.set_ylabel("Plasma concentration (mg/L)")
ax.set_title("Paracetamol concentration after a single oral dose (one-compartment model)")
ax.legend()
fig.tight_layout()
fig.savefig(RESULTS / "figures" / "single_dose_concentration.png", dpi=150)
plt.show()
```

## 5. Hepatotoxicity risk factors — quick visualisation

```python
fig, ax = plt.subplots(figsize=(8, 5))
counts = rf["strength_of_evidence"].value_counts()
counts.plot(kind="barh", ax=ax)
ax.set_xlabel("Number of risk factors")
ax.set_title("Hepatotoxicity risk factors by evidence strength")
fig.tight_layout()
fig.savefig(RESULTS / "figures" / "risk_factor_evidence.png", dpi=150)
plt.show()
```

## 6. Where to go next

- Replace the one-compartment model with a published popPK model and recompute
- Add per-trial effect sizes to `efficacy_systematic_reviews.csv` and run a meta-regression
- Pull FAERS / Yellow Card disproportionality data into `data/external/` for pharmacovigilance work
- Build a Rumack–Matthew nomogram simulator from `risk_factors_hepatotoxicity.csv` thresholds
