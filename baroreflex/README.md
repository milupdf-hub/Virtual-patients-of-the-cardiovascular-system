# Baroreflex: Smith (2004) model + Ursino (1998) baroreflex

Development and validation of the baroreflex. The final models for OpenCOR are in `model/`
(`smith_baroreflex.cellml` and the final `smith_v5.cellml`, each with its `.sedml`); this folder contains everything
needed to create and check them.

## Files

| File | Content |
|---|---|
| `smith_py.py` | Smith model in Python (same equations as the CellML, RK4 with 0.001 s, vectorised to simulate several patients at once). |
| `baro_ursino.py` | Smith + Ursino (1998) baroreflex: Eqs. 30-42 and Table 3 unchanged. Includes the calibration of the resting state (`calibrar`). |
| `make_cellml.py` | Creates `smith_baroreflex.cellml` from `smith_chase_continuous.cellml`: `python make_cellml.py ../model/smith_chase_continuous.cellml ../model/smith_baroreflex.cellml calibration_nominal.json` |
| `py2mathml.py`, `mathml2py.py` | Conversion between Python expressions and MathML (to write and read the CellML equations). |
| `mini_cellml.py` | Minimal CellML interpreter to check the generated file without OpenCOR. |
| `test_cellml.py`, `test_cellml_baro.py` | Check that the CellML files give exactly the same results as the Python code. |
| `calibration_nominal.json` | Resting state of the reflex for the nominal patient (initial and reference values of the CellML). |
| `exp3.py` | Validation: 10 % haemorrhage in 5 s and sensitivity of the effectors (Ursino's Fig. 9). Output in `exp3_results.txt`. |
| `exp5.py` | Effect of the set point P_n. |
| `exp6.py` | Graded haemorrhage from 5 to 40 % (ATLS classes), with and without reflex (`exp6_graded_haemorrhage.csv`). |
| `exp7.py` | Calibration of the nominal patient and check that the resting state does not change over 190 s. |
| `ref_test_python.csv` | Reference result of `scripts/test_baroreflex.py` (to compare with OpenCOR). |
| `y_rest.npy` | Resting state of Smith's nominal patient (after 60 s). |

## Usage

Python 3 with numpy, pandas and lxml (for example the project's `.venv` environment):

```bash
cd virtual-patients-of-the-cardiovascular-system/baroreflex
python exp3.py
```

## v5 model (3/11/2026): realistic filling pressures

Diagnosis of the haemorrhage problem (the model collapsed with losses ≥ 30 % and blood pressure fell from 15 % onwards):

| File | Content |
|---|---|
| `diagA.py` → `diagA_co_hr.csv` | Cardiac output versus HR with a fixed systole (Smith) and with a systole that shortens (Ursino Eq. 22). |
| `diagB.py` → `diagB_grid.csv` | Search for venous elastances and diastolic stiffness giving CVP ≈ 5 and LAP ≈ 8-10 mmHg. |
| `exp8.py` → `exp8_*.csv` | Graded haemorrhage (5-40 %) with variants V0, A, B, AB, AB2 and C. Usage: `python exp8.py AB2 C`. |
| `fit_C.py` | Fine adjustment of R_sys for 120/80 mmHg (`y_rest_C_candidates.npy`). |
| `calibrate_v5.py` → `calibration_v5.json` | Nominal v5 parameters, resting state and calibration of the reflex. |
| `test_cellml_v5.py` | Checks that `model/smith_v5.cellml` = Python (error ~1e-11); reference in `ref_test_v5_python.csv`. |

Changes of the v5 model with respect to Smith (2004), all justified by the literature:
- Systole that shortens with HR: T_sys = 0.5 − 0.075/T (Ursino 1998, Eq. 22).
- Stressed volume 1860 mL (previously 1500), as in Ursino (1998, Table 1).
- E_es_pu ×2, E_es_vc ×1.6, P_0_lvf ×3, P_0_rvf ×2: CVP 5.2 and LAP 9.7 mmHg at rest (previously 2 and 2).
- R_pul ×0.5 (1.3 Wood units): mean PAP 17 mmHg (previously 21 with the new pressures).
- R_sys ×0.95: blood pressure 120/81 mmHg.

Regenerate the v5 CellML: `python make_cellml.py ../model/smith_chase_continuous.cellml ../model/smith_v5.cellml calibration_v5.json`

## Later tests

- [`exp9/`](exp9/README.md): fixes from the external validation (18/11/2026).
- [`exp10/`](exp10/README.md): fixes of the shocks (26/11/2026).

The names of the CellML component (`barorreflejo`) and of the model variables are kept in Spanish, as in OpenCOR.
