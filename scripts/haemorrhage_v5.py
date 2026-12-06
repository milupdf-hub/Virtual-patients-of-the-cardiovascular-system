import os
import numpy as np
import opencor as oc

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEDML = os.path.join(RAIZ, "model", "smith_v5.sedml")
PERDIDA_ML = 1060.0          # 20 % of 5.3 L (ATLS class II)
REFLEJO = True              # True = baroreflex active, False = switched off
VOLUMENES = ["left_ventricle/V_lv", "right_ventricle/V_rv", "aorta/V_ao",
             "vena_cava/V_vc", "pulmonary_artery/V_pa", "pulmonary_vein/V_pu"]

sim = oc.open_simulation(SEDML)
datos = sim.data()
datos.set_ending_point(120.0)
sim.reset()
# Switch the 4 baroreflex effectors on or off
c = datos.constants()
for interruptor in ["on_E", "on_R", "on_V", "on_T"]:
    c["barorreflejo/" + interruptor] = 1.0 if REFLEJO else 0.0
print("Barorreflejo:", "activo" if REFLEJO else "apagado")
# Haemorrhage: remove blood from the 6 compartments in the same proportion
s = datos.states()
total = sum(float(s[v]) for v in VOLUMENES)
escala = (total - PERDIDA_ML) / total
for v in VOLUMENES:
    s[v] = float(s[v]) * escala
print(f"Sangre en el modelo: {total:.0f} mL -> {total - PERDIDA_ML:.0f} mL")

sim.run()

r = sim.results()
P_ao = np.asarray(r.algebraic()["aorta/P_ao"].values())
phi = np.asarray(r.states()["driver_function/phi"].values())
latido = np.floor(phi).astype(int)

# Blood pressure and HR every 20 beats, and in the last complete beat
ultimo = latido[-1] - 1
for k in list(range(0, ultimo, 20)) + [ultimo]:
    puntos = P_ao[latido == k]
    fc = 60 / (len(puntos) * 0.001)
    print(f"Latido {k}: {puntos.max():.1f}/{puntos.min():.1f} mmHg, FC {fc:.1f} lpm")
