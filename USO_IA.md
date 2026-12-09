# Declaración de uso de IA

Se utilizó Claude (Anthropic, claude.ai) para comprender las instrucciones de la actividad, como apoyo en el código y en la redacción del informe. El código fue ejecutado y sus salidas revisadas. No se incluyeron datos personales ni credenciales en las consultas.

| Herramienta | Fecha | Consulta | Contenido incorporado | Comprobación independiente | Decisión |
|---|---|---|---|---|---|
| Claude (Anthropic, claude.ai) | 2026-12-07 | Comprender la consigna, la rúbrica y el material suministrado. | Ninguno directo; orientación sobre los pasos solicitados. | Contraste con la consigna y la rúbrica publicadas. | Usado como apoyo de lectura. |
| Claude (Anthropic) | 2026-12-07 | Completar los bloques PENDIENTE de `apdl/modelo_base.mac` y `src/modelo.py` según la consigna. | Comandos APDL (ET, KEYOPT, R, MP, D, F, *GET, ESEL/NSLE) y métodos PyMAPDL equivalentes. | Ejecución en MAPDL 2026 R1; APDL y PyMAPDL dan valores idénticos en M1; equilibrio e_R ≤ 6e−8 %; resultante nodal −qL. | Incorporado sin cambios tras la verificación. |
| Claude (Anthropic) | 2026-12-07 | Implementar la referencia Euler–Bernoulli por sección transformada. | `src/referencia.py` y `tests/test_referencia.py`. | Cálculo manual: ȳ=250 mm y D=1,70e13 N·mm² en el caso base; caso homogéneo de control en el test. | Incorporado. |
| Claude (Anthropic) | 2026-12-07/08 | Postproceso para generar verificacion.csv, la tabla de convergencia y las figuras desde los CSV. | `src/postproceso.py`. | Prueba con datos sintéticos (no entregados); revisión de las figuras y de las 127 filas de `salidas/verificacion.csv`. | Incorporado. |
| Claude (Anthropic) | 2026-12-08 | Borrador del informe LaTeX y de la bitácora a partir de los resultados. | Texto de `informe/main.tex` y `BITACORA.md`. | Todos los números del informe se leen de `informe/valores.tex` y de las tablas generadas desde `salidas/`; ningún valor proviene de la IA. | Incorporado tras la revisión del equipo. |

Los resultados numéricos provienen exclusivamente de MAPDL, ejecutado por el equipo el 2026-12-08. La microdefensa y el cuestionario individual se realizan sin asistencia generativa.
