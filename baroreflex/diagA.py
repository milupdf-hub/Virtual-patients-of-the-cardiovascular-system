"""Diagnostic A: cardiac output - heart rate curve (virtual pacemaker, no reflex)."""
import sys, time, numpy as np, pandas as pd
from baro_ursino import simular, medias, estado_reflejo_inicial, U
FC = np.array([50, 60, 70, 80, 90, 100, 110, 120, 130, 140.])
periodo = 60 / FC
n = len(FC)
apagado = {"on_E": 0.0, "on_R": 0.0, "on_V": 0.0, "on_T": 0.0}
y0 = np.vstack([np.tile(np.load("y_rest.npy")[:10, :1], (1, n)), estado_reflejo_inicial(U, n)])
filas = []
for var, sfc in [("Smith original (sístole fija)", 0.0), ("Variante A (sístole se acorta)", 1.0)]:
    t0 = time.time()
    res = simular(p={"period": periodo, "sistole_fc": sfc}, sw=apagado, y0=y0, duracion=40, guardar_cada=2)
    for fc, d in zip(FC, medias(res, 30, 40)):
        filas.append({"variante": var, "FC": fc, "GC": round(d["GC"], 2), "VS": round(d["VS"], 1),
                      "PAS/PAD": f"{d['PAS']:.0f}/{d['PAD']:.0f}", "PAI": round(d["PAI"], 2)})
    print(f"{time.time()-t0:.0f} s", file=sys.stderr)
df = pd.DataFrame(filas)
print(df.pivot(index="FC", columns="variante", values=["GC", "VS"]).to_string())
df.to_csv("diagA_co_hr.csv", index=False)
