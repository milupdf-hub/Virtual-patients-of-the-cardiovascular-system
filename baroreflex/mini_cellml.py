"""
mini_cellml.py: minimal CellML 1.0 interpreter (only to check the generated file).

Reads components, variables, connections and equations, and simulates with fixed-step RK4, solving
the only implicit equation (0 = ...) with Newton's method. It is not a substitute for OpenCOR: it is
used to verify that the CellML contains exactly the equations we want.
"""
import math, re
from lxml import etree
from mathml2py import conv

C = "{http://www.cellml.org/cellml/1.0#}"
M = "{http://www.w3.org/1998/Math/MathML}"


class Modelo:
    def __init__(self, ruta):
        doc = etree.parse(ruta).getroot()
        padre = {}

        def raiz(k):
            while padre.get(k, k) != k:
                k = padre[k]
            return k

        self.iniciales, comps = {}, {}
        for c in doc.iter(C + "component"):
            nombre = c.get("name")
            comps[nombre] = c
            for v in c.findall(C + "variable"):
                k = f"{nombre}__{v.get('name')}"
                padre.setdefault(k, k)
                if v.get("initial_value") is not None:
                    self.iniciales[k] = float(v.get("initial_value"))
        for con in doc.iter(C + "connection"):
            mc = con.find(C + "map_components")
            c1, c2 = mc.get("component_1"), mc.get("component_2")
            for mv in con.findall(C + "map_variables"):
                a, b = raiz(f"{c1}__{mv.get('variable_1')}"), raiz(f"{c2}__{mv.get('variable_2')}")
                # the root must be the variable that has a value or an equation: decided later
                padre[b] = a
        self.raiz = raiz
        # equations, translated to global names
        self.alg, self.odes, self.implicitas = [], [], []
        for nombre, c in comps.items():
            locales = {v.get("name") for v in c.findall(C + "variable")}

            def glob(expr):
                return re.sub(r"\b([A-Za-z_]\w*)\b",
                              lambda m: f"v['{raiz(nombre + '__' + m.group(1))}']" if m.group(1) in locales else m.group(1),
                              expr)
            for mth in c.findall(M + "math"):
                for eq in mth:
                    txt = conv(eq)
                    izq, der = txt.split(" = ", 1)
                    if izq.startswith("d("):
                        var = izq[2:izq.index(")")]
                        self.odes.append((raiz(f"{nombre}__{var}"), compile(glob(der), "ode", "eval")))
                    elif izq.strip() == "0":
                        self.implicitas.append(compile(glob(der), "imp", "eval"))
                    else:
                        self.alg.append((raiz(f"{nombre}__{izq.strip()}"), glob(der)))
        # initial values at the roots
        self.ini = {}
        for k, val in self.iniciales.items():
            self.ini[raiz(k)] = val
        self.estados = [k for k, _ in self.odes]
        self.tiempo = raiz("environment__time")
        # topological order of the algebraic equations
        definidos = set(self.ini) | {self.tiempo}
        pend = list(self.alg)
        orden = []
        incognita = raiz("septum__V_spt")
        definidos.add(incognita)
        while pend:
            avance = False
            for k, e in list(pend):
                deps = set(re.findall(r"v\['([^']+)'\]", e))
                if deps <= definidos:
                    orden.append((k, compile(e, k, "eval")))
                    definidos.add(k)
                    pend.remove((k, e))
                    avance = True
            if not avance:
                raise RuntimeError(f"dependencias sin resolver: {[k for k, _ in pend]}")
        self.orden = orden
        self.incognita = incognita
        self.entorno = {"exp": math.exp, "ln": math.log, "floor": math.floor, "abs": abs}

    def evaluar(self, t, x, v_spt):
        v = dict(self.ini)
        v[self.tiempo] = t
        for k, val in zip(self.estados, x):
            v[k] = val
        env = {**self.entorno, "v": v}

        def residuo(s):
            v[self.incognita] = s
            for k, c in self.orden:
                v[k] = eval(c, env)
            return eval(self.implicitas[0], env)
        s = v_spt
        for _ in range(30):
            r = residuo(s)
            h = 1e-6
            dr = (residuo(s + h) - r) / h
            paso = r / dr
            s -= paso
            if abs(paso) < 1e-10:
                break
        residuo(s)
        d = [eval(c, env) for _, c in self.odes]
        return d, v, s

    def simular(self, duracion, dt=0.001, x0=None, guardar=("aorta__P_ao",), cada=1):
        x = [self.ini[k] for k in self.estados] if x0 is None else list(x0)
        vs = 3.12
        out = {g: [] for g in guardar}
        ts = []
        n = int(round(duracion / dt))
        for i in range(n + 1):
            t = i * dt
            if i % cada == 0:
                _, v, vs = self.evaluar(t, x, vs)
                ts.append(t)
                for g in guardar:
                    out[g].append(v[self.raiz(g)])
            if i == n:
                break
            k1, _, vs = self.evaluar(t, x, vs)
            k2, _, vs = self.evaluar(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k1)], vs)
            k3, _, vs = self.evaluar(t + dt / 2, [a + dt / 2 * b for a, b in zip(x, k2)], vs)
            k4, _, vs = self.evaluar(t + dt, [a + dt * b for a, b in zip(x, k3)], vs)
            x = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(x, k1, k2, k3, k4)]
        return ts, out, x
