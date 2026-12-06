"""Step 2: simulates one part of the samples (one task of the SLURM array).
Usage: python sobol_simulate.py TAREA N_TAREAS
Saves results/part_TAREA.npz. If it already exists, it does nothing (it can be relaunched)."""
import sys, os, time
import numpy as np
from sobol_common import simular_filas, AQUI, SALIDAS

tarea, n_tareas = int(sys.argv[1]), int(sys.argv[2])
os.makedirs(os.path.join(AQUI, "results"), exist_ok=True)
salida = os.path.join(AQUI, "results", f"parte_{tarea:03d}.npz")
if os.path.exists(salida):
    print("Ya existe:", salida); sys.exit(0)
X = np.load(os.path.join(AQUI, "samples.npz"))["X"]
idx = np.array_split(np.arange(len(X)), n_tareas)[tarea]
t0 = time.time()
Y = np.vstack([simular_filas(X[b]) for b in np.array_split(idx, max(1, len(idx) // 1000))])
tmp = salida + ".tmp.npz"
np.savez(tmp, idx=idx, Y=Y, salidas=np.array(SALIDAS))
os.replace(tmp, salida)
print(f"Tarea {tarea}: {len(idx)} pacientes en {time.time() - t0:.0f} s; NaN: {int(np.isnan(Y).any(1).sum())}")
