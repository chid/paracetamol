"""
Generate the standard figure set for the paracetamol workspace.

Run from the workspace root:
    python src/make_figures.py

Outputs go to results/figures/.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
FIG = ROOT / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 130,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


# ---------------------------------------------------------------------------
# 1-compartment oral PK model
# ---------------------------------------------------------------------------
def conc_time(dose_mg, weight_kg, CL_L_per_h, V_L, F=0.85, ka=2.0, t_max_h=12, dt=0.05):
    """Plasma concentration (mg/L) over time for a single oral dose."""
    ke = CL_L_per_h / V_L
    t = np.arange(0, t_max_h, dt)
    if abs(ka - ke) < 1e-6:
        ka += 1e-3
    C = (F * dose_mg * ka) / (V_L * (ka - ke)) * (np.exp(-ke * t) - np.exp(-ka * t))
    return t, C


def multi_dose_conc(dose_mg, weight_kg, CL_L_per_h, V_L, interval_h=6, n_doses=4,
                    F=0.85, ka=2.0, t_max_h=24, dt=0.05):
    """Repeated dosing using superposition."""
    t = np.arange(0, t_max_h, dt)
    C_total = np.zeros_like(t)
    for k in range(n_doses):
        t_dose = k * interval_h
        if t_dose >= t_max_h:
            break
        _, C_single = conc_time(dose_mg, weight_kg, CL_L_per_h, V_L, F, ka, t_max_h, dt)
        # shift right by t_dose
        shift_idx = int(t_dose / dt)
        if shift_idx < len(C_single):
            C_total[shift_idx:] += C_single[:len(C_single) - shift_idx]
    return t, C_total


# ---------------------------------------------------------------------------
# Figure 1 — Adult single-dose dose comparison
# ---------------------------------------------------------------------------
def fig1_adult_single_dose():
    pk = pd.read_csv(RAW / "population_pk_by_age.csv")
    adult = pk.query("age_group == 'adult'").iloc[0]
    CL = adult["clearance_L_per_h_per_70kg"]
    V = adult["volume_central_L_per_70kg"]

    fig, ax = plt.subplots(figsize=(7, 4.2))
    for dose, color in zip([500, 650, 1000], ["#4c78a8", "#f58518", "#54a24b"]):
        t, C = conc_time(dose, 70, CL, V, t_max_h=12)
        ax.plot(t, C, label=f"{dose} mg single dose", color=color, lw=2)

    ax.axhline(10, color="grey", ls="--", lw=1, alpha=0.7)
    ax.text(11.5, 10.3, "10 mg/L target (analgesic)", fontsize=8, color="grey", ha="right")
    ax.set_xlabel("Time after dose (h)")
    ax.set_ylabel("Plasma concentration (mg/L)")
    ax.set_title("Adult (70 kg) — paracetamol concentration after a single oral dose\n"
                 "One-compartment model with parameters from population_pk_by_age.csv")
    ax.legend()
    fig.savefig(FIG / "fig1_adult_single_dose.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 2 — Adult repeated dosing schedules
# ---------------------------------------------------------------------------
def fig2_adult_repeat_dose():
    pk = pd.read_csv(RAW / "population_pk_by_age.csv")
    adult = pk.query("age_group == 'adult'").iloc[0]
    CL = adult["clearance_L_per_h_per_70kg"]
    V = adult["volume_central_L_per_70kg"]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    schedules = [
        ("1000 mg q6h × 4 (max recommended)", 1000, 6, 4, "#4c78a8"),
        ("500 mg q6h × 4 (low-dose option)", 500, 6, 4, "#f58518"),
        ("1000 mg q4h × 6 (overdose by frequency)", 1000, 4, 6, "#e45756"),
    ]
    for label, dose, interval, n, color in schedules:
        t, C = multi_dose_conc(dose, 70, CL, V, interval, n, t_max_h=24)
        ax.plot(t, C, label=label, color=color, lw=2)

    ax.axhline(10, color="grey", ls="--", lw=1, alpha=0.7, label="Analgesic target ~10 mg/L")
    ax.set_xlabel("Time (h)")
    ax.set_ylabel("Plasma concentration (mg/L)")
    ax.set_title("Adult (70 kg) — repeated oral dosing schedules over 24 h\n"
                 "Note: q4h × 6 exceeds the 4 g/day cap and is shown for illustration only")
    ax.legend(loc="upper right", fontsize=8)
    fig.savefig(FIG / "fig2_adult_repeated_dosing.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 3 — Clearance maturation across the lifespan
# ---------------------------------------------------------------------------
def fig3_clearance_maturation():
    pk = pd.read_csv(RAW / "population_pk_by_age.csv")
    pk = pk[pk["postmenstrual_age_weeks"].notna()].copy()
    # Use a representative subset progressing through age
    pediatric_order = [
        "preterm_neonate", "term_neonate", "neonate_post_birth",
        "infant_3_months", "infant_6_months", "infant_1_year",
        "child_5_years", "child_10_years", "adolescent_16_years", "adult"
    ]
    pk_seq = pk.set_index("age_group").loc[pediatric_order].reset_index()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(pk_seq["postmenstrual_age_weeks"], pk_seq["clearance_L_per_h_per_70kg"],
            marker="o", color="#4c78a8", lw=2)
    for _, row in pk_seq.iterrows():
        ax.annotate(row["age_descriptor"],
                    (row["postmenstrual_age_weeks"], row["clearance_L_per_h_per_70kg"]),
                    fontsize=7, xytext=(5, 4), textcoords="offset points")
    ax.set_xscale("log")
    ax.set_xlabel("Postmenstrual age (weeks, log scale)")
    ax.set_ylabel("Clearance (L/h, standardised to 70 kg)")
    ax.set_title("Paracetamol clearance maturation from preterm neonate to adult\n"
                 "Source: Anderson & Holford popPK + Allegaert IV neonatal data")
    ax.grid(True, alpha=0.3)
    fig.savefig(FIG / "fig3_clearance_maturation.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 4 — Pediatric concentration-time curves at weight-based doses
# ---------------------------------------------------------------------------
def fig4_pediatric_single_dose():
    pk = pd.read_csv(RAW / "population_pk_by_age.csv")

    cases = [
        ("Term neonate (3.5 kg)", 3.5, "term_neonate", 7.5),         # 7.5 mg/kg IV-equivalent
        ("Infant 6 months (8 kg)", 8.0, "infant_6_months", 15),
        ("Child 5 years (18 kg)", 18.0, "child_5_years", 15),
        ("Child 10 years (32 kg)", 32.0, "child_10_years", 15),
        ("Adolescent 16 years (55 kg)", 55.0, "adolescent_16_years", 15),
        ("Adult (70 kg)", 70.0, "adult", 14),                        # 1000 mg / 70 kg
    ]

    fig, ax = plt.subplots(figsize=(8, 4.8))
    cmap = plt.get_cmap("viridis")
    for i, (label, wt, group, mg_per_kg) in enumerate(cases):
        row = pk.set_index("age_group").loc[group]
        # allometric scaling of CL and V from 70 kg standard
        CL = row["clearance_L_per_h_per_70kg"] * (wt / 70.0) ** 0.75
        V = row["volume_central_L_per_70kg"] * (wt / 70.0)
        dose = mg_per_kg * wt
        t, C = conc_time(dose, wt, CL, V, t_max_h=12)
        ax.plot(t, C, label=f"{label} — {dose:.0f} mg",
                color=cmap(i / (len(cases) - 1)), lw=2)

    ax.axhline(10, color="grey", ls="--", lw=1, alpha=0.7)
    ax.text(11.7, 10.3, "10 mg/L analgesic target", fontsize=8, color="grey", ha="right")
    ax.set_xlabel("Time after dose (h)")
    ax.set_ylabel("Plasma concentration (mg/L)")
    ax.set_title("Paracetamol single-dose concentration profiles across age\n"
                 "Allometric scaling (CL ∝ wt^0.75, V ∝ wt) applied to popPK parameters")
    ax.legend(fontsize=8, loc="upper right")
    fig.savefig(FIG / "fig4_pediatric_single_dose.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 5 — Pediatric weight-based dosing schedule
# ---------------------------------------------------------------------------
def fig5_pediatric_dosing_table():
    df = pd.read_csv(RAW / "pediatric_dosing_by_weight.csv")
    df = df[df["age_band"].str.contains("years|months", na=False)].copy()
    df["mid_weight"] = (df["weight_kg_low"] + df["weight_kg_high"]) / 2

    # Extract numeric mg from strings like "240" or "240-250" or "180"
    def parse_mg(x):
        s = str(x).split("-")[0]
        try:
            return float(s)
        except ValueError:
            return np.nan
    df["dose_mg_low"] = df["single_dose_mg"].apply(parse_mg)
    df["max_daily_num"] = df["max_daily_mg"].apply(parse_mg)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.6))

    ax1.bar(df["age_band"], df["dose_mg_low"], color="#4c78a8")
    ax1.set_xticklabels(df["age_band"], rotation=45, ha="right", fontsize=8)
    ax1.set_ylabel("Single dose (mg)")
    ax1.set_title("Single oral paracetamol dose by NHS pediatric age band")

    ax2.bar(df["age_band"], df["max_daily_num"], color="#f58518")
    ax2.set_xticklabels(df["age_band"], rotation=45, ha="right", fontsize=8)
    ax2.set_ylabel("Max daily dose (mg)")
    ax2.set_title("Maximum daily oral paracetamol dose by age band")

    fig.suptitle("Pediatric dosing schedule (NHS / weight-banded OTC)", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "fig5_pediatric_dosing_schedule.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 6 — Metabolic split by age
# ---------------------------------------------------------------------------
def fig6_metabolic_split():
    pk = pd.read_csv(RAW / "population_pk_by_age.csv")
    pediatric_order = [
        "preterm_neonate", "term_neonate", "infant_3_months",
        "infant_6_months", "infant_1_year", "child_5_years",
        "child_10_years", "adolescent_16_years", "adult"
    ]
    df = pk.set_index("age_group").loc[pediatric_order].reset_index()

    glu = df["fraction_glucuronidation_pct"].values
    sul = df["fraction_sulphation_pct"].values
    cyp = 100 - glu - sul  # remaining (CYP + unchanged)

    x = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(x, glu, label="Glucuronidation", color="#4c78a8")
    ax.bar(x, sul, bottom=glu, label="Sulphation", color="#f58518")
    ax.bar(x, cyp, bottom=glu + sul, label="CYP oxidation + unchanged", color="#e45756")
    ax.set_xticks(x)
    ax.set_xticklabels(df["age_descriptor"], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("Fraction of dose (%)")
    ax.set_title("Paracetamol metabolic pathway split by age\n"
                 "Sulphation dominates in early life; glucuronidation matures slowly to adult 2:1 ratio")
    ax.legend(loc="lower right")
    fig.savefig(FIG / "fig6_metabolic_split_by_age.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 7 — Hepatotoxicity risk factors
# ---------------------------------------------------------------------------
def fig7_risk_factors():
    df = pd.read_csv(RAW / "risk_factors_hepatotoxicity.csv")
    counts = df.groupby(["strength_of_evidence", "direction"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(7, 4))
    counts.plot(kind="barh", stacked=True, ax=ax,
                color=["#e45756", "#54a24b", "#bbbbbb"])
    ax.set_xlabel("Number of factors")
    ax.set_title("Hepatotoxicity risk factors by evidence strength and direction")
    ax.legend(title="Direction", loc="lower right")
    fig.savefig(FIG / "fig7_risk_factor_evidence.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 8 — Behavioural-effects studies overview
# ---------------------------------------------------------------------------
def fig8_behavioural():
    df = pd.read_csv(RAW / "behavioral_effects.csv")
    domains = df.groupby(["outcome_domain", "direction"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    domains.plot(kind="barh", stacked=True, ax=ax,
                 color=["#e45756", "#bbbbbb", "#4c78a8"])
    ax.set_xlabel("Number of studies")
    ax.set_title("Paracetamol behavioural / psychological effect studies\n"
                 "(experimental studies generally find blunting; large observational studies do not)")
    ax.legend(title="Direction", loc="lower right")
    fig.savefig(FIG / "fig8_behavioural_effects.png")
    plt.close(fig)


def main():
    fig1_adult_single_dose()
    fig2_adult_repeat_dose()
    fig3_clearance_maturation()
    fig4_pediatric_single_dose()
    fig5_pediatric_dosing_table()
    fig6_metabolic_split()
    fig7_risk_factors()
    fig8_behavioural()
    print("Wrote figures to:", FIG)


if __name__ == "__main__":
    main()
