# English version of the external validation figure (same data and code as notebook 10, labels in English).
# Run from the notebooks/ folder: python ../docs/report_en/make_validation_figure.py <output.png>
import json, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

nb = json.load(open("10_external_validation_v6.ipynb"))
codigo = ["".join(nb["cells"][i]["source"]) for i in (1, 3, 5)]
codigo[0] = codigo[0].replace('ARCHIVO = "database_v6_realistic.csv"', 'ARCHIVO = "../data/database_v6_realistic.csv"')
codigo[2] = codigo[2].replace('tabla.to_csv("validation_v6_table.csv", index=False)\n', '').replace("print(tabla.to_string(index=False))", "")
g = {}
for c in codigo:
    exec(c, g)
comp = g["comp"]

COHORTES = {"sana": "Healthy", "hipertension": "Hypertension", "ic_fe_reducida": "HFrEF", "ic_fe_conservada": "HFpEF",
            "hta_icfep": "HTN + HFpEF", "ic_biventricular": "Biventricular HF", "hipertension_pulmonar": "Pulmonary hypertension",
            "estenosis_aortica": "Aortic stenosis", "estenosis_mitral": "Mitral stenosis", "shock_cardiogenico": "Cardiogenic shock",
            "shock_distributivo": "Distributive shock", "shock_hemorragico": "Haemorrhagic shock", "hemorragia_compensada": "Compensated haemorrhage"}
FILTROS = {"H": "men", "M": "women", "grave": "severe", "moderada": "moderate"}
FUENTES = {"ATLS, tabla clásica (clase II)": "ATLS, classic table (class II)", "ATLS, tabla clásica (clase III)": "ATLS, classic table (class III)",
           "De Azevedo 2023 (grave)": "De Azevedo 2023 (severe)", "De Azevedo 2023 (moderada)": "De Azevedo 2023 (moderate)",
           "Dumas 2019 (sepsis, mediana y RIC)": "Dumas 2019 (sepsis, median and IQR)", "ESCAPE 2005 (IC avanzada)": "ESCAPE 2005 (advanced HF)",
           "Gorter 2018 (cateterismo)": "Gorter 2018 (catheterisation)", "Guía ESC/ERS HP 2022 (normal)": "ESC/ERS PH guidelines 2022 (normal)",
           "Hamzaoui 2010 (antes de noradrenalina)": "Hamzaoui 2010 (before noradrenaline)", "Kiavar 2018 (antes de valvuloplastia)": "Kiavar 2018 (before valvuloplasty)",
           "Lang 2015 (FE normal)": "Lang 2015 (normal EF)", "Lang 2015 (eco 2D)": "Lang 2015 (2D echo)", "Registro SHOCK (Fincke 2004)": "SHOCK registry (Fincke 2004)",
           "Registro francés (Humbert 2006)": "French registry (Humbert 2006)"}
TITULOS = {"PAS_mmHg": "SBP (mmHg)", "FC_lpm": "HR (bpm)", "FE_pct": "EF (%)", "IC_Lmin_m2": "CI (L/min/m²)",
           "PAI_mmHg": "LAP ≈ PCWP (mmHg)", "PVC_mmHg": "CVP ≈ RAP (mmHg)", "PAPm_mmHg": "mPAP (mmHg)"}

def cohorte_en(nombre):
    base, _, resto = nombre.partition(" (")
    return COHORTES[base] + (f" ({FILTROS[resto.rstrip(')')]})" if resto else "")

if any("Inter" in f.name for f in font_manager.fontManager.ttflist):
    plt.rcParams["font.family"] = "Inter"

FIG_VARS = ["PAS_mmHg", "FC_lpm", "FE_pct", "IC_Lmin_m2", "PAI_mmHg", "PVC_mmHg", "PAPm_mmHg"]
AZUL, GRIS, TINTA, TINTA2 = "#2a78d6", "#c9c7c0", "#0b0b0b", "#52514e"
fig, ejes = plt.subplots(2, 4, figsize=(15, 8.5))
for ax, v in zip(ejes.flat, FIG_VARS):
    c = comp[comp._var == v].reset_index(drop=True)
    y = np.arange(len(c))[::-1]
    for yi, (_, r) in zip(y, c.iterrows()):
        ax.plot([r._bajo, r._alto], [yi, yi], color=GRIS, lw=9, solid_capstyle="butt", zorder=1)
        if r._central is not None and not r._solo_rango:
            ax.plot([r._central], [yi], marker="|", color=TINTA2, ms=12, mew=1.5, zorder=2)
        ax.plot([r._q1, r._q3], [yi, yi], color=AZUL, lw=2, zorder=3)
        ax.plot([r._med], [yi], "o", color=AZUL, ms=6, mec="white", mew=1, zorder=4)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{cohorte_en(coh)}\n{FUENTES.get(fu, fu)}" for coh, fu in zip(c.cohorte, c.fuente)], fontsize=7, color=TINTA2)
    ax.set_title(TITULOS[v], fontsize=10, color=TINTA, loc="left")
    ax.grid(axis="x", color="#e8e7e3", lw=0.6); ax.set_axisbelow(True)
    for lado in ["top", "right", "left"]:
        ax.spines[lado].set_visible(False)
    ax.tick_params(axis="x", labelsize=8, colors=TINTA2); ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.7, len(c) - 0.3)
ejes.flat[-1].axis("off")
from matplotlib.lines import Line2D
leyenda = [Line2D([], [], color=GRIS, lw=9, label="Real patients: mean ± SD or normal range"),
           Line2D([], [], marker="|", color=TINTA2, ls="", ms=12, mew=1.5, label="Published mean"),
           Line2D([], [], color=AZUL, lw=2, marker="o", ms=6, mec="white", label="Model v6: median and interquartile range")]
fig.legend(handles=leyenda, loc="lower center", ncol=3, frameon=False, fontsize=9)
fig.suptitle("External validation: v6 cohorts (realistic) versus real patients", fontsize=12, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0.04, 1, 0.97))
fig.savefig(sys.argv[1], dpi=130)
print("ok", fig.get_size_inches() * 130)
