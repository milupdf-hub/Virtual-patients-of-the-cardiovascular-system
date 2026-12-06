"""Step 1: Saltelli design (matrices A, B and AB_i) with a Sobol sequence.
Usage: python sobol_samples.py [N]   (N = base samples, a power of 2; 2048 by default)
Generates samples.npz with X (N*(D+2) rows). Row order: A, B, AB_1, ..., AB_D."""
import sys, os
import numpy as np
from scipy.stats import qmc
from sobol_common import ENTRADAS, NOMBRES, SEMILLA, escalar, AQUI

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
D = len(ENTRADAS)
u = qmc.Sobol(d=2 * D, scramble=True, seed=SEMILLA).random(N)
A, B = escalar(u[:, :D]), escalar(u[:, D:])
bloques = [A, B]
for i in range(D):
    ABi = A.copy(); ABi[:, i] = B[:, i]
    bloques.append(ABi)
X = np.vstack(bloques)
np.savez(os.path.join(AQUI, "samples.npz"), X=X, N=N, nombres=np.array(NOMBRES))
print(f"{len(X)} simulaciones ({N} x {D + 2}), {D} entradas -> samples.npz")
