import time, sys, numpy as np, pandas as pd
from baro_ursino import simular, medias, calibrar
PN = np.array([70, 76, 82, 88, 97.78])
y_smith = np.tile(np.load("y_rest.npy")[:10, :1], (1, len(PN)))
y0, r0 = calibrar(u={"P_n": PN}, y_smith=y_smith, duracion=40)
res = simular(u={"P_n": PN}, y0=y0, r0=r0, duracion=100, hemorragia=(10.0, 5.0, 530.0))
antes = medias(res, 0, 10); despues = medias(res, 85, 95)
filas = [{"P_n": pn, "delta": round(pn - 97.78, 1), **{f"{k} %": round(100 * (d[k] / a[k] - 1), 1) for k in ["PAM", "GC", "R", "FC"]},
          "FC": f"{a['FC']:.0f}->{d['FC']:.0f}", "dVu mL": round(d["dVu"])} for pn, a, d in zip(PN, antes, despues)]
filas.append({"P_n": "Ursino 1998 (modelo)", "PAM %": -10, "GC %": -16, "R %": 9, "FC %": 9})
filas.append({"P_n": "Kumada (perro)", "PAM %": -8, "GC %": -18, "R %": 12, "FC %": 28})
print(pd.DataFrame(filas).to_string(index=False))
