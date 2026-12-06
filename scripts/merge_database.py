"""
merge_database.py
Merges the single-disease cohorts (cohorts_v3.csv) and the comorbidities
(comorbidities_v3.csv) into a single database with multi-label labels.

Usage (in JupyterLab, with the CSV files in the same folder):
    %run merge_database.py
By default it generates the two versions of v4 (realistic and balanced). The files can be changed
in the CONFIGURATION section.

Outputs: database_v4_realistic.csv and database_v4_balanced.csv
  - one row per patient
  - "cohorte" column (group of origin) and one 0/1 column per disease (et_...)
  - "n_enfermedades" column (0 = healthy, 1 = one disease, 2 = comorbidity)
"""

import pandas as pd

# ---- CONFIGURATION
# (single-disease cohorts, output file)
VERSIONES = [
    ("cohorts_v4_realistic.csv", "database_v4_realistic.csv"),
    ("cohorts_v4_balanced.csv", "database_v4_balanced.csv"),
]
ARCHIVO_COMORBILIDADES = "comorbidities_v3.csv"   # comorbidities: balanced by severity (no data)

ETIQUETAS = ["et_hta", "et_icfer", "et_icfep", "et_ic_derecha", "et_htp", "et_estenosis_aortica",
             "et_shock_cardiogenico", "et_shock_distributivo", "et_hipovolemia", "et_estenosis_mitral"]

# label of each single-disease cohort
ETIQUETA_DE_COHORTE = {
    "sana": [],
    "hipertension": ["et_hta"],
    "ic_fe_reducida": ["et_icfer"],
    "ic_fe_conservada": ["et_icfep"],
    "ic_derecha": ["et_ic_derecha"],
    "hipertension_pulmonar": ["et_htp"],
    "estenosis_aortica_moderada": ["et_estenosis_aortica"],
    "estenosis_aortica_grave": ["et_estenosis_aortica"],
    "estenosis_aortica": ["et_estenosis_aortica"],                  # v4: a single cohort with grades
    "shock_cardiogenico": ["et_shock_cardiogenico"],
    "shock_distributivo": ["et_shock_distributivo"],
    "hipovolemia": ["et_hipovolemia"],
    "estenosis_mitral": ["et_estenosis_mitral"],
}

comorb = pd.read_csv(ARCHIVO_COMORBILIDADES)

for archivo_simples, salida in VERSIONES:
    simples = pd.read_csv(archivo_simples)
    desconocidas = set(simples.cohorte) - set(ETIQUETA_DE_COHORTE)
    if desconocidas:
        raise ValueError(f"Cohortes sin etiqueta definida: {desconocidas}")

    for e in ETIQUETAS:
        simples[e] = simples.cohorte.map(lambda c: int(e in ETIQUETA_DE_COHORTE[c]))

    base = pd.concat([simples, comorb], ignore_index=True)
    base["n_enfermedades"] = base[ETIQUETAS].sum(axis=1)

    # columns in a readable order: identification, labels, parameters, clinical variables, rest
    primeras = ["id", "cohorte", "n_enfermedades"] + ETIQUETAS + [c for c in ["grado", "gravedad"] if c in base.columns]
    base = base[primeras + [c for c in base.columns if c not in primeras]]

    if not base.id.is_unique:
        raise ValueError("Hay identificadores repetidos")

    base.to_csv(salida, index=False)
    print(f"\n===== {salida}: {len(base)} pacientes "
          f"({len(simples)} con 0-1 enfermedades + {len(comorb)} con comorbilidades)")
    print("\nPacientes por numero de enfermedades:")
    print(base.n_enfermedades.value_counts().sort_index().to_string())
    print("\nPacientes con cada etiqueta:")
    print(base[ETIQUETAS].sum().to_string())
