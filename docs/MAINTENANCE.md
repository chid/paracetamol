# Maintaining this Research Workspace

A living evidence base only stays useful if there is a defined process for adding new findings. This document is that process.

---

## When to refresh

| Trigger | Action | Frequency |
|---|---|---|
| New mechanism / clinical trial paper appears | Add to `recent_mechanism_experiments.csv` or `efficacy_systematic_reviews.csv` | As discovered |
| Routine literature sweep | Run `python src/check_pubmed.py` | Monthly recommended; quarterly minimum |
| NTM-006 trial readout | Update `mechanism_deep_dive.md` synthesis | Event-driven |
| Major safety signal | Update `adverse_effects.csv` and `risk_factors_hepatotoxicity.csv` | Event-driven |
| Guideline change (WHO, NICE, FDA) | Update `dosing_recommendations.csv` and `docs/research_outcomes.md` | Event-driven |

---

## The monthly sweep (5–15 minutes)

```bash
# 1. From the workspace root, surface new PubMed hits across all tracked topics
python src/check_pubmed.py --since 2026-04-01

# 2. Review the printed titles. For anything significant:
#    - Open the PubMed link
#    - If worth keeping, add a row to the appropriate dataset (see templates below)
#    - Add the citation to references/bibliography.md

# 3. Mark this batch as seen so next month's sweep doesn't repeat it
python src/check_pubmed.py --since 2026-04-01 --mark-seen

# 4. If you added rows to mechanism datasets, update the deep-dive doc
#    Edit docs/mechanism_deep_dive.md "Last refreshed" date and any synthesis changes

# 5. Regenerate figures if data changed
python src/make_figures.py
```

---

## Adding a new study — templates

### Mechanism / experimental study
Add a row to `data/raw/recent_mechanism_experiments.csv`:

```
study_short,year,design,model,intervention,key_finding,what_it_rules_in,what_it_rules_out,evidence_strength,source_key,notes
your_short_name,2026,RCT_or_KO_or_invivo,human_or_mouse_or_rat,what_was_administered,one_sentence_finding,what_hypothesis_it_supports,what_it_excludes,high_or_moderate_or_low,bib_key,short_remark
```

Then add the bibliography entry under the appropriate section in `references/bibliography.md`.

### Clinical efficacy study
Add a row to `data/raw/efficacy_systematic_reviews.csv`:

```
condition,evidence_quality,direction_of_effect,effect_magnitude,n_trials_pooled,source_key,notes
specific_condition,high_or_moderate_or_low,positive_or_null_or_negative,modest_or_large_or_no_effect,N,bib_key,short_remark
```

### Adverse-effect signal
Add to `data/raw/adverse_effects.csv`:

```
adverse_effect,exposure_pattern,effect_estimate,effect_type,confidence,source_key,notes
specific_outcome,acute_or_chronic_or_dose_pattern,number,relative_risk_or_percent,high_or_moderate_or_low,bib_key,short_remark
```

### New mechanism hypothesis or revision
Update `data/raw/mechanism_hypotheses.csv`. Bump the `evidence_strength` if new data tips the balance. If a hypothesis is decisively refuted, leave the row and change `evidence_summary` to reflect the refutation (don't delete — provenance matters).

---

## When to update the synthesis docs

The narrative documents in `docs/` are summaries; they should be updated when the underlying data changes meaningfully. Triggers:

- A new high-evidence experiment appears → update `mechanism_deep_dive.md` "What each landmark experiment rules in or out" table
- A new study contradicts an existing claim → update `research_outcomes.md` and add a note in `mechanism_deep_dive.md`
- Guideline change → update `research_outcomes.md` §5 dosing table

Always bump the **Last refreshed** date at the top of any doc you edit.

---

## The watchlist

`data/raw/research_watchlist.csv` lists *specific questions* you want answers to. When the monthly sweep surfaces a paper that addresses one of these, that's a high-priority hit. Update the watchlist when:

- A question is answered → mark the row resolved (add `resolved_yyyy_mm_dd` to `notes`) but keep it for provenance
- A new question emerges from current findings → add a row

---

## What to do if the sweep finds nothing

That's fine. The watchlist makes the *negative* result informative — you've confirmed there's no new movement on the questions you care about.

If the sweep keeps finding nothing for a topic, broaden the query in `src/check_pubmed.py:TOPIC_QUERIES`.

---

## Reproducibility checklist before publishing or sharing analysis

- [ ] All `source_key` values in the dataset you used resolve in `references/bibliography.md`
- [ ] The deep-dive / outcomes doc "Last refreshed" date is recent
- [ ] `python src/load_data.py` runs without error
- [ ] `python src/make_figures.py` regenerates all figures
- [ ] If you wrote new analysis code, it's in `src/` and reads only from `data/raw/`
- [ ] Outputs go to `data/processed/` or `results/` — never overwrite `data/raw/`

---

## Optional: schedule the sweep

You can have a Claude Code background agent run the monthly sweep for you. From an interactive Claude session:

```
/schedule monthly paracetamol literature sweep
```

The agent will:
1. Run `python src/check_pubmed.py --since <last_run_date>`
2. Triage hits against the watchlist
3. Open a PR (or write a summary to `docs/sweep_<date>.md`) with proposed dataset additions
4. You review and merge

This is the only part of the workflow that needs a human in the loop — everything else is mechanical.
