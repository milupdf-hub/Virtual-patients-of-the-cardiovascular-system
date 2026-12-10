"""Cohort definitions taken AS THEY ARE from the v6 OpenCOR generators.

So that the final database uses exactly the same cohorts, ranges, clinical criteria, plausibility
filters, quotas, profile and rules as the v6 database, they are not copied: the CONFIGURATION and
FUNCTIONS part of scripts/generate_cohorts_v6.py and scripts/generate_comorbidities_v6.py is executed
(everything before the PROGRAM section), with an empty "opencor" module so that the import does not fail.
"""
import os
import sys
import types

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA = "# ================================================================ PROGRAM"
_cache = {}


def _cargar(nombre_script):
    if nombre_script in _cache:
        return _cache[nombre_script]
    ruta = os.path.join(RAIZ, "scripts", nombre_script)
    texto = open(ruta, encoding="utf-8").read()
    if MARCA not in texto:
        raise RuntimeError(f"No encuentro la sección PROGRAMA en {nombre_script}")
    sys.modules.setdefault("opencor", types.ModuleType("opencor"))
    ns = {"__file__": ruta, "__name__": "definiciones_" + nombre_script[:-3]}
    exec(compile(texto.split(MARCA)[0], ruta, "exec"), ns)
    _cache[nombre_script] = ns
    return ns


def cohortes():
    """Namespace of generate_cohorts_v6.py (COHORTES, PLAUSIBLE, PROPORCIONES, cuotas, ...)."""
    return _cargar("generate_cohorts_v6.py")


def comorbilidades():
    """Namespace of generate_comorbidities_v6.py."""
    return _cargar("generate_comorbidities_v6.py")
