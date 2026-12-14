# Football Scouting & Performance Analytics

Plataforma web para organizar scouting individual, evaluaciones, comparativas y observaciones de partidos.

## Funcionalidades

- Dashboard de scouting.
- Alta, edición, búsqueda y eliminación de jugadores.
- Evaluaciones de técnica, táctica, físico, mental y toma de decisiones.
- Valoración global e historial por jugador.
- Comparación visual de hasta cinco futbolistas.
- Registro de partidos y observaciones tácticas.
- Importación y exportación CSV.
- Persistencia con Supabase PostgreSQL cuando se configura; SQLite local como alternativa de desarrollo.
- Pruebas automáticas con pytest y GitHub Actions.

## Publicación en Streamlit Community Cloud

1. Crea un proyecto en [Supabase](https://supabase.com/).
2. En Supabase, abre **SQL Editor**, crea una consulta y ejecuta el contenido de [supabase/schema.sql](supabase/schema.sql).
3. En el proyecto de Streamlit Cloud, abre **Settings → Secrets** y añade:

```toml
[supabase]
url = "https://TU-PROYECTO.supabase.co"
key = "TU_CLAVE_DE_SERVIDOR"
```

Usa la clave de servidor (service role/secret key) solo en los secretos privados de Streamlit. Nunca la guardes en el repositorio, en archivos compartidos ni en el navegador. No uses la clave pública/anon para esta configuración de servidor sin diseñar antes políticas RLS específicas.

4. Guarda los secretos y reinicia/redeploy la aplicación. La app seleccionará Supabase automáticamente cuando encuentre ambas variables. Si no existen, seguirá usando SQLite local y mostrará un aviso.

También se admiten las variables de entorno `SUPABASE_URL` y `SUPABASE_KEY`.

## Importante: datos existentes

La configuración de Supabase no migra automáticamente los datos que ya están en el archivo SQLite del hosting. Antes de cambiar el backend, exporta los jugadores desde **Importar / exportar** y guarda el CSV. Las evaluaciones y partidos deben exportarse o migrarse por separado antes de abandonar la instancia SQLite. No borres la base anterior hasta verificar la nueva.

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

## Tests

```bash
pytest -q
```

## Privacidad y uso profesional

No introduzcas datos personales, médicos o confidenciales de futbolistas sin base legítima y autorización adecuada. Restringe el acceso al proyecto de Supabase y a los secretos de Streamlit. Programa exportaciones de respaldo y verifica restauraciones periódicamente.

## Roadmap

1. Matrices de valoración por posición y rol.
2. Informes PDF profesionales.
3. Percentiles y comparativas por competición.
4. Scouting colectivo y análisis táctico.
5. Etiquetado de vídeo y vinculación de clips.
6. Integraciones de datos con licencias adecuadas.
7. IA como apoyo al analista, con validación humana.
