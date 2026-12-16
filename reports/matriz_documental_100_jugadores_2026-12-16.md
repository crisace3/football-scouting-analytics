# Auditoría de matriz documental · 100 jugadores

**Fecha:** 16-12-2026  
**Versión:** `desk-scout-v13`  
**Estado:** matriz documental generada y guardada en Supabase para los 100 jugadores.

## Resultado de control

- 100/100 jugadores tienen un objeto de matriz documental con todos los criterios de su rol.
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
