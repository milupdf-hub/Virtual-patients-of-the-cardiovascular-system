"""
app.py: website to explore the virtual patient database.

Usage (in the Mac Terminal, from the project folder, with the environment activated):
    streamlit run web/app.py

The website is in Spanish, French and English (selector at the top right; also ?lang=es|fr|en in
the address). All the texts are in web/texts.py.

The website reads the project's data/database*.csv files. Nothing about the cohorts or the variables
is written by hand: it detects everything in the CSV. So a new database
(another version, or another model such as Heldt's) can be explored without changing the code,
if it follows these naming conventions:
    id, cohorte                    required
    et_<enfermedad>                0/1 labels (one column per disease)
    grado, gravedad, n_enfermedades, modelo   optional
    <variable>_mmHg, _mL, _pct, _lpm, _Lmin, _Lmin_m2   clinical variables
    edad, sexo, altura_m, peso_kg, IMC, ...   patient profile (optional, from v6 onwards)
    the other numeric columns                 model parameters
"""

import io
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texts as tx  # noqa: E402  (texts.py is next to this file)

# ======================================================================
# 1. CONFIGURATION
# ======================================================================

CARPETA_DATOS = Path(__file__).resolve().parent.parent / "data"
# The website shows only the large database (32 000 patients in each version). The 3200-patient database and v5
# are still in data/ and can be uploaded with the button in the sidebar.
PATRON_ARCHIVOS = "database_v6_large_*.csv"

SUFIJOS_CLINICOS = ("_mmHg", "_mL", "_pct", "_lpm", "_Lmin", "_Lmin_m2")
NO_SON_CLINICAS = {"Vol_total_mL", "volumen_extra_patologia_mL"}   # they have a unit, but they are parameters
COLUMNAS_ESPECIALES = {"id", "cohorte", "grado", "gravedad", "n_enfermedades", "modelo"}
PERFIL_NUMERICO = ["edad", "altura_m", "peso_kg", "IMC", "superficie_m2"]   # patient profile (v6)
ORDEN_GRADOS = list(tx.GRADOS)   # grado_1, grado_2, grado_3, moderada, grave (grade 1-3, moderate, severe)

# Colours (palette tested for colour blindness: blue, orange, aquamarine) and grey for the rest
COLOR_PRINCIPAL = "#2a78d6"
COLORES_DESTACADOS = ["#2a78d6", "#eb6834", "#1baf7a"]
COLOR_RESTO = "#a8a7a0"
COLOR_BANDA_SANOS = "rgba(137, 135, 129, 0.18)"


# ======================================================================
# 2. LANGUAGE
# ======================================================================
# The chosen language is stored in the session (key "idioma", that of the selector) and in the address (?lang=fr),
# so that a link in another language can be shared. The selector allows deselecting the marked option:
# in that case it goes back to the previous language.

if st.session_state.get("idioma") not in tx.IDIOMAS:
    pedido = st.query_params.get("lang")
    st.session_state.idioma = pedido if pedido in tx.IDIOMAS else st.session_state.get("idioma_previo", "es")
IDIOMA = st.session_state.idioma
CAMBIO_DE_IDIOMA = st.session_state.get("idioma_previo", IDIOMA) != IDIOMA
st.session_state.idioma_previo = IDIOMA


def t(clave, **datos):
    """Interface text in the chosen language (with the {placeholders} filled in)."""
    texto = tx.TEXTOS[clave][IDIOMA]
    return texto.format(**datos) if datos else texto


def traducir(tabla, clave, defecto):
    return tabla[clave][IDIOMA] if clave in tabla else defecto


def entero(n):
    """32000 -> 32.000 (es), 32 000 (fr), 32,000 (en)."""
    s = f"{int(n):,}"
    return {"es": s.replace(",", "."), "fr": s.replace(",", " ")}.get(IDIOMA, s)


def decimal(x, cifras=1):
    s = f"{x:.{cifras}f}"
    return s if IDIOMA == "en" else s.replace(".", ",")


def porcentaje(x):
    return f"{decimal(x)}%" if IDIOMA == "en" else f"{decimal(x)} %"


# ======================================================================
# 3. HELPER FUNCTIONS
# ======================================================================

ARCHIVO_VERSION = {"realistic": "realista", "balanced": "equilibrado"}   # file name -> key of tx.VERSIONES


def version_base(ruta):
    """Version of a database in the data/ folder: "realista" or "equilibrado" (None if it is neither)."""
    return next((v for sufijo, v in ARCHIVO_VERSION.items() if sufijo in ruta.name), None)


def nombre_base(ruta):
    """Name of the database in the drop-down: Realistic or Balanced (in the chosen language)."""
    v = version_base(ruta)
    return tx.VERSIONES[v][IDIOMA] if v else ruta.name


def nombre_modelo(m):
    """Name of the model to show on the website. The `modelo` column of the data says "Smith 2004 v5 ...",
    where v5 is the version of the model file (model/smith_v5.cellml): the final model of the project."""
    m = str(m)
    for original, traducciones in tx.MODELO.items():
        m = m.replace(original, traducciones[IDIOMA])
    return m


# Readable names. If a column or cohort is not in texts.py, its name is shown as it is.
def nombre_cohorte(c):
    return traducir(tx.COHORTES, c, str(c).replace("_", " ").capitalize())


def nombre_etiqueta(e):
    return traducir(tx.ETIQUETAS, e, e.removeprefix("et_").replace("_", " ").capitalize())


def unidad(col):
    # the longest suffix first, so that _Lmin_m2 is not read as _Lmin
    for sufijo in sorted(tx.UNIDADES, key=len, reverse=True):
        if col.endswith(sufijo):
            return tx.UNIDADES[sufijo][IDIOMA]
    return ""


def nombre_variable(col, con_unidad=True):
    nombre = traducir(tx.VARIABLES, col, col)
    u = unidad(col)
    return f"{nombre} [{u}]" if con_unidad and u else nombre


def nombre_corto(col):
    """Short name for table headers: the abbreviation in brackets and the unit, e.g. "PAS [mmHg]"."""
    nombre = traducir(tx.VARIABLES, col, "")
    if "(" in nombre:
        sigla = nombre[nombre.rindex("(") + 1:nombre.rindex(")")]
    else:
        sigla = col
        for sufijo in SUFIJOS_CLINICOS:
            sigla = sigla.removesuffix(sufijo)
    u = unidad(col)
    return f"{sigla} [{u}]" if u else sigla


def nombre_grado(g):
    if pd.isna(g):
        return "—"
    g = str(g)
    if g.startswith("cuarto_"):
        return t("cuartil", n=g.removeprefix("cuarto_"))
    return traducir(tx.GRADOS, g, g.replace("_", " ").capitalize())


@st.cache_data
def cargar(origen, version=None):
    """Reads a CSV (file path or content of an uploaded file).
    `version` (modification date of the file) only serves to refresh the cache when
    the data change: without it, the website could keep showing an older database."""
    return pd.read_csv(io.BytesIO(origen) if isinstance(origen, bytes) else origen, low_memory=False)


def clasificar_columnas(df):
    """Splits the columns into labels, clinical variables, patient profile and model parameters."""
    etiquetas = [c for c in df.columns if c.startswith("et_")]
    numericas = df.select_dtypes("number").columns
    auxiliares = [c for c in numericas if c.startswith(("var_", "factor_"))]
    perfil = [c for c in PERFIL_NUMERICO if c in numericas]
    clinicas = [c for c in numericas
                if c.endswith(SUFIJOS_CLINICOS) and c not in NO_SON_CLINICAS and c not in auxiliares]
    parametros = [c for c in numericas
                  if c not in clinicas and c not in etiquetas and c not in auxiliares
                  and c not in perfil and c not in COLUMNAS_ESPECIALES]
    return etiquetas, clinicas, perfil, parametros


def rango_sanos(df, columnas):
    """Percentiles 5, 50 and 95 of the healthy cohort (None if there is no healthy cohort)."""
    sanos = df[df.cohorte == "sana"]
    if sanos.empty:
        return None
    return sanos[columnas].quantile([0.05, 0.5, 0.95]).T.set_axis(["p5", "mediana", "p95"], axis=1)


def alto_tabla(filas):
    """Height (px) so that a table shows all its rows without a scroll bar."""
    return 35 * (filas + 1) + 3


def estilo_grafica(fig, alto):
    fig.update_layout(height=alto, margin=dict(l=10, r=10, t=30, b=10),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(showgrid=True, gridwidth=1, zeroline=False)
    fig.update_yaxes(showgrid=False)
    return fig


# Drop-down menus with translated options. Streamlit keeps a widget (and the names of its options) as long as
# its key does not change, so when the language changes the options would stay in the previous language. That is why the key
# includes the language (the widget is created again) and the choice is stored separately ("_<nombre>") to recover it.
# Before creating the widget, the options that no longer exist are removed from the choice (e.g. a cohort that has been
# removed in the sidebar).
def _preparar(nombre, opciones, inicial, varias):
    clave = f"{nombre}_{IDIOMA}"
    if CAMBIO_DE_IDIOMA or clave not in st.session_state:   # the last choice, made in another language, is recovered
        actual = st.session_state.get("_" + nombre)
    else:
        actual = st.session_state[clave]
    if varias:
        st.session_state[clave] = [o for o in actual if o in opciones] if actual is not None else inicial
    else:
        st.session_state[clave] = actual if actual is not None and actual in opciones else inicial
    return clave


def elegir_una(lugar, nombre, etiqueta, opciones, inicial, **kw):
    clave = _preparar(nombre, opciones, inicial, varias=False)
    valor = lugar.selectbox(etiqueta, opciones, key=clave, **kw)
    st.session_state["_" + nombre] = valor
    return valor


def elegir_varias(lugar, nombre, etiqueta, opciones, inicial, **kw):
    clave = _preparar(nombre, opciones, list(inicial), varias=True)
    valor = lugar.multiselect(etiqueta, opciones, key=clave, **kw)
    st.session_state["_" + nombre] = valor
    return valor


# ======================================================================
# 4. HEADER (TITLE AND LANGUAGE SELECTOR) AND SIDEBAR
# ======================================================================

st.set_page_config(page_title=t("titulo_pestana"), page_icon="🫀", layout="wide")

# language selector in its own row, top right (so it also fits on narrow screens)
try:
    barra_idioma = st.container(horizontal=True, horizontal_alignment="right")
except TypeError:   # Streamlit versions without horizontal containers
    barra_idioma = st.container()
barra_idioma.segmented_control(t("idioma"), list(tx.IDIOMAS), format_func=tx.IDIOMAS.get, key="idioma",
                               label_visibility="collapsed")
st.query_params["lang"] = IDIOMA
st.title(t("titulo"))
st.caption(t("subtitulo"))

st.sidebar.title(t("titulo_barra"))

archivos = sorted(CARPETA_DATOS.glob(PATRON_ARCHIVOS), key=lambda p: "realistic" not in p.name)   # the realistic one first
subido = st.sidebar.file_uploader(t("subir_csv"), type="csv")

if subido is not None:
    origen, nombre_origen = subido.getvalue(), subido.name
    archivo_descarga = t("prefijo_descarga") + subido.name
elif archivos:
    elegido = elegir_una(st.sidebar, "base", t("base_de_datos"), archivos, archivos[0], format_func=nombre_base)
    st.sidebar.caption(t("explicacion_versiones"))
    origen, nombre_origen = elegido, t("version_de", nombre=nombre_base(elegido).lower())
    v = version_base(elegido)
    archivo_descarga = tx.ARCHIVO_DESCARGA[v][IDIOMA] if v else t("prefijo_descarga") + elegido.name
else:
    st.error(t("sin_archivos", patron=PATRON_ARCHIVOS, carpeta=CARPETA_DATOS))
    st.stop()

datos = cargar(origen, origen.stat().st_mtime if isinstance(origen, Path) else None)
faltan = {"id", "cohorte"} - set(datos.columns)
if faltan:
    st.error(t("faltan_columnas", columnas=", ".join(sorted(faltan))))
    st.stop()

ETIQUETAS, CLINICAS, PERFIL, PARAMETROS = clasificar_columnas(datos)

# Model: filter only if the CSV mixes several models (e.g. Smith and Heldt together); with only one,
# as in the v5 and v6 databases, a drop-down with a single option already chosen is useless: it is shown as text
if "modelo" in datos.columns:
    modelos = sorted(datos.modelo.dropna().unique())
    if len(modelos) > 1:
        elegidos = elegir_varias(st.sidebar, "modelos", t("modelo"), modelos, modelos, format_func=nombre_modelo)
        datos = datos[datos.modelo.isin(elegidos)]
    elif modelos:
        st.sidebar.markdown(f"**{t('modelo')}**  \n{nombre_modelo(modelos[0])}")

# The cohorts appear in the order of the file (healthy first)
todas_cohortes = list(dict.fromkeys(datos.cohorte))
cohortes = elegir_varias(st.sidebar, "cohortes", t("cohortes"), todas_cohortes, todas_cohortes,
                         format_func=nombre_cohorte)

if "n_enfermedades" in datos.columns:
    opciones_n = sorted(datos.n_enfermedades.unique())
    n_elegidos = st.sidebar.multiselect(t("numero_enfermedades"), opciones_n, default=opciones_n,
                                        key="n_enfermedades")
else:
    n_elegidos = None

filtro = datos.cohorte.isin(cohortes)
if n_elegidos is not None:
    filtro &= datos.n_enfermedades.isin(n_elegidos)

# Profile filters (only if the database has it, from v6 onwards)
if "sexo" in datos.columns:
    sexos = sorted(datos.sexo.dropna().unique())
    sexos_elegidos = elegir_varias(st.sidebar, "sexos", t("sexo"), sexos, sexos,
                                   format_func=lambda s: traducir(tx.SEXOS, s, s))
    filtro &= datos.sexo.isin(sexos_elegidos)
if "edad" in datos.columns:
    edad_min, edad_max = int(datos.edad.min()), int(-(-datos.edad.max() // 1))   # rounding up
    desde, hasta = st.sidebar.slider(t("edad_anios"), edad_min, edad_max, (edad_min, edad_max), key="edades")
    filtro &= datos.edad.between(desde, hasta)
df = datos[filtro]

# The reference range is always computed with all the healthy subjects, even if they are filtered out
REFERENCIA = rango_sanos(datos, CLINICAS + PARAMETROS)

st.sidebar.caption(t("seleccionados", n=entero(len(df)), total=entero(len(datos))) + "  \n"
                   + t("base_linea", nombre=nombre_origen))

if df.empty:
    st.warning(t("sin_pacientes"))
    st.stop()


# ======================================================================
# 5. TABS
# ======================================================================

COHORTE = t("cohorte")   # name of the cohort column in tables and plots

tab_resumen, tab_dist, tab_rel, tab_pac, tab_datos, tab_info = st.tabs(
    [t("tab_resumen"), t("tab_distribuciones"), t("tab_relaciones"), t("tab_paciente"), t("tab_datos"),
     t("tab_acerca")])

# ---------------------------------------------------------------- Summary
with tab_resumen:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(t("pacientes"), entero(len(df)))
    c2.metric(t("cohortes"), df.cohorte.nunique())
    c3.metric(t("enfermedades_etiquetas"), len(ETIQUETAS))
    if "n_enfermedades" in df.columns:
        c4.metric(t("con_dos_enfermedades"), entero((df.n_enfermedades >= 2).sum()))

    izq, der = st.columns([3, 2])

    with izq:
        st.subheader(t("cohortes"))
        cohortes_tabla = df.groupby("cohorte", sort=False).agg(**{t("pacientes"): ("id", "size")})
        if ETIQUETAS:
            # diseases of each cohort: the labels that all its patients have
            cohortes_tabla[t("enfermedades")] = [
                ", ".join(nombre_etiqueta(e) for e in ETIQUETAS if (grupo[e] == 1).all()) or t("ninguna")
                for _, grupo in df.groupby("cohorte", sort=False)]
        cohortes_tabla.index = cohortes_tabla.index.map(nombre_cohorte).rename(COHORTE)
        st.dataframe(cohortes_tabla, width="stretch", height=alto_tabla(len(cohortes_tabla)))

    with der:
        if ETIQUETAS:
            st.subheader(t("pacientes_cada_enfermedad"))
            st.caption(t("cuenta_en_las_dos"))
            por_etiqueta = (df[ETIQUETAS].sum().rename(index=nombre_etiqueta)
                            .sort_values(ascending=False).rename(t("pacientes")).to_frame())
            st.dataframe(por_etiqueta, width="stretch", height=alto_tabla(len(por_etiqueta)))

    # Clinical grades (e.g. HTN grade 1-3, moderate/severe stenosis). The severity quartiles
    # are only for sampling and are not shown here.
    if "grado" in df.columns:
        con_grado = df[df.grado.notna() & ~df.grado.astype(str).str.startswith("cuarto_")]
        if not con_grado.empty:
            st.subheader(t("grados_clinicos"))
            tabla = pd.crosstab(con_grado.cohorte.map(nombre_cohorte).rename(COHORTE),
                                con_grado.grado.astype(str))
            tabla = tabla[[g for g in ORDEN_GRADOS if g in tabla] + [g for g in tabla if g not in ORDEN_GRADOS]]
            pct = tabla.div(tabla.sum(axis=1), axis=0).mul(100)
            texto = tabla.astype(str) + " (" + pct.map(porcentaje) + ")"
            texto = texto.where(tabla > 0, "—")
            texto.columns = pd.Index([nombre_grado(g) for g in texto.columns], name=t("grado"))
            st.dataframe(texto, width="stretch")

    if "edad" in df.columns and "sexo" in df.columns:
        st.subheader(t("perfil_pacientes"))
        st.caption(t("perfil_fuentes"))
        grupos = df.groupby("cohorte", sort=False)
        perfil_tabla = pd.DataFrame({t("edad_media"): grupos.edad.mean(),
                                     t("mujeres_pct"): grupos.sexo.apply(lambda s: 100 * (s == "M").mean())})
        if "IMC" in df.columns:
            perfil_tabla[t("imc_medio")] = grupos.IMC.mean()
        for col, nombres in tx.PERFIL_SI_NO.items():
            if col in df.columns:
                perfil_tabla[f"{nombres[IDIOMA]} [%]"] = grupos[col].mean() * 100
        perfil_tabla.index = perfil_tabla.index.map(nombre_cohorte).rename(COHORTE)
        st.dataframe(perfil_tabla, width="stretch", height=alto_tabla(len(perfil_tabla)),
                     column_config={c: st.column_config.NumberColumn(format="%.1f") for c in perfil_tabla.columns})

    st.subheader(t("variables_clinicas_mediana"))
    st.caption(t("pasa_raton"))
    medianas = df.groupby("cohorte", sort=False)[CLINICAS].median()
    medianas.index = medianas.index.map(nombre_cohorte).rename(COHORTE)
    medianas.columns = [nombre_corto(c) for c in medianas.columns]
    st.dataframe(medianas, width="stretch", height=alto_tabla(len(medianas)),
                 column_config={nombre_corto(c): st.column_config.NumberColumn(
                     help=nombre_variable(c), format="%.1f") for c in CLINICAS})

# ---------------------------------------------------------------- Distributions
with tab_dist:
    st.subheader(t("como_se_reparte"))
    opciones = CLINICAS + PERFIL + PARAMETROS
    variable = elegir_una(st, "var_dist", t("variable"), opciones, opciones[0], format_func=nombre_variable)
    mostrar_puntos = st.checkbox(t("mostrar_puntos"), value=False, key="puntos")

    tabla = df[["id", "cohorte", variable]].dropna().copy()
    tabla[COHORTE] = tabla.cohorte.map(nombre_cohorte)
    orden = tabla.groupby(COHORTE)[variable].median().sort_values().index.tolist()

    fig = px.box(tabla, x=variable, y=COHORTE, orientation="h", hover_data=["id"],
                 points="all" if mostrar_puntos else "outliers",
                 category_orders={COHORTE: orden}, labels={variable: nombre_variable(variable)},
                 color_discrete_sequence=[COLOR_PRINCIPAL])
    fig.update_traces(marker=dict(size=5, opacity=0.5), line=dict(width=1.5))
    fig.update_xaxes(title=nombre_variable(variable))
    fig.update_yaxes(title=None)
    if REFERENCIA is not None and variable in REFERENCIA.index:
        p5, p95 = REFERENCIA.loc[variable, ["p5", "p95"]]
        fig.add_vrect(x0=p5, x1=p95, fillcolor=COLOR_BANDA_SANOS, line_width=0, layer="below",
                      annotation_text=t("banda_sanos"), annotation_position="top left")
    st.plotly_chart(estilo_grafica(fig, 80 + 40 * len(orden)), width="stretch")
    st.caption(t("explicacion_cajas"))

# ---------------------------------------------------------------- Relations
with tab_rel:
    st.subheader(t("relacion_dos_variables"))
    opciones = CLINICAS + PERFIL + PARAMETROS
    defecto_x = opciones.index("FE_pct") if "FE_pct" in opciones else 0
    defecto_y = opciones.index("PAI_mmHg") if "PAI_mmHg" in opciones else min(1, len(opciones) - 1)

    c1, c2 = st.columns(2)
    eje_x = elegir_una(c1, "eje_x", t("eje_horizontal"), opciones, opciones[defecto_x], format_func=nombre_variable)
    eje_y = elegir_una(c2, "eje_y", t("eje_vertical"), opciones, opciones[defecto_y], format_func=nombre_variable)

    presentes = list(dict.fromkeys(df.cohorte))
    defecto = [c for c in ["ic_fe_reducida", "ic_fe_conservada", "sana"] if c in presentes]
    destacadas = elegir_varias(st, "destacadas", t("cohortes_color"), presentes, defecto[:3], max_selections=3,
                               format_func=nombre_cohorte)

    fig = go.Figure()
    resto = df[~df.cohorte.isin(destacadas)]
    fig.add_trace(go.Scattergl(
        x=resto[eje_x], y=resto[eje_y], mode="markers", name=t("otras_cohortes"),
        marker=dict(size=6, color=COLOR_RESTO, opacity=0.35),
        customdata=resto[["id"]].assign(c=resto.cohorte.map(nombre_cohorte)).to_numpy(),
        hovertemplate="%{customdata[0]} (%{customdata[1]})<br>x = %{x:.1f}<br>y = %{y:.1f}<extra></extra>"))
    for cohorte, color in zip(destacadas, COLORES_DESTACADOS):
        sub = df[df.cohorte == cohorte]
        fig.add_trace(go.Scattergl(
            x=sub[eje_x], y=sub[eje_y], mode="markers", name=nombre_cohorte(cohorte),
            marker=dict(size=8, color=color, opacity=0.8, line=dict(width=1, color="white")),
            customdata=sub[["id"]].to_numpy(),
            hovertemplate="%{customdata[0]}<br>x = %{x:.1f}<br>y = %{y:.1f}<extra></extra>"))
    fig.update_xaxes(title=nombre_variable(eje_x))
    fig.update_yaxes(title=nombre_variable(eje_y), showgrid=True)
    st.plotly_chart(estilo_grafica(fig, 560), width="stretch")
    st.caption(t("ejemplo_relacion"))

# ---------------------------------------------------------------- Patient
with tab_pac:
    st.subheader(t("ficha_paciente"))
    c1, c2 = st.columns(2)
    cohortes_pac = list(dict.fromkeys(df.cohorte))
    cohorte_pac = elegir_una(c1, "cohorte_pac", COHORTE, cohortes_pac, cohortes_pac[0], format_func=nombre_cohorte)
    id_pac = c2.selectbox(t("paciente"), df.loc[df.cohorte == cohorte_pac, "id"].tolist(), key=f"id_pac_{cohorte_pac}")
    paciente = df[df.id == id_pac].iloc[0]

    enfermedades = [nombre_etiqueta(e) for e in ETIQUETAS if paciente[e] == 1]
    linea = f"{t('enfermedades_negrita')} {', '.join(enfermedades) if enfermedades else t('ninguna_sano')}"
    if "grado" in paciente.index and pd.notna(paciente.grado):
        linea += f"  ·  {t('grado_negrita')} {nombre_grado(paciente.grado)}"
    if "modelo" in paciente.index:
        linea += f"  ·  {t('modelo_negrita')} {nombre_modelo(paciente.modelo)}"
    st.markdown(linea)
    if "edad" in paciente.index and "sexo" in paciente.index:
        partes = [t("mujer_edad" if paciente.sexo == "M" else "hombre_edad", edad=f"{paciente.edad:.0f}")]
        if "altura_m" in paciente.index and "peso_kg" in paciente.index:
            texto = f"{decimal(paciente.altura_m, 2)} m, {paciente.peso_kg:.0f} kg"
            if "IMC" in paciente.index:
                texto += f" ({t('imc')} {decimal(paciente.IMC)}"
                if "categoria_IMC" in paciente.index:
                    texto += f", {traducir(tx.CATEGORIAS_IMC, paciente.categoria_IMC, paciente.categoria_IMC)}"
                texto += ")"
            partes.append(texto)
        factores = [nombres[IDIOMA].lower() for col, nombres in tx.PERFIL_SI_NO.items()
                    if col in paciente.index and bool(paciente[col])]
        partes.append(", ".join(factores) if factores else t("sin_factores"))
        st.markdown(f"{t('perfil_negrita')} " + "  ·  ".join(partes))

    VARIABLE, VALOR, UNIDAD, SANOS, ESTADO = (t("col_variable"), t("col_valor"), t("col_unidad"),
                                              t("col_sanos"), t("col_estado"))
    PARAMETRO, RELATIVO = t("col_parametro"), t("col_mediana_sanos")
    izq, der = st.columns(2)
    with izq:
        st.markdown(t("variables_clinicas"))
        filas = []
        for v in CLINICAS:
            fila = {VARIABLE: nombre_variable(v, con_unidad=False), VALOR: paciente[v], UNIDAD: unidad(v)}
            if REFERENCIA is not None:
                p5, p95 = REFERENCIA.loc[v, ["p5", "p95"]]
                fila[SANOS] = f"{decimal(p5)} – {decimal(p95)}"
                if pd.isna(paciente[v]):
                    fila[ESTADO] = "—"
                elif paciente[v] > p95:
                    fila[ESTADO] = t("alto")
                elif paciente[v] < p5:
                    fila[ESTADO] = t("bajo")
                else:
                    fila[ESTADO] = t("en_rango")
            filas.append(fila)
        st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch", height=alto_tabla(len(filas)),
                     column_config={VALOR: st.column_config.NumberColumn(format="%.1f")})

    with der:
        st.markdown(t("parametros_modelo"))
        filas = []
        for p in PARAMETROS:
            fila = {PARAMETRO: nombre_variable(p), VALOR: paciente[p]}
            if REFERENCIA is not None and REFERENCIA.loc[p, "mediana"] != 0:
                fila[RELATIVO] = paciente[p] / REFERENCIA.loc[p, "mediana"]
            filas.append(fila)
        st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch", height=alto_tabla(len(filas)),
                     column_config={VALOR: st.column_config.NumberColumn(format="%.4g"),
                                    RELATIVO: st.column_config.NumberColumn(format="%.2f")})
    st.caption(t("rango_referencia"))

# ---------------------------------------------------------------- Data
with tab_datos:
    st.subheader(t("tabla_seleccionados"))
    ver_todo = st.checkbox(t("mostrar_parametros"), value=False, key="ver_todo")
    columnas = list(df.columns) if ver_todo else (
        [c for c in ["id", "cohorte", "grado", "edad", "sexo", "IMC"] if c in df.columns] + ETIQUETAS + CLINICAS)
    st.dataframe(df[columnas], hide_index=True, width="stretch", height=500)
    st.download_button(t("descargar"), df.to_csv(index=False).encode("utf-8"),
                       file_name=archivo_descarga, mime="text/csv")

# ---------------------------------------------------------------- About
with tab_info:
    st.markdown(tx.ACERCA_DE[IDIOMA])
