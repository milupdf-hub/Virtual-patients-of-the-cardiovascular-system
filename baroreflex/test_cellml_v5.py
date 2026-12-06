"""Checks that smith_v5.cellml gives the same result as baro_ursino.py with the v5 parameters (sudden 500 mL haemorrhage)."""
import json, sys, numpy as np, pandas as pd
from mini_cellml import Modelo
from baro_ursino import simular, NOMBRES_REFLEJO
from smith_py import NOMBRES_ESTADO
RUTA = sys.argv[1] if len(sys.argv) > 1 else "../model/smith_v5.cellml"
cal = json.load(open("calibration_v5.json"))
QUITAR = 500.0
m = Modelo(RUTA)
vols = ["left_ventricle__V_lv", "right_ventricle__V_rv", "pulmonary_artery__V_pa", "pulmonary_vein__V_pu", "aorta__V_ao", "vena_cava__V_vc"]
rv = {m.raiz(v) for v in vols}
tot = sum(m.ini[k] for k in rv); esc = (tot - QUITAR) / tot
print(f"volumen total del CellML: {tot:.1f} mL")
x0 = [m.ini[k] * (esc if k in rv else 1) for k in m.estados]
G = ("aorta__P_ao", "barorreflejo__T", "barorreflejo__k_R", "barorreflejo__dVu", "left_ventricle__V_lv")
ts, out, _ = m.simular(30.0, x0=x0, guardar=G)
y = np.zeros((23, 1))
y[:10, 0] = [cal["estado_smith"][k] for k in NOMBRES_ESTADO]; y[:6, 0] *= esc
for i, k in enumerate(NOMBRES_REFLEJO):
    y[10 + i, 0] = 0.0 if k == "phi" else cal[k]
r0 = {k[4:]: cal[k] for k in cal if k.startswith("ref_")}
res = simular(p=cal["parametros"], u={"P_n": cal["P_n"]}, y0=y, r0=r0, duracion=30.0)
comp = {"aorta__P_ao": res["P_ao"][:, 0], "barorreflejo__T": res["T"][:, 0], "barorreflejo__k_R": res["k_R"][:, 0],
        "barorreflejo__dVu": res["dVu"][:, 0], "left_ventricle__V_lv": res["V_lv"][:, 0]}
for k in G:
    a, b = np.array(out[k]), comp[k]
    print(f"{k:25s} error máx {np.abs(a-b).max():.3e}   rango {b.min():.3f} .. {b.max():.3f}")
pd.DataFrame({"time": ts, **{k.split("__")[1]: v for k, v in out.items()}}).to_csv("ref_test_v5_python.csv", index=False)
t = np.array(ts); P = np.array(out["aorta__P_ao"]); T = np.array(out["barorreflejo__T"])
print("PAM 0-5", P[t < 5].mean().round(1), "PAM 25-30", P[t >= 25].mean().round(1), "FC final", round(60 / T[-1], 1))
