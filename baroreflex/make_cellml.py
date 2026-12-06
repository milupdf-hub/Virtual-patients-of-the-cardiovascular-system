"""
make_cellml.py: creates model/smith_baroreflex.cellml from smith_chase_continuous.cellml
by adding the Ursino (1998) baroreflex. See baro_ursino.py for the explanation of the model.

The names of the parameters used by the scripts (heart_parameters/R_sys, lvf_calculator/E_es_lvf,
driver_function/period, ...) do not change: they are still the patient's baseline values, and the
reflex computes the effective values (R_sys_ef, E_es_lvf_ef, T...).
"""
import json, sys
from lxml import etree
from py2mathml import ecuacion, ode, math

ORIGEN, DESTINO, CALIB = sys.argv[1], sys.argv[2], sys.argv[3]
C = "http://www.cellml.org/cellml/1.0#"
NS = {"c": C, "m": "http://www.w3.org/1998/Math/MathML"}
cal = json.load(open(CALIB))

parser = etree.XMLParser(remove_blank_text=True)
doc = etree.parse(ORIGEN, parser)
modelo = doc.getroot()
modelo.set("name", "smith_2004_barorreflejo_ursino_1998")


def comp(nombre):
    return modelo.find(f"c:component[@name='{nombre}']", NS)


def var(componente, nombre):
    return componente.find(f"c:variable[@name='{nombre}']", NS)


def nueva_var(componente, nombre, unidades, valor=None, pub=None, priv=None):
    v = etree.SubElement(componente, f"{{{C}}}variable", name=nombre, units=unidades)
    if valor is not None:
        v.set("initial_value", repr(float(valor)))
    if pub:
        v.set("public_interface", pub)
    if priv:
        v.set("private_interface", priv)
    # the variables must come before the math block
    m = componente.find("m:math", NS)
    if m is not None:
        m.addprevious(v)
    return v


def poner_math(componente, *ecs):
    for m in componente.findall("m:math", NS):
        componente.remove(m)
    componente.append(etree.fromstring(math(*ecs)))


def nuevas_unidades(nombre, *partes):
    u = etree.Element(f"{{{C}}}units", name=nombre)
    for unidad, exp in partes:
        p = etree.SubElement(u, f"{{{C}}}unit", units=unidad)
        if exp != 1:
            p.set("exponent", str(exp))
    modelo.find("c:units", NS).addprevious(u)


nuevas_unidades("per_second", ("second", -1))
nuevas_unidades("kPa_per_second", ("kPa", 1), ("second", -1))
nuevas_unidades("second2", ("second", 2))

# ------------------------------------------------------------------ cardiac cycle with phase
d = comp("driver_function")
var(d, "period").set("public_interface", "out")
nueva_var(d, "T", "second", pub="in")
nueva_var(d, "phi", "dimensionless", valor=0.0)
# Systole that shortens with HR (Ursino 1998, Eq. 22): the width of the Gaussian is scaled with
# T_sys(T) / T_sys(T_sys_ref), with T_sys = T_sys0 - k_sys/T. sistole_fc = 0 disables the effect.
nueva_var(d, "sistole_fc", "dimensionless", valor=cal.get("parametros", {}).get("sistole_fc", 0.0))
nueva_var(d, "T_sys0", "second", valor=0.5)
nueva_var(d, "k_sys", "second2", valor=0.075)
nueva_var(d, "T_sys_ref", "second", valor=0.75)
nueva_var(d, "B_ef", "per_second2")
poner_math(d,
    ode("phi", "1/T"),
    ecuacion("tau", "(phi - floor(phi))*T"),
    ecuacion("B_ef", "B*(1 + sistole_fc*(((T_sys0 - k_sys/T_sys_ref)/(T_sys0 - k_sys/T))**2 - 1))"),
    ecuacion("e_t", "A*exp(-B_ef*(tau - C*T/period)**2)"))

# ------------------------------------------------------------------ effective systemic resistance
h = comp("heart_parameters")
nueva_var(h, "k_R", "dimensionless", pub="in")
nueva_var(h, "R_sys_ef", "kPa_second_per_mL", pub="out")
poner_math(h, ecuacion("R_sys_ef", "R_sys*k_R"))

# ------------------------------------------------------------------ effective contractility
for lado in ["l", "r"]:
    ven = comp(f"{'left' if lado == 'l' else 'right'}_ventricle")
    calc = comp(f"{lado}vf_calculator")
    k = f"k_E{lado}v"
    nueva_var(ven, k, "dimensionless", pub="in", priv="out")
    nueva_var(calc, k, "dimensionless", pub="in")
    nueva_var(calc, f"E_es_{lado}vf_ef", "kPa_per_mL", pub="out")
    poner_math(calc,
        ecuacion(f"E_es_{lado}vf_ef", f"E_es_{lado}vf*{k}"),
        ecuacion(f"P_es_{lado}vf", f"E_es_{lado}vf_ef*(V_{lado}vf - V_d_{lado}vf)"),
        ecuacion(f"P_ed_{lado}vf", f"P_0_{lado}vf*(exp(lambda_{lado}vf*(V_{lado}vf - V_0_{lado}vf)) - 1)"))

# ------------------------------------------------------------------ aorta: derivative of the pressure
a = comp("aorta")
nueva_var(a, "dV_ao_dt", "mL_per_second")
nueva_var(a, "dP_ao_dt", "kPa_per_second", pub="out")
poner_math(a,
    ecuacion("P_ao", "E_es_ao*(V_ao - V_d_ao)"),
    ecuacion("dV_ao_dt", "pw(Q_av < 0, -Q_sys, Q_av - Q_sys)"),
    ode("V_ao", "dV_ao_dt"),
    ecuacion("dP_ao_dt", "E_es_ao*dV_ao_dt"))

# ------------------------------------------------------------------ vena cava: unstressed volume
vc = comp("vena_cava")
v = var(vc, "V_d_vc")
del v.attrib["initial_value"]
v.set("public_interface", "in")

# ------------------------------------------------------------------ baroreflex component
b = etree.Element(f"{{{C}}}component", name="barorreflejo")
comp("flow").addnext(b)
P = [  # (name, units, value) parameters from Ursino 1998, Table 3
    ("P_n", "kPa", cal.get("P_n", 97.78)), ("k_a", "kPa", 11.758), ("f_min", "dimensionless", 2.52),
    ("f_max", "dimensionless", 47.78), ("tau_z", "second", 6.37), ("tau_p", "second", 2.076),
    ("f_es_inf", "dimensionless", 2.10), ("f_es_0", "dimensionless", 16.11),
    ("k_es", "dimensionless", 0.0675), ("f_es_min", "dimensionless", 2.66),
    ("f_ev_0", "dimensionless", 3.2), ("f_ev_inf", "dimensionless", 6.3),
    ("k_ev", "dimensionless", 7.06), ("f_cs_0", "dimensionless", 25.0),
    ("G_Elv", "kPa_per_mL", 0.475), ("tau_Elv", "second", 8.0), ("D_E", "second", 2.0), ("Elv_0", "kPa_per_mL", 2.392),
    ("G_Erv", "kPa_per_mL", 0.282), ("tau_Erv", "second", 8.0), ("Erv_0", "kPa_per_mL", 1.412),
    ("G_Rsp", "kPa_second_per_mL", 0.695), ("tau_Rsp", "second", 6.0), ("Rsp_0", "kPa_second_per_mL", 2.49),
    ("G_Rep", "kPa_second_per_mL", 0.53), ("tau_Rep", "second", 6.0), ("Rep_0", "kPa_second_per_mL", 0.78),
    ("G_Vusv", "mL", -265.4), ("tau_Vusv", "second", 20.0), ("D_V", "second", 5.0), ("Vusv_0", "mL", 1435.4),
    ("G_Vuev", "mL", -132.5), ("tau_Vuev", "second", 20.0), ("Vuev_0", "mL", 1537.0),
    ("G_Ts", "second", -0.13), ("tau_Ts", "second", 2.0), ("T_0", "second", 0.58),
    ("G_Tv", "second", 0.09), ("tau_Tv", "second", 1.5), ("D_Tv", "second", 0.2),
    ("R_sa", "kPa_second_per_mL", 0.06), ("R_sv", "kPa_second_per_mL", 0.038), ("R_ev", "kPa_second_per_mL", 0.016),
    # switches (1 = mechanism active) for the sensitivity analysis
    ("on_E", "dimensionless", 1.0), ("on_R", "dimensionless", 1.0), ("on_V", "dimensionless", 1.0), ("on_T", "dimensionless", 1.0),
    # reference values at rest (calibration with the patient's pulsatile pressure)
    ("Elv_ref", "kPa_per_mL", cal["ref_Elv"]), ("Erv_ref", "kPa_per_mL", cal["ref_Erv"]),
    ("Rtot_ref", "kPa_second_per_mL", cal["ref_Rtot"]), ("Vu_ref", "mL", cal["ref_Vu"]), ("T_ref", "second", cal["ref_T"]),
]
for n_, u_, v_ in P:
    nueva_var(b, n_, u_, v_)
for n_, u_ in [("time", "second"), ("P_ao", "kPa"), ("dP_ao_dt", "kPa_per_second"), ("period", "second")]:
    nueva_var(b, n_, u_, pub="in")
ESTADOS = [("P_t", "kPa"), ("z_es2", "dimensionless"), ("z_es5", "dimensionless"), ("z_ev", "dimensionless"),
           ("d_Elv", "kPa_per_mL"), ("d_Erv", "kPa_per_mL"), ("d_Rsp", "kPa_second_per_mL"),
           ("d_Rep", "kPa_second_per_mL"), ("d_Vusv", "mL"), ("d_Vuev", "mL"), ("d_Ts", "second"), ("d_Tv", "second")]
for n_, u_ in ESTADOS:
    nueva_var(b, n_, u_, cal[n_])
for n_, u_ in [("f_cs", "dimensionless"), ("f_es", "dimensionless"), ("f_ev", "dimensionless"),
               ("s_Elv", "kPa_per_mL"), ("s_Erv", "kPa_per_mL"), ("s_Rsp", "kPa_second_per_mL"),
               ("s_Rep", "kPa_second_per_mL"), ("s_Vusv", "mL"), ("s_Vuev", "mL"), ("s_Ts", "second"),
               ("Rtot", "kPa_second_per_mL")]:
    nueva_var(b, n_, u_)
for n_, u_ in [("T", "second"), ("k_R", "dimensionless"), ("k_Elv", "dimensionless"),
               ("k_Erv", "dimensionless"), ("dVu", "mL")]:
    nueva_var(b, n_, u_, pub="out")


def sig(G, z):
    """Eq. 35: G*ln(f - f_es_min + 1) if f >= f_es_min, 0 otherwise."""
    return f"pw({z} >= f_es_min, {G}*ln({z} - f_es_min + 1), 0)"


poner_math(b,
    # afferent pathway (Eqs. 30-31)
    ode("P_t", "(P_ao + tau_z*dP_ao_dt - P_t)/tau_p"),
    ecuacion("f_cs", "(f_min + f_max*exp((P_t - P_n)/k_a))/(1 + exp((P_t - P_n)/k_a))"),
    # efferent pathways (Eqs. 33-34)
    ecuacion("f_es", "f_es_inf + (f_es_0 - f_es_inf)*exp(-k_es*f_cs)"),
    ecuacion("f_ev", "(f_ev_0 + f_ev_inf*exp((f_cs - f_cs_0)/k_ev))/(1 + exp((f_cs - f_cs_0)/k_ev))"),
    # pure delays approximated with a first-order filter
    ode("z_es2", "(f_es - z_es2)/D_E"),
    ode("z_es5", "(f_es - z_es5)/D_V"),
    ode("z_ev", "(f_ev - z_ev)/D_Tv"),
    # effectors (Eqs. 35-41)
    ecuacion("s_Elv", sig("G_Elv", "z_es2")), ode("d_Elv", "(s_Elv - d_Elv)/tau_Elv"),
    ecuacion("s_Erv", sig("G_Erv", "z_es2")), ode("d_Erv", "(s_Erv - d_Erv)/tau_Erv"),
    ecuacion("s_Rsp", sig("G_Rsp", "z_es2")), ode("d_Rsp", "(s_Rsp - d_Rsp)/tau_Rsp"),
    ecuacion("s_Rep", sig("G_Rep", "z_es2")), ode("d_Rep", "(s_Rep - d_Rep)/tau_Rep"),
    ecuacion("s_Vusv", sig("G_Vusv", "z_es5")), ode("d_Vusv", "(s_Vusv - d_Vusv)/tau_Vusv"),
    ecuacion("s_Vuev", sig("G_Vuev", "z_es5")), ode("d_Vuev", "(s_Vuev - d_Vuev)/tau_Vuev"),
    ecuacion("s_Ts", sig("G_Ts", "z_es2")), ode("d_Ts", "(s_Ts - d_Ts)/tau_Ts"),
    ode("d_Tv", "(G_Tv*z_ev - d_Tv)/tau_Tv"),
    # transfer to Smith: relative factors with respect to rest
    ecuacion("Rtot", "R_sa + 1/(1/(Rsp_0 + d_Rsp + R_sv) + 1/(Rep_0 + d_Rep + R_ev))"),
    ecuacion("k_R", "1 + on_R*(Rtot/Rtot_ref - 1)"),
    ecuacion("k_Elv", "1 + on_E*((Elv_0 + d_Elv)/Elv_ref - 1)"),
    ecuacion("k_Erv", "1 + on_E*((Erv_0 + d_Erv)/Erv_ref - 1)"),
    ecuacion("T", "period*(1 + on_T*((T_0 + d_Ts + d_Tv)/T_ref - 1))"),
    ecuacion("dVu", "on_V*(Vusv_0 + d_Vusv + Vuev_0 + d_Vuev - Vu_ref)"),
)

# ------------------------------------------------------------------ connections
for con in modelo.findall("c:connection", NS):
    mc = con.find("c:map_components", NS)
    par = (mc.get("component_1"), mc.get("component_2"))
    for mv in con.findall("c:map_variables", NS):
        if par[0] == "heart_parameters" and mv.get("variable_1") == "R_sys":
            mv.set("variable_1", "R_sys_ef")
        for lado, ven in [("l", "left_ventricle"), ("r", "right_ventricle")]:
            if par == (ven, f"{lado}vf_calculator") and mv.get("variable_2") == f"E_es_{lado}vf":
                mv.set("variable_2", f"E_es_{lado}vf_ef")
    for lado, ven in [("l", "left_ventricle"), ("r", "right_ventricle")]:
        if par == (ven, f"{lado}vf_calculator"):
            etree.SubElement(con, f"{{{C}}}map_variables", variable_1=f"k_E{lado}v", variable_2=f"k_E{lado}v")


def conectar(c1, c2, *pares):
    con = etree.SubElement(modelo, f"{{{C}}}connection")
    etree.SubElement(con, f"{{{C}}}map_components", component_1=c1, component_2=c2)
    for v1, v2 in pares:
        etree.SubElement(con, f"{{{C}}}map_variables", variable_1=v1, variable_2=v2)


conectar("environment", "barorreflejo", ("time", "time"))
conectar("aorta", "barorreflejo", ("P_ao", "P_ao"), ("dP_ao_dt", "dP_ao_dt"))
conectar("driver_function", "barorreflejo", ("period", "period"), ("T", "T"))
conectar("heart_parameters", "barorreflejo", ("k_R", "k_R"))
conectar("left_ventricle", "barorreflejo", ("k_Elv", "k_Elv"))
conectar("right_ventricle", "barorreflejo", ("k_Erv", "k_Erv"))
conectar("vena_cava", "barorreflejo", ("V_d_vc", "dVu"))

# ------------------------------------------------------------------ nominal values (v5 model)
DONDE = {"R_sys": "heart_parameters", "R_pul": "heart_parameters", "E_es_pu": "pulmonary_vein",
         "E_es_vc": "vena_cava", "P_0_lvf": "lvf_calculator", "P_0_rvf": "rvf_calculator",
         "V_lv": "left_ventricle", "V_rv": "right_ventricle", "V_pa": "pulmonary_artery",
         "V_pu": "pulmonary_vein", "V_ao": "aorta", "V_vc": "vena_cava",
         "Q_mt": "flow", "Q_av": "flow", "Q_tc": "flow", "Q_pv": "flow"}
for k, val in {**cal.get("parametros", {}), **cal.get("estado_smith", {})}.items():
    if k in DONDE:
        var(comp(DONDE[k]), k).set("initial_value", repr(float(val)))

etree.indent(doc, space="   ")
doc.write(DESTINO, xml_declaration=True, encoding="utf-8", pretty_print=True)
print("escrito", DESTINO)
