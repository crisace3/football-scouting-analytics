# Auditoría de consistencia — lote de 100 jugadores
Fecha de corte: 14-12-2026  
Archivo revisado: `100_jugadores_scouting_europa_18-25(1).csv`

## Resultado
- 100/100 filas revisadas estructuralmente.
- 10 jugadores por cada posición: POR, DFC, LD, LI, MCD, MC, MP, ED, EI y DC.
- 8 columnas físicas: una columna técnica `index` y los 7 campos de jugador requeridos por el importador.
- Todas las edades declaradas están dentro del intervalo 18–25.
- Dos pies dominantes sin informar: Lucca Brughmans y Mateus Mané.
- 23 perfiles contrastados individualmente en esta pasada; 77 quedan pendientes de contraste individual.
- No se han importado valoraciones a Supabase ni asignado notas técnicas sin evidencia.

## Correcciones y comprobaciones contrastadas
| Jugador | CSV | Resultado contrastado |
|---|---|---|
| Lucca Brughmans | KRC Genk | Genk; 13 partidos y 1.170 minutos (FotMob). |
| Tommaso Martinelli | US Avellino | Avellino; 15 partidos de Serie B (FBref). |
| Rome-Jayden Owusu-Oduro | AZ Alkmaar | Jong AZ en Eerste Divisie; 4 partidos, 360 minutos (FBref). |
| Jonas Urbig | 1. FC Köln | Bayern München (Opta Analyst). |
| Maarten Vandevoordt | KRC Genk | RB Leipzig (Bundesliga). |
| Sander Tangvik | Rosenborg BK | Hamburger SV (Bundesliga). |
| Ousmane Diomande | Sporting CP | Nottingham Forest (FBref). |
| Givairo Read | Feyenoord | Feyenoord; 15 partidos, 1.291 minutos, 5 asistencias (Opta Analyst). |
| Zakaria El Ouahdi | KRC Genk | Hamburger SV; salida confirmada en plantilla de Genk. |
| Elias Jelert | FC København | Le Havre; 6 partidos, 432 minutos (Opta Analyst). |
| Joaquin Seys | Club Brugge | Club Brugge; 13 partidos, 1.160 minutos, 4 asistencias (Opta Analyst). |
| Jorrel Hato | AFC Ajax | Chelsea (Soccerway). |
| Maxim De Cuyper | Club Brugge | Brighton; 14 partidos y más de 1.100 minutos (Futistik/FotMob). |
| Souffian El Karouani | FC Utrecht | Benfica (cedido por Al-Qadsiah; comunicado oficial del club). |
| Ryan Flamingo | PSV Eindhoven | PSV; 10 partidos y 534 minutos (Opta Analyst). |
| Raphael Onyedika | Club Brugge | Eintracht Frankfurt; 13 partidos, 1.149 minutos (Opta Analyst). |
| Noah Sadiki | Union SG | Sunderland; 14 partidos, 1.199 minutos (Opta Analyst). |
| Konstantinos Karetsas | KRC Genk | Borussia Dortmund; 9 partidos y 3 asistencias (Opta Analyst/Bundesliga). |
| Ernest Poku | AZ Alkmaar | Beşiktaş, cedido; 8 partidos, 287 minutos (FotMob). |
| Orri Óskarsson | FC København | Real Sociedad; 13 partidos, 734 minutos, 4 goles (Opta Analyst). |
| Brian Brobbey | AFC Ajax | Sunderland; 10 apariciones, 8 goles, 672 minutos (SAFC Stats). |
| Ruud Nijstad | FC Twente | FC Twente; 18 años, 13 apariciones de liga (Eredivisie.tv/UEFA). |
| Zeno Debast | Sporting CP | Sporting CP (Opta Analyst). |

## Qué significa esta auditoría
La revisión estructural cubre los 100 registros. El contraste individual de club y estadísticas solo está cerrado para los 31 nombres únicos documentados entre ambas tablas; los otros 69 no deben interpretarse como confirmados. No se ha entregado todavía un CSV de control con el estado individual de cada registro.

Las estadísticas de temporada permiten describir participación y producción, pero no bastan para inferir concentración, comunicación, escaneo, orientación corporal, disciplina táctica o toma de decisiones contextual. Por tanto, no se han generado notas ficticias ni evaluaciones por rol. La aplicación ya admite importar un JSON de evaluaciones auditadas, pero ningún lote se ha cargado en Supabase.

## Fuentes
- [FBref — Tommaso Martinelli](https://fbref.com/en/players/968ddd14/Tommaso-Martinelli)
- [FBref — Rome-Jayden Owusu-Oduro](https://fbref.com/en/players/169df85b/Rome-Jayden-Owusu-Oduro)
- [Opta Analyst — Jonas Urbig](https://theanalyst.com/players/5541/jonas-urbig/stats)
- [Bundesliga — Maarten Vandevoordt](https://www.bundesliga.com/en/player/maarten-vandevoordt/)
- [Bundesliga — Sander Tangvik](https://www.bundesliga.com/en/player/sander-tangvik/)
- [FBref — Big 5 2026/27](https://fbref.com/en/comps/Big5/2026-2027/stats/players/2026-2027-Big-5-European-Leagues-Stats)
- [KRC Genk — plantilla 2026/27](https://footballsquads.co.uk/belgium/2026-2027/prolge/genk.htm)
- [Opta Analyst — Elias Jelert](https://theanalyst.com/players/6804/elias-jelert)
- [Soccerway — Jorrel Hato](https://www.soccerway.com/player/hato-jorrel/nFLCJBzK/)
- [Futistik — Maxim De Cuyper](https://futistik.com/en/player/m-de-cuyper?league=39&season=2026)
- [FBref — Souffian El Karouani](https://fbref.com/en/players/2e5a31cb/Souffian-El-Karouani)
- [Opta Analyst — Raphael Onyedika](https://theanalyst.com/players/7541/raphael-onyedika)
- [Opta Analyst — Noah Sadiki](https://theanalyst.com/players/6398/noah-sadiki)
- [Opta Analyst — Konstantinos Karetsas](https://theanalyst.com/players/15021/konstantinos-karetsas)
- [FotMob — Ernest Poku](https://www.fotmob.com/players/1251666/ernest-poku)
- [Opta Analyst — Orri Óskarsson](https://theanalyst.com/players/1686/orri-oskarsson)
- [SAFC Stats — Brian Brobbey](https://www.safcstats.co.uk/players/4/brian-brobbey)
- [Opta Analyst — Givairo Read](https://theanalyst.com/players/8144/givairo-read)
- [Opta Analyst — Joaquin Seys](https://theanalyst.com/players/8097/joaquin-seys)
- [Eredivisie.tv — Ruud Nijstad](https://www.eredivisie.tv/en/player/ruud-nijstad)
- [Opta Analyst — Ryan Flamingo](https://theanalyst.com/players/8177/ryan-flamingo)
- [Opta Analyst — Zeno Debast](https://theanalyst.com/players/8666/zeno-debast/stats)
- [FotMob — Lucca Brughmans](https://www.fotmob.com/players/1679949/lucca-brughmans)

**Conclusión:** auditoría estructural completa del archivo, contraste individual parcial (23/100) y evaluación técnica pendiente de observación/evidencia. No cargar el CSV original sin depurarlo.


## Ampliación de auditoría — actualización 15-12-2026
Se han añadido comprobaciones individuales adicionales con datos de temporada 2026/27. El total de jugadores con contraste individual documentado pasa de 23 a 30; quedan 70 pendientes de contraste individual. No se debe interpretar el dato como auditoría final de los 100.

| Jugador | Club contrastado | Datos 2026/27 observados | Fuente |
|---|---|---|---|
| Jorthy Mokio | Ajax | 13 partidos, 928 minutos, 4 goles y 1 asistencia en Eredivisie | Opta Analyst |
| Bilal El Khannouss | Stuttgart | 12 partidos, 610 minutos, 2 goles y 1 asistencia en Bundesliga | Opta Analyst |
| Jobe Bellingham | Borussia Dortmund | 13 partidos, 933 minutos y 2 asistencias en Bundesliga | Opta Analyst |
| Konstantinos Karetsas | Borussia Dortmund | 9 partidos, 392 minutos y 3 asistencias en Bundesliga | Opta Analyst |
| Gianluca Prestianni | Benfica | 13 partidos, 1.090 minutos, 8 goles y 4 asistencias en Primeira Liga; además 5 partidos europeos | FBref |
| Oskar Pietuszewski | FC Porto | 147 minutos, 1 gol y 0 asistencias en Liga Portugal | FotMob |
| Francesco Pio Esposito | Inter | 20 apariciones, 1.127 minutos, 9 goles y 1 asistencia en todas las competiciones | Tifolab |
| Yeremay Hernández | Deportivo La Coruña | 15 apariciones, 704 minutos, 1 gol y 1 asistencia en todas las competiciones | Tifolab |
| Noah Sadiki | Sunderland | 14 partidos y 1.199 minutos en Premier League | Opta Analyst |

### Notas de calidad
- Las cifras de diferentes fuentes pueden tener cortes temporales y ámbitos competitivos distintos. No comparar totales de liga con totales de todas las competiciones.
- En Prestianni, FBref informa 13 partidos, 1.090 minutos, 8 goles y 4 asistencias en liga; una fuente secundaria reporta 14 apariciones y 5 asistencias. Se conserva FBref como referencia principal y se registra la discrepancia.
- En Pio Esposito, el dato de 20 apariciones incluye todas las competiciones; no se presenta como cifra exclusiva de Serie A.
- Estas estadísticas no justifican notas técnicas o tácticas. Para evaluar criterios de rol se necesita vídeo codificado, datos de eventos/ tracking comparables o una observación documentada.

### Fuentes adicionales
- [Opta Analyst — Jorthy Mokio](https://theanalyst.com/players/9625/jorthy-mokio)
- [Opta Analyst — Noah Sadiki](https://theanalyst.com/players/6398/noah-sadiki)
- [Opta Analyst — Bilal El Khannouss](https://theanalyst.com/players/4070/bilal-el-khannouss)
- [Opta Analyst — Jobe Bellingham](https://theanalyst.com/players/5193/jobe-bellingham)
- [Opta Analyst — Konstantinos Karetsas](https://theanalyst.com/players/15021/konstantinos-karetsas)
- [FBref — Gianluca Prestianni](https://fbref.com/en/players/d203fb17/)
- [FotMob — Oskar Pietuszewski](https://www.fotmob.com/players/1647807/oskar-pietuszewski)
- [Tifolab — Francesco Pio Esposito](https://www.tifolab.com/players/345808?season=2026%2F27)
- [Tifolab — Yeremay Hernández](https://www.tifolab.com/players/295880?season=2026%2F27)


### Corrección posterior basada en fuente primaria — 15-12-2026
La mención anterior a Al-Qadsiah como club actual de Souffian El Karouani era incompleta. Benfica anunció oficialmente el 1 de septiembre de 2026 su incorporación cedido por Al-Qadsiah hasta el final de 2026/27. El campo `team` debe reflejar Benfica (cedido por Al-Qadsiah), no Al-Qadsiah como equipo de competición. Opta y Soccerway corroboran Benfica como equipo actual y la cesión.
Fuentes: [comunicado oficial Benfica](https://www.slbenfica.pt/es-es/agora/noticias/2026/09/01/futebol-benfica-el-karouani-reforco-contratacao), [Opta Analyst](https://theanalyst.com/players/7554/souffian-el-karouani), [Soccerway](https://www.soccerway.com/player/el-karouani-souffian/2a6uUHNC/).
