# Pacientes virtuales del sistema cardiovascular

**Un modelo hemodinámico para generar bases de datos sintéticas de pacientes sanos y enfermos.**
Prácticas en el instituto **DaSCI** (Data Science and Computational Intelligence), Universidad de Granada, octubre–diciembre 2026.

*English version: [README.md](README.md)*

---

## Acceso rápido

| | Qué es | Enlace |
|---|---|---|
| **Simulador web** | Genera un paciente virtual (o créalo tú) y mira su circulación latido a latido, en el navegador y sin instalar nada. En español, francés e inglés. | **[Abrir el simulador](https://milupdf-hub.github.io/simulador-pacientes-virtuales/)** |
| **Web de la base de datos** | Explora los 32 000 pacientes sin programar: resumen por cohorte, distribuciones, relaciones entre variables, ficha de cada paciente y descarga. En español, francés e inglés. | **[Abrir la web de exploración](https://pacientes-virtuales-v6.streamlit.app)** |
| **Base de datos (CSV)** | Base final de 3200 pacientes y base grande de 32 000, cada una en versión realista y equilibrada. | **[Carpeta `data/`](data/README.md)** |
| **Documentación técnica** | Informe completo del proyecto (30 páginas): modelo, perfil del paciente, generación, validación, caso de uso de IA y limitaciones. | **[PDF en español](docs/report_es/report_es.pdf)** · **[PDF in English](docs/report_en/report_en.pdf)** |
| **Diccionario de datos** | Las 75 columnas de la base, una a una, y cómo se genera cada cohorte. | **[docs/data_dictionary.md](docs/data_dictionary.md)** (en inglés) |

> Los datos son **sintéticos**: salen de un modelo matemático y no corresponden a ninguna persona real.

![Simulador web: paciente con insuficiencia cardíaca con fracción de eyección reducida](docs/report_es/figures/simulator.png)

---

## El proyecto en pocas palabras

Los datos clínicos son difíciles de obtener y de compartir, y rara vez reúnen todas las pruebas de un mismo paciente. Los **pacientes virtuales** son una alternativa: personas simuladas con un modelo de la fisiología, que se pueden generar en la cantidad que haga falta, sin problemas de privacidad y sabiendo exactamente qué enfermedad tiene cada una y por qué.

Este proyecto parte del modelo mínimo de la circulación de **Smith et al. (2004)**, lo corrige, le añade el **barorreflejo de Ursino (1998)**, presiones de llenado realistas y el tamaño de cada paciente, y con él genera bases de datos de pacientes sanos y enfermos que cumplen los criterios clínicos de su enfermedad.

| En cifras | |
|---|---|
| Pacientes | **3200** en la base de referencia y **32 000** en la base grande (clúster Hércules de la UGR) |
| Cohortes | **16**: sanos, 11 enfermedades y 4 combinaciones de dos enfermedades |
| Variables por paciente | **75 columnas**: perfil, parámetros del modelo (las causas) y **17 variables clínicas** (las consecuencias) |
| Validación externa | **44 de 62** comparaciones con pacientes reales (15 registros, ensayos y guías) dentro de la media ± DE publicada |
| Caso de uso de IA | Combinación completa de enfermedades bien reconocida en el **26 %** de los pacientes con la consulta, **70 %** con el ecocardiograma y **90 %** con el cateterismo |
| Herramientas | Simulador web y web de exploración, en **español, francés e inglés** |

---

## La base de datos

**Base de datos v6 (versión final): 3200 pacientes virtuales**, en dos versiones que solo se diferencian en los grados de la hipertensión y de la estenosis aórtica:

| Versión | Archivo | Para qué |
|---|---|---|
| Realista | [`data/database_v6_realistic.csv`](data/database_v6_realistic.csv) | Evaluar algoritmos y hacer estudios descriptivos: grados con las proporciones de la literatura |
| Equilibrada | [`data/database_v6_balanced.csv`](data/database_v6_balanced.csv) | Entrenar algoritmos: el mismo número de pacientes en cada grado |

**Base grande: 32 000 pacientes** (2000 por cohorte), generada en el clúster Hércules con las mismas reglas: [`data/database_v6_large_realistic.csv`](data/database_v6_large_realistic.csv) y [`data/database_v6_large_balanced.csv`](data/database_v6_large_balanced.csv) (unos 29 MB cada una). Detalles en [`large_database/README.md`](large_database/README.md).

- **Cohortes de una enfermedad** (200 pacientes cada una en la base de referencia): hipertensión, insuficiencia cardíaca con fracción de eyección reducida y conservada, insuficiencia cardíaca derecha, hipertensión pulmonar, estenosis aórtica, estenosis mitral, shock cardiogénico, shock distributivo, hemorragia compensada y shock hemorrágico, además de una cohorte de **personas sanas**.
- **Comorbilidades**: HTA + ICFEp, HTA + estenosis aórtica, HTA + ICFEr e insuficiencia cardíaca biventricular.
- **11 etiquetas**: una columna 0/1 por enfermedad, para clasificación multietiqueta.
- **Perfil de cada paciente**: edad, sexo, altura, peso, tabaco y diabetes de la población española, con la edad y el sexo propios de su enfermedad; el perfil modifica los parámetros del modelo.
- Para cada paciente: **parámetros del modelo** (las causas) y **17 variables clínicas** (tensión arterial, frecuencia cardíaca, volúmenes, fracción de eyección, gasto e índice cardíacos, presiones venosa, auricular izquierda y pulmonares, gradientes valvulares).

> Las dos versiones comparten los pacientes de casi todas las cohortes: no hay que juntarlas en un solo archivo ni entrenar con una y evaluar con la otra sin separar antes los pacientes comunes.

**Base de datos y simulador: para qué sirve cada uno.** La base de datos es el resultado principal: miles de pacientes ya simulados y etiquetados, para estudiar las enfermedades cardiovasculares y para entrenar y evaluar algoritmos de inteligencia artificial. El simulador es la ventana al modelo que la genera: simula un paciente cada vez, con las mismas reglas que el generador, y muestra al momento qué cambia al tocar un parámetro; sirve para entender el modelo, enseñar y hacer demostraciones.

![Web de exploración de la base de datos: resumen de los 32 000 pacientes](docs/report_es/figures/app.png)

---

## Estructura del repositorio

```
data/            bases de datos finales (v6 y base grande) y versiones anteriores         → data/README.md
docs/            documentación técnica en español (report_es/) y en inglés (report_en/),
                 diccionario de datos, referencias comentadas y resultados de la IA
web/             simulador web (simulator/) y web de exploración (Streamlit)              → web/README.md
model/           modelos CellML y SED-ML para OpenCOR; el modelo final es smith_v5.cellml
scripts/         generadores de la base de datos (consola Python de OpenCOR) y unión de la base
notebooks/       análisis en Jupyter: validación, sensibilidad, cohortes, perfil, IA y validación externa
baroreflex/      desarrollo y validación del barorreflejo y del modelo final en Python    → baroreflex/README.md
sensitivity/     análisis de sensibilidad global (índices de Sobol) en el clúster Hércules → sensitivity/README.md
large_database/  base grande de 32 000 pacientes: motor por lotes y tareas del clúster     → large_database/README.md
```

Los nombres de carpetas y archivos, los comentarios del código y las guías de cada carpeta están en inglés. Los nombres de las columnas de la base de datos y sus valores están en español (descritos uno a uno en el [diccionario de datos](docs/data_dictionary.md) y en el anexo A de la documentación técnica).

---

## Modelo

### Modelo base
- Modelo mínimo de **Smith, Chase, Nokes, Shaw y Wake (2004)**, *Medical Engineering & Physics* 26:131–139: 6 compartimentos (ventrículos, aorta, vena cava, arteria y vena pulmonares), 4 válvulas e interacción entre ventrículos a través del septo.
- Implementación CellML del Physiome Model Repository, simulada en **OpenCOR**.
- **Corrección:** la versión del repositorio solo simulaba 13 latidos (9,75 s), porque el ciclo cardíaco estaba programado con 13 casos `if`; se sustituyeron por `tau = time − period · floor(time / period)` (`model/smith_chase_continuous.cellml`).

### Modelo final: Smith + barorreflejo (`model/smith_v5.cellml`)
El archivo se llama `smith_v5` porque es la quinta versión del modelo; es el modelo final del proyecto, con el que se generaron las bases v5 y v6.

1. **Barorreflejo carotídeo de Ursino (1998)**, *Am J Physiol* 275:H1733: vía aferente, vías simpática y vagal y cuatro efectores (frecuencia cardíaca, resistencia sistémica, contractilidad y volumen no tensionado venoso), con las ecuaciones y los parámetros del artículo. Adaptaciones: el punto de consigna es la PAM de reposo de cada paciente, el reflejo se calibra con su presión pulsátil, y los retardos puros se aproximan con filtros de primer orden. El ciclo cardíaco se integra con una fase (dφ/dt = 1/T) para que el periodo pueda cambiar latido a latido.
2. **Sístole que se acorta con la frecuencia** (Ursino 1998, ec. 22): el gasto cardíaco se mantiene al subir la frecuencia.
3. **Presiones de llenado realistas:** elastancias venosas y rigidez diastólica ajustadas para PVC ≈ 5 y PAI ≈ 10 mmHg (antes ≈ 2), resistencia pulmonar normal (1,3 unidades Wood) y volumen tensionado de 1860 mL (el de Ursino; antes 1500).

Paciente nominal del modelo final en reposo: **120/81 mmHg, FC 80 lpm, GC 5,5 L/min, FE 60 %, PVC 5,2, PAI 9,7 y PAP media 16,9 mmHg**.

### Simulación
- Método: **Runge-Kutta de 4.º orden, paso 0,001 s** (CVODE con los ajustes por defecto falla en las discontinuidades de las válvulas).
- Enfermedades crónicas: 60 s; enfermedades agudas (hemorragias y shock cardiogénico): 30 s de reposo + 40 s de calibración del reflejo + 120 s con la enfermedad. Variables clínicas sobre los **5 últimos latidos**.
- El modelo existe en tres versiones que dan los mismos resultados: CellML (OpenCOR), Python (análisis y base grande) y JavaScript (simulador web).

> Nota: el CellML etiqueta las presiones en kPa, pero los valores corresponden a **mmHg**.

---

## Validación

| Qué | Resultado |
|---|---|
| Smith corregido frente al artículo original | 116/79 mmHg (artículo: 120/80); R_sys × 2 → 164/132 en el latido 6 (artículo: 165/130) |
| Smith corregido frente a la referencia de OpenCOR del trabajo previo del grupo | Error p99 < 0,3 % del pico en presiones y volúmenes (`notebooks/03_validation.ipynb`) |
| Versión Python del modelo frente a OpenCOR | < 0,3 % del pico; los CellML generados coinciden con Python con un error de 10⁻¹¹ (`baroreflex/`) |
| Barorreflejo frente a Ursino (1998), hemorragia del 10 % en 5 s | PAM −11 % (Ursino −10 %), GC −13 % (−16 %), R +4 % (+9 %), FC +6 % (+9 %); sin venoconstricción el GC cae un 15 %: es el mecanismo que más lo sostiene, como en el artículo |
| Modelo final frente a la clasificación de la hemorragia del ATLS | Tensión mantenida hasta ~25 % de pérdida (clases I–II), hipotensión con taquicardia al 30–35 % (clase III), colapso al 40 % (clase IV) |
| Simulador web (JavaScript) frente a OpenCOR | 160 pacientes de la base v6 (10 por cohorte): diferencia máxima de 0,1 mmHg en la tensión y 0,05 lpm en la FC (`web/simulator/validate_v6.js`) |
| Motor por lotes de la base grande frente a OpenCOR | Diferencia máxima de 0,1 mmHg en la PAS y 0,07 lpm en la FC; con la semilla de la v6 acepta exactamente los mismos pacientes en las cohortes sana y de shock cardiogénico |
| Cohortes v6 frente a pacientes reales (registros, ensayos y guías) | **44 de 62** comparaciones dentro de la media ± DE publicada (`notebooks/10_external_validation_v6.ipynb`) |

![Validación externa: cohortes v6 frente a pacientes reales](docs/report_es/figures/validation_v6.png)

---

## Principales hallazgos

- **Con el barorreflejo, el modelo responde a la hemorragia como un paciente real:** taquicardia, estrechamiento de la presión de pulso y defensa de la diastólica; sin él, la frecuencia no cambia. No existía un modelo humano con barorreflejo listo para OpenCOR: el barorreflejo de Ursino añadido al modelo de Smith es una aportación de este trabajo.
- **Sin control explícito, una cohorte sintética no reproduce la epidemiología real:** el modelo genera de forma natural un 44–52 % de hipertensión de grado 3 (en la población, 3,5 %); por eso hay una versión realista y otra equilibrada.
- **Los casos graves con dos enfermedades rara vez siguen compensados:** en HTA + ICFEp grave solo se acepta uno de cada 35 candidatos.
- **Sensibilidad global (índices de Sobol, 61 440 simulaciones en el clúster Hércules):** la rigidez diastólica del ventrículo izquierdo es el parámetro que más pesa; la resistencia sistémica y la frecuencia determinan la tensión diastólica y media, y la contractilidad, la fracción de eyección.
- **Base grande:** con 10 veces más pacientes, las medianas de cada cohorte cambian como mucho 2,3 mmHg en la PAS y 0,6 puntos en la FE: la base de 3200 pacientes ya era representativa.
- **Inteligencia artificial:** las enfermedades se agrupan en tres niveles diagnósticos coherentes con la clínica. La hipertensión y el shock distributivo se reconocen en la consulta; la insuficiencia cardíaca con FE reducida, las estenosis y los shocks cardiogénico e hipovolémico necesitan el ecocardiograma; la insuficiencia cardíaca con FE conservada, la derecha, la hemorragia compensada y la hipertensión pulmonar, el cateterismo. Detalles en [`docs/ai_results.md`](docs/ai_results.md).

## Limitaciones

Barorreflejo solo carotídeo y a corto plazo (sin hormonas ni paso de líquido desde los tejidos), por lo que la frecuencia sube menos que en la clínica; colapso con pérdidas de sangre del 40 % o más; presión venosa central ligeramente negativa en el shock hemorrágico (las venas no se colapsan); sin aurículas ni insuficiencias valvulares; estenosis mitral solo moderada, y un gradiente mitral medio de unos 4 mmHg ya en los sanos (cerca del umbral de 5 mmHg del criterio de estenosis mitral); variabilidad individual de ± 20 % pendiente de justificar con datos reales. La sección 8 de la documentación técnica las detalla.

## Trabajo futuro

- Calibrar automáticamente los rangos de cada cohorte frente a los registros de pacientes reales, con muchas más simulaciones en el clúster de cálculo.
- Añadir aurículas, insuficiencias valvulares y el colapso de las venas al modelo.
- Justificar la variabilidad individual con datos reales y ampliar el perfil a menores de 30 y mayores de 80 años.
- En la inteligencia artificial: validación cruzada repetida, predicción del grado de la enfermedad y salida «indeterminado».

---

## Cómo reproducir la base de datos v6

Los generadores se ejecutan en la **consola Python de OpenCOR**; la unión, en la Terminal con el entorno `.venv` del proyecto. Todos los muestreos usan una semilla fija, así que los resultados son reproducibles.

| Paso | Dónde | Script | Salida |
|---|---|---|---|
| 1 | OpenCOR | `generate_cohorts_v6.py` (versión realista) | `data/cohorts_v6_realistic.csv` (y los umbrales de los sanos, `data/cohorts_v6_realistic_thresholds.csv`) |
| 2 | OpenCOR | `generate_cohorts_v6_balanced.py`: genera solo la hipertensión y la estenosis aórtica y copia el resto de la versión realista | `data/cohorts_v6_balanced.csv` |
| 3 | OpenCOR | `generate_comorbidities_v6.py` | `data/comorbidities_v6.csv` |
| 4 | Terminal | `merge_database_v6.py` | `data/database_v6_realistic.csv` y `data/database_v6_balanced.csv` |
| 5 (opcional) | Clúster Hércules | `large_database/` (pasos en [`large_database/README.md`](large_database/README.md)) | `data/database_v6_large_realistic.csv` y `data/database_v6_large_balanced.csv` |

En OpenCOR:

```python
%run "/ruta/al/proyecto/scripts/generate_cohorts_v6.py"
```

En la Terminal:

```bash
cd virtual-patients-of-the-cardiovascular-system
source .venv/bin/activate
python scripts/merge_database_v6.py
```

> **Importante: cierra y vuelve a abrir OpenCOR antes de cada generación grande.** OpenCOR no libera toda la memoria entre simulaciones: tras unas 3500 simulaciones seguidas en la misma sesión llegó a ocupar 33 GB y macOS lo detuvo. Usa también `caffeinate -d` en la Terminal para que el Mac no se duerma.

El paso 2 necesita el resultado del paso 1 (copia las cohortes que son iguales en las dos versiones); si solo se regeneraron otras cohortes, basta con `python scripts/rebuild_balanced_v6.py`, sin OpenCOR. El paso 3 usa los umbrales de la cohorte sana del paso 1. Para una prueba rápida, poner `N_POR_COHORTE = 4` antes de lanzar un generador. Los mismos pasos están en el anexo B de la documentación técnica.

### Scripts

| Script | Para qué |
|---|---|
| `generate_cohorts_v6.py`, `_v6_balanced.py`, `generate_comorbidities_v6.py` | Generadores actuales (v6: perfil del paciente y arreglos de la validación externa) |
| `rebuild_balanced_v6.py`, `merge_database_v6.py` | Rehacen la versión equilibrada sin OpenCOR y unen la base v6 |
| `patient_profile.py` | Perfil del paciente: sorteo con la población española y su efecto sobre los parámetros del modelo |
| `calibration_age/`, `calibration_bmi/`, `calibration_diabetes/`, `calibration_medication/` | Calibración de los factores del perfil (edad, IMC, diabetes) y de los medicamentos del simulador, con sus resultados en JSON |
| `generate_cohorts_v5.py`, `_v5_balanced.py`, `generate_comorbidities_v5.py`, `merge_database_v5.py` | Base v5 (modelo con barorreflejo; hemorragias con el reflejo activo) |
| `explore_v5.py`, `haemorrhage_v5.py` | Ejercicios: latidos con la fase, hemorragia del 20 % con y sin barorreflejo |
| `test_baroreflex.py`, `test_v5.py` | Pruebas de los modelos con barorreflejo en OpenCOR (comparación con Python) |
| `generate_cohorts.py`, `_v2`, `_v3`, `_v4`, `generate_comorbidities.py`, `merge_database.py` | Versiones anteriores (modelo de Smith sin modificar) |
| `generate_patients.py` | Primer generador (3 pacientes de prueba) |
| `sensitivity.py` | Análisis de sensibilidad local de 12 parámetros y barrido de la estenosis aórtica |
| `calibration_v3.py` | Calibración de las cohortes nuevas de la v3 |
| `compare_validation.py` | Comparación con la referencia del trabajo previo |

### Notebooks

| Notebook | Contenido |
|---|---|
| `01_patient_zero.ipynb` | Primer análisis del paciente nominal |
| `02_patient_comparison.ipynb` | Comparación nominal frente a hipertenso; equilibrio latido a latido |
| `03_validation.ipynb` | Validación frente a la referencia del trabajo previo |
| `04_sensitivity.ipynb` | Análisis de sensibilidad local: curvas de respuesta y mapa de coeficientes |
| `05_cohort_analysis.ipynb` | Controles de calidad, perfil clínico y clasificador de IA de una versión de las cohortes |
| `06_ai_diagnosis.ipynb` | Primer caso de uso de IA (base v4) |
| `07_profile.ipynb` | Pruebas del perfil del paciente: IMC, volumen de sangre, rigidez por la edad, FC por sexo y edad |
| `08_spanish_population.ipynb` | Datos de la población española para sortear el perfil |
| `09_ai_diagnosis_v6.ipynb` | Caso de uso de IA con la base v6: perfil, sesgo por sexo y ruido de medida |
| `10_external_validation_v6.ipynb` | Validación externa: cada cohorte v6 frente a pacientes reales publicados |

---

## Evolución de la base de datos

| Versión | Pacientes | Novedad |
|---|---|---|
| v1 | 1600 (8 cohortes) | Primera generación con hipercubo latino y filtros |
| v2 | 1600 | Volumen de sangre variable, retención de líquido en la insuficiencia cardíaca y filtro físico |
| v3 | 2400 + 800 | Shock cardiogénico y distributivo, hipovolemia y estenosis mitral; primeras comorbilidades |
| v4 | 2200 + 800 | Cuotas por grado clínico: versiones realista y equilibrada |
| v5 | 2400 + 800 | Modelo con barorreflejo y presiones de llenado realistas; hemorragia compensada y shock hemorrágico |
| **v6** | **2400 + 800** | **Perfil de cada paciente (población española), tamaño corporal, índice cardíaco y arreglos de la validación externa** |
| v6 grande | 24 000 + 8000 | La misma base con 2000 pacientes por cohorte, generada en el clúster Hércules |

---

## Documentación

- **Documentación técnica:** [PDF en español](docs/report_es/report_es.pdf) (fuente LaTeX en `docs/report_es/`) y [PDF en inglés](docs/report_en/report_en.pdf) (`docs/report_en/`; el original en español es la versión de referencia).
- [`docs/data_dictionary.md`](docs/data_dictionary.md) (en inglés): todas las columnas de la base y la definición de cada cohorte.
- [`docs/references.md`](docs/references.md) (en inglés): bibliografía comentada y fuentes de los datos epidemiológicos y clínicos.
- [`docs/ai_results.md`](docs/ai_results.md) (en inglés): resultados del caso de uso de inteligencia artificial.
- [`web/README.md`](web/README.md) y [`web/simulator/README.md`](web/simulator/README.md): la web de exploración y el simulador.
- [`baroreflex/README.md`](baroreflex/README.md), [`sensitivity/README.md`](sensitivity/README.md) y [`large_database/README.md`](large_database/README.md): barorreflejo, sensibilidad global y base grande.

## Cómo citar

> ARAB SLIMANI, E. M. (2026). *Pacientes virtuales del sistema cardiovascular: un modelo hemodinámico para generar bases de datos sintéticas de pacientes sanos y enfermos.* Documentación técnica, instituto DaSCI, Universidad de Granada.

## Autor

**El Miloud ARAB SLIMANI**, Licence 3 Sciences pour la Santé, parcours Numérique en Santé (ILIS, Université de Lille).
Prácticas en el instituto DaSCI (Universidad de Granada), con la supervisión de la **Dra. Rocío Romero Zaliz**.
Las simulaciones grandes se hicieron en el clúster de cálculo **Hércules** de la Universidad de Granada.
