# Web simulator of virtual patients (final version, v6)

Web page that simulates patients with the final model (Smith 2004 + Ursino 1998 baroreflex) and the patient
profile of the v6 database, directly in the browser, without Python or OpenCOR.
Public at https://milupdf-hub.github.io/simulador-pacientes-virtuales/ (repository `simulador-pacientes-virtuales`).

**What it is for.** The main result of the project is the database (thousands of patients already simulated and labelled, to
study the diseases and to train and evaluate AI algorithms). The simulator is a window onto the model that generates it: it simulates one
patient at a time, with the same rules as the generator, to see what changes when a parameter is modified (understanding the model, teaching,
demonstrations). It takes the thresholds of the healthy subjects from the database (`data/cohorts_v6_realistic_thresholds.csv`; those of the
balanced version are identical) and was validated with its patients.

**Languages.** Spanish, French and English, with the selector at the top right or with `?lang=es`, `?lang=fr` or `?lang=en` in the
address (the page remembers the last language chosen). All the texts are in the `I18N` object, in the first `<script>` of the
page; `comprobarTextos()` in the browser console lists any missing translations. The model code does not change with the language.

## Files

| File | What it is |
|---|---|
| `simulator.html` | The complete page (it includes the code of `model_v5.js`). It opens with a double click in any browser. It is the same page as `index.html` in the public repository of the simulator. |
| `model_v5.js` | The final model translated to JavaScript: Smith equations + baroreflex, RK4 with a 1 ms step, computation of the clinical variables and scenarios (chronic and haemorrhage in 3 phases), as in `scripts/generate_cohorts_v5.py`. |
| `validate.js` | Checks that `model_v5.js` gives the same values as OpenCOR with patients of `data/database_v5_realistic.csv`. Run it with `node web/simulator/validate.js` (Node.js is needed). |
| `validate_v6.js` | The same with the code inside `simulator.html` and patients of the v6 database (with their body size, acute cardiogenic shock and the haemorrhages): `node web/simulator/validate_v6.js 10`. |

## What the page does

- **Random patient**: you choose one of the 16 cohorts; the parameters are drawn as in the generator
  (±20 % individual variability, ranges of the disease, volume linked to severity) and the draw is repeated until the
  patient meets the clinical criteria of the cohort.
- **Create patient**: sliders (contractility, stiffness, resistances, valves, volume, HR) and a
  haemorrhage scenario (5–40 %) with the baroreflex on or off.
- Results: monitor cards with normal ranges, aortic and LV pressures, LV volume,
  pressure-volume loop, beat-to-beat MAP and HR after the haemorrhage, diagnostic criteria and a table
  of parameters.

## Validation

- **v6 database (27/11/2026, `validate_v6.js`):** 160 patients (10 per cohort, including acute cardiogenic
  shock and the haemorrhages): maximum difference from OpenCOR of 0.10 mmHg in SBP, 0.05 bpm in HR,
  0.004 L/min in cardiac output, 0.02 mmHg in CVP and LAP and 0.66 mmHg in the mean aortic gradient.
- v5 database: 160 patients (10 per cohort): maximum difference from OpenCOR of 0.08 mmHg in SBP,
  0.04 bpm in HR and 0.005 L/min in cardiac output.

## Version 2 (4/11/2026): patient profile

- **Create patient**: sex, age, height, weight, smoking, type 2 diabetes and medication (ACE inhibitor/ARB, calcium channel blocker, diuretic, beta-blocker, dobutamine), in addition to the disease sliders.
- **Random patient**: the profile is also drawn (from the Spanish population since v6). Without ticking the box, the reference patient is used (man, 45 years, 1.75 m, 70 kg), as in the v5 database.
- Same logic as `scripts/patient_profile.py`; calibrations in `docs/references.md`, sections 8.5–8.8, and in `scripts/calibration_*`.
- Order of application: parameters of the disease → age (R_sys, E_es_ao) and smoking → diabetes (lambda_lvf, +264 mL) → size (s) → medication. Haemorrhage: percentage of 5300·s mL.
- New card: cardiac index (CO / body surface area).
- `model_v5.js` now accepts `opciones.ursino` to change baroreflex parameters (scaling by size); the validation against OpenCOR still gives the same results.
