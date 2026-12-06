"""
texts.py: all the texts of the exploration website (web/app.py) in Spanish, French and English.

Each entry has the three translations: {"es": ..., "fr": ..., "en": ...}. To add a language,
just add its key in IDIOMAS and in each entry (comprobar_textos() warns if one is missing).
Texts with {nombre} are filled in with .format().
"""

IDIOMAS = {"es": "Español", "fr": "Français", "en": "English"}

# ---------------------------------------------------------------- interface texts
TEXTOS = {
    # header and sidebar
    "titulo_pestana": {"es": "Pacientes virtuales v6", "fr": "Patients virtuels v6", "en": "Virtual patients v6"},
    "titulo_barra": {"es": "🫀 Pacientes virtuales", "fr": "🫀 Patients virtuels", "en": "🫀 Virtual patients"},
    "idioma": {"es": "Idioma", "fr": "Langue", "en": "Language"},
    "subir_csv": {"es": "…o sube otra base de datos (CSV)", "fr": "…ou charge une autre base de données (CSV)",
                  "en": "…or upload another database (CSV)"},
    "base_de_datos": {"es": "Base de datos", "fr": "Base de données", "en": "Database"},
    "explicacion_versiones": {
        "es": "**Realista:** los grados de hipertensión y de estenosis aórtica tienen las proporciones de la "
              "población (solo un 3,5 % de hipertensos de grado 3); sirve para evaluar algoritmos y describir los "
              "datos.  \n**Equilibrada:** el mismo número de pacientes en cada grado de esas dos enfermedades, "
              "para entrenar algoritmos.  \nEl resto de cohortes es idéntico en las dos versiones: no conviene "
              "juntarlas.",
        "fr": "**Réaliste :** les grades de l'hypertension et du rétrécissement aortique suivent les proportions "
              "de la population (seulement 3,5 % d'hypertendus de grade 3) ; pour évaluer des algorithmes et "
              "décrire les données.  \n**Équilibrée :** le même nombre de patients dans chaque grade de ces deux "
              "maladies, pour entraîner des algorithmes.  \nLes autres cohortes sont identiques dans les deux "
              "versions : il vaut mieux ne pas les fusionner.",
        "en": "**Realistic:** hypertension and aortic stenosis grades follow the proportions of the population "
              "(only 3.5% of grade 3 hypertension); use it to evaluate algorithms and describe the data.  \n"
              "**Balanced:** the same number of patients in each grade of those two diseases, to train "
              "algorithms.  \nAll other cohorts are identical in both versions: do not merge them."},
    "version_de": {"es": "versión {nombre}", "fr": "version {nombre}", "en": "{nombre} version"},
    "sin_archivos": {"es": "No se encontró ningún archivo {patron} en {carpeta}. Copia allí las bases de datos o "
                           "sube un CSV en la barra lateral.",
                     "fr": "Aucun fichier {patron} dans {carpeta}. Copiez-y les bases de données ou chargez un CSV "
                           "dans la barre latérale.",
                     "en": "No {patron} file found in {carpeta}. Copy the databases there or upload a CSV in the "
                           "sidebar."},
    "faltan_columnas": {"es": "Al archivo le faltan las columnas obligatorias: {columnas}",
                        "fr": "Il manque au fichier les colonnes obligatoires : {columnas}",
                        "en": "The file is missing the required columns: {columnas}"},
    "modelo": {"es": "Modelo", "fr": "Modèle", "en": "Model"},
    "cohortes": {"es": "Cohortes", "fr": "Cohortes", "en": "Cohorts"},
    "numero_enfermedades": {"es": "Número de enfermedades", "fr": "Nombre de maladies", "en": "Number of diseases"},
    "sexo": {"es": "Sexo", "fr": "Sexe", "en": "Sex"},
    "edad_anios": {"es": "Edad (años)", "fr": "Âge (ans)", "en": "Age (years)"},
    "seleccionados": {"es": "**{n}** de {total} pacientes seleccionados",
                      "fr": "**{n}** patients sélectionnés sur {total}",
                      "en": "**{n}** of {total} patients selected"},
    "base_linea": {"es": "Base: {nombre}", "fr": "Base : {nombre}", "en": "Database: {nombre}"},
    "sin_pacientes": {"es": "Ningún paciente cumple los filtros de la barra lateral.",
                      "fr": "Aucun patient ne correspond aux filtres de la barre latérale.",
                      "en": "No patient matches the sidebar filters."},
    # title and tabs
    "titulo": {"es": "Base de datos de pacientes virtuales (v6, versión final)",
               "fr": "Base de données de patients virtuels (v6, version finale)",
               "en": "Virtual patient database (v6, final version)"},
    "subtitulo": {"es": "Generados con el modelo cardiovascular de Smith et al. (2004). Datos sintéticos: no "
                        "corresponden a personas reales.",
                  "fr": "Générés avec le modèle cardiovasculaire de Smith et al. (2004). Données synthétiques : "
                        "elles ne correspondent à aucune personne réelle.",
                  "en": "Generated with the cardiovascular model of Smith et al. (2004). Synthetic data: they do "
                        "not correspond to real people."},
    "tab_resumen": {"es": "Resumen", "fr": "Résumé", "en": "Summary"},
    "tab_distribuciones": {"es": "Distribuciones", "fr": "Distributions", "en": "Distributions"},
    "tab_relaciones": {"es": "Relaciones", "fr": "Relations", "en": "Relationships"},
    "tab_paciente": {"es": "Paciente", "fr": "Patient", "en": "Patient"},
    "tab_datos": {"es": "Datos", "fr": "Données", "en": "Data"},
    "tab_acerca": {"es": "Acerca de", "fr": "À propos", "en": "About"},
    # summary
    "pacientes": {"es": "Pacientes", "fr": "Patients", "en": "Patients"},
    "enfermedades_etiquetas": {"es": "Enfermedades (etiquetas)", "fr": "Maladies (étiquettes)",
                               "en": "Diseases (labels)"},
    "con_dos_enfermedades": {"es": "Con dos enfermedades", "fr": "Avec deux maladies", "en": "With two diseases"},
    "cohorte": {"es": "Cohorte", "fr": "Cohorte", "en": "Cohort"},
    "enfermedades": {"es": "Enfermedades", "fr": "Maladies", "en": "Diseases"},
    "ninguna": {"es": "ninguna", "fr": "aucune", "en": "none"},
    "pacientes_cada_enfermedad": {"es": "Pacientes con cada enfermedad", "fr": "Patients avec chaque maladie",
                                  "en": "Patients with each disease"},
    "cuenta_en_las_dos": {"es": "Un paciente con dos enfermedades cuenta en las dos.",
                          "fr": "Un patient avec deux maladies compte dans les deux.",
                          "en": "A patient with two diseases counts in both."},
    "grados_clinicos": {"es": "Grados clínicos", "fr": "Grades cliniques", "en": "Clinical grades"},
    "grado": {"es": "Grado", "fr": "Grade", "en": "Grade"},
    "perfil_pacientes": {"es": "Perfil de los pacientes (cada cohorte)", "fr": "Profil des patients (chaque cohorte)",
                         "en": "Patient profile (each cohort)"},
    "perfil_fuentes": {"es": "La edad y el sexo de cada enfermedad salen de registros clínicos; los factores de "
                             "riesgo, de la población española (fuentes en docs/references.md, sección 8).",
                       "fr": "L'âge et le sexe de chaque maladie viennent de registres cliniques ; les facteurs de "
                             "risque, de la population espagnole (sources dans docs/references.md, section 8).",
                       "en": "Age and sex for each disease come from clinical registries; risk factors, from the "
                             "Spanish population (sources in docs/references.md, section 8)."},
    "edad_media": {"es": "Edad media [años]", "fr": "Âge moyen [ans]", "en": "Mean age [years]"},
    "mujeres_pct": {"es": "Mujeres [%]", "fr": "Femmes [%]", "en": "Women [%]"},
    "imc_medio": {"es": "IMC medio [kg/m²]", "fr": "IMC moyen [kg/m²]", "en": "Mean BMI [kg/m²]"},
    "variables_clinicas_mediana": {"es": "Variables clínicas (mediana de cada cohorte)",
                                   "fr": "Variables cliniques (médiane de chaque cohorte)",
                                   "en": "Clinical variables (median of each cohort)"},
    "pasa_raton": {"es": "Pasa el ratón por encima de una cabecera para ver el nombre completo de la variable.",
                   "fr": "Passez la souris sur un en-tête pour voir le nom complet de la variable.",
                   "en": "Hover over a column header to see the full name of the variable."},
    # distributions
    "como_se_reparte": {"es": "¿Cómo se reparte una variable en cada cohorte?",
                        "fr": "Comment une variable se répartit-elle dans chaque cohorte ?",
                        "en": "How is a variable distributed in each cohort?"},
    "variable": {"es": "Variable", "fr": "Variable", "en": "Variable"},
    "mostrar_puntos": {"es": "Mostrar todos los pacientes (puntos)", "fr": "Afficher tous les patients (points)",
                       "en": "Show every patient (points)"},
    "banda_sanos": {"es": "sanos p5–p95", "fr": "sains p5–p95", "en": "healthy p5–p95"},
    "explicacion_cajas": {"es": "Caja: 50 % central de los pacientes; línea: mediana. Banda gris: valores entre el "
                                "percentil 5 y el 95 de los pacientes sanos.",
                          "fr": "Boîte : 50 % central des patients ; trait : médiane. Bande grise : valeurs entre "
                                "le 5e et le 95e centile des patients sains.",
                          "en": "Box: middle 50% of patients; line: median. Grey band: values between the 5th and "
                                "95th percentiles of healthy patients."},
    # relations
    "relacion_dos_variables": {"es": "Relación entre dos variables", "fr": "Relation entre deux variables",
                               "en": "Relationship between two variables"},
    "eje_horizontal": {"es": "Eje horizontal", "fr": "Axe horizontal", "en": "Horizontal axis"},
    "eje_vertical": {"es": "Eje vertical", "fr": "Axe vertical", "en": "Vertical axis"},
    "cohortes_color": {"es": "Cohortes en color (máximo 3; el resto en gris)",
                       "fr": "Cohortes en couleur (3 au maximum ; les autres en gris)",
                       "en": "Cohorts in colour (up to 3; the rest in grey)"},
    "otras_cohortes": {"es": "Otras cohortes", "fr": "Autres cohortes", "en": "Other cohorts"},
    "ejemplo_relacion": {"es": "Ejemplo: con FE frente a PAI se separan la IC con FE reducida (FE baja) y la IC con "
                               "FE conservada (FE normal, presión de llenado alta).",
                         "fr": "Exemple : avec la FE en fonction de la POG, on sépare l'IC à FE réduite (FE basse) "
                               "et l'IC à FE préservée (FE normale, pression de remplissage élevée).",
                         "en": "Example: plotting EF against LAP separates HF with reduced EF (low EF) from HF "
                               "with preserved EF (normal EF, high filling pressure)."},
    # patient
    "ficha_paciente": {"es": "Ficha de un paciente", "fr": "Fiche d'un patient", "en": "Patient record"},
    "paciente": {"es": "Paciente", "fr": "Patient", "en": "Patient"},
    "enfermedades_negrita": {"es": "**Enfermedades:**", "fr": "**Maladies :**", "en": "**Diseases:**"},
    "ninguna_sano": {"es": "ninguna (sano)", "fr": "aucune (sain)", "en": "none (healthy)"},
    "grado_negrita": {"es": "**Grado:**", "fr": "**Grade :**", "en": "**Grade:**"},
    "modelo_negrita": {"es": "**Modelo:**", "fr": "**Modèle :**", "en": "**Model:**"},
    "perfil_negrita": {"es": "**Perfil:**", "fr": "**Profil :**", "en": "**Profile:**"},
    "hombre_edad": {"es": "Hombre, {edad} años", "fr": "Homme, {edad} ans", "en": "Man, {edad} years old"},
    "mujer_edad": {"es": "Mujer, {edad} años", "fr": "Femme, {edad} ans", "en": "Woman, {edad} years old"},
    "imc": {"es": "IMC", "fr": "IMC", "en": "BMI"},
    "sin_factores": {"es": "sin factores de riesgo", "fr": "sans facteur de risque", "en": "no risk factors"},
    "variables_clinicas": {"es": "**Variables clínicas**", "fr": "**Variables cliniques**",
                           "en": "**Clinical variables**"},
    "col_variable": {"es": "Variable", "fr": "Variable", "en": "Variable"},
    "col_valor": {"es": "Valor", "fr": "Valeur", "en": "Value"},
    "col_unidad": {"es": "Unidad", "fr": "Unité", "en": "Unit"},
    "col_sanos": {"es": "Sanos p5–p95", "fr": "Sains p5–p95", "en": "Healthy p5–p95"},
    "col_estado": {"es": "Estado", "fr": "État", "en": "Status"},
    "alto": {"es": "▲ alto", "fr": "▲ élevé", "en": "▲ high"},
    "bajo": {"es": "▼ bajo", "fr": "▼ bas", "en": "▼ low"},
    "en_rango": {"es": "en rango", "fr": "dans la plage", "en": "in range"},
    "parametros_modelo": {"es": "**Parámetros del modelo** (las causas)", "fr": "**Paramètres du modèle** (les causes)",
                          "en": "**Model parameters** (the causes)"},
    "col_parametro": {"es": "Parámetro", "fr": "Paramètre", "en": "Parameter"},
    "col_mediana_sanos": {"es": "× mediana de sanos", "fr": "× médiane des sains", "en": "× healthy median"},
    "rango_referencia": {"es": "El rango de referencia es el de los pacientes sanos de esta base de datos "
                               "(percentiles 5 y 95), no un valor clínico normal.",
                         "fr": "La plage de référence est celle des patients sains de cette base de données "
                               "(5e et 95e centiles), pas une valeur clinique normale.",
                         "en": "The reference range is that of the healthy patients in this database (5th and "
                               "95th percentiles), not a clinical normal value."},
    # data
    "tabla_seleccionados": {"es": "Tabla de pacientes seleccionados", "fr": "Tableau des patients sélectionnés",
                            "en": "Table of selected patients"},
    "mostrar_parametros": {"es": "Mostrar también los parámetros y columnas auxiliares",
                           "fr": "Afficher aussi les paramètres et les colonnes auxiliaires",
                           "en": "Also show the parameters and auxiliary columns"},
    "descargar": {"es": "⬇️ Descargar los pacientes seleccionados (CSV, todas las columnas)",
                  "fr": "⬇️ Télécharger les patients sélectionnés (CSV, toutes les colonnes)",
                  "en": "⬇️ Download the selected patients (CSV, all columns)"},
    "prefijo_descarga": {"es": "seleccion_", "fr": "selection_", "en": "selection_"},
    "cuartil": {"es": "Cuartil de gravedad {n} de 4", "fr": "Quartile de gravité {n} sur 4",
                "en": "Severity quartile {n} of 4"},
}

# ---------------------------------------------------------------- names of things in the data
VERSIONES = {   # name of each database version in the drop-down and name of the downloaded file
    "realista": {"es": "Realista", "fr": "Réaliste", "en": "Realistic"},
    "equilibrado": {"es": "Equilibrada", "fr": "Équilibrée", "en": "Balanced"},
}
ARCHIVO_DESCARGA = {
    "realista": {"es": "seleccion_realista.csv", "fr": "selection_realiste.csv", "en": "selection_realistic.csv"},
    "equilibrado": {"es": "seleccion_equilibrada.csv", "fr": "selection_equilibree.csv",
                    "en": "selection_balanced.csv"},
}

MODELO = {   # the "modelo" column of the data says "Smith 2004 v5 + barorreflejo (Ursino 1998) + perfil ... (v6)"
    "Smith 2004 v5 + barorreflejo (Ursino 1998)": {
        "es": "Modelo final (Smith 2004 + barorreflejo de Ursino 1998)",
        "fr": "Modèle final (Smith 2004 + baroréflexe d'Ursino 1998)",
        "en": "Final model (Smith 2004 + Ursino 1998 baroreflex)"},
    " + perfil del paciente (v6)": {"es": " + perfil del paciente (v6)", "fr": " + profil du patient (v6)",
                                    "en": " + patient profile (v6)"},
}

COHORTES = {
    "sana": {"es": "Sanos", "fr": "Sains", "en": "Healthy"},
    "hipertension": {"es": "Hipertensión", "fr": "Hypertension", "en": "Hypertension"},
    "ic_fe_reducida": {"es": "IC con FE reducida", "fr": "IC à FE réduite", "en": "HF with reduced EF"},
    "ic_fe_conservada": {"es": "IC con FE conservada", "fr": "IC à FE préservée", "en": "HF with preserved EF"},
    "ic_derecha": {"es": "IC derecha", "fr": "IC droite", "en": "Right HF"},
    "hipertension_pulmonar": {"es": "Hipertensión pulmonar", "fr": "Hypertension pulmonaire",
                              "en": "Pulmonary hypertension"},
    "estenosis_aortica": {"es": "Estenosis aórtica", "fr": "Rétrécissement aortique", "en": "Aortic stenosis"},
    "shock_cardiogenico": {"es": "Shock cardiogénico", "fr": "Choc cardiogénique", "en": "Cardiogenic shock"},
    "shock_distributivo": {"es": "Shock distributivo", "fr": "Choc distributif", "en": "Distributive shock"},
    "hipovolemia": {"es": "Hipovolemia", "fr": "Hypovolémie", "en": "Hypovolaemia"},
    "hemorragia_compensada": {"es": "Hemorragia compensada", "fr": "Hémorragie compensée",
                              "en": "Compensated haemorrhage"},
    "shock_hemorragico": {"es": "Shock hemorrágico", "fr": "Choc hémorragique", "en": "Haemorrhagic shock"},
    "estenosis_mitral": {"es": "Estenosis mitral", "fr": "Rétrécissement mitral", "en": "Mitral stenosis"},
    "hta_icfep": {"es": "HTA + ICFEp", "fr": "HTA + ICFEp", "en": "HTN + HFpEF"},
    "hta_estenosis_aortica": {"es": "HTA + estenosis aórtica", "fr": "HTA + rétrécissement aortique",
                              "en": "HTN + aortic stenosis"},
    "hta_icfer": {"es": "HTA + ICFEr", "fr": "HTA + ICFEr", "en": "HTN + HFrEF"},
    "ic_biventricular": {"es": "IC biventricular", "fr": "IC biventriculaire", "en": "Biventricular HF"},
}

ETIQUETAS = {
    "et_hta": {"es": "Hipertensión", "fr": "Hypertension", "en": "Hypertension"},
    "et_icfer": {"es": "IC con FE reducida", "fr": "IC à FE réduite", "en": "HF with reduced EF"},
    "et_icfep": {"es": "IC con FE conservada", "fr": "IC à FE préservée", "en": "HF with preserved EF"},
    "et_ic_derecha": {"es": "IC derecha", "fr": "IC droite", "en": "Right HF"},
    "et_htp": {"es": "Hipertensión pulmonar", "fr": "Hypertension pulmonaire", "en": "Pulmonary hypertension"},
    "et_estenosis_aortica": {"es": "Estenosis aórtica", "fr": "Rétrécissement aortique", "en": "Aortic stenosis"},
    "et_shock_cardiogenico": {"es": "Shock cardiogénico", "fr": "Choc cardiogénique", "en": "Cardiogenic shock"},
    "et_shock_distributivo": {"es": "Shock distributivo", "fr": "Choc distributif", "en": "Distributive shock"},
    "et_hipovolemia": {"es": "Hipovolemia (hemorragia compensada)", "fr": "Hypovolémie (hémorragie compensée)",
                       "en": "Hypovolaemia (compensated haemorrhage)"},
    "et_shock_hipovolemico": {"es": "Shock hipovolémico", "fr": "Choc hypovolémique", "en": "Hypovolaemic shock"},
    "et_estenosis_mitral": {"es": "Estenosis mitral", "fr": "Rétrécissement mitral", "en": "Mitral stenosis"},
}

# The abbreviation in brackets is the one used in the short table headers
VARIABLES = {
    "PAS_mmHg": {"es": "Presión arterial sistólica (PAS)", "fr": "Pression artérielle systolique (PAS)",
                 "en": "Systolic blood pressure (SBP)"},
    "PAD_mmHg": {"es": "Presión arterial diastólica (PAD)", "fr": "Pression artérielle diastolique (PAD)",
                 "en": "Diastolic blood pressure (DBP)"},
    "PAM_mmHg": {"es": "Presión arterial media (PAM)", "fr": "Pression artérielle moyenne (PAM)",
                 "en": "Mean arterial pressure (MAP)"},
    "FC_lpm": {"es": "Frecuencia cardíaca (FC)", "fr": "Fréquence cardiaque (FC)", "en": "Heart rate (HR)"},
    "EDV_mL": {"es": "Volumen telediastólico del VI (EDV)", "fr": "Volume télédiastolique du VG (VTD)",
               "en": "LV end-diastolic volume (EDV)"},
    "ESV_mL": {"es": "Volumen telesistólico del VI (ESV)", "fr": "Volume télésystolique du VG (VTS)",
               "en": "LV end-systolic volume (ESV)"},
    "VS_mL": {"es": "Volumen sistólico (VS)", "fr": "Volume d'éjection systolique (VES)", "en": "Stroke volume (SV)"},
    "FE_pct": {"es": "Fracción de eyección (FE)", "fr": "Fraction d'éjection (FE)", "en": "Ejection fraction (EF)"},
    "GC_Lmin": {"es": "Gasto cardíaco (GC)", "fr": "Débit cardiaque (DC)", "en": "Cardiac output (CO)"},
    "IC_Lmin_m2": {"es": "Índice cardíaco (IC)", "fr": "Index cardiaque (IC)", "en": "Cardiac index (CI)"},
    "PVC_mmHg": {"es": "Presión venosa central (PVC)", "fr": "Pression veineuse centrale (PVC)",
                 "en": "Central venous pressure (CVP)"},
    "PAPs_mmHg": {"es": "Presión arterial pulmonar sistólica (PAPs)", "fr": "Pression artérielle pulmonaire systolique (PAPs)",
                  "en": "Pulmonary artery systolic pressure (PASP)"},
    "PAPd_mmHg": {"es": "Presión arterial pulmonar diastólica (PAPd)", "fr": "Pression artérielle pulmonaire diastolique (PAPd)",
                  "en": "Pulmonary artery diastolic pressure (PADP)"},
    "PAPm_mmHg": {"es": "Presión arterial pulmonar media (PAPm)", "fr": "Pression artérielle pulmonaire moyenne (PAPm)",
                  "en": "Mean pulmonary artery pressure (mPAP)"},
    "PAI_mmHg": {"es": "Presión de la aurícula izquierda (PAI)", "fr": "Pression de l'oreillette gauche (POG)",
                 "en": "Left atrial pressure (LAP)"},
    "Grad_Ao_medio_mmHg": {"es": "Gradiente aórtico medio (Grad. Ao)", "fr": "Gradient aortique moyen (Grad. Ao)",
                           "en": "Mean aortic gradient (Ao grad.)"},
    "Grad_Mi_medio_mmHg": {"es": "Gradiente mitral medio (Grad. Mi)", "fr": "Gradient mitral moyen (Grad. Mi)",
                           "en": "Mean mitral gradient (Mi grad.)"},
    "PAS_reposo_mmHg": {"es": "PAS antes del problema agudo (PAS reposo)", "fr": "PAS avant le problème aigu (PAS repos)",
                        "en": "SBP before the acute event (rest SBP)"},
    "PAM_reposo_mmHg": {"es": "PAM antes del problema agudo (PAM reposo)", "fr": "PAM avant le problème aigu (PAM repos)",
                        "en": "MAP before the acute event (rest MAP)"},
    "FC_reposo_lpm": {"es": "FC antes del problema agudo (FC reposo)", "fr": "FC avant le problème aigu (FC repos)",
                      "en": "HR before the acute event (rest HR)"},
    "E_es_lvf": {"es": "Contractilidad del VI (E_es_lvf)", "fr": "Contractilité du VG (E_es_lvf)",
                 "en": "LV contractility (E_es_lvf)"},
    "E_es_rvf": {"es": "Contractilidad del VD (E_es_rvf)", "fr": "Contractilité du VD (E_es_rvf)",
                 "en": "RV contractility (E_es_rvf)"},
    "P_0_lvf": {"es": "Rigidez diastólica del VI: P0 (P_0_lvf)", "fr": "Rigidité diastolique du VG : P0 (P_0_lvf)",
                "en": "LV diastolic stiffness: P0 (P_0_lvf)"},
    "lambda_lvf": {"es": "Rigidez diastólica del VI: lambda (lambda_lvf)",
                   "fr": "Rigidité diastolique du VG : lambda (lambda_lvf)",
                   "en": "LV diastolic stiffness: lambda (lambda_lvf)"},
    "R_sys": {"es": "Resistencia sistémica (R_sys)", "fr": "Résistance systémique (R_sys)",
              "en": "Systemic resistance (R_sys)"},
    "R_pul": {"es": "Resistencia pulmonar (R_pul)", "fr": "Résistance pulmonaire (R_pul)",
              "en": "Pulmonary resistance (R_pul)"},
    "R_av": {"es": "Resistencia de la válvula aórtica (R_av)", "fr": "Résistance de la valve aortique (R_av)",
             "en": "Aortic valve resistance (R_av)"},
    "R_mt": {"es": "Resistencia de la válvula mitral (R_mt)", "fr": "Résistance de la valve mitrale (R_mt)",
             "en": "Mitral valve resistance (R_mt)"},
    "E_es_ao": {"es": "Elastancia de la aorta (E_es_ao)", "fr": "Élastance de l'aorte (E_es_ao)",
                "en": "Aortic elastance (E_es_ao)"},
    "E_es_vc": {"es": "Elastancia de la vena cava (E_es_vc)", "fr": "Élastance de la veine cave (E_es_vc)",
                "en": "Vena cava elastance (E_es_vc)"},
    "E_es_pa": {"es": "Elastancia de la arteria pulmonar (E_es_pa)", "fr": "Élastance de l'artère pulmonaire (E_es_pa)",
                "en": "Pulmonary artery elastance (E_es_pa)"},
    "period": {"es": "Periodo cardíaco (period, s)", "fr": "Période cardiaque (period, s)",
               "en": "Cardiac period (period, s)"},
    "Vol_total_mL": {"es": "Volumen total de sangre", "fr": "Volume sanguin total", "en": "Total blood volume"},
    "volumen_extra_patologia_mL": {"es": "Volumen añadido por la enfermedad", "fr": "Volume ajouté par la maladie",
                                   "en": "Volume added by the disease"},
    "perdida_pct": {"es": "Sangre perdida en las hemorragias (Pérdida)",
                    "fr": "Sang perdu lors des hémorragies (Perte)", "en": "Blood lost in haemorrhages (Loss)"},
    "perdida_mL": {"es": "Sangre perdida en las hemorragias (Pérdida)",
                   "fr": "Sang perdu lors des hémorragies (Perte)", "en": "Blood lost in haemorrhages (Loss)"},
    # patient profile
    "edad": {"es": "Edad [años]", "fr": "Âge [ans]", "en": "Age [years]"},
    "altura_m": {"es": "Altura [m]", "fr": "Taille [m]", "en": "Height [m]"},
    "peso_kg": {"es": "Peso [kg]", "fr": "Poids [kg]", "en": "Weight [kg]"},
    "IMC": {"es": "Índice de masa corporal (IMC) [kg/m²]", "fr": "Indice de masse corporelle (IMC) [kg/m²]",
            "en": "Body mass index (BMI) [kg/m²]"},
    "superficie_m2": {"es": "Superficie corporal [m²]", "fr": "Surface corporelle [m²]", "en": "Body surface area [m²]"},
}

UNIDADES = {"_mmHg": {"es": "mmHg", "fr": "mmHg", "en": "mmHg"}, "_mL": {"es": "mL", "fr": "mL", "en": "mL"},
            "_pct": {"es": "%", "fr": "%", "en": "%"}, "_lpm": {"es": "lpm", "fr": "bpm", "en": "bpm"},
            "_Lmin": {"es": "L/min", "fr": "L/min", "en": "L/min"},
            "_Lmin_m2": {"es": "L/min/m²", "fr": "L/min/m²", "en": "L/min/m²"}}

PERFIL_SI_NO = {
    "fumador": {"es": "Fumador/a", "fr": "Fumeur/euse", "en": "Smoker"},
    "diabetes": {"es": "Diabetes", "fr": "Diabète", "en": "Diabetes"},
    "colesterol_alto": {"es": "Colesterol alto", "fr": "Cholestérol élevé", "en": "High cholesterol"},
    "sedentario": {"es": "Sedentario/a", "fr": "Sédentaire", "en": "Sedentary"},
}
SEXOS = {"H": {"es": "Hombres", "fr": "Hommes", "en": "Men"}, "M": {"es": "Mujeres", "fr": "Femmes", "en": "Women"}}
CATEGORIAS_IMC = {
    "bajo peso": {"es": "bajo peso", "fr": "insuffisance pondérale", "en": "underweight"},
    "normal": {"es": "normal", "fr": "normal", "en": "normal"},
    "sobrepeso": {"es": "sobrepeso", "fr": "surpoids", "en": "overweight"},
    "obesidad": {"es": "obesidad", "fr": "obésité", "en": "obesity"},
}
GRADOS = {
    "grado_1": {"es": "Grado 1", "fr": "Grade 1", "en": "Grade 1"},
    "grado_2": {"es": "Grado 2", "fr": "Grade 2", "en": "Grade 2"},
    "grado_3": {"es": "Grado 3", "fr": "Grade 3", "en": "Grade 3"},
    "moderada": {"es": "Moderada", "fr": "Modéré", "en": "Moderate"},
    "grave": {"es": "Grave", "fr": "Sévère", "en": "Severe"},
}

# ---------------------------------------------------------------- "About" tab
ACERCA_DE = {
    "es": """
### Qué es esta base de datos
Pacientes **virtuales** generados con el modelo hemodinámico mínimo de **Smith, Chase, Nokes,
Shaw y Wake (2004)**: dos ventrículos, aorta, vena cava, arteria y vena pulmonares, cuatro
válvulas e interacción entre los ventrículos. El **modelo final** del proyecto incluye además el
**barorreflejo carotídeo de Ursino (1998)**, una sístole que se acorta al subir la frecuencia y
presiones de llenado realistas. En la **base v6** cada paciente tiene además un **perfil**
(edad, sexo, altura, peso, tabaco, diabetes, colesterol y sedentarismo) sorteado con datos de la
población española de 30 a 79 años, con la edad y el sexo propios de su enfermedad según registros
clínicos. El perfil modifica los parámetros: la edad y el tabaco endurecen la aorta y suben la
resistencia, la diabetes vuelve más rígido el ventrículo, la frecuencia cardíaca cambia con el sexo y
la edad, y el corazón y los vasos se escalan con el tamaño corporal. Cada paciente es una simulación
del modelo; las variables clínicas se calculan sobre los 5 últimos latidos, cuando el paciente está
en equilibrio. La web muestra la **base de 32 000 pacientes** (2000 por cohorte), generada con las
mismas reglas que la base de 3200 pacientes del proyecto en el clúster Hércules de la UGR, con una
réplica en Python del modelo que da los mismos valores que OpenCOR.

- **Parámetros del modelo:** las causas (contractilidad, rigidez, resistencias, volumen de sangre…).
  Cada enfermedad se crea modificando los parámetros que la producen.
- **Variables clínicas:** lo que se mediría en el paciente (tensión, FC, volúmenes, FE, gasto cardíaco, presiones).
- **Etiquetas `et_…`:** enfermedades del paciente (0/1). Algunos pacientes tienen dos.
- **Hemorragias:** personas sanas a las que se quita del 10 al 36 % de la sangre; los valores son los
  de 2 minutos después, con el barorreflejo respondiendo (taquicardia, vasoconstricción).
- **Perfil (v6):** la edad, el sexo y los factores de riesgo son características del paciente. Fuentes de
  todos los valores: [docs/references.md](https://github.com/milupdf-hub/Virtual-patients-of-the-cardiovascular-system/blob/main/docs/references.md) (sección 8).
- **Versiones:** *realista* (grados de hipertensión y estenosis aórtica con las proporciones
  de la población, para evaluar algoritmos) y *equilibrada* (mismo número de pacientes por grado,
  para entrenar algoritmos). El resto de cohortes es idéntico en las dos, así que no se deben juntar
  ni entrenar con una y evaluar con la otra (habría pacientes repetidos).

### La base de datos y el simulador
Esta base de datos es el **resultado principal** del proyecto: muchos pacientes ya simulados y etiquetados, listos
para estudiar las enfermedades cardiovasculares y para entrenar y evaluar algoritmos de inteligencia artificial. El
[simulador web](https://milupdf-hub.github.io/simulador-pacientes-virtuales/?lang=es) es la ventana al modelo que la genera: simula **un paciente cada vez**, con las
mismas reglas que el generador, para ver al momento cómo cambian la tensión, el gasto cardíaco o la fracción de
eyección al modificar un parámetro. Sirve para entender el modelo, enseñar y hacer demostraciones; para trabajar con
muchos pacientes a la vez se usa esta base.

### Limitaciones principales
Barorreflejo solo carotídeo y a corto plazo (sin hormonas ni recuperación de volumen), por lo que la
FC sube menos que en la clínica; sin aurículas ni insuficiencias valvulares; con pérdidas de sangre
≥ 40 % el modelo colapsa y en el shock hemorrágico la PVC baja ligeramente de 0. Los valores no
tienen ruido de medida. En la v6, solo adultos de 30 a 79 años (la estenosis aórtica sale algo más
joven que en la realidad), y los criterios basados en el índice cardíaco cambian la proporción de
mujeres de algunas cohortes.

### Más información
Descripción de cada columna: [diccionario de datos](https://github.com/milupdf-hub/Virtual-patients-of-the-cardiovascular-system/blob/main/docs/data_dictionary.md) en el repositorio del proyecto (en inglés).

---
Proyecto de prácticas de **El Miloud ARAB SLIMANI** (ILIS, Université de Lille) en el instituto DaSCI,
Universidad de Granada, 2026. Supervisión: Dra. Rocío Romero Zaliz.
""",
    "fr": """
### Qu'est-ce que cette base de données ?
Des patients **virtuels** générés avec le modèle hémodynamique minimal de **Smith, Chase, Nokes,
Shaw et Wake (2004)** : deux ventricules, aorte, veine cave, artère et veine pulmonaires, quatre
valves et interaction entre les ventricules. Le **modèle final** du projet y ajoute le
**baroréflexe carotidien d'Ursino (1998)**, une systole qui raccourcit quand la fréquence augmente et
des pressions de remplissage réalistes. Dans la **base v6**, chaque patient a en plus un **profil**
(âge, sexe, taille, poids, tabac, diabète, cholestérol et sédentarité) tiré des données de la
population espagnole de 30 à 79 ans, avec l'âge et le sexe propres à sa maladie d'après des registres
cliniques. Le profil modifie les paramètres : l'âge et le tabac rigidifient l'aorte et augmentent la
résistance, le diabète rigidifie le ventricule, la fréquence cardiaque varie selon le sexe et l'âge,
et le cœur et les vaisseaux sont mis à l'échelle de la corpulence. Chaque patient est une simulation
du modèle ; les variables cliniques sont calculées sur les 5 derniers battements, une fois le patient
à l'équilibre. Le site affiche la **base de 32 000 patients** (2000 par cohorte), générée avec les
mêmes règles que la base de 3200 patients du projet sur le cluster Hércules de l'UGR, avec une
réplique en Python du modèle qui donne les mêmes valeurs qu'OpenCOR.

- **Paramètres du modèle :** les causes (contractilité, rigidité, résistances, volume sanguin…).
  Chaque maladie est créée en modifiant les paramètres qui la produisent.
- **Variables cliniques :** ce que l'on mesurerait chez le patient (tension, FC, volumes, FE, débit cardiaque, pressions).
- **Étiquettes `et_…` :** maladies du patient (0/1). Certains patients en ont deux.
- **Hémorragies :** des personnes saines à qui l'on retire de 10 à 36 % du sang ; les valeurs sont
  celles de 2 minutes après, avec la réponse du baroréflexe (tachycardie, vasoconstriction).
- **Profil (v6) :** l'âge, le sexe et les facteurs de risque sont des caractéristiques du patient. Sources
  de toutes les valeurs : [docs/references.md](https://github.com/milupdf-hub/Virtual-patients-of-the-cardiovascular-system/blob/main/docs/references.md) (section 8).
- **Versions :** *réaliste* (grades de l'hypertension et du rétrécissement aortique selon les proportions
  de la population, pour évaluer des algorithmes) et *équilibrée* (même nombre de patients par grade,
  pour entraîner des algorithmes). Les autres cohortes sont identiques dans les deux : il ne faut ni les
  fusionner ni entraîner avec l'une et évaluer avec l'autre (il y aurait des patients en double).

### La base de données et le simulateur
Cette base de données est le **résultat principal** du projet : de nombreux patients déjà simulés et étiquetés,
prêts pour étudier les maladies cardiovasculaires et pour entraîner et évaluer des algorithmes d'intelligence
artificielle. Le [simulateur web](https://milupdf-hub.github.io/simulador-pacientes-virtuales/?lang=fr) est la fenêtre sur le modèle qui la génère : il simule **un patient
à la fois**, avec les mêmes règles que le générateur, pour voir immédiatement comment la tension, le débit cardiaque
ou la fraction d'éjection changent quand on modifie un paramètre. Il sert à comprendre le modèle, à enseigner et à
faire des démonstrations ; pour travailler avec de nombreux patients à la fois, on utilise cette base.

### Principales limites
Baroréflexe uniquement carotidien et à court terme (sans hormones ni récupération de volume) : la FC
augmente moins qu'en clinique ; pas d'oreillettes ni d'insuffisances valvulaires ; au-delà de 40 % de
perte de sang le modèle s'effondre, et dans le choc hémorragique la PVC descend légèrement sous 0. Les
valeurs n'ont pas de bruit de mesure. Dans la v6, uniquement des adultes de 30 à 79 ans (le
rétrécissement aortique est un peu plus jeune que dans la réalité), et les critères fondés sur l'index
cardiaque modifient la proportion de femmes de certaines cohortes.

### Plus d'informations
Description de chaque colonne : [dictionnaire des données](https://github.com/milupdf-hub/Virtual-patients-of-the-cardiovascular-system/blob/main/docs/data_dictionary.md) dans le dépôt du projet (en anglais).

---
Projet de stage d'**El Miloud ARAB SLIMANI** (ILIS, Université de Lille) à l'institut DaSCI,
Université de Grenade, 2026. Encadrement : Dr Rocío Romero Zaliz.
""",
    "en": """
### What is this database?
**Virtual** patients generated with the minimal haemodynamic model of **Smith, Chase, Nokes,
Shaw and Wake (2004)**: two ventricles, aorta, vena cava, pulmonary artery and vein, four
valves and ventricular interaction. The project's **final model** adds the
**carotid baroreflex of Ursino (1998)**, a systole that shortens as heart rate rises and
realistic filling pressures. In the **v6 database** each patient also has a **profile**
(age, sex, height, weight, smoking, diabetes, cholesterol and physical inactivity) drawn from data on the
Spanish population aged 30 to 79, with the age and sex typical of their disease according to clinical
registries. The profile changes the parameters: age and smoking stiffen the aorta and raise
resistance, diabetes stiffens the ventricle, heart rate changes with sex and age, and the heart and
vessels are scaled to body size. Each patient is a simulation of the model; clinical variables are
computed over the last 5 heartbeats, once the patient is at steady state. The site shows the
**32,000-patient database** (2,000 per cohort), generated with the same rules as the project's
3,200-patient database on the Hércules cluster of the University of Granada, using a Python replica of
the model that gives the same values as OpenCOR.

- **Model parameters:** the causes (contractility, stiffness, resistances, blood volume…).
  Each disease is created by changing the parameters that produce it.
- **Clinical variables:** what would be measured in the patient (blood pressure, HR, volumes, EF, cardiac output, pressures).
- **`et_…` labels:** the patient's diseases (0/1). Some patients have two.
- **Haemorrhages:** healthy people who lose 10 to 36% of their blood; values are those 2 minutes
  later, with the baroreflex responding (tachycardia, vasoconstriction).
- **Profile (v6):** age, sex and risk factors are characteristics of the patient. Sources for all
  values: [docs/references.md](https://github.com/milupdf-hub/Virtual-patients-of-the-cardiovascular-system/blob/main/docs/references.md) (section 8).
- **Versions:** *realistic* (hypertension and aortic stenosis grades with population proportions,
  to evaluate algorithms) and *balanced* (same number of patients per grade, to train algorithms).
  All other cohorts are identical in both, so do not merge them or train on one and evaluate on the
  other (there would be duplicate patients).

### The database and the simulator
This database is the project's **main result**: many patients already simulated and labelled, ready to study
cardiovascular diseases and to train and evaluate artificial-intelligence algorithms. The
[web simulator](https://milupdf-hub.github.io/simulador-pacientes-virtuales/?lang=en) is the window onto the model that generates it: it simulates **one patient at a
time**, with the same rules as the generator, so you can see straight away how blood pressure, cardiac output or
ejection fraction change when a parameter is modified. It is meant for understanding the model, teaching and
demonstrations; to work with many patients at once, use this database.

### Main limitations
Carotid, short-term baroreflex only (no hormones or volume recovery), so heart rate rises less than
in clinical practice; no atria or valve regurgitation; with blood losses ≥ 40% the model collapses,
and in haemorrhagic shock CVP falls slightly below 0. Values have no measurement noise. In v6, adults
aged 30 to 79 only (aortic stenosis patients are somewhat younger than in reality), and the
cardiac-index criteria change the proportion of women in some cohorts.

### More information
Description of every column: [data dictionary](https://github.com/milupdf-hub/Virtual-patients-of-the-cardiovascular-system/blob/main/docs/data_dictionary.md) in the project repository.

---
Internship project by **El Miloud ARAB SLIMANI** (ILIS, Université de Lille) at the DaSCI institute,
University of Granada, 2026. Supervisor: Dr Rocío Romero Zaliz.
""",
}


def comprobar_textos():
    """List of entries missing a language (empty if everything is translated)."""
    faltan = []
    for nombre, tabla in [("TEXTOS", TEXTOS), ("VERSIONES", VERSIONES), ("ARCHIVO_DESCARGA", ARCHIVO_DESCARGA),
                          ("MODELO", MODELO), ("COHORTES", COHORTES), ("ETIQUETAS", ETIQUETAS),
                          ("VARIABLES", VARIABLES), ("UNIDADES", UNIDADES), ("PERFIL_SI_NO", PERFIL_SI_NO),
                          ("SEXOS", SEXOS), ("CATEGORIAS_IMC", CATEGORIAS_IMC), ("GRADOS", GRADOS)]:
        for clave, traducciones in tabla.items():
            faltan += [f"{nombre}[{clave}][{i}]" for i in IDIOMAS if not traducciones.get(i)]
    faltan += [f"ACERCA_DE[{i}]" for i in IDIOMAS if not ACERCA_DE.get(i)]
    return faltan
