import time, numpy as np
from mini_cellml import Modelo
from smith_py import simular as sim_smith
t0 = time.time()
m = Modelo("../model/smith_chase_continuous.cellml")
ts, out, _ = m.simular(2.0, guardar=("aorta__P_ao", "left_ventricle__V_lv"))
print(f"intérprete: {time.time()-t0:.0f} s; estados: {len(m.estados)}")
t, est, aux = sim_smith({}, duracion=2.0)
pa = np.array(out["aorta__P_ao"]); pp = aux["P_ao"].reshape(len(t), -1)[:, 0]
print("Smith CellML vs Python: error máx P_ao", np.abs(pa - pp).max(), " V_lv", np.abs(np.array(out["left_ventricle__V_lv"]) - est["V_lv"][:, 0]).max())
