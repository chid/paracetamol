# Paracetamol Mechanism of Action — Deep Dive

**Last refreshed:** 2026-05-02
**Companion datasets:** `data/raw/mechanism_hypotheses.csv`, `data/raw/recent_mechanism_experiments.csv`

After ~130 years of clinical use, paracetamol's mechanism of action is finally moving from "we don't know" to a converging multi-pathway story. This document captures the current best-guess synthesis, the experiments that drove it, and the open questions whose resolution would settle the field.

---

## Current best-guess synthesis

```
Paracetamol (oral)
   │
   ├── 90% → glucuronidation + sulphation → renal excretion (inactive)
   │
   └── ~10% → CYP oxidation
                ├── NAPQI ─→ glutathione conjugation (toxic if GSH depleted)
                │             [NOT required for analgesia — see NTM-006]
                │
                └── 4-aminophenol ─→ enters bloodstream → reaches brain & DRG
                                       │
                                       └── + arachidonic acid (FAAH-mediated)
                                              │
                                              ▼
                                            AM404
                                              │
   ┌──────────────────────────────────────────┴───────────────────────────────────────┐
   │                                          │                                       │
   ▼                                          ▼                                       ▼
CENTRAL (PAG / RVM)                   CENTRAL (Cav3.2)                    PERIPHERAL (DRG)
TRPV1 → mGlu5 → PLC → DAGL → CB1     AM404 weakly inhibits Cav3.2        AM404 inhibits NaV
+ anandamide reuptake inhibition      directly + via TRPV1 activation     pain-specific channels
  → sustained CB1 activation
   │
   ▼
Descending serotonergic facilitation of antinociception
(5-HT3 antagonist tropisetron blocks paracetamol analgesia in humans)
```

---

## What each landmark experiment rules in or out

| Experiment | Year | Rules IN | Rules OUT |
|---|---|---|---|
| FAAH⁻/⁻ mouse loses analgesia | 2008 | FAAH-mediated AM404 production | FAAH-independent dominant pathway |
| CB1⁻/⁻ mouse + AM251 RVM injection | 2018 | RVM CB1 endocannabinoid pathway | Spinal-only CB1 mechanism |
| AM404 detected in human CSF (LC-MS) | 2017 | AM404 pathway active in humans | Pure rodent extrapolation concerns |
| **NTM-006: same AM404, no NAPQI, retains analgesia, no hepatotoxicity** | 2022–25 | **AM404 (or downstream) is the active species** | **NAPQI required for analgesia; hepatotoxicity inherent to class** |
| NTM-006 third-molar extraction RCT | 2023 | AM404 pathway produces analgesia in humans | (single trial; phase 3 pending) |
| AM404 peripheral NaV inhibition | 2025 | Peripheral AM404 action contributes | Purely central mechanism |
| PAG TRPV1→mGlu5→PLC→DAGL→CB1 cascade | 2024 | Multi-receptor PAG cascade | Single-receptor PAG action |
| Paracetamol inhibits DAGL synthesis of 2-AG | 2025 | DAGL as additional mechanism | Pure AM404→CB1 simplicity |
| Tropisetron blocks paracetamol analgesia | 2006 | Descending serotonergic potentiation | Endocannabinoid-only mechanism |
| AM404 inhibits Cav3.2 (direct + via TRPV1) | 2014 | Cav3.2 as downstream target | (none decisive) |
| Cav3.2 cryo-EM with selective antagonists | 2024 | Selective tool compounds for follow-up | (structural; not paracetamol-specific) |

---

## Why NTM-006 matters most

The NTM-006 / JNJ-10450232 program is the single most informative experimental tool the field has. It's a structural analog designed by Janssen to:

1. Generate the same brain levels of AM404 as paracetamol
2. *Not* generate NAPQI in liver

Outcome: comparable analgesic and antipyretic effect, no hepatotoxicity at supratherapeutic doses (mouse, rat, dog, NHP), safe and tolerated in first-in-human, and a successful third-molar extraction analgesia trial showing 24h duration superior to paracetamol after 7h.

This is essentially a **clean dissociation experiment**: it splits the analgesic pathway from the toxic pathway and shows the analgesic pathway alone is sufficient. Two implications:

- **AM404 (or a downstream effect) is the relevant pharmacologically active species.** This was hypothesised since 2005 but never cleanly demonstrated.
- **NAPQI is a metabolic accident, not a mechanism.** The hepatotoxicity is *not* tied to whatever produces analgesia.

A successful NTM-006 phase 3 would essentially close the mechanism question for clinical purposes — even without disentangling the downstream targets, you'd have proof that the AM404 pathway is the right level of explanation.

---

## What still needs to be done — ranked by payoff

| Priority | Experiment | What it would settle |
|---|---|---|
| 1 | **NTM-006 phase 2/3 efficacy in humans** | Confirms AM404 hypothesis at clinical scale; settles the mechanism question for practical purposes |
| 2 | **Direct intra-PAG AM404 microinjection in NHP / human volunteers** | Localises the central site of action |
| 3 | **Conditional cell-type-specific FAAH knockouts** (PAG-only, RVM-only, DRG-only) | Identifies *where* the relevant AM404 is generated |
| 4 | **AM404 PET tracer development** | Living-human distribution & saturation kinetics — long-standing gap |
| 5 | **Cav3.2-selective antagonist + paracetamol additivity in humans** | Tests whether Cav3.2 is downstream of paracetamol |
| 6 | **CB1 inverse agonist + paracetamol in humans** | Direct test of CB1 dependence in the clinical pain context |
| 7 | **Mendelian randomisation / pharmacogenomic studies** of FAAH, CB1, TRPV1, UGT1A6 polymorphisms vs paracetamol response | Confirms causal role of pathway components |
| 8 | **Dose-response curves at clinically relevant brain AM404 concentrations** for each putative target (TRPV1, CB1, Cav3.2, NaV, DAGL) | Quantifies the relative contribution of each downstream effector |

---

## Honest summary

The mechanism is *probably* AM404-centric, with both central (PAG/RVM endocannabinoid potentiation, Cav3.2 inhibition) and peripheral (NaV inhibition in DRG) actions, plus descending serotonergic facilitation. The 2025 evidence has shifted the field from "central, COX-mediated, possibly via AM404" to "AM404, central + peripheral, via multiple downstream effectors." NAPQI is now decisively understood as orthogonal to analgesia.

**The single most important pending data point is NTM-006 phase 3.** If it works at scale, the AM404 hypothesis is essentially settled. If it fails, the field will need to rethink — the alternative explanations (descending serotonergic, COX-2 central, Cav3.2 direct) would re-enter the running.

---

## How this document is maintained

See `docs/MAINTENANCE.md` for the workflow:

- Run `python src/check_pubmed.py` to surface new mechanism papers since the last refresh
- For each significant new study, add a row to `data/raw/recent_mechanism_experiments.csv`
- If the study introduces or revises a hypothesis, update `data/raw/mechanism_hypotheses.csv`
- Update the **Last refreshed** date at the top of this file
- If the synthesis changes materially, update the diagram and ranked-priority table
