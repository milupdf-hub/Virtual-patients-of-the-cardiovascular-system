# Test of the fixes from the external validation (18/11/2026)

The external validation (`docs/references.md`, 8.16) found two recurring differences: CVP is low in left heart failure (HF) and in cardiogenic shock, and there is no tachycardia in cardiogenic and distributive shock. The fixes are tested here before generating again in OpenCOR. The **same 40 patients** of each cohort of the realistic v6 database are used, simulated in Python with and without the change.

- `replicate.py`: rebuilds each patient from the columns of the database (final parameters, size and volume) and simulates them with the v5 model of `../`. It gives the same values as OpenCOR (SBP, CVP, LAP, EF and CI equal to within 0.1).
- `exp_cvp.py`: weaker right ventricle (E_es_rvf × 0.7 or × 0.5) and/or more volume (+400 or +800 mL, × size).
- `exp_hr.py`: baseline HR +25 bpm, or acute shock with the baroreflex active (calibrated with the person before the shock, as in the haemorrhages).
- `exp_extra.py pvc` and `exp_extra.py dist`: E_es_rvf × 0.6 / × 0.8 with +600 mL; HR +25 with R_sys × 0.8 / × 0.7.
- `exp_mixed.py`: realistic proposal, with the RV affected (× 0.5–0.7) in only 1 out of 3 patients, as in clinical practice, and +600 mL in all of them.
- `exp_final.py` and `exp_shock_novol.py`: check of the final configuration of the generators (also HTN + HFpEF and HTN + HFrEF; cardiogenic shock with reflex, RV and no extra volume). Results in `docs/references.md`, 8.17.

Usage: `python exp_cvp.py` (≈ 3 min), `python exp_hr.py` (≈ 10 min), `python exp_extra.py pvc`, `python exp_extra.py dist` and `python exp_mixed.py`.

## Results (medians)

**CVP in left HF and cardiogenic shock** (CVP / LAP in mmHg; % that still meet the criterion of their cohort)

| Variant | HF with reduced EF | HF with preserved EF | Cardiogenic shock |
|---|---|---|---|
| Current | 4.5 / 21.5 (100 %) | 4.5 / 27.2 (100 %) | 3.5 / 27.5 (100 %) |
| +800 mL | 7.9 / 27.6 (100 %) | 7.7 / 33.5 (98 %) | 6.7 / 33.6 (90 %) |
| RV × 0.7 | 6.8 / 18.3 (90 %) | 7.0 / 22.6 (80 %) | 6.1 / 23.4 (100 %) |
| RV × 0.7 + 400 mL | 8.8 / 20.9 (100 %) | 9.1 / 24.9 (80 %) | 8.0 / 25.7 (100 %) |
| RV × 0.6 + 600 mL (all) | 11.2 / 20.2 (98 %) | 11.8 / 23.6 (68 %) | 10.4 / 24.8 (100 %) |
| Real patients | 14 / 25 (ESCAPE) | 12 / 20 (Gorter 2018) | 14 / 24 (SHOCK registry) |

With volume alone, CVP rises little and the wedge pressure (LAP) shoots up. With a somewhat weaker right ventricle, the blood is better distributed: CVP rises and LAP stays where it was. The cardiac index falls slightly (HF with preserved EF 1.7 → 1.6).

**Realistic proposal** (`exp_mixed.py`: RV affected in 1 out of 3 patients, +600 mL in all). In clinical practice the RV is affected in 18–38 % of patients with left HF or cardiogenic shock (`docs/references.md`, 8.17), so setting RV × 0.6 for everyone is an exaggeration.

| Cohort | CVP (all) | CVP with RV affected / without | LAP | Meet criterion |
|---|---|---|---|---|
| HF with reduced EF | 9.1 | 11.7 / 6.6 | 23.0 | 98 % |
| HF with preserved EF | 7.8 | 10.9 / 6.8 | 28.9 | 90 % |
| Cardiogenic shock | 7.0 | 10.0 / 5.7 | 30.1 | 95 % |

**Tachycardia in the shocks**

| Cohort | Variant | HR (bpm) | SBP | MAP | CI | Meet criterion |
|---|---|---|---|---|---|---|
| Cardiogenic shock | Current (reflex at rest) | 75 | 66 | 54 | 1.2 | 100 % |
| | Baseline HR +25 | 100 | 69 | 60 | 1.3 | 88 % |
| | **Baroreflex active (acute shock)** | **93** | **75** | **63** | **1.3** | **85 %** |
| | CardShock (real patients) | 90 | 78 | 57 | – | |
| Distributive shock | Current | 74 | 81 | 54 | 3.0 | 98 % |
| | Baseline HR +25 | 99 | 88 | 66 | 3.7 | 50 % |
| | Baroreflex active | 83 | 90 | 65 | 3.3 | 50 % |
| | **HR +25 and R_sys × 0.8** | **99** | **78** | **56** | **3.8** | **98 %** |
| | Real patients (Hamzaoui 2010, Dumas 2019) | 105 | – | 54 | 3.2 | |

- Cardiogenic shock: with the baroreflex active, HR and blood pressure end up almost the same as in CardShock.
- Distributive shock: the reflex only raises HR to 83 and partly compensates the vasodilation (MAP rises to 65). In sepsis the tachycardia also comes from fever and inflammation, which the model lacks: it is represented with a baseline HR +25 bpm, and the vasodilation has to be 20 % stronger to stay at MAP < 65.
