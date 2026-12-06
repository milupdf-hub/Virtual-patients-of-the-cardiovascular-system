"""Python replica (v5 model) of patients of the v6 database, to test the fixes from the external validation
(docs/references.md, 8.16 and 8.17). With the same parameters, SBP, CVP, LAP, EF and CI match OpenCOR."""
import os, sys, json, time, numpy as np, pandas as pd
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))
BASE = os.path.join(AQUI, "..", "..", "data", "database_v6_realistic.csv")
from baro_ursino import simular, U, estado_reflejo_inicial
from smith_py import NOMINALES as N, NOMBRES_ESTADO

CAL = json.load(open(os.path.join(AQUI, "..", "calibration_v5.json")))
V5 = {**N, **CAL["parametros"], "B": 80.0}
Y_V5 = np.array([CAL["estado_smith"][k] for k in NOMBRES_ESTADO])
DIVIDIR = ["E_es_lvf", "E_es_rvf", "E_es_spt", "E_es_pa", "E_es_pu", "E_es_ao", "E_es_vc", "lambda_lvf",
           "lambda_rvf", "lambda_spt", "lambda_pcd", "R_mt", "R_av", "R_tc", "R_pv", "R_pul", "R_sys",
           "L_mt", "L_av", "L_tc", "L_pv"]
MULT = ["V_0_pcd", "V_d_spt", "V_0_spt"]
EN_CSV = ["E_es_lvf", "E_es_rvf", "P_0_lvf", "lambda_lvf", "R_sys", "R_pul", "R_av", "R_mt",
          "E_es_ao", "E_es_vc", "E_es_pa", "period"]
APAGADO = {k: 0.0 for k in ["on_E", "on_R", "on_V", "on_T"]}

def parametros(df):
    """Final parameters of each patient (arrays) from the columns of the database."""
    s = df.factor_tamano.to_numpy()
    p = {}
    for k, v in V5.items():
        if k in EN_CSV:
            p[k] = df[k].to_numpy().astype(float)
        elif k in DIVIDIR:
            p[k] = v / s
        elif k in MULT:
            p[k] = v * s
        else:
            p[k] = np.full(len(df), float(v))
    p["sistole_fc"] = np.ones(len(df))
    p["C"] = 0.375 * p["period"] / 0.75
    return p

def estado_inicial(vol_total):
    n = len(vol_total)
    y = np.tile(Y_V5[:, None], (1, n)).astype(float)
    y[5] += vol_total - 1860.0          # the extra volume goes to the vena cava, as in the generator
    return np.vstack([y, estado_reflejo_inicial(U, n)])

def clinicas(res, n_lat=5):
    """Clinical variables over the last n beats (like variables_clinicas in the generator)."""
    t, phi = res["t"], res["phi"]
    out = []
    for j in range(phi.shape[1]):
        lat = np.floor(phi[:, j]).astype(int)
        ult = lat.max()
        sel = [(lat == b) for b in range(ult - n_lat, ult)]
        Vlv = [res["V_lv"][m, j] for m in sel]
        edv = np.array([v.max() for v in Vlv]); esv = np.array([v.min() for v in Vlv])
        dur = np.array([t[m][-1] - t[m][0] + (t[1] - t[0]) for m in sel])
        fc = 60 / dur
        g = lambda k, f: np.mean([f(res[k][m, j]) for m in sel])
        out.append({"PAS": g("P_ao", np.max), "PAD": g("P_ao", np.min), "PAM": g("P_ao", np.mean),
                    "FC": fc.mean(), "EDV": edv.mean(), "FE": (100 * (edv - esv) / edv).mean(),
                    "GC": ((edv - esv) * fc).mean() / 1000, "PVC": g("P_vc", np.mean),
                    "PAI": g("P_pu", np.mean), "PAPm": g("P_pa", np.mean)})
    return pd.DataFrame(out)

def correr(df, cambios=None, extra_vol=0.0, duracion=60.0, guardar=5):
    p = parametros(df)
    for k, f in (cambios or {}).items():
        p[k] = p[k] * f
    if "period" in (cambios or {}):
        p["C"] = 0.375 * p["period"] / 0.75
    vol = df.Vol_total_mL.to_numpy() + extra_vol * df.factor_tamano.to_numpy()
    with np.errstate(all="ignore"):
        r = simular(p=p, sw=APAGADO, y0=estado_inicial(vol), duracion=duracion - 8, guardar_cada=5000)
        r = simular(p=p, sw=APAGADO, y0=r["y_final"], duracion=8.0, guardar_cada=guardar)
    c = clinicas(r)
    c["IC"] = c.GC / df.superficie_m2.to_numpy()
    return c
