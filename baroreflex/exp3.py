import time, sys, numpy as np, pandas as pd
from baro_ursino import simular, medias, calibrar
u = {"P_n": 97.78}
casos = ["Basal", "Sin resistencia", "Sin vol. no tensionado", "Sin contractilidad", "Sin FC", "Sin barorreflejo"]
sw = {"on_R": np.array([1, 0, 1, 1, 1, 0.]), "on_V": np.array([1, 1, 0, 1, 1, 0.]),
      "on_E": np.array([1, 1, 1, 0, 1, 0.]), "on_T": np.array([1, 1, 1, 1, 0, 0.])}
y_smith = np.tile(np.load("y_rest.npy")[:10, :1], (1, 6))
t0 = time.time()
y0, r0 = calibrar(u=u, y_smith=y_smith, duracion=40)
print(f"calibración {time.time()-t0:.0f} s; r0:", {k: float(np.ravel(v)[0]) for k, v in r0.items()}, file=sys.stderr)
res = simular(u=u, sw=sw, y0=y0, r0=r0, duracion=100, hemorragia=(10.0, 5.0, 530.0))
print(f"{time.time()-t0:.0f} s", file=sys.stderr)
antes = medias(res, 0, 10); despues = medias(res, 85, 95)
filas = []
for c, a, d in zip(casos, antes, despues):
    filas.append({"caso": c, **{f"{k} %": round(100 * (d[k] / a[k] - 1), 1) for k in ["PAM", "GC", "R", "FC"]},
                  "PAS/PAD antes": f"{a['PAS']:.0f}/{a['PAD']:.0f}", "PAS/PAD después": f"{d['PAS']:.0f}/{d['PAD']:.0f}",
                  "FC antes": round(a["FC"]), "FC después": round(d["FC"]), "dVu mL": round(d["dVu"])})
print(pd.DataFrame(filas).to_string(index=False))
np.savez("exp3.npz", **{k: res[k][::20] for k in ["t", "P_ao", "T", "k_R", "dVu", "P_t"]})
