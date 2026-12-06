# Exploration website (Streamlit)

Website to explore the virtual patient databases: summary, distributions by cohort, relationships between variables, a record for each patient and download of the filtered data.

**Online version:** https://pacientes-virtuales-v6.streamlit.app (published on Streamlit Community Cloud). What follows
explains how to run it on your own computer.

The website is in **Spanish, French and English**: the language selector is at the top right. The language can also be
chosen in the address, to share a link that is already translated: `?lang=es`, `?lang=fr` or `?lang=en`.

## Installation (only once)

1. Install **Python 3.13** from https://www.python.org/downloads/ (on macOS, the "macOS 64-bit universal2" installer).
2. In the Terminal, from the project folder:

```bash
cd virtual-patients-of-the-cardiovascular-system
python3 -m venv .venv                 # creates the project's Python environment
source .venv/bin/activate             # activates it: (.venv) appears at the start of the line
pip install -r web/requirements.txt   # installs streamlit, pandas and plotly
```

## Usage (every time)

```bash
cd virtual-patients-of-the-cardiovascular-system
source .venv/bin/activate
streamlit run web/app.py
```

The browser opens at http://localhost:8501. To stop it: `Ctrl + C` in the Terminal.

## Data

The website shows the large database of 32,000 patients (`data/database_v6_large_realistic.csv` and
`data/database_v6_large_balanced.csv`, about 29 MB each), with the names **Realistic** and **Balanced**
and a short explanation of the difference below the drop-down. The 3200-patient database and v5 are still in `data/`
and can be opened with the button to upload another CSV in the sidebar.
Nothing about the cohorts or the variables is written by hand: a new database (another version or another model, such as Heldt's) works without changing the code if it follows these conventions:

| Column | Meaning |
|---|---|
| `id`, `cohorte` | required |
| `et_<enfermedad>` | 0/1 labels |
| `grado`, `gravedad`, `n_enfermedades` | optional |
| `modelo` | optional: if present, a filter by model appears (e.g. Smith and Heldt in the same file) |
| ending in `_mmHg`, `_mL`, `_pct`, `_lpm`, `_Lmin`, `_Lmin_m2` | clinical variables |
| other numeric columns | model parameters (those starting with `var_` or `factor_` are considered auxiliary) |

All the texts of the website, in the three languages (interface, names of cohorts, diseases and variables, "About"
tab), are in `texts.py`. If the name of a cohort or variable is missing, the column name is shown.
To add a language, just add its key in `IDIOMAS` and in each entry; `texts.comprobar_textos()` lists the
entries that are missing a translation. The data (column names and values of the CSV) are not translated.
