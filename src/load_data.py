"""Convenience loaders for the paracetamol raw datasets."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def load_pharmacokinetics() -> pd.DataFrame:
    return pd.read_csv(RAW / "pharmacokinetics.csv")


def load_dosing() -> pd.DataFrame:
    return pd.read_csv(RAW / "dosing_recommendations.csv")


def load_efficacy() -> pd.DataFrame:
    df = pd.read_csv(RAW / "efficacy_systematic_reviews.csv")
    df["evidence_quality"] = pd.Categorical(
        df["evidence_quality"],
        categories=["high", "moderate", "low", "insufficient"],
        ordered=True,
    )
    return df


def load_adverse_effects() -> pd.DataFrame:
    return pd.read_csv(RAW / "adverse_effects.csv")


def load_risk_factors() -> pd.DataFrame:
    return pd.read_csv(RAW / "risk_factors_hepatotoxicity.csv")


def load_mechanism_hypotheses() -> pd.DataFrame:
    return pd.read_csv(RAW / "mechanism_hypotheses.csv")


def load_metabolic_pathways() -> dict:
    with open(RAW / "metabolic_pathways.json") as fh:
        return json.load(fh)


def load_population_pk_by_age() -> pd.DataFrame:
    return pd.read_csv(RAW / "population_pk_by_age.csv")


def load_pediatric_dosing() -> pd.DataFrame:
    return pd.read_csv(RAW / "pediatric_dosing_by_weight.csv")


def load_behavioral_effects() -> pd.DataFrame:
    return pd.read_csv(RAW / "behavioral_effects.csv")


def load_all() -> dict[str, pd.DataFrame | dict]:
    return {
        "pharmacokinetics": load_pharmacokinetics(),
        "population_pk_by_age": load_population_pk_by_age(),
        "dosing": load_dosing(),
        "pediatric_dosing": load_pediatric_dosing(),
        "efficacy": load_efficacy(),
        "adverse_effects": load_adverse_effects(),
        "risk_factors": load_risk_factors(),
        "mechanism_hypotheses": load_mechanism_hypotheses(),
        "behavioral_effects": load_behavioral_effects(),
        "metabolic_pathways": load_metabolic_pathways(),
    }


if __name__ == "__main__":
    data = load_all()
    for name, obj in data.items():
        if isinstance(obj, pd.DataFrame):
            print(f"{name:25s}  {obj.shape[0]:3d} rows x {obj.shape[1]:2d} cols")
        else:
            print(f"{name:25s}  dict with {len(obj)} top-level keys")
