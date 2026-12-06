"""
Calibrates a normal distribution of BMI by sex and age group for Spain with the
2023 Spanish Health Survey (INE): obesity (BMI >= 30) by age and sex, and
overweight or obesity (BMI >= 25) by sex. Population weights: INE, 1/1/2025.
Hypothesis: normal BMI with the same standard deviation at all ages within a sex.
For each standard deviation, the mean of each group comes from its % of obesity; the
standard deviation is chosen so that the % of BMI >= 25 among all adults matches.
"""
import csv, math, json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
GRUPOS = ["18-24", "25-34", "35-44", "45-54", "55-64", "65-74", "75-84", "85+"]
OBESIDAD = {"H": [7.5, 10.6, 11.3, 17.1, 21.1, 20.3, 17.2, 10.8],      # ESdE 2023, %
            "M": [6.6, 10.6, 11.9, 15.5, 17.9, 22.7, 18.7, 16.5]}
SOBREPESO_U_OBESIDAD = {"H": 62.2, "M": 48.0}                         # ESdE 2023, %

# population by five-year group (INE) -> groups of the ESdE survey
pob = {}
with open(os.path.join(AQUI, "..", "..", "data", "spain_population_2025.csv"), encoding="utf-8") as f:
    for fila in csv.DictReader(f):
        pob[fila["Grupo quinquenal de edad"]] = (int(fila["Hombres"]), int(fila["Mujeres"]))
def q(nombre, i): return pob[nombre][i]
def pesos(i):
    g = lambda a, b: q(f"De {a} a {b} años", i)
    return [g(15, 19) * 2 / 5 + g(20, 24), g(25, 29) + g(30, 34), g(35, 39) + g(40, 44), g(45, 49) + g(50, 54),
            g(55, 59) + g(60, 64), g(65, 69) + g(70, 74), g(75, 79) + g(80, 84), g(85, 89) + q("90 y más años", i)]

Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
def z_cuantil(p):                      # inverse of Phi by bisection
    lo, hi = -8.0, 8.0
    for _ in range(100):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if Phi(m) < p else (lo, m)
    return (lo + hi) / 2

resultado = {}
for i, sexo in enumerate(["H", "M"]):
    w = pesos(i)
    def p25(sd):
        medias = [30 - z_cuantil(1 - o / 100) * sd for o in OBESIDAD[sexo]]
        return sum(wi * (1 - Phi((25 - m) / sd)) for wi, m in zip(w, medias)) / sum(w) * 100, medias
    lo, hi = 1.0, 15.0
    for _ in range(100):
        sd = (lo + hi) / 2
        lo, hi = (sd, hi) if p25(sd)[0] > SOBREPESO_U_OBESIDAD[sexo] else (lo, sd)
    sd = (lo + hi) / 2
    medias = p25(sd)[1]
    resultado[sexo] = {"desviacion_tipica": round(sd, 2), "medias": [round(m, 2) for m in medias], "grupos": GRUPOS}
    print(sexo, "DT", round(sd, 2), "| medias", [round(m, 1) for m in medias], "| IMC>=25:", round(p25(sd)[0], 1), "%")
json.dump(resultado, open(os.path.join(AQUI, "calibration_bmi.json"), "w"), indent=1)
