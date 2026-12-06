"""Diagnostic B: search for venous elastances and diastolic stiffness giving realistic filling pressures."""
import sys, time, itertools, numpy as np, pandas as pd
from baro_ursino import simular, medias, estado_reflejo_inicial, U
from smith_py import NOMINALES as N
combos = list(itertools.product([1.5, 2.0, 2.5], [1.0, 2.0], [1.0, 2.0, 3.0, 4.0]))
k_pu, k_vc, k_lv = (np.array(c) for c in zip(*combos))
n = len(combos)
p = {"E_es_pu": N["E_es_pu"] * k_pu, "E_es_vc": N["E_es_vc"] * k_vc,
     "P_0_lvf": N["P_0_lvf"] * k_lv, "P_0_rvf": N["P_0_rvf"] * k_vc, "sistole_fc": 1.0}
apagado = {"on_E": 0.0, "on_R": 0.0, "on_V": 0.0, "on_T": 0.0}
y0 = np.vstack([np.tile(np.load("y_rest.npy")[:10, :1], (1, n)), estado_reflejo_inicial(U, n)])
t0 = time.time()
res = simular(p=p, sw=apagado, y0=y0, duracion=60, guardar_cada=2)
print(f"{time.time()-t0:.0f} s", file=sys.stderr)
filas = []
for (a, b, c), d, j in zip(combos, medias(res, 50, 60), range(n)):
    lv = res["V_lv"][-3000:, j]
    filas.append({"k_pu": a, "k_vc": b, "k_lv": c, "PAS/PAD": f"{d['PAS']:.0f}/{d['PAD']:.0f}",
                  "GC": round(d["GC"], 2), "EDV": round(lv.max(), 1), "FE": round(100 * d["VS"] / lv.max(), 1),
                  "PVC": round(d["PVC"], 1), "PAI": round(d["PAI"], 1)})
df = pd.DataFrame(filas); print(df.to_string(index=False)); df.to_csv("diagB_grid.csv", index=False)
