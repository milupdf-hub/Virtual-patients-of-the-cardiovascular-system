"""Graded haemorrhage (5-40 % of 5300 mL) over 60 s, with and without baroreflex; means at 120 s."""
import time, sys, numpy as np, pandas as pd
from baro_ursino import simular, medias, calibrar
frac = np.array([0, 5, 10, 15, 20, 25, 30, 35, 40.])
vol = frac / 100 * 5300
n = len(frac)
y_smith = np.tile(np.load("y_rest.npy")[:10, :1], (1, n))
u = {"P_n": 97.78}
t0 = time.time()
y0, r0 = calibrar(u=u, y_smith=y_smith, duracion=40)
filas = []
for reflejo in [True, False]:
    sw = None if reflejo else {"on_E": 0.0, "on_R": 0.0, "on_V": 0.0, "on_T": 0.0}
    with np.errstate(all="ignore"):
        res = simular(u=u, sw=sw, y0=y0, r0=r0, duracion=190, guardar_cada=5,
                      hemorragia=(10.0, 60.0, vol))
    print(f"{time.time()-t0:.0f} s", file=sys.stderr, flush=True)
    antes = medias(res, 0, 10)
    for j, (f, v, a) in enumerate(zip(frac, vol, antes)):
        ok = np.all(np.isfinite(res["P_ao"][:, j])) and np.all(res["V_pu"][:, j] > 0)
        try:
            d = medias(res, 175, 190)[j] if ok else None
        except Exception:
            d = None
        fila = {"reflejo": reflejo, "perdida_%": f, "perdida_mL": round(v)}
        if d is None:
            fila["estado"] = "colapso numérico/físico"
        else:
            fila.update({"PAS": round(d["PAS"]), "PAD": round(d["PAD"]), "PP": round(d["PAS"] - d["PAD"]),
                         "PAM": round(d["PAM"], 1), "FC": round(d["FC"]), "GC": round(d["GC"], 2),
                         "PVC": round(d["PVC"], 2), "PAI": round(d["PAI"], 2), "dVu": round(d["dVu"]),
                         "Vpu_min": round(float(res["V_pu"][:, j].min()))})
        filas.append(fila)
df = pd.DataFrame(filas)
df.to_csv("exp6_graded_haemorrhage.csv", index=False)
print(df.to_string(index=False))
