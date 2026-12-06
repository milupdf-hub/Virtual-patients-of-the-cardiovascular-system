"""
merge_database_v6.py
Merges the single-disease cohorts (cohorts_v6_<mode>.csv) and the comorbidities
(comorbidities_v6.csv) into a single database with multi-label labels.

Usage (in the Mac Terminal, with the project's .venv environment activated):
    cd virtual-patients-of-the-cardiovascular-system
    source .venv/bin/activate
    python scripts/merge_database_v6.py

Outputs (data/ folder): database_v6_realistic.csv and database_v6_balanced.csv
  - one row per patient
  - "cohorte" column (group of origin) and one 0/1 column per disease (et_...)
  - "n_enfermedades" column (0 = healthy, 1 = one disease, 2 = comorbidity)
  - "modelo" column (version of the model each patient was generated with)

What is new in v6: each patient has a profile (age, sex, height, weight, BMI, smoking, diabetes,
cholesterol, sedentary lifestyle) with the age and sex typical of their disease (docs/references.md,
sections 8.5-8.12). The profile columns come right after the labels.
"""
import os

import pandas as pd

# ---- CONFIGURATION
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_DATOS = os.path.join(RAIZ, "data")
MODELO = "Smith 2004 v5 + barorreflejo (Ursino 1998) + perfil del paciente (v6)"
VERSIONES = [   # (single-disease cohorts, output file)
    ("cohorts_v6_realistic.csv", "database_v6_realistic.csv"),
    ("cohorts_v6_balanced.csv", "database_v6_balanced.csv"),
]
ARCHIVO_COMORBILIDADES = "comorbidities_v6.csv"

ETIQUETAS = ["et_hta", "et_icfer", "et_icfep", "et_ic_derecha", "et_htp", "et_estenosis_aortica",
             "et_shock_cardiogenico", "et_shock_distributivo", "et_hipovolemia", "et_shock_hipovolemico",
             "et_estenosis_mitral"]

PERFIL = ["edad", "sexo", "altura_m", "peso_kg", "IMC", "categoria_IMC", "superficie_m2", "factor_tamano",
          "fumador", "diabetes", "colesterol_alto", "sedentario"]

ETIQUETA_DE_COHORTE = {   # label of each single-disease cohort
    "sana": [],
    "hipertension": ["et_hta"],
    "ic_fe_reducida": ["et_icfer"],
    "ic_fe_conservada": ["et_icfep"],
    "ic_derecha": ["et_ic_derecha"],
    "hipertension_pulmonar": ["et_htp"],
    "estenosis_aortica": ["et_estenosis_aortica"],
    "shock_cardiogenico": ["et_shock_cardiogenico"],
    "shock_distributivo": ["et_shock_distributivo"],
    "hemorragia_compensada": ["et_hipovolemia"],
    "shock_hemorragico": ["et_shock_hipovolemico"],
    "estenosis_mitral": ["et_estenosis_mitral"],
}

comorb = pd.read_csv(os.path.join(CARPETA_DATOS, ARCHIVO_COMORBILIDADES))
for e in ETIQUETAS:                       # in case a label column is missing
    if e not in comorb.columns:
        comorb[e] = 0

for archivo_simples, salida in VERSIONES:
    ruta = os.path.join(CARPETA_DATOS, archivo_simples)
    if not os.path.exists(ruta):
        print(f"(no existe {archivo_simples}: se omite)")
        continue
    simples = pd.read_csv(ruta)
    desconocidas = set(simples.cohorte) - set(ETIQUETA_DE_COHORTE)
    if desconocidas:
        raise ValueError(f"Cohortes sin etiqueta definida: {desconocidas}")
    for e in ETIQUETAS:
        simples[e] = simples.cohorte.map(lambda c: int(e in ETIQUETA_DE_COHORTE[c]))

    base = pd.concat([simples, comorb], ignore_index=True)
    base["n_enfermedades"] = base[ETIQUETAS].sum(axis=1)
    base["modelo"] = MODELO

    # columns in a readable order: identification, labels, parameters, clinical variables, rest
    primeras = (["id", "cohorte", "n_enfermedades"] + ETIQUETAS
                + [c for c in ["grado", "gravedad"] + PERFIL if c in base.columns])
    base = base[primeras + [c for c in base.columns if c not in primeras]]
    if not base.id.is_unique:
        raise ValueError("Hay identificadores repetidos")

    base.to_csv(os.path.join(CARPETA_DATOS, salida), index=False)
    print(f"\n===== {salida}: {len(base)} pacientes "
          f"({len(simples)} con 0-1 enfermedades + {len(comorb)} con comorbilidades)")
    print("\nPacientes por numero de enfermedades:")
    print(base.n_enfermedades.value_counts().sort_index().to_string())
    print("\nPacientes con cada etiqueta:")
    print(base[ETIQUETAS].sum().to_string())
    print("\nEdad media y % de mujeres por cohorte:")
    resumen = base.groupby("cohorte").agg(edad_media=("edad", "mean"),
                                          mujeres_pct=("sexo", lambda s: 100 * (s == "M").mean()))
    print(resumen.round(1).to_string())
