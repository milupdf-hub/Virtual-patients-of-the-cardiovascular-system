import os
import numpy as np
import opencor as oc

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_v5.sedml")

sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(60.0)
sim.reset()
sim.run()

r = sim.results()
P_ao = np.asarray(r.algebraic()["aorta/P_ao"].values())
phi = np.asarray(r.states()["driver_function/phi"].values())
print("Puntos simulados:", len(P_ao))

latido = np.floor(phi).astype(int)

ultimo = latido[-1] - 1          # last complete beat (the last one is half done)
primero = ultimo - 4             # 5 beats: from the first to the last

for k in range(primero, ultimo + 1):
    puntos = P_ao[latido == k]
    sistolica = puntos.max()
    diastolica = puntos.min()
    duracion = len(puntos) * 0.001      # seconds a beat lasts
    fc = 60 / duracion                  # beats per minute
    print(f"Latido {k}: {sistolica:.1f}/{diastolica:.1f} mmHg, FC {fc:.1f} lpm")
