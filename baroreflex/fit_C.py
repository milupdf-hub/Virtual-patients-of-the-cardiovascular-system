"""Fine adjustment of the rest state of variant C (target ~120/80 mmHg)."""
import numpy as np, pandas as pd
from baro_ursino import simular, medias, estado_reflejo_inicial, U
from smith_py import NOMINALES as N
kR = np.array([0.86, 0.89, 0.92, 0.95, 1.0])
n = len(kR)
p = {"sistole_fc": 1.0, "E_es_pu": N["E_es_pu"] * 2.0, "E_es_vc": N["E_es_vc"] * 1.6,
     "P_0_lvf": N["P_0_lvf"] * 3.0, "P_0_rvf": N["P_0_rvf"] * 2.0, "R_pul": N["R_pul"] * 0.5,
     "R_sys": N["R_sys"] * kR}
y0 = np.vstack([np.tile(np.load("y_rest.npy")[:10, :1], (1, n)), estado_reflejo_inicial(U, n)])
y0[:6] *= 1860 / 1500
r = simular(p=p, sw={k: 0.0 for k in ["on_E", "on_R", "on_V", "on_T"]}, y0=y0, duracion=60, guardar_cada=2)
filas = []
for k, d, j in zip(kR, medias(r, 50, 60), range(n)):
    lv = r["V_lv"][-3000:, j]
    filas.append({"k_Rsys": k, "PAS/PAD": f"{d['PAS']:.1f}/{d['PAD']:.1f}", "PAM": round(d["PAM"], 1), "GC": round(d["GC"], 2),
                  "EDV": round(lv.max(), 1), "ESV": round(lv.min(), 1), "FE": round(100 * d["VS"] / lv.max(), 1),
                  "PVC": round(d["PVC"], 1), "PAI": round(d["PAI"], 1), "PAPm": round(d["PAPm"], 1)})
print(pd.DataFrame(filas).to_string(index=False))
np.save("y_rest_C_candidates.npy", r["y_final"])
