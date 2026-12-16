# Auditoría de matriz documental · 100 jugadores

**Fecha:** 16-12-2026  
**Versión:** `desk-scout-v13`  
**Estado:** 100 informes y matrices de rol guardados en Supabase; la versión v14 corrige el control de versiones del generador y conserva la trazabilidad de las puntuaciones.

## Resultado de control

- 100/100 jugadores tienen un informe de scouting y un objeto de matriz documental con los 6 criterios de su rol.
- 100/100 informes incluyen resumen técnico documental, propuesta táctica, límites de evaluación física y límites de toma de decisiones.
- 55/100 jugadores tienen al menos una puntuación numérica respaldada por una estadística pública compatible.
- 71 puntuaciones de criterio almacenadas en total.
- 71/71 puntuaciones tienen proveedor y URL de fuente.
- 0 puntuaciones fuera de la escala 1–10.
- 45 jugadores no tienen todavía una puntuación numérica en su matriz: en su rol y muestra actuales no hay un dato importado que mida directamente alguno de los criterios, o la muestra no alcanza el mínimo definido.
- Los criterios restantes aparecen como **N/D**, no como una nota inventada.

## Cobertura por posición

| Posición | Jugadores | Jugadores con al menos una nota | Notas de criterio |
|---|---:|---:|---:|
| DC | 10 | 9 | 9 |
| DFC | 10 | 0 | 0 |
| ED | 10 | 4 | 8 |
| EI | 10 | 8 | 15 |
| LD | 10 | 8 | 8 |
| LI | 10 | 4 | 4 |
| MC | 10 | 7 | 12 |
| MCD | 10 | 0 | 0 |
| MP | 10 | 10 | 10 |
| POR | 10 | 5 | 5 |
| **Total** | **100** | **55** | **71** |

## Por qué no se han puntuado todos los criterios

La base estadística actual dispone principalmente de apariciones, minutos, goles, asistencias y algunas métricas de portero. No contiene de forma homogénea, para los 100 jugadores y sus ligas, duelos defensivos, intercepciones, entradas, pases progresivos, centros completados, regates, xG/xA, velocidad, aceleraciones o datos de tracking.

Por eso la versión actual puntúa solo:
- Paradas y blocajes: porcentaje de paradas, con muestra suficiente.
- Finalización, remate y llegada al área: goles por 90 minutos.
- Pase decisivo, último pase y creación de ocasiones: asistencias por 90 minutos.
- Producción ofensiva: goles + asistencias por 90 minutos cuando el criterio existe en el rol.

No se extrapolan estas métricas a anticipación, duelos, posicionamiento, presión, velocidad, resistencia, comunicación, escaneo o toma de decisiones.

## Interpretación y siguiente fase

La nota visible es un **proxy documental parcial**, relativo a jugadores de la misma posición dentro de la base; no es una nota global, de potencial ni de encaje definitivo. No está ajustada por fuerza de liga, posesión, rival o rol táctico exacto.

Para completar cuantitativamente los criterios que siguen en N/D hay que incorporar estadísticas públicas específicas y comparables por competición (duelos, intercepciones, recuperaciones, pases progresivos, key passes, centros, regates y métricas de portería avanzadas). Hasta que esas fuentes estén disponibles, dejar N/D protege la calidad del scouting frente a una falsa precisión.

Metodología completa: [metodologia_matriz_documental.md](metodologia_matriz_documental.md).


## Estado de finalización

La base de informes y matrices está completa estructuralmente, pero **la evaluación numérica completa de los 600 criterios no está terminada**. Solo se han podido puntuar 71 criterios con evidencia estadística compatible. Los otros 529 criterios están descritos y ponderados, pero no tienen una puntuación numérica defendible con las estadísticas actualmente importadas. No se asignan valores ficticios al resto. Los informes técnicos son de escritorio y no equivalen a una evaluación observacional; la cobertura de datos públicos no permite calificar con rigor todas las dimensiones técnicas, tácticas y físicas de los 100 jugadores. Las 100 evaluaciones técnicas son documentales: describen qué evidencian las estadísticas y qué no pueden demostrar; no son notas observacionales de habilidad.

La ejecución de pruebas de GitHub Actions asociada al commit de aplicación v14 finalizó correctamente: https://github.com/crisace3/football-scouting-analytics/actions/runs/49785407672


## Evaluación documental en los 100 dossiers

Se actualizaron los campos técnicos de los 100 informes para expresar las métricas de producción disponibles (o su ausencia) y separar explícitamente la evidencia de rendimiento de las habilidades que no se pueden inferir. También se dejaron documentados los límites de evaluación física y de toma de decisiones en los 100 jugadores. Las tablas `evaluations`, `role_evaluations` y `matches` siguen sin registros de observación real; no se han rellenado automáticamente con notas ficticias.


## Corrección de visualización de la matriz · 16-12-2026

La auditoría de interfaz detectó por qué el usuario veía todas las barras en 5: la vista principal estaba mostrando los deslizadores de la evaluación observacional manual, inicializados deliberadamente en 5, en vez de representar visualmente las puntuaciones documentales calculadas desde `criterion_scores`.

Corrección aplicada en `app.py`:
- La matriz ahora representa cada puntuación documental disponible con una barra de progreso proporcional a su nota real sobre 10.
- Los criterios sin evidencia compatible se muestran como **N/D**, sin barra ni nota neutra.
- Se muestran junto a cada barra el peso, la métrica, el proveedor y el tamaño de muestra.
- La evaluación observacional manual queda separada dentro de un desplegable y rotulada como tal. Su valor inicial 5 se explica como punto de partida del formulario, no como nota del futbolista.
- No se han modificado ni inventado puntuaciones en la base de datos.

Verificación SQL posterior al cambio: 100 jugadores, 100 informes v14, 100 matrices documentales y 71 puntuaciones numéricas de criterio guardadas. La tabla estadística contiene principalmente apariciones, minutos, goles y asistencias; las únicas variables avanzadas presentes de forma limitada son métricas de portero. Por tanto, las 529 celdas restantes no pueden convertirse honestamente en puntuaciones con los datos importados actuales.

Commit de corrección de interfaz: `b82a197a39dd14d7b29d21122a671bf947a5da1b`.


## Auditoría de estimaciones razonadas · versión 15 · 16-12-2026

Se ha sustituido el comportamiento de celdas vacías por una estimación razonada para cada criterio de la matriz. Las estadísticas directas tienen prioridad; para el resto se usan descriptores individuales ya documentados, únicamente cuando corresponden semánticamente al criterio. En ausencia de evidencia específica se asigna una estimación conservadora cercana al centro de escala, con confianza muy baja y explicación.

La app regenera los 100 informes al detectar la versión `desk-scout-v15`. La interfaz muestra barras numéricas para todos los criterios y añade la confianza junto a la métrica, muestra y fuente cuando existen. La evaluación observacional sigue separada.

La versión 15 no afirma que las 600 celdas sean mediciones estadísticas: diferencia explícitamente puntuación estadística y estimación razonada. La calidad de cada inferencia queda indicada por el nivel de confianza.
