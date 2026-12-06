"""Generates ONE BLOCK of patients of a cohort (200 by default) with the batch engine, without OpenCOR.

The large database (2000 patients per cohort) consists of 10 independent blocks per cohort, each with its
own seed and generated exactly like a cohort of the v6 database: the same Latin hypercube of 200 rows
per round, the same quotas (clinical grades or severity quarters), the same profile, the same filters and
criteria (definitions.py takes them from the v6 generators). Only the way of simulating changes: the
candidates are simulated in batches and then reviewed IN ORDER with the same logic as the generator.

Usage:
    python generate_block.py tarea <etapa> <indice>      (what the SLURM array launches)
    python generate_block.py <cohorte> <modo> <bloque>   (e.g.: sana realista 0)

Outputs: results/<modo>/<cohorte>_b<bloque>.csv, ..._rejected.csv and ..._info.json
The cohorts with relative thresholds use the thresholds of the healthy subjects of the large database (all
the "sana" blocks), which are computed in stage 2 with umbrales_de_sanos() from the v6 generator.
"""
import csv
import glob
import json
import os
import sys
import time

import numpy as np

import engine as motor
from definitions import cohortes as defs_cohortes, comorbilidades as defs_comorb
from tasks import N_BLOQUE, SEMILLA, tareas

AQUI = os.path.dirname(os.path.abspath(__file__))
RESULTADOS = os.path.join(AQUI, "results")
LOTE_MIN, LOTE_MAX = 64, 500        # patients per simulation batch
NOMINALES_TAMANO = None             # model constants that change with size (as in OpenCOR)


def nominales_tamano(G):
    out = {}
    for n in G["DIVIDIR_POR_S"] + G["MULTIPLICAR_POR_S"]:
        comp, k = n.split("/")
        out[n] = motor.U_MODELO[k] if comp == "barorreflejo" else motor.P_MODELO[k]
    return out


# ------------------------------------------------------------------ candidates (same as the generator)
def candidatos(G, cohorte, rng, n_por, comorbilidad):
    """Produces the candidates in the same order and with the same random draws as the loop of the v6 generator
    (generate_cohorts_v6.py or generate_comorbidities_v6.py): one round = one hypercube of n_por rows."""
    NOM = G["NOMINALES"]
    VAR = G["VARIABILIDAD"]
    EES_RV = G["EES_RV"]
    base = [p for p in NOM if p != "driver_function/period"]
    pato = list(cohorte["patologia"])
    vmin, vmax, v_grav = cohorte["volumen"]
    nt = nominales_tamano(G)
    while True:
        u = G["latin_hypercube"](n_por, len(base) + 3 + len(pato), rng)
        for fila_u in u:
            valores = {p: NOM[p] * (1 - VAR + 2 * VAR * fila_u[j]) for j, p in enumerate(base)}
            k = len(base)
            valores["driver_function/period"] = G["PERIODO_MIN"] + (G["PERIODO_MAX"] - G["PERIODO_MIN"]) * fila_u[k]
            vol_individual = G["VOLUMEN_VARIABILIDAD"] * (2 * fila_u[k + 1] - 1)
            vol_patologia = vmin + (vmax - vmin) * fila_u[k + 2]
            perdida = lo_p = hi_p = None
            if "perdida" in cohorte:
                lo_p, hi_p = cohorte["perdida"]
                perdida = lo_p + (hi_p - lo_p) * fila_u[k + 2]

            valores_antes = dict(valores)              # the same person without the disease
            factores = {}
            for j, p in enumerate(pato):
                lo, hi = cohorte["patologia"][p]
                factores[p] = lo + (hi - lo) * fila_u[k + 3 + j]
                valores[p] *= factores[p]
            if cohorte.get("vd_afectado") and rng.random() < G["VD_AFECTADO_PROB"]:
                factores[EES_RV] = rng.uniform(*G["VD_AFECTADO_FACTOR"])
                valores[EES_RV] *= factores[EES_RV]
            if cohorte.get("fc_extra"):
                valores["driver_function/period"] = 60.0 / (60.0 / valores["driver_function/period"]
                                                            + cohorte["fc_extra"])

            gravedad = np.nan
            if cohorte["gravedad"] is not None:
                p_grav, extremo = cohorte["gravedad"]
                if p_grav == "perdida":
                    gravedad = (perdida - lo_p) / (hi_p - lo_p)
                elif p_grav == "volumen":
                    gravedad = (vmax - vol_patologia) / (vmax - vmin) if extremo == "min" else \
                               (vol_patologia - vmin) / (vmax - vmin)
                else:
                    lo, hi = cohorte["patologia"][p_grav]
                    gravedad = (factores[p_grav] - lo) / (hi - lo)
                    if extremo == "min":
                        gravedad = 1 - gravedad
                vol_patologia += v_grav * gravedad
            volumen_extra = vol_individual + vol_patologia

            p_perfil = G["perfil"].sortear_perfil(rng, cohorte["nombre"])
            f_perfil = G["perfil"].parametros_desde_perfil(**p_perfil)
            s_tam = f_perfil["factor_tamano"]
            c = {"valores": G["aplicar_perfil"](valores, p_perfil, f_perfil, nt),
                 "volumen": f_perfil["volumen_extra_mL"] + s_tam * volumen_extra,
                 "p_perfil": p_perfil, "f_perfil": f_perfil, "gravedad": gravedad, "factores": factores,
                 "vol_patologia": vol_patologia, "perdida": perdida, "v": "pendiente"}
            if not comorbilidad:
                c["valores_antes"] = G["aplicar_perfil"](valores_antes, p_perfil, f_perfil, nt)
                c["volumen_antes"] = f_perfil["volumen_extra_mL"] + s_tam * vol_individual
                if perdida is not None:
                    c["perdida_ml"] = perdida * G["VOLUMEN_SANGRE_TOTAL"] * s_tam
            yield c


def simular_lote(cohorte, lote):
    """Simulates a batch of candidates (all from the same cohort) and stores the result in c["v"]."""
    if not lote:
        return
    if lote[0]["perdida"] is not None:
        res = motor.simular_hemorragia([c["valores"] for c in lote], [c["volumen"] for c in lote],
                                       [c["perdida_ml"] for c in lote])
    elif cohorte.get("reflejo"):
        res = motor.simular_shock_agudo([c["valores_antes"] for c in lote], [c["valores"] for c in lote],
                                        [c["volumen_antes"] for c in lote],
                                        [c["volumen"] - c["volumen_antes"] for c in lote])
    else:
        res = motor.simular_cronico([c["valores"] for c in lote], [c["volumen"] for c in lote])
    for c, v in zip(lote, res):
        if v is not None:
            v["IC_Lmin_m2"] = v["GC_Lmin"] / c["f_perfil"]["superficie_corporal_m2"]
            v["sexo"] = c["p_perfil"]["sexo"]
        c["v"] = v


class Fuente:
    """List of candidates that are simulated in batches when needed. `salta(c)` says whether a candidate
    would be skipped without simulating, given the current state (severity quarter full): it is not simulated."""

    def __init__(self, gen, cohorte):
        self.gen, self.cohorte, self.lista, self.n_sim = gen, cohorte, [], 0

    def obtener(self, i, n_lote, salta):
        while i >= len(self.lista):
            nuevos, lote = [], []
            while len(lote) < n_lote and len(nuevos) < 50 * n_lote:
                c = next(self.gen)
                nuevos.append(c)
                if salta(c):
                    c["v"] = "saltado"
                else:
                    lote.append(c)
            simular_lote(self.cohorte, lote)
            self.n_sim += len(lote)
            self.lista += nuevos
        return self.lista[i]


def tamano_lote(n_ok, n_intentos, n_por, maximo):
    tasa = (n_ok + 1) / (n_intentos + 2)                     # observed acceptance (with prior 1/2)
    falta = n_por - n_ok
    k = int(np.ceil(1.25 * falta / max(tasa, 0.02))) + 8
    return int(np.clip(min(k, maximo - n_intentos + 8), LOTE_MIN, LOTE_MAX))


# ------------------------------------------------------------------ blocks
def bloque_simple(nombre, modo, bloque, umbrales, rng, n_por=N_BLOQUE):
    """Like the loop of one cohort in generate_cohorts_v6.py (n_por patients)."""
    G = defs_cohortes()
    cohorte = next(c for c in G["COHORTES"] if c["nombre"] == nombre)
    funcion_grado = cohorte.get("grado")
    maximo = G["MAX_INTENTOS"] * n_por
    if funcion_grado is not None:
        cuota = G["cuotas"](G["PROPORCIONES"][nombre][modo], n_por)
    elif cohorte["gravedad"] is not None:
        cuota = G["cuotas"]({f"cuarto_{i + 1}": 0.25 for i in range(4)}, n_por)
    else:
        cuota = None
    lleno = {g: 0 for g in (cuota or {})}
    simulados = {g: 0 for g in (cuota or {})}

    def cuarto(c):
        return f"cuarto_{min(int(c['gravedad'] * 4), 3) + 1}"

    def salta(c):
        return cuota is not None and funcion_grado is None and lleno[cuarto(c)] >= cuota[cuarto(c)]

    fuente = Fuente(candidatos(G, cohorte, rng, n_por, False), cohorte)
    aceptados, descartados = [], []
    n_ok = n_intentos = n_cuota_llena = i = 0
    while n_ok < n_por and n_intentos < maximo:
        c = fuente.obtener(i, tamano_lote(n_ok, n_intentos, n_por, maximo), salta)
        i += 1
        grado = None
        if cuota is not None and funcion_grado is None:
            grado = cuarto(c)
            if lleno[grado] >= cuota[grado]:
                continue
            simulados[grado] += 1
        n_intentos += 1
        assert c["v"] != "saltado", "candidato sin simular"
        v = c["v"]
        motivo = G["motivo_rechazo"](v, cohorte, umbrales)
        if motivo is None and funcion_grado is not None:
            grado = funcion_grado(v)
            simulados[grado] += 1
            if lleno[grado] >= cuota[grado]:
                n_cuota_llena += 1
                continue
        p_perfil, f_perfil = c["p_perfil"], c["f_perfil"]
        fila = {"cohorte": nombre, "grado": grado, "gravedad": c["gravedad"]}
        fila.update({k: p_perfil[k] for k in G["PERFIL_COLUMNAS"]})
        fila["IMC"] = f_perfil["imc"]
        fila["categoria_IMC"] = f_perfil["categoria_imc"]
        fila["superficie_m2"] = f_perfil["superficie_corporal_m2"]
        fila["factor_tamano"] = f_perfil["factor_tamano"]
        fila.update({p.split("/")[-1]: c["valores"][p] for p in G["NOMINALES"]})
        fila["Vol_total_mL"] = G["VOLUMEN_NOMINAL"] + c["volumen"]
        fila["volumen_extra_patologia_mL"] = c["vol_patologia"]
        if c["perdida"] is not None:
            fila["perdida_pct"] = 100 * c["perdida"]
            fila["perdida_mL"] = c["perdida_ml"]
        fila.update({"factor_" + p.split("/")[-1]: f for p, f in c["factores"].items()})
        if v is not None:
            fila.update(v)
        if motivo is None:
            n_ok += 1
            if grado is not None:
                lleno[grado] += 1
            aceptados.append({"id": f"{nombre.upper()}_{bloque * n_por + n_ok:04d}", **fila})
        else:
            fila["motivo"] = motivo
            descartados.append(fila)
    info = {"n_ok": n_ok, "n_intentos": n_intentos, "n_simulaciones": fuente.n_sim,
            "cuota": cuota, "lleno": lleno, "simulados_por_grado": simulados, "n_cuota_llena": n_cuota_llena}
    return aceptados, descartados, info


def bloque_comorbilidad(nombre, bloque, umbrales, rng, n_por=N_BLOQUE):
    """Like the loop of one cohort in generate_comorbidities_v6.py (n_por patients)."""
    G = defs_comorb()
    cohorte = next(c for c in G["COHORTES"] if c["nombre"] == nombre)
    maximo = G["MAX_INTENTOS"] * n_por
    cuota = n_por // 4
    en_cuarto, sim_cuarto, ok_cuarto = [0] * 4, [0] * 4, [0] * 4

    def cuarto(c):
        return None if not (G["ESTRATIFICAR"] and not np.isnan(c["gravedad"])) else min(int(c["gravedad"] * 4), 3)

    def salta(c):
        q = cuarto(c)
        return q is not None and en_cuarto[q] >= cuota

    fuente = Fuente(candidatos(G, cohorte, rng, n_por, True), cohorte)
    aceptados, descartados = [], []
    n_ok = n_intentos = i = 0
    while n_ok < n_por and n_intentos < maximo:
        c = fuente.obtener(i, tamano_lote(n_ok, n_intentos, n_por, maximo), salta)
        i += 1
        q = cuarto(c)
        if q is not None:
            if en_cuarto[q] >= cuota:
                continue
            sim_cuarto[q] += 1
        n_intentos += 1
        assert c["v"] != "saltado", "candidato sin simular"
        v = c["v"]
        motivo = G["motivo_rechazo"](v, cohorte, umbrales)
        p_perfil, f_perfil = c["p_perfil"], c["f_perfil"]
        fila = {"cohorte": nombre, "gravedad": c["gravedad"]}
        fila.update({e: int(e in cohorte["etiquetas"]) for e in G["ETIQUETAS"]})
        fila.update({k: p_perfil[k] for k in G["PERFIL_COLUMNAS"]})
        fila["IMC"] = f_perfil["imc"]
        fila["categoria_IMC"] = f_perfil["categoria_imc"]
        fila["superficie_m2"] = f_perfil["superficie_corporal_m2"]
        fila["factor_tamano"] = f_perfil["factor_tamano"]
        fila.update({p.split("/")[-1]: c["valores"][p] for p in G["NOMINALES"]})
        fila["Vol_total_mL"] = G["VOLUMEN_NOMINAL"] + c["volumen"]
        fila["volumen_extra_patologia_mL"] = c["vol_patologia"]
        fila.update({"factor_" + p.split("/")[-1]: f for p, f in c["factores"].items()})
        if v is not None:
            fila.update(v)
        if motivo is None:
            n_ok += 1
            if q is not None:
                en_cuarto[q] += 1
                ok_cuarto[q] += 1
            aceptados.append({"id": f"{nombre.upper()}_{bloque * n_por + n_ok:04d}", **fila})
        else:
            fila["motivo"] = motivo
            descartados.append(fila)
    info = {"n_ok": n_ok, "n_intentos": n_intentos, "n_simulaciones": fuente.n_sim,
            "en_cuarto": en_cuarto, "simulados_por_cuarto": sim_cuarto, "aceptados_por_cuarto": ok_cuarto}
    return aceptados, descartados, info


# ------------------------------------------------------------------ thresholds, files
def leer_csv(ruta):
    with open(ruta, newline="") as fh:
        return list(csv.DictReader(fh))


def umbrales_grandes(n_bloques_esperados):
    """Relative thresholds (p95 of LAP, median CI by sex, ...) of ALL the healthy subjects generated."""
    archivos = sorted(glob.glob(os.path.join(RESULTADOS, "realista", "sana_b*[0-9].csv")))
    if len(archivos) < n_bloques_esperados:
        raise RuntimeError(f"Faltan bloques de sanos ({len(archivos)}/{n_bloques_esperados}): "
                           "termina antes la etapa 1.")
    sanos = [f for a in archivos for f in leer_csv(a)]
    return defs_cohortes()["umbrales_de_sanos"](sanos)


def guardar(filas, ruta):
    columnas = []
    for f in filas:
        columnas += [k for k in f if k not in columnas]
    tmp = ruta + ".tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=columnas, restval="")
        w.writeheader()
        w.writerows(filas)
    os.replace(tmp, ruta)


def generar(nombre, modo, bloque, n_bloques=10, rng=None, n_por=N_BLOQUE, umbrales=None, carpeta=RESULTADOS):
    salida = os.path.join(carpeta, modo, f"{nombre}_b{bloque:02d}")
    if os.path.exists(salida + ".csv"):
        print(f"{salida}.csv ya existe: se salta")
        return
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    comorb = modo == "comorbilidades"
    if rng is None:
        lista = [c["nombre"] for c in (defs_comorb() if comorb else defs_cohortes())["COHORTES"]]
        rng = np.random.default_rng([SEMILLA, int(comorb), lista.index(nombre),
                                     ["realista", "equilibrado", "comorbilidades"].index(modo), bloque])
    if umbrales is None:
        umbrales = {} if nombre == "sana" else umbrales_grandes(n_bloques)
    inicio = time.time()
    if comorb:
        acep, desc, info = bloque_comorbilidad(nombre, bloque, umbrales, rng, n_por)
    else:
        acep, desc, info = bloque_simple(nombre, modo, bloque, umbrales, rng, n_por)
    info.update({"cohorte": nombre, "modo": modo, "bloque": bloque, "segundos": round(time.time() - inicio, 1)})
    guardar(desc, salida + "_rejected.csv")
    json.dump(info, open(salida + "_info.json", "w"), indent=1, default=str)
    guardar(acep, salida + ".csv")                     # the last one: marks the block as finished
    print(json.dumps(info, default=str))
    if info["n_ok"] < n_por:
        print(f"AVISO: solo {info['n_ok']} de {n_por} pacientes en {nombre} ({modo}) bloque {bloque}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] == "tarea":
        etapa, indice = int(a[1]), int(a[2])
        nombre, modo, bloque = tareas(etapa)[indice]
    elif len(a) == 3:
        nombre, modo, bloque = a[0], a[1], int(a[2])
    else:
        sys.exit(__doc__)
    print(f"Cohorte {nombre}, modo {modo}, bloque {bloque}")
    generar(nombre, modo, bloque)
