## Metodología de matriz documental

Consulta [la metodología completa de la matriz documental automática](reports/metodologia_matriz_documental.md), que explica qué indicadores se pueden puntuar con estadísticas públicas, cómo se normalizan y por qué otros permanecen como N/D.

# Football Scouting & Performance Analytics

**Scouting Intelligence**: espacio privado de captación para organizar la base de jugadores, las evaluaciones, el seguimiento y los informes.

## Pantallas

| Pantalla | Qué hace |
| --- | --- |
| Menú principal | Primera pantalla tras el acceso, con una entrada por sección. La botonera está en la parte superior de toda la app. |
| Centro de mando | Indicadores de la red, prioridades de visionado, calidad de la información y líderes por posición. |
| Jugadores | Alta, filtros (posición, competición, prioridad, edad, minutos, ámbito, observación), tabla y exportación CSV. |
| Base europea | Jugadores de ligas europeas construidos a partir de actas de partidos: filtros, detalle, índices 1–10 y exportación. |
| Ficha de jugador | Percentiles por posición, radar de rol, perfiles afines, evaluaciones, seguimiento, datos con fuentes, edición e informe PDF. |
| Comparador | De dos a cuatro jugadores: radares, tabla y exportación. |
| Mapa de talento | Campograma con los tres mejores de cada demarcación y ranking por posición. |
| Dispersión | Cruce de dos métricas con las medianas de la muestra. |
| Seguimiento | Fases de captación y nota del analista por jugador. |
| Partidos | Registro de partidos y observaciones tácticas. |
| Datos y calidad | Auditoría, importación y exportación, actualización de dossiers. |

Los percentiles comparan jugadores de la misma posición con al menos 180 minutos de liga y no están ajustados por nivel de liga. La matriz de rol automática es una estimación de escritorio, distinta de la observación propia.

## Datos y seguridad

- Persistencia con Supabase PostgreSQL cuando se configura; SQLite local como alternativa de desarrollo.
- Importación CSV (1–500 registros por lote, validación de edad y posición, control de duplicados).
- Registro de auditoría por jugador y estadísticas por temporada y competición con proveedor y URL.
- Acceso protegido por contraseña y eliminación de jugadores con confirmación.
- Pruebas automáticas con pytest y GitHub Actions.

La pantalla **Base europea** necesita la tabla `player_directory` (`supabase/migrations/20270101120000_add_player_directory.sql`).

La pantalla **Seguimiento** necesita la tabla `player_pipeline`: en un proyecto Supabase ya existente, aplica `supabase/migrations/20261224110000_add_player_pipeline.sql`. Sin ella, el resto de la aplicación funciona igual.

El tema visual está en `.streamlit/config.toml` y `src/ui/theme.py`.

## Publicación en Streamlit Community Cloud

1. Crea un proyecto en [Supabase](https://supabase.com/).
2. En Supabase, abre **SQL Editor**, crea una consulta y ejecuta el contenido de [supabase/schema.sql](supabase/schema.sql). El esquema activa RLS y revoca el acceso directo a los roles públicos; la aplicación opera desde el servidor con su clave privada.
3. En el proyecto de Streamlit Cloud, abre **Settings → Secrets** y añade:

```toml
[supabase]
url = "https://TU-PROYECTO.supabase.co"
key = "TU_CLAVE_DE_SERVIDOR"
```

Usa la clave de servidor (service role/secret key) solo en los secretos privados de Streamlit. Nunca la guardes en el repositorio, en archivos compartidos ni en el navegador. No uses la clave pública/anon para esta configuración de servidor sin diseñar antes políticas RLS específicas.

4. Añade también una contraseña privada de acceso a la app. Es obligatoria porque la aplicación utiliza una clave de servidor para operar con Supabase y no debe quedar abierta al público:

[app]
password = "UNA_CONTRASEÑA_LARGA_Y_UNICA"

No reutilices la clave de Supabase como contraseña ni guardes ninguna de las dos en GitHub. La app bloquea el acceso si falta esta contraseña y ofrece cierre de sesión.

5. Guarda los secretos y reinicia/redeploy la aplicación. La app seleccionará Supabase automáticamente cuando encuentre ambas variables. Si no existen, seguirá usando SQLite local y mostrará un aviso.

También se admiten las variables de entorno `SUPABASE_URL` y `SUPABASE_KEY`.

## Importante: datos existentes

La configuración de Supabase no migra automáticamente los datos que ya están en SQLite. Antes de activar Supabase:

1. Antes de nada, descarga en **Datos y calidad** las copias de jugadores, evaluaciones individuales, evaluaciones por rol, partidos/observaciones, auditorías, estadísticas de temporada, informes de scouting y seguimiento. Para editar y volver a importar jugadores, utiliza el archivo separado **jugadores importables**, que contiene solo las siete columnas admitidas.
2. En Supabase, importa los CSV en este orden: `players`, `evaluations`, `matches` (los IDs de jugador deben conservarse para mantener las relaciones).
3. Para un proyecto existente, aplica primero las migraciones versionadas de `supabase/migrations/` en orden cronológico. Importa también las tablas `role_evaluations`, `player_audit`, `player_season_stats` y `player_scouting_reports`, conservando `player_id` y `id` cuando proceda. No ejecutes todos los scripts de `supabase/updates/` indiscriminadamente: los scripts de corrección/seed son operaciones de datos específicas y deben revisarse contra el estado actual.
4. Tras importar, ejecuta en SQL Editor para sincronizar los contadores de IDs:

```sql
select setval(pg_get_serial_sequence('public.players','id'), coalesce(max(id), 1), max(id) is not null) from public.players;
select setval(pg_get_serial_sequence('public.evaluations','id'), coalesce(max(id), 1), max(id) is not null) from public.evaluations;
select setval(pg_get_serial_sequence('public.matches','id'), coalesce(max(id), 1), max(id) is not null) from public.matches;
select setval(pg_get_serial_sequence('public.role_evaluations','id'), coalesce(max(id), 1), max(id) is not null) from public.role_evaluations;
select setval(pg_get_serial_sequence('public.player_audit','id'), coalesce(max(id), 1), max(id) is not null) from public.player_audit;
select setval(pg_get_serial_sequence('public.player_season_stats','id'), coalesce(max(id), 1), max(id) is not null) from public.player_season_stats;\nselect setval(pg_get_serial_sequence('public.player_scouting_reports','id'), coalesce(max(id), 1), max(id) is not null) from public.player_scouting_reports;
```

5. Añade los secretos de Supabase en Streamlit Cloud y reinicia la app.
6. Comprueba que jugadores, evaluaciones individuales y por rol, auditorías, estadísticas y partidos aparecen correctamente y crea un registro de prueba.

No borres la instancia anterior ni los CSV hasta verificar la migración.

## Estado de los datos (corte 31-12-2026)

- Cartera: 100 jugadores, todos con fecha de nacimiento. La auditoría sigue en estado `partial`.
- Base europea (tabla `player_directory`): 15.415 jugadores con minutos esta temporada; partidos registrados hasta el 30-12-2026.
- Fuentes: actas de [open-matchday](https://github.com/oladeeayo/open-matchday) (origen ESPN), fechas de nacimiento de [reep](https://github.com/withqwerty/reep) y perfiles de Transfermarkt recopilados en [football-datasets](https://github.com/salimt/football-datasets). Uso privado y no comercial; cada proveedor mantiene sus condiciones.
- No todos los campos están confirmados: cada ficha indica si su fecha coincide en dos fuentes y si las estadísticas cuadran con los marcadores.
- Las notas de vídeo y los atributos físicos/mentales siguen pendientes de observación real. No se generan puntuaciones ficticias.

## Desarrollo local

```bash
git clone https://github.com/crisace3/football-scouting-analytics.git
cd football-scouting-analytics
python -m venv .venv
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`

macOS/Linux: `source .venv/bin/activate`

```bash
pip install -r requirements.txt
streamlit run app.py
```

Sin credenciales Supabase, el desarrollo local usa `data/scouting.db`.

## Auditoría y estadísticas

La pestaña **Auditoría y estadísticas** (en Datos y calidad) muestra el estado de verificación de cada jugador y las líneas estadísticas por temporada/competición. Una ficha solo puede marcarse como `verified` si incluye fecha de nacimiento, equipo, posición, pie dominante y una fuente HTTP(S) para cada dimensión. La edad se recalcula contra la fecha de corte y se rechazan discrepancias. No se deben cargar notas de rendimiento como si fueran estadísticas oficiales.

Para un proyecto nuevo, utiliza `supabase/schema.sql` como bootstrap completo. Para proyectos ya existentes, utiliza las migraciones versionadas de `supabase/migrations/` en orden cronológico. Los scripts de `supabase/updates/` son operaciones de datos específicas; no los ejecutes en bloque ni sobre producción sin revisar previamente sus condiciones y efectos.

## Informes de scouting y matriz de rol

La aplicación genera automáticamente un dossier inicial para cada jugador a partir de las fuentes de identidad/club, las notas de perfil y las estadísticas de temporada disponibles. Los informes incluyen rol de trabajo propuesto, fortalezas documentadas, prioridades para revisar en vídeo, desglose por competición, fuentes enlazadas, limitaciones y prioridad de seguimiento.

El índice de producción es deliberadamente parcial:
- Jugadores de campo: contribuciones de gol por 90 minutos, comparadas únicamente con la muestra disponible de la misma posición.
- Porteros: porcentaje de paradas cuando la fuente lo aporta; si no, porcentaje de porterías a cero.
- El resultado se ajusta por tamaño de muestra y **no** es una nota global, una valoración técnica observacional ni una predicción de potencial.
- Las muestras inferiores a 180 minutos generan un índice muy reducido hacia 5, con prioridad `insufficient_evidence`; una ficha sin índice significa ausencia de minutos o métricas no comparables, no que el jugador sea malo.
- Los atributos técnicos, tácticos, físicos y de toma de decisiones que exigen vídeo o tracking permanecen pendientes de validación humana.

En **Datos y calidad → Dossiers** se puede actualizar toda la plantilla después de importar datos nuevos. La matriz por posición propone un rol de trabajo y conserva la evaluación observacional separada del índice estadístico.

## Tests

```bash
python -m compileall -q app.py src tests
pytest -q
```

## Privacidad y uso profesional

No introduzcas datos personales, médicos o confidenciales de futbolistas sin base legítima y autorización adecuada. Restringe el acceso al proyecto de Supabase y a los secretos de Streamlit. Programa exportaciones de respaldo y verifica restauraciones periódicamente.

## Roadmap

1. Percentiles ajustados por nivel de competición.
2. Scouting colectivo y análisis táctico.
3. Etiquetado de vídeo y vinculación de clips.
4. Mapas de calor, cuando haya datos de posición o eventos.
5. Integraciones de datos con licencias adecuadas.
6. IA como apoyo al analista, con validación humana.
