import time, json, numpy as np
from mini_cellml import Modelo
from baro_ursino import simular, NOMBRES_REFLEJO
from smith_py import ESTADO_INICIAL, NOMBRES_ESTADO
cal = json.load(open("calibration_nominal.json"))
QUITAR = 400.0
m = Modelo("../model/smith_baroreflex.cellml")
print("estados CellML:", len(m.estados))
vols = {"left_ventricle__V_lv": 0, "right_ventricle__V_rv": 1, "pulmonary_artery__V_pa": 2,
        "pulmonary_vein__V_pu": 3, "aorta__V_ao": 4, "vena_cava__V_vc": 5}
tot = ESTADO_INICIAL[:6].sum(); esc = (tot - QUITAR) / tot
x0 = [m.ini[k] * (esc if any(k == m.raiz(v) for v in vols) else 1) for k in m.estados]
t0 = time.time()
G = ("aorta__P_ao", "barorreflejo__T", "barorreflejo__k_R", "barorreflejo__dVu", "left_ventricle__V_lv")
ts, out, _ = m.simular(30.0, x0=x0, guardar=G)
print(f"CellML: {time.time()-t0:.0f} s")
# Python with the same initial state
y = np.zeros((23, 1))
y[:10, 0] = ESTADO_INICIAL; y[:6, 0] *= esc
for i, k in enumerate(NOMBRES_REFLEJO):
    y[10 + i, 0] = 0.0 if k == "phi" else cal[k]
r0 = {k[4:]: cal[k] for k in cal if k.startswith("ref_")}
res = simular(u={"P_n": 97.78}, y0=y, r0=r0, duracion=30.0)
comp = {"aorta__P_ao": res["P_ao"][:, 0], "barorreflejo__T": res["T"][:, 0], "barorreflejo__k_R": res["k_R"][:, 0],
        "barorreflejo__dVu": res["dVu"][:, 0], "left_ventricle__V_lv": res["V_lv"][:, 0]}
for k in G:
    a, b = np.array(out[k]), comp[k]
    print(f"{k:25s} error máx {np.abs(a-b).max():.3e}   rango {b.min():.3f} .. {b.max():.3f}")
