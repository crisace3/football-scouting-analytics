# Football Scouting & Performance Analytics

Plataforma web local para organizar scouting individual, evaluaciones técnicas, comparativas y observaciones de partidos.

## Funcionalidades incluidas

- Base de datos local SQLite.
- Alta, edición, búsqueda y eliminación de jugadores.
- Evaluaciones de 5 dimensiones: técnica, táctica, físico, mental y toma de decisiones.
- Cálculo automático de valoración global.
- Historial de evaluaciones por jugador.
- Comparación visual de hasta cinco futbolistas mediante gráfico radar.
- Registro de partidos y observaciones tácticas.
- Importación y exportación de jugadores en CSV.
- Pruebas automáticas con pytest y GitHub Actions.

## Requisitos

- Python 3.10 o superior.
- Git (recomendado).
- Cuenta de GitHub para publicar el repositorio.

## Instalación local

```bash
git clone https://github.com/TU-USUARIO/football-scouting-analytics.git
cd football-scouting-analytics

python -m venv .venv
```

Activar entorno virtual:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Instalar dependencias y arrancar:

```bash
pip install -r requirements.txt
streamlit run app.py
```

La aplicación se abrirá normalmente en `http://localhost:8501`.

## Ejecutar tests

```bash
pytest -q
```

## Importar jugadores

Desde la sección **Importar / exportar**, carga un CSV con estas columnas:

```csv
name,team,position,age,foot,competition,notes
Jugador Ejemplo,Club Ejemplo,MC,21,Derecha,Competición,Centrocampista
```

## Datos y privacidad

La base de datos se crea automáticamente en `data/scouting.db`. Es un archivo local: no se suben datos a GitHub salvo que tú decidas añadirlos y hacer commit. No publiques información personal, médica o confidencial de jugadores sin autorización.

## Publicar en GitHub

1. Crea un repositorio vacío en GitHub llamado `football-scouting-analytics`.
2. Descomprime este proyecto y abre una terminal en su carpeta.
3. Ejecuta:

```bash
git init
git add .
git commit -m "Initial release: Football Scouting Analytics MVP"
git branch -M main
git remote add origin https://github.com/TU-USUARIO/football-scouting-analytics.git
git push -u origin main
```

Sustituye `TU-USUARIO` por tu usuario de GitHub.

## Próximas fases recomendadas

1. Plantillas de informes PDF con identidad visual configurable.
2. Matrices de valoración por posición y rol táctico.
3. Comparación con percentiles y datos de competición.
4. Integración de proveedores de datos mediante API, respetando sus licencias.
5. Etiquetado de vídeo y vinculación de clips a observaciones.
6. Modelos de IA como apoyo al análisis, siempre con validación del analista.

## Licencia

MIT. Consulta `LICENSE`.
