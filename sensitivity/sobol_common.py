"""Global sensitivity analysis (Sobol indices) of the v5 model: common pieces.

Inputs: the 13 parameters that vary between patients in the database (individual variability):
11 model parameters x 0.8-1.2, beat duration 0.65-0.95 s and volume 1860 +- 186 mL.
Patient of reference size (size factor 1), baroreflex at rest, 60 s of simulation,
like the healthy and chronic patients of the database. The Python replica of the v5 model is used
(baroreflex/exp9/replicate.py), which reproduces OpenCOR with less than 0.07 mmHg of difference.
"""
import os, sys
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "baroreflex", "exp9"))
sys.path.insert(0, os.path.join(AQUI, "..", "baroreflex"))
from replicate import V5, correr  # noqa: E402

FACTORES = ["E_es_lvf", "E_es_rvf", "P_0_lvf", "lambda_lvf", "R_sys", "R_pul", "R_av", "R_mt",
            "E_es_ao", "E_es_vc", "E_es_pa"]
# name, minimum, maximum (the first 11 are factors on the nominal value of the v5 model)
ENTRADAS = [(k, 0.8, 1.2) for k in FACTORES] + [("period", 0.65, 0.95), ("Vol_total_mL", 1674.0, 2046.0)]
NOMBRES = [e[0] for e in ENTRADAS]
SALIDAS = ["PAS", "PAD", "PAM", "FE", "EDV", "GC", "PVC", "PAI", "PAPm"]
SEMILLA = 2026


def escalar(u):
    """Maps a sample in [0, 1)^D to the ranges of ENTRADAS."""
    lo = np.array([e[1] for e in ENTRADAS]); hi = np.array([e[2] for e in ENTRADAS])
    return lo + u * (hi - lo)


def simular_filas(x):
    """Simulates the patients defined by the rows of x (n x 13) and returns their clinical variables."""
    n = len(x)
    df = pd.DataFrame({"factor_tamano": np.ones(n), "superficie_m2": np.full(n, 1.9)})
    for j, k in enumerate(NOMBRES):
        if k in FACTORES:
            df[k] = V5[k] * x[:, j]
        else:
            df[k] = x[:, j]
    c = correr(df)
    return c[SALIDAS].to_numpy()
