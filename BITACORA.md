# Bitácora

| Fecha | Predicción / decisión | Cambio | Prueba y evidencia | Commit |
|---|---|---|---|---|
| 2026-12-07 | Predicción: con EB (sección transformada) ȳ=250 mm, flecha ≈3,83 mm, σ madera ≈+1,47 MPa, σ hormigón ≈−4,41 MPa; el 2D debería dar algo más de flecha (cortante, apoyos). | `src/referencia.py` | `tests/test_referencia.py` (sección homogénea, equilibrio, linealidad); cálculo manual de ȳ y D | sin repositorio |
| 2026-12-07 | Decisión: fuerzas nodales consistentes −q·Δx (mitad en extremos), sin multiplicar por b; tensiones por material con ESEL,MAT + NSLE para no promediar en la interfaz. | `apdl/modelo_base.mac`; `src/modelo.py` (propiedades, contorno_y_carga, extraer) | `pytest` 7/7; resultante −qL en `verificacion.csv` | sin repositorio |
| 2026-12-07 | Decisión: todo valor del informe y de las figuras sale de los CSV, sin copiar a mano. | `src/postproceso.py` (verificacion.csv, tabla de convergencia, tablas LaTeX, valores.tex, figuras) | Prueba con datos sintéticos fuera del proyecto (no entregados) | sin repositorio |
| 2026-12-08 | Ejecución en MAPDL 2026 R1 Student / PyMAPDL 0.74.1 (G. Yáñez): instalación, APDL M1 y convergencia M1–M3. | `salidas/apdl_*`, `salidas/convergencia_*` (la prueba de instalación no se incluye) | APDL = PyMAPDL en M1 (dif. 0 %); e_R ≤ 6e−8 %; 0 fallos | sin repositorio |
| 2026-12-08 | Para no repetir el envío al equipo con licencia, se ejecutaron en una misma sesión los barridos en M2 y M3. La malla se decidió solo con la convergencia; M3 queda como control. | `salidas/parametrico_20261208_193956_916477` (M2), `salidas/parametrico_20261208_194031_357249` (M3) | — | sin repositorio |
| 2026-12-08 | Decisión: malla M2. Cambio M2→M3 de 0,39 % en flecha y 0,03 % en tensiones (umbrales 2 % y 5 %). | `python src/postproceso.py --malla M2` | `salidas/verificacion.csv`: 127 filas, 0 incumplen; cambio máx. M2→M3 en los 9 casos 0,42 % | sin repositorio |
| 2026-12-08 | Observación: la diferencia de flecha con EB crece al refinar (2,64 → 3,10 → 3,51 %) y las tensiones quedan a ≤0,35 %. Se atribuye al efecto local de los apoyos puntuales más el cortante; no se cambian propiedades. | Informe, sección 4 | Cuadro 2 y Figura 1 | sin repositorio |
| 2026-12-08 | Informe LaTeX de 3 páginas; `requirements-lock.txt` convertido de UTF-16 (PowerShell) a UTF-8 sin cambiar su contenido. | `informe/main.tex` | Compilación pdfLaTeX + BibTeX; revisión de estructura del ZIP | sin repositorio |
| 2026-12-08 | Entrega limitada a lo solicitado: se retiraron archivos de instrucciones de la plantilla, la plantilla de defensa individual (se entrega aparte), configuración de editor y archivos temporales y binarios del solver; README reescrito. | Estructura del ZIP | Reproducción desde una copia extraída: `pytest` y `postproceso.py` con resultados idénticos | sin repositorio |

## Contribuciones y revisión cruzada
- Luis Muñoz: preparación del código y del informe (con asistencia de IA declarada en `USO_IA.md`); revisión de las salidas recibidas.
- Gustavo Yáñez: ejecución de MAPDL/PyMAPDL con licencia (instalación, APDL, convergencia y barridos) y entrega de `salidas/` y `requirements-lock.txt`; revisión de la ejecución del código preparado.
