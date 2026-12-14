# Auditoría inicial de la base de scouting (14-12-2026)

## Alcance y criterio

Este informe registra únicamente comprobaciones que han podido contrastarse con fuentes públicas de la temporada 2026/27. No representa una auditoría completa de los 100 futbolistas del CSV original. No se asignan puntuaciones técnicas, tácticas, físicas o mentales a partir de datos insuficientes: las estadísticas de producción y participación no permiten inferir por sí solas comunicación, concentración, toma de decisiones o ejecución técnica en vídeo.

## Correcciones de club confirmadas

| Jugador | Club en CSV | Dato contrastado 2026/27 | Fuente |
|---|---|---|---|
| Ousmane Diomande | Sporting CP | Nottingham Forest | [FBref 2026/27 Big 5](https://fbref.com/en/comps/Big5/2026-2027/stats/players/2026-2027-Big-5-European-Leagues-Stats) |
| Zakaria El Ouahdi | KRC Genk | Hamburger SV | [Bundesliga – perfil y estadísticas 2026/27](https://www.bundesliga.com/en/player/zakaria-el-ouahdi) |
| Caspar Jander | 1. FC Nürnberg | Southampton | [FBref – Southampton 2026/27](https://fbref.com/en/squads/33c895d4/2026-2027/all_comps/Southampton-Stats-All-Competitions) |
| Noah Sadiki | Royale Union Saint-Gilloise | Sunderland | [Statto – estadísticas 2026/27](https://statto.pythonanywhere.com/stats/players?dir=asc&limit=all&season=2026-27&sort=player_name) |
| Brian Brobbey | AFC Ajax | Sunderland | [FBref 2026/27 Big 5](https://fbref.com/en/comps/Big5/2026-2027/stats/players/2026-2027-Big-5-European-Leagues-Stats) |

## Datos recientes contrastados (sin convertirlos automáticamente en notas)

- **Lucca Brughmans (Genk, POR):** 13 partidos y 1.170 minutos en la liga 2026/27, según [Opta Analyst](https://theanalyst.com/players/15023/lucca-brughmans/stats) y [FBref – Genk](https://fbref.com/en/squads/1e972a99/2026-2027/c37/Genk-Stats-Belgian-Pro-League).
- **Givairo Read (Feyenoord, LD):** 15 partidos, 1.291 minutos, 5 asistencias y datos de duelos/pases en Eredivisie 2026/27; véanse [Opta Analyst](https://theanalyst.com/players/8144/givairo-read) y [UEFA](https://www.uefa.com/uefachampionsleague/clubs/players/250183808--givairo-read/statistics/).
- **Aaron Bouwman y Ruud Nijstad:** aparecen en las tablas estadísticas de Eredivisie 2026/27 consultadas, pero esas tablas no bastan para construir una evaluación integral por rol. [Zerozero – estadísticas de jugadores](https://www.zerozero.pt/edicao/eredivisie-fase-regular-2026-27/219558/estatisticas-jogadores?stat=100).

## Resultado operativo

1. El CSV original no debe considerarse verificado en cuanto a club, edad, competición y descripción.
2. Las correcciones anteriores son concretas y tienen fuente; no deben extrapolarse a los demás registros.
3. No se han importado valoraciones automáticas con notas neutrales o inventadas.
4. El importador de evaluaciones auditadas ya está integrado en la aplicación. Permite cargar lotes identificados por `batch_id`, con las cinco dimensiones individuales y los criterios de rol ya existentes, y evita duplicar el mismo lote.
5. Para asignar puntuaciones válidas al conjunto completo hace falta completar la revisión estadística individual y, para indicadores observacionales, revisar vídeo/partidos. La ausencia de datos se debe dejar como pendiente, no como una nota media ficticia.

