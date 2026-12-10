"""List of tasks of the final database (one task = one block of 200 patients of a cohort).

Stage 1: the 10 blocks of healthy subjects (their relative thresholds are needed for the rest).
Stage 2: the rest: 11 single-disease cohorts (realistic mode), hypertension and aortic stenosis in
balanced mode (the only ones that change between modes) and the 4 comorbidities; the slowest first.
"""
N_BLOQUE = 200        # patients per block (like one cohort of the v6 database)
N_BLOQUES = 10        # blocks per cohort -> 2000 patients per cohort, 32 000 in total
SEMILLA = 2026

SIMPLES = ["hipertension", "ic_fe_reducida", "ic_fe_conservada", "ic_derecha", "hipertension_pulmonar",
           "estenosis_aortica", "shock_cardiogenico", "shock_distributivo", "hemorragia_compensada",
           "shock_hemorragico", "estenosis_mitral"]
CON_GRADO = ["hipertension", "estenosis_aortica"]
COMORBILIDADES = ["hta_icfep", "hta_estenosis_aortica", "hta_icfer", "ic_biventricular"]
# approximate cost of a block (simulations x simulated duration) in the v6 database, for ordering
COSTE = {"hta_icfep": 2940, "shock_cardiogenico": 478 * 3.2, "hemorragia_compensada": 304 * 3.2,
         "hta_icfer": 715, "ic_biventricular": 665, "shock_hemorragico": 245 * 3.2, "ic_fe_conservada": 585,
         "shock_distributivo": 359, "ic_fe_reducida": 349, "hta_estenosis_aortica": 312, "hipertension": 283,
         "estenosis_mitral": 239, "ic_derecha": 223, "estenosis_aortica": 210, "hipertension_pulmonar": 206}


def tareas(etapa):
    if etapa == 1:
        return [("sana", "realista", b) for b in range(N_BLOQUES)]
    lista = [(c, "realista", b) for c in SIMPLES for b in range(N_BLOQUES)]
    lista += [(c, "equilibrado", b) for c in CON_GRADO for b in range(N_BLOQUES)]
    lista += [(c, "comorbilidades", b) for c in COMORBILIDADES for b in range(N_BLOQUES)]
    return sorted(lista, key=lambda t: (-COSTE[t[0]], t[1], t[2]))


if __name__ == "__main__":
    for e in (1, 2):
        print(f"Etapa {e}: {len(tareas(e))} tareas (array 0-{len(tareas(e)) - 1})")
