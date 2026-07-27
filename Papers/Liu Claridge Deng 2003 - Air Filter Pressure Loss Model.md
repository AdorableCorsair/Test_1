---
title: "An air filter pressure loss model for fan energy calculation in air handling units"
authors:
  - Mingsheng Liu
  - David E. Claridge
  - Song Deng
year: 2003
journal: International Journal of Energy Research
volume: 27
pages: 589-600
doi: 10.1002/er.897
tags:
  - HVAC
  - air-filters
  - fan-energy
  - building-energy-simulation
  - pressure-loss-model
source: "[[liu2003.pdf]]"
---

# An Air Filter Pressure Loss Model for Fan Energy Calculation in Air Handling Units

> [!cite]
> Liu, M., Claridge, D. E., & Deng, S. (2003). An air filter pressure loss model for fan
> energy calculation in air handling units. *International Journal of Energy Research*,
> 27, 589–600. https://doi.org/10.1002/er.897

Attachment: [[liu2003.pdf]]

## Summary

Air filters can account for 10–70% of total fan energy in air handling units (AHUs), but
existing methods usually estimate this using *average* airflow and *average* pressure drop —
which is inaccurate because pressure drop varies nonlinearly with airflow and filter
resistance changes as dirt accumulates. The authors propose and experimentally validate a
new filter pressure-loss model that projects pressure loss across a filter for both constant
and variable airflow, suitable for hourly building energy simulation at the AHU level.

## Motivation

- Prior models (Gunn & McDonough 1980; Raber 1982; Rivers 1990) treated pressure loss as
  local loss + filter loss, assuming laminar flow through the filter medium — but only under
  *clean-filter* conditions.
- Rivers & Murphy (1996, ASHRAE RP-675) argued that a reliable model needs to account for:
  particle collection efficiency vs. airflow, efficiency changes with dust accumulation,
  resistance pattern vs. dust accumulation, seasonal outdoor/indoor dust characteristics,
  outdoor/recirculated air ratio, desired IAQ, and filter service life — plus added
  complexity for VAV systems.
- No reliable, simulation-ready filter pressure-loss model existed prior to this paper. This
  paper addresses *pressure loss* only (not filtration/efficiency performance).

## Model — Assumptions

1. **(a)** Pressure loss correlates with air velocity via a power-law form, for a fixed
   accumulated dust level (effective pass area `A`):
   `Δp = b (m/A)^n`
2. **(b)** The power-law order `n` is independent of accumulated dust level.
3. **(c)** Effective filter pass area decays exponentially with accumulated dust `G`:
   `A/A0 = e^(-cG)`
4. **(d)** Accumulated dust is proportional to operating time since filter replacement.

## Key Equations

- Pressure loss (combining assumptions above), in dimensionless form:
  `Δp/Δp0 = ṁ^n · e^(n·a·t̂)`
  where `a = (1/n)·ln(Δpe/Δp0)`, `ṁ = m/m0` (dimensionless flow), `t̂` = dimensionless time.
- Effective pass-area ratio from measured data:
  `A/A0 = (m/m0)·(Δp0/Δp)^(1/n)`
- Model inputs needed: pressure-loss coefficient `n` (from a resistance-traverse test, or
  from manufacturer data), the design/initial pressure loss `Δp0` at design flow, and the
  final pressure loss `Δpe` at scheduled replacement. No field measurement is required if the
  manufacturer supplies `n`, design flow, and initial pressure loss.

## Experimental Verification

- Data: 31 full-scale filters from ASHRAE RP-675 (Rivers & Murphy, 1996); filter #30
  (electronic/ionizer type) excluded since the model doesn't apply to it → 30 filters used.
- Tests per filter: initial (clean) resistance traverse, final/loaded resistance traverse,
  and atmospheric dust-spot efficiency (DSE) per ASHRAE 52.1.
- **Assumption (a) check:** power-law regression vs. 2nd-order polynomial regression on
  initial traverse data. Power-law R² ranged 0.971–1.000 (vs. 0.865–1.000 for polynomial) —
  power law fits as well or better in 19/30 cases, confirming it's a valid, simpler form.
- **Assumption (b) check:** pressure-loss coefficient `n` compared between clean vs. loaded
  filters — differences were small and roughly normally distributed (higher in 13 cases,
  lower in 16), consistent with measurement uncertainty → `n` is effectively independent of
  dust accumulation.
- **Assumption (c) check:** exponential regression of `A/A0` vs. dust feed `G` — R² from
  0.801 to 0.998 across filters (coefficient `c` roughly −0.48 to −1.62, average ≈ −1.468).
  Poor fits for filters 17, 18, 31, likely due to measurement error.
- Overall regression error: <10% when pressure loss > 100 Pa; up to 21% when pressure loss
  < 100 Pa (lower Δp → higher relative error). Only 4 of 275 measurements fell outside the
  estimated measurement-error band.
- **Assumption (d)** is not directly tested experimentally but argued as reasonable when
  outside-air intake and recirculated-air dust production are roughly constant.

## Conclusions

- A comprehensive filter pressure-loss model was developed and shown to be highly consistent
  with experimental data across 30 filter types.
- To use the model: run an initial traverse test (pressure drop vs. flow rate) to get the
  pressure-loss coefficient `n` and initial pressure loss at design flow.
- The assumption that accumulated dust is proportional to time since replacement needs
  further study.
- Intended use: implementation inside hourly building energy simulation programs at the AHU
  level, for both constant- and variable-air-volume systems.

## Nomenclature

| Symbol | Meaning |
|---|---|
| `A` | pass area (m² or ft²) |
| `G` | accumulated dust level |
| `Δp` | differential pressure (Pa or in. H₂O) |
| `b, c` | regression coefficients |
| `m` | airflow rate (kg/s or lb/h); `ṁ` = dimensionless airflow (m/m0) |
| `n` | order of the power law (pressure-loss coefficient) |
| `t̂` | dimensionless time |
| subscript `0` | start / design |
| subscript `e` | end / lifetime |

## Related

#HVAC #air-handling-units #fan-energy #filter-pressure-drop #ASHRAE #building-energy-simulation

## My Notes

-
