"""Merges the blocks generated on Hércules into the large database (like merge_database_v6.py for v6).

    python merge_large.py

Reads results/<modo>/<cohorte>_bXX.csv and writes to data/:
  - database_v6_large_realistic.csv and database_v6_large_balanced.csv (32 000 patients each)
  - cohorts_v6_large_thresholds.csv (relative thresholds of the 2000 healthy subjects)
and to large_database/: generation_summary.csv (simulations, accepted patients and rejection reasons per cohort).
The cohorts without a clinical grade are the same in both versions; only hypertension and aortic
stenosis change (real or equal proportions of grades), as in the v6 database.
"""
import glob
import json
import os

import pandas as pd

from definitions import cohortes as defs_cohortes, comorbilidades as defs_comorb
from tasks import CON_GRADO, N_BLOQUE, N_BLOQUES

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
RES = os.path.join(AQUI, "results")
DATOS = os.path.join(RAIZ, "data")
ARCHIVO = {"realista": "realistic", "equilibrado": "balanced"}   # file names in English
MODELO = "Smith 2004 v5 + barorreflejo (Ursino 1998) + perfil del paciente (v6)"
ETIQUETAS = defs_comorb()["ETIQUETAS"]
PERFIL = ["edad", "sexo", "altura_m", "peso_kg", "IMC", "categoria_IMC", "superficie_m2", "factor_tamano",
          "fumador", "diabetes", "colesterol_alto", "sedentario"]
ETIQUETA_DE_COHORTE = {        # same as scripts/merge_database_v6.py
    "sana": [], "hipertension": ["et_hta"], "ic_fe_reducida": ["et_icfer"], "ic_fe_conservada": ["et_icfep"],
    "ic_derecha": ["et_ic_derecha"], "hipertension_pulmonar": ["et_htp"],
    "estenosis_aortica": ["et_estenosis_aortica"], "shock_cardiogenico": ["et_shock_cardiogenico"],
    "shock_distributivo": ["et_shock_distributivo"], "hemorragia_compensada": ["et_hipovolemia"],
    "shock_hemorragico": ["et_shock_hipovolemico"], "estenosis_mitral": ["et_estenosis_mitral"],
}
SIMPLES = [c["nombre"] for c in defs_cohortes()["COHORTES"]]
COMORB = [c["nombre"] for c in defs_comorb()["COHORTES"]]


def leer_bloques(modo, cohorte, sufijo=""):
    archivos = [os.path.join(RES, modo, f"{cohorte}_b{b:02d}{sufijo}.csv") for b in range(N_BLOQUES)]
    faltan = [os.path.basename(a) for a in archivos if not os.path.exists(a)]
    if faltan:
        raise FileNotFoundError(f"Faltan bloques de {cohorte} ({modo}): {faltan}")
    partes = [pd.read_csv(a) for a in archivos if os.path.getsize(a) > 1]
    return pd.concat(partes, ignore_index=True) if partes else pd.DataFrame()


def info_bloques(modo, cohorte):
    return [json.load(open(a)) for a in sorted(glob.glob(os.path.join(RES, modo, f"{cohorte}_b*_info.json")))]


def main():
    # ---- single-disease cohorts (realistic) and comorbidities
    realista = pd.concat([leer_bloques("realista", c) for c in SIMPLES], ignore_index=True)
    equil = pd.concat([leer_bloques("equilibrado", c) for c in CON_GRADO], ignore_index=True)
    equilibrado = pd.concat([realista[~realista.cohorte.isin(CON_GRADO)], equil], ignore_index=True)
    orden = {c: i for i, c in enumerate(SIMPLES)}
    equilibrado = equilibrado.sort_values("cohorte", key=lambda s: s.map(orden), kind="stable")
    comorb = pd.concat([leer_bloques("comorbilidades", c) for c in COMORB], ignore_index=True)
    for e in ETIQUETAS:
        if e not in comorb.columns:
            comorb[e] = 0

    # ---- thresholds of the healthy subjects (the same ones used by stage 2)
    sanos = realista[realista.cohorte == "sana"].astype({"sexo": str}).to_dict("records")
    umbrales = defs_cohortes()["umbrales_de_sanos"](sanos)
    pd.DataFrame({"umbral": list(umbrales), "valor": list(umbrales.values())}).to_csv(
        os.path.join(DATOS, "cohorts_v6_large_thresholds.csv"), index=False)

    # ---- database (same structure as merge_database_v6.py)
    for simples, nombre in [(realista, "realista"), (equilibrado, "equilibrado")]:
        s = simples.copy()
        for e in ETIQUETAS:
            s[e] = s.cohorte.map(lambda c: int(e in ETIQUETA_DE_COHORTE[c]))
        base = pd.concat([s, comorb], ignore_index=True)
        base["n_enfermedades"] = base[ETIQUETAS].sum(axis=1)
        base["modelo"] = MODELO
        primeras = (["id", "cohorte", "n_enfermedades"] + ETIQUETAS
                    + [c for c in ["grado", "gravedad"] + PERFIL if c in base.columns])
        base = base[primeras + [c for c in base.columns if c not in primeras]]
        referencia = os.path.join(DATOS, f"database_v6_{ARCHIVO[nombre]}.csv")    # same order as the v6 database
        if os.path.exists(referencia):
            orden_v6 = list(pd.read_csv(referencia, nrows=0).columns)
            if set(orden_v6) == set(base.columns):
                base = base[orden_v6]
        if not base.id.is_unique:
            raise ValueError("Hay identificadores repetidos")
        cuenta = base.cohorte.value_counts()
        incompletas = cuenta[cuenta < N_BLOQUE * N_BLOQUES]
        salida = os.path.join(DATOS, f"database_v6_large_{ARCHIVO[nombre]}.csv")
        base.to_csv(salida, index=False)
        print(f"{os.path.basename(salida)}: {len(base)} pacientes, {base.cohorte.nunique()} cohortes"
              + (f"; INCOMPLETAS: {incompletas.to_dict()}" if len(incompletas) else ""))
        if nombre == "realista":
            print(base.n_enfermedades.value_counts().sort_index().to_string())

    # ---- generation summary
    filas = []
    for modo, lista in [("realista", SIMPLES), ("equilibrado", CON_GRADO), ("comorbilidades", COMORB)]:
        for c in lista:
            info = info_bloques(modo, c)
            desc = leer_bloques(modo, c, "_descartados")
            motivos = desc.motivo.value_counts().to_dict() if len(desc) else {}
            fila = {"cohorte": c, "modo": modo, "bloques": len(info),
                    "aceptados": sum(i["n_ok"] for i in info),
                    "candidatos_evaluados": sum(i["n_intentos"] for i in info),
                    "simulaciones": sum(i["n_simulaciones"] for i in info),
                    "minutos_cpu": round(sum(i["segundos"] for i in info) / 60, 1)}
            fila["aceptacion_pct"] = round(100 * fila["aceptados"] / max(fila["candidatos_evaluados"], 1), 1)
            fila.update({f"rechazo: {k}": v for k, v in motivos.items()})
            filas.append(fila)
    resumen = pd.DataFrame(filas)
    resumen.to_csv(os.path.join(AQUI, "generation_summary.csv"), index=False)
    pd.set_option("display.width", 200)
    print(resumen[["cohorte", "modo", "aceptados", "candidatos_evaluados", "aceptacion_pct",
                   "minutos_cpu"]].to_string(index=False))
    print(f"Total: {resumen.simulaciones.sum()} simulaciones, {resumen.minutos_cpu.sum() / 60:.1f} h de CPU")


if __name__ == "__main__":
    main()
