"""Step 3: joins the parts and computes the first-order (S1) and total (ST) Sobol indices,
with 95 % bootstrap confidence intervals. Saltelli (2010) estimators for S1 and
Jansen for ST. Generates sobol_indices.csv and sobol.png.
Usage: python sobol_analyse.py"""
import os, glob
import numpy as np
import pandas as pd
from sobol_common import NOMBRES, SALIDAS, AQUI

m = np.load(os.path.join(AQUI, "samples.npz")); X, N = m["X"], int(m["N"])
D = len(NOMBRES)
Y = np.full((len(X), len(SALIDAS)), np.nan)
partes = sorted(glob.glob(os.path.join(AQUI, "results", "part_*.npz")))
for f in partes:
    r = np.load(f); Y[r["idx"]] = r["Y"]
faltan = int(np.isnan(Y).all(1).sum())
print(f"{len(partes)} partes; simulaciones sin resultado: {faltan}; con algún NaN: {int(np.isnan(Y).any(1).sum())}")
YA, YB = Y[:N], Y[N:2 * N]
YAB = [Y[(2 + i) * N:(3 + i) * N] for i in range(D)]


def indices(fA, fB, fAB):
    V = np.var(np.concatenate([fA, fB]), ddof=1)
    S1 = np.array([np.mean(fB * (fi - fA)) for fi in fAB]) / V
    ST = np.array([0.5 * np.mean((fA - fi) ** 2) for fi in fAB]) / V
    return S1, ST


rng = np.random.default_rng(2026)
filas = []
for k, sal in enumerate(SALIDAS):
    fA, fB, fAB = YA[:, k], YB[:, k], [a[:, k] for a in YAB]
    ok = np.isfinite(fA) & np.isfinite(fB) & np.all([np.isfinite(a) for a in fAB], axis=0)
    fA, fB, fAB = fA[ok], fB[ok], [a[ok] for a in fAB]
    S1, ST = indices(fA, fB, fAB)
    boot = []
    for _ in range(500):
        b = rng.integers(0, ok.sum(), ok.sum())
        boot.append(indices(fA[b], fB[b], [a[b] for a in fAB]))
    boot = np.array(boot)
    q = np.percentile(boot, [2.5, 97.5], axis=0)
    for i, ent in enumerate(NOMBRES):
        filas.append({"salida": sal, "entrada": ent, "S1": S1[i], "S1_ic_inf": q[0, 0, i], "S1_ic_sup": q[1, 0, i],
                      "ST": ST[i], "ST_ic_inf": q[0, 1, i], "ST_ic_sup": q[1, 1, i], "n_validas": int(ok.sum())})
res = pd.DataFrame(filas)
res.to_csv(os.path.join(AQUI, "sobol_indices.csv"), index=False, float_format="%.4f")
tabla = res.pivot(index="entrada", columns="salida", values="ST").loc[NOMBRES, SALIDAS]
print("\nÍndices totales (ST):\n", tabla.round(2).to_string())
print("\nSuma de S1 por salida (cerca de 1 = efectos casi aditivos):\n",
      res.groupby("salida").S1.sum().loc[SALIDAS].round(2).to_string())
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    im = ax.imshow(tabla.clip(0, 1).to_numpy(), cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(SALIDAS)), SALIDAS); ax.set_yticks(range(D), NOMBRES)
    for (i, j), v in np.ndenumerate(tabla.to_numpy()):
        ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if v > 0.55 else "black")
    fig.colorbar(im, ax=ax, label="Índice de Sobol total (ST)")
    fig.tight_layout(); fig.savefig(os.path.join(AQUI, "sobol.png"), dpi=200)
    print("\nFigura: sobol.png")
except ImportError:
    pass
