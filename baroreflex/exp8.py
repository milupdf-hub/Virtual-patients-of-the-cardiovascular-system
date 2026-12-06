"""Graded haemorrhage (5-40 % of 5300 mL over 60 s) with Ursino's reflex, for each model variant.
Usage: python exp8.py V0 A   (or B AB)"""
import sys, time, numpy as np, pandas as pd
from baro_ursino import simular, medias, calibrar, estado_reflejo_inicial, U
from smith_py import NOMINALES as N
VARIANTES = {
    "V0": {},
    "A": {"sistole_fc": 1.0},
    "B": {"E_es_pu": N["E_es_pu"] * 2.5, "E_es_vc": N["E_es_vc"] * 2.0, "P_0_lvf": N["P_0_lvf"] * 3.0, "P_0_rvf": N["P_0_rvf"] * 2.0},
    "AB": {"sistole_fc": 1.0, "E_es_pu": N["E_es_pu"] * 2.5, "E_es_vc": N["E_es_vc"] * 2.0, "P_0_lvf": N["P_0_lvf"] * 3.0, "P_0_rvf": N["P_0_rvf"] * 2.0},
}
VARIANTES["AB2"] = {**VARIANTES["AB"], "R_pul": N["R_pul"] * 0.5}
VARIANTES["C"] = {**VARIANTES["AB2"], "E_es_pu": N["E_es_pu"] * 2.0, "E_es_vc": N["E_es_vc"] * 1.6}
VARIANTES["V5"] = {**VARIANTES["C"], "R_sys": N["R_sys"] * 0.95}
VARIANTES["V5col"] = {**VARIANTES["V5"], "s_col": 25.0}          # 26/11: collapsible veins (exp10)
VOL_EXTRA = {"C": 1860.0 / 1500.0, "V5": 1860.0 / 1500.0, "V5col": 1860.0 / 1500.0}   # Ursino's stressed volume (5300 - 3440 mL unstressed)
nombres = sys.argv[1:]
frac = np.array([0, 5, 10, 15, 20, 25, 30, 35, 40.])
nf = len(frac)
# parameters per patient (variant x haemorrhage level)
claves = sorted({k for v in nombres for k in VARIANTES[v]})
p = {k: np.concatenate([np.full(nf, VARIANTES[v].get(k, N.get(k, 0.0))) for v in nombres]) for k in claves}
vol = np.tile(frac / 100 * 5300, len(nombres))
n = len(vol)
apagado = {k: 0.0 for k in ["on_E", "on_R", "on_V", "on_T"]}
t0 = time.time()
# 1) rest of each variant without reflex (60 s) -> Smith state and resting MAP
y0 = np.vstack([np.tile(np.load("y_rest.npy")[:10, :1], (1, n)), estado_reflejo_inicial(U, n)])
for i, v in enumerate(nombres):
    y0[:6, i * nf:(i + 1) * nf] *= VOL_EXTRA.get(v, 1.0)
r = simular(p=p, sw=apagado, y0=y0, duracion=60, guardar_cada=2)
pam = np.array([d["PAM"] for d in medias(r, 50, 60)])
y_smith = r["y_final"][:10]
# 2) calibration of the reflex and 3) haemorrhage with the reflex active
y0, r0 = calibrar(p=p, u={"P_n": pam}, y_smith=y_smith, duracion=40)
with np.errstate(all="ignore"):
    res = simular(p=p, u={"P_n": pam}, y0=y0, r0=r0, duracion=190, guardar_cada=5, hemorragia=(10.0, 60.0, vol))
print(f"{time.time()-t0:.0f} s", file=sys.stderr)
filas = []
antes = medias(res, 0, 10)
for j in range(n):
    v = nombres[j // nf]; f = frac[j % nf]
    fila = {"variante": v, "perdida_%": f}
    ok = np.all(np.isfinite(res["P_ao"][:, j])) and np.all(res["V_pu"][:, j] > 0)
    d = None
    if ok:
        try:
            d = medias(res, 175, 190)[j]
        except Exception:
            d = None
    if d is None:
        fila["estado"] = "colapso"
    else:
        fila.update({"PAS": round(d["PAS"]), "PAD": round(d["PAD"]), "PP": round(d["PAS"] - d["PAD"]),
                     "PAM": round(d["PAM"], 1), "FC": round(d["FC"]), "GC": round(d["GC"], 2),
                     "PVC": round(d["PVC"], 1), "PAI": round(d["PAI"], 1), "PAPm": round(d["PAPm"], 1),
                     "dVu": round(d["dVu"])})
    filas.append(fila)
df = pd.DataFrame(filas)
df.to_csv(f"exp8_{'_'.join(nombres)}.csv", index=False)
print(df.to_string(index=False))
