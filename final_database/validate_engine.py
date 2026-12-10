"""Checks the batch engine against OpenCOR: simulates again patients of the v6 database (generated with
OpenCOR) with their same parameters and compares the clinical variables.

    python validate_engine.py [patients_per_cohort]      (20 by default)

Output: engine_validation.csv (maximum and median difference of each variable in each cohort).
"""
import os
import sys
import time

import numpy as np
import pandas as pd

import engine as motor
from definitions import cohortes as defs_cohortes

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(motor.RAIZ, "data", "database_v6_realistic.csv")
G = defs_cohortes()
NOMBRES = list(G["NOMINALES"])                      # 12 parameters with OpenCOR names
VARIABLES = ["PAS_mmHg", "PAD_mmHg", "PAM_mmHg", "EDV_mL", "ESV_mL", "FE_pct", "FC_lpm", "GC_Lmin",
             "PVC_mmHg", "PAPm_mmHg", "PAI_mmHg", "Grad_Ao_medio_mmHg", "Grad_Mi_medio_mmHg",
             "PAS_reposo_mmHg", "FC_reposo_lpm"]


def nominal_tamano(nombre):
    comp, k = nombre.split("/")
    return motor.U_MODELO[k] if comp == "barorreflejo" else motor.P_MODELO[k]


def valores_de_fila(f, quitar_enfermedad=False):
    """Final parameters (OpenCOR names) of a patient of the database."""
    s = f["factor_tamano"]
    v = {n: f[n.split("/")[-1]] for n in NOMBRES}
    if quitar_enfermedad:                       # the same person before the shock
        for n in NOMBRES:
            fac = f.get("factor_" + n.split("/")[-1], np.nan)
            if pd.notna(fac):
                v[n] = v[n] / fac
    for n in G["DIVIDIR_POR_S"]:
        v.setdefault(n, nominal_tamano(n) / s)
    for n in G["MULTIPLICAR_POR_S"]:
        v.setdefault(n, nominal_tamano(n) * s)
    return v


def main():
    n_por = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    base = pd.read_csv(BASE)
    muestra = base.groupby("cohorte", sort=False).head(n_por).reset_index(drop=True)
    agudas = {"shock_cardiogenico": "shock", "hemorragia_compensada": "hemo", "shock_hemorragico": "hemo"}
    tipo = muestra.cohorte.map(agudas).fillna("cronico")
    filas = muestra.to_dict("records")
    res = [None] * len(filas)
    t0 = time.time()
    idx = np.flatnonzero(tipo == "cronico")
    v = motor.simular_cronico([valores_de_fila(filas[i]) for i in idx],
                              [filas[i]["Vol_total_mL"] - 1860.0 for i in idx])
    for i, r in zip(idx, v):
        res[i] = r
    print(f"crónicos: {len(idx)} pacientes en {time.time() - t0:.0f} s")
    t0 = time.time()
    idx = np.flatnonzero(tipo == "shock")
    if len(idx):
        fs = [filas[i] for i in idx]
        vol_final = np.array([f["Vol_total_mL"] - 1860.0 for f in fs])
        vol_pat = np.array([f["factor_tamano"] * f["volumen_extra_patologia_mL"] for f in fs])
        v = motor.simular_shock_agudo([valores_de_fila(f, True) for f in fs], [valores_de_fila(f) for f in fs],
                                      vol_final - vol_pat, vol_pat)
        for i, r in zip(idx, v):
            res[i] = r
    idx = np.flatnonzero(tipo == "hemo")
    if len(idx):
        fs = [filas[i] for i in idx]
        v = motor.simular_hemorragia([valores_de_fila(f) for f in fs], [f["Vol_total_mL"] - 1860.0 for f in fs],
                                     [f["perdida_mL"] for f in fs])
        for i, r in zip(idx, v):
            res[i] = r
    print(f"agudos: {int((tipo != 'cronico').sum())} pacientes en {time.time() - t0:.0f} s")

    filas_dif = []
    for f, r in zip(filas, res):
        d = {"cohorte": f["cohorte"], "id": f["id"], "fallo": r is None}
        if r is not None:
            for k in VARIABLES:
                if k in r and pd.notna(f.get(k, np.nan)):
                    d[k] = r[k] - f[k]
        filas_dif.append(d)
    dif = pd.DataFrame(filas_dif)
    print("Simulaciones fallidas:", int(dif.fallo.sum()))
    cols = [c for c in VARIABLES if c in dif.columns]
    tabla = dif.groupby("cohorte", sort=False)[cols].agg(lambda x: np.nanmax(np.abs(x)) if x.notna().any() else np.nan)
    pd.set_option("display.width", 250)
    print("\nDiferencia máxima (motor - OpenCOR), en valor absoluto:")
    print(tabla.round(3).to_string())
    print("\nMáximo global por variable:")
    print(dif[cols].abs().max().round(4).to_string())
    tabla.to_csv(os.path.join(AQUI, "engine_validation.csv"))


if __name__ == "__main__":
    main()
