# Metodología de matriz documental automática

**Corte de datos:** temporada 2026/27, con las líneas estadísticas importadas y contrastadas hasta el 15-12-2026.  
**Versión del motor:** desk-scout-v14.

## Qué hace esta matriz

La matriz documental calcula una nota provisional únicamente cuando una estadística pública importada representa de forma razonablemente directa un criterio del rol. No pretende sustituir el análisis completo de vídeo ni convertir datos incompletos en una nota técnica global.

## Fuentes y trazabilidad

Cada puntuación conserva proveedor, competición, muestra, métrica original y URL de origen. Se priorizan registros oficiales de liga, federación, UEFA o club cuando están disponibles; también se conservan estadísticas de proveedores especializados (por ejemplo, Opta/Stats Perform y FBref) cuando son la fuente registrada para esa línea. La metodología de recogida de Opta se basa en definiciones estandarizadas de eventos y controles posteriores a partido: https://optaplayerstats.statsperform.com/en_GB/about

## Normalización

- Se utiliza una única línea doméstica de liga por jugador: la de mayor número de minutos entre las líneas etiquetadas como `league`. No se suman competiciones diferentes.
- Se comparan jugadores de la misma posición dentro del grupo actual de la base de datos; no se mezclan porteros y jugadores de campo.
- Goles, asistencias y participaciones de gol se normalizan por 90 minutos.
- Para porteros se utiliza el porcentaje de paradas publicado, siempre que exista muestra de tiros a puerta enfrentados.
- La nota se expresa en una escala 1–10 a partir del percentil de la cohorte. Se aplica una contracción hacia 5 cuando la muestra es reducida: minutos/900 para jugadores de campo y tiros enfrentados/40 para porteros.
- No se asigna nota con menos de 180 minutos de liga a jugadores de campo ni con menos de 20 tiros enfrentados a porteros.

## Correspondencia de indicadores

- **Paradas y blocajes:** porcentaje de paradas. Es un proxy de rendimiento bajo palos, no mide dificultad del tiro, colocación, blocaje ni uno contra uno.
- **Finalización / llegada al área / remate:** goles por 90. No mide xG, calidad del remate ni volumen de ocasiones.
- **Pase decisivo / último pase / creación de ocasiones:** asistencias por 90. No mide key passes, xA ni la calidad de la ocasión creada.
- **Producción ofensiva:** goles + asistencias por 90.

Los demás indicadores permanecen como **N/D** cuando no hay una estadística pública importada que los mida directamente. En particular, no se infieren velocidad, aceleración, potencia, resistencia, escaneo, posicionamiento, disciplina táctica, comunicación, personalidad o toma de decisiones a partir de goles, minutos, edad o reputación.

## Interpretación

La nota visible en la matriz es un **proxy documental parcial**, no una evaluación observacional ni una calificación de potencial. La cobertura indica qué porcentaje del peso de la matriz dispone de una métrica compatible. No se extrapola la nota parcial a criterios sin datos.

La comparación por percentiles es relativa a la cohorte de jugadores de esta base y no está ajustada por fuerza de liga, posesión, rol táctico exacto, calidad del rival o contexto del equipo. La publicación de una estadística por un proveedor no implica que todas las competiciones tengan idéntica cobertura.

## Referencias metodológicas

- Opta / Stats Perform, definiciones de eventos y controles de calidad: https://optaplayerstats.statsperform.com/en_GB/about
- Premier League, explicación de estadísticas y recogida de datos Opta: https://www.premierleague.com/en/stats/clarification
- CIES Football Observatory, clasificación de acciones y perfiles técnicos: https://football-observatory.com/IMG/pdf/perf_glossary_en.pdf


## Versión 15 · estimación razonada de todos los criterios

Desde la versión `desk-scout-v15`, cada criterio de la matriz recibe una puntuación provisional 1–10. La jerarquía es:

1. Estadística directa disponible (goles/90, asistencias/90, participaciones de gol/90 o porcentaje de paradas), normalizada frente a la cohorte posicional disponible y contraída según el tamaño de muestra.
2. Descriptor individual documentado en la ficha (por ejemplo, regate, movilidad, potencia, juego aéreo, asociación o velocidad) cuando guarda relación con la definición del criterio.
3. Si no existe evidencia individual específica para el criterio, estimación conservadora próxima al valor neutro, con confianza muy baja/baja y explicación explícita.

La puntuación incluye `assessment_type=reasoned_estimate`, estado, confianza, muestra, proveedor, URL y justificación. La etiqueta de estimación significa que no es una medición directa. No se presenta como dato objetivo ni como evaluación de vídeo. El volumen de minutos afecta a la confianza y a la contracción de la nota; no concede calidad por sí mismo.

**Importante:** una estimación subjetiva y trazable puede servir para priorizar jugadores y orientar el scouting, pero no convierte variables como velocidad máxima, escaneo, comunicación o posicionamiento en hechos medidos. Esas dimensiones deben validarse con vídeo o tracking cuando sea posible.
