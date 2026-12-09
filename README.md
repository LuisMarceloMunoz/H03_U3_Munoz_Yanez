# H03 · Viga bicapa madera–hormigón automatizada en APDL y PyMAPDL

Equipo Munoz_Yanez: Luis Muñoz y Gustavo Yáñez. Unidad 3, Hito 3.

Modelo 2D (PLANE182, tensión plana con espesor b = 200 mm) de una viga bicapa simplemente apoyada:
caso base en APDL, automatización en PyMAPDL, estudio de malla M1–M3, barrido de 9 casos (q, Ec) y
comparación con una referencia Euler–Bernoulli independiente.

## Contenido

| Carpeta / archivo | Contenido |
|---|---|
| `datos/` | Entradas: `modelo.json` (geometría, materiales, carga base), `mallas.csv`, `casos.csv` |
| `apdl/` | `modelo_base.mac` (caso M1 por comandos) y `malla_base.mac` (geometría suministrada) |
| `src/` | `modelo.py` (bloques PyMAPDL), `referencia.py` (Euler–Bernoulli), `postproceso.py`, `estudio.py` y `ejecutar_apdl_base.py` (lanzadores), `malla_2d.py` y `sesion.py` (suministrados) |
| `tests/` | `test_malla.py` (geometría suministrada) y `test_referencia.py` (referencia analítica) |
| `salidas/` | Una carpeta por ejecución MAPDL (resultados, registro por caso, comandos y versiones), además de `verificacion.csv` y `tabla_convergencia.csv` |
| `informe/` | `main.tex`, `referencias.bib`, tablas y valores generados, `figures/` y el PDF compilado `main.pdf` |
| `BITACORA.md`, `USO_IA.md`, `entrega.json` | Registro de decisiones, declaración de IA y datos de la entrega |
| `requirements.txt`, `requirements-lock.txt` | Dependencias y versiones exactas usadas |

## Requisitos

Ansys Mechanical APDL con licencia (usado: 2026 R1) y Python 3.12. Instalación: `python -m pip install -r requirements.txt`.
Si PyMAPDL no encuentra el motor, defina `MAPDL_EXECUTABLE` con la ruta de `ANSYS*.exe`.

## Reproducción (desde esta carpeta, en este orden)

```
python -m pytest -q
python src/ejecutar_apdl_base.py
python src/estudio.py --fase convergencia
python src/estudio.py --fase parametrico --malla M2
python src/postproceso.py --malla M2
```

`postproceso.py` regenera `salidas/verificacion.csv`, `salidas/tabla_convergencia.csv`, `informe/tabla_*.tex`,
`informe/valores.tex` e `informe/figures/*.pdf` solo a partir de los CSV/JSON de `salidas/`. Luego compile
`informe/main.tex` con pdfLaTeX, BibTeX, pdfLaTeX, pdfLaTeX.

## Resultados de esta entrega

- Malla elegida: M2. El cambio M2→M3 es 0,39 % en la flecha y 0,03 % en las tensiones (umbrales 2 % y 5 %).
- APDL y PyMAPDL coinciden en M1; las 127 comprobaciones de `verificacion.csv` se cumplen y no hubo casos fallidos.
- El barrido se ejecutó también en M3 (`parametrico_20261208_194031_357249`), solo como control de la malla.
- Las carpetas usadas por el postproceso están en `salidas/postproceso_fuentes.txt`.
- Se excluyeron los archivos binarios y temporales del solver (.db, .rst, .esav, .full, file*.err, .__tmp__); se conservan los registros de texto.
