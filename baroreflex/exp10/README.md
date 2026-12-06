# Test of the fixes of the shocks (26/11/2026)

After the external validation (`docs/references.md`, 8.19) three problems remained in the shocks. They are tested here in Python before regenerating in OpenCOR, as in `../exp9/`.

- `exp_hemo.py`: haemorrhagic shock with **collapsible veins** (option `s_col` of `../baro_ursino.py`: the pressure of the vena cava and of the pulmonary veins no longer falls below zero when they empty; `s_col = 0` is the current model). The Python replica gives the same as OpenCOR (maximum error 0.07 mmHg).
- `../exp8.py V5col`: graded haemorrhage (0–40 %) with collapsible veins (`exp8_V5col.txt`; without them, `../exp8_V5.csv`).
- `exp_cardio.py`: cardiogenic shock with another LV contractility and more patients with the RV affected (40 patients from the database before the fixes, with the RV untouched; that intermediate version of the database is not included in this repository).
- `exp_dist.py`: distributive shock with other ranges of resistance and aortic stiffness.

The `.txt` files are the console output of each experiment.

## Results

**1. Haemorrhagic shock: collapsible veins. Discarded.**

| 10 patients | SBP | HR | CVP | LAP | Meet SBP < 90 |
|---|---|---|---|---|---|
| Current model | 78 | 88 | −0.6 (10 of 10 negative) | 0.1 | 100 % |
| Collapsible veins (`s_col` 25 mL) | 91 | 81 | 0.0 (none negative) | 1.1 | 40 % |

The negative pressure disappears, but the graded haemorrhage shows a worse problem: with 30 and 35 % loss the result is identical (85/63 mmHg, HR 96). The empty vein stays at zero pressure but keeps delivering blood "below empty": it works like a bottomless reservoir that absorbs the loss with no effect on the circulation. Doing it properly would require modelling that a collapsed vein limits flow (Starling resistor), with a new calibration and validation of the haemorrhage. The linear model is kept: the CVP of haemorrhagic shock stays between −2 and 0.5 mmHg (in practice, CVP ≈ 0, within the ±2 mmHg measurement error of section 8.14).

**2. Cardiogenic shock** (medians of the patients who meet the criterion)

| Variant | Meet criterion | HR | SBP | EF | CI | CVP | LAP | EF < 15 | LAP > 35 |
|---|---|---|---|---|---|---|---|---|---|
| Current (LV × 0.15–0.30; RV 1 out of 3) | 85 % | 94 | 71 | 19 | 1.17 | 3.8 | 28.1 | 7 | 6 |
| **LV × 0.22–0.40; RV 1 out of 3** | 45 % | 83 | 81 | 24 | 1.33 | 5.5 | 24.7 | 0 | 2 |
| LV × 0.22–0.40; RV 2 out of 3 | 55 % | 83 | 81 | 24 | 1.33 | 7.1 | 22.5 | 1 | 1 |
| LV × 0.22–0.40; RV all × 0.4–0.7 | 65 % | 85 | 81 | 24 | 1.29 | 8.3 | 21.2 | 1 | 0 |
| Real patients (CardShock, SHOCK) | | 90 | 78 | 33 ± 14 | – | 13.9 | 24 | | |

With a less extreme LV, EF < 15 % and almost all wedge pressures > 35 disappear, and EF, SBP and wedge pressure fall within the real values. CVP only rises if the RV is affected in almost all patients, more than the registries report (RV affected in 37–38 %, Lala 2018). Proposal: LV × 0.22–0.40 and the RV in 1 out of 3, as in the other cohorts.

**3. Distributive shock** (40 patients)

| Variant | SBP | DBP | MAP | CI | DBP < 30 | DBP ≤ 40 | Meet criterion |
|---|---|---|---|---|---|---|---|
| Current (R_sys × 0.28–0.48) | 80 | 33 | 54 | 3.7 | 30 % | 82 % | 100 % |
| **R_sys × 0.32–0.50** | 84 | 36 | 57 | 3.7 | 15 % | 72 % | 83 % |
| R_sys × 0.35–0.52 | 86 | 39 | 61 | 3.6 | 10 % | 62 % | 75 % |
| R_sys × 0.30–0.48 and aorta × 0.8 | 77 | 38 | 55 | 3.7 | 10 % | 65 % | 93 % |
| Real patients (Hamzaoui 2010, n = 105) | | ≤ 40 in 64 % | 54 ± 8 | 3.2 ± 1.0 | | 64 % | |

The more compliant aorta fits better, but it goes against the literature: in a model of septic shock arterial compliance falls by half (Carrara et al. 2020, Front Physiol 11:594). Proposal: R_sys × 0.32–0.50, without touching the aorta.
