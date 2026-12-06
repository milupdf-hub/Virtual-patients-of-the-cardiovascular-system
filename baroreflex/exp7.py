import json, numpy as np
from baro_ursino import calibrar, simular, medias, NOMBRES_REFLEJO
y_smith = np.load("y_rest.npy")[:10, :1]
y0, r0 = calibrar(u={"P_n": 97.78}, y_smith=y_smith, duracion=40)
import baro_ursino
cal = {k: float(np.ravel(baro_ursino.ULTIMAS_MEDIAS[k])[0]) for k in NOMBRES_REFLEJO}
cal.update({f"ref_{k}": float(np.ravel(v)[0]) for k, v in r0.items()})
json.dump(cal, open("calibration_nominal.json", "w"), indent=1)
