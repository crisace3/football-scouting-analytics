# Auditoría de consistencia — lote de 100 jugadores
Fecha de corte: 14-12-2026  
Archivo revisado: `100_jugadores_scouting_europa_18-25(1).csv`

**Nota de vigencia:** este documento conserva el historial de comprobaciones. Si una sección histórica indica que una estadística no se importó, prevalece el apartado final **Estado final de producción — 15-12-2026**, que recoge las reconciliaciones posteriores y el estado real de Supabase.

## Estado de producción comprobado — 15-12-2026


### Contraste oficial de clubes — Bundesliga 2026/27

### Contraste adicional — LaLiga, UEFA y Ligue 1

### Contraste adicional — Ajax, Eredivisie y Pro League

### Contraste adicional — perfiles de Eredivisie y Pro League












### Correcciones — Everton, Wolves, Braga y Benfica

- Hayden Hackney: Middlesbrough → Everton; DOB 26-06-2002, edad 24, pie derecho; Premier League 13 PJ/429 min/1 asistencia y League Cup 2 PJ/142 min/1 gol/1 asistencia.
- Mateus Mané: Wolves, DOB 16-09-2007, edad 19, pie derecho. No se importan estadísticas porque overview Opta indica 20 PJ/1.287 min y su breakdown indica 21 PJ/1.377 min.
- Bright Arrey-Mbi: Braga, DOB 26-03-2003, edad 23, pie izquierdo. Se retienen estadísticas por discrepancia entre overview y breakdown (Primeira Liga 5/314 vs 4/224; Conference League 6/363 vs 5/338).
- Gianluca Prestianni: Benfica, DOB 31-01-2006, edad 20, pie derecho; Primeira Liga 13 PJ/1.097 min/8 goles/4 asistencias; Europa League 9 PJ/477 min/5 goles/3 asistencias; Taça da Liga 1 PJ/18 min; Taça de Portugal 1 PJ/84 min/1 gol.

Fuentes:
- Hayden Hackney: https://theanalyst.com/players/894/hayden-hackney
- Mateus Mané: https://theanalyst.com/players/13377/mateus-mane
- Bright Arrey-Mbi: https://theanalyst.com/players/14785/bright-arrey-mbi
- Gianluca Prestianni: https://theanalyst.com/players/9028/gianluca-prestianni


### Correcciones — Porto y Al-Ittihad

- Oskar Pietuszewski: Porto, DOB 20-05-2008, edad 18, pie derecho; Primeira Liga 5 PJ/146 min/1 gol, Champions 4 PJ/184 min, Taça de Portugal 1 PJ/74 min.
- Borja Sainz: Porto, DOB 21-02-2001, edad 25, pie derecho. No se importan estadísticas por discrepancia Opta overview (14 PJ/470 min) frente a breakdown (13 PJ/454 min) en Primeira Liga.
- Martim Fernandes: Porto, DOB 18-01-2006, edad 20, pie derecho. Estadísticas no importadas por discrepancia overview (9/454) vs breakdown (8/374) en Primeira Liga.
- Roger Fernandes: Braga → Al-Ittihad; DOB 21-11-2005, edad 21, pie izquierdo. Se corrige la competición a Saudi Pro League.

Fuentes:
- Oskar Pietuszewski: https://theanalyst.com/players/10872/oskar-pietuszewski
- Borja Sainz: https://theanalyst.com/players/947/borja-sainz
- Martim Fernandes: https://theanalyst.com/players/11392/martim-fernandes
- Roger Fernandes: https://theanalyst.com/players/13419/roger-fernandes

### Contraste adicional — Fenerbahçe, Sparta, Sporting, AZ y Strasbourg

- Archie Brown: Gent → Fenerbahçe; DOB 28-05-2002, edad 24, pie izquierdo; Süper Lig 10 PJ/791 min/1 asistencia y Champions 10 PJ/870 min/3 goles/2 asistencias.
- Sivert Mannsverk: se corrige la competición Eredivisie → Czech First League; DOB 08-05-2002, edad 24, pie derecho; Sparta Praha 7 PJ/437 min y Europa League 4 PJ/285 min.
- Zeno Debast: Sporting, DOB 24-10-2003, edad 23, pie derecho; Primeira Liga 5 PJ/399 min y Champions 1 PJ/6 min.
- Rome-Jayden Owusu-Oduro: AZ, DOB 02-07-2004, edad 22, portero; no tiene partidos Eredivisie, pero registra 4 PJ/360 min con AZ II en Eerste Divisie.
- Samu Aghehowa: se mantiene Porto; Opta confirma DOB 05-05-2004, edad 22 y pie derecho. No se cargan estadísticas por discrepancia entre overview y career history.
- Conrad Harder: Sporting → Strasbourg, cedido desde RB Leipzig; DOB 07-04-2005, edad 21. No se cargan estadísticas por discrepancia entre overview y career history.

Fuentes:
- Archie Brown: https://theanalyst.com/players/8884/archie-brown
- Sivert Mannsverk: https://theanalyst.com/players/5545/sivert-mannsverk
- Zeno Debast: https://theanalyst.com/players/8666/zeno-debast
- Rome-Jayden Owusu-Oduro: https://theanalyst.com/players/16311/rome-jayden-owusu-oduro
- Samu Aghehowa: https://theanalyst.com/players/11378/samu-aghehowa
- Conrad Harder: https://theanalyst.com/players/6815/conrad-harder

### Contraste adicional — Eredivisie y cantera AZ

- Aske Adelgaard: Twente, DOB 10-11-2003, edad 23, pie izquierdo; Eredivisie 12 PJ/990 min/1 asistencia, Conference League 7 PJ/550 min, Europa League 2 PJ/136 min/1 gol y KNVB Beker 1 PJ/74 min.
- Ricardo Pepi: PSV, DOB 09-01-2003, edad 23, pie derecho; Eredivisie 12 PJ/660 min/4 goles/1 asistencia y Champions 3 PJ/194 min/1 gol.
- Anton Gaaei: Ajax, DOB 19-11-2002, edad 24, pie derecho; Eredivisie 5 PJ/388 min, Conference League 5 PJ/363 min/1 gol y KNVB Beker 1 PJ/90 min/1 gol/1 asistencia.
- Andrea Natali: se corrige AZ primer equipo → AZ II y Eredivisie → Eerste Divisie. DOB 28-01-2008, edad 18; 10 PJ/729 min/1 gol/1 asistencia en Eerste Divisie.

Fuentes:
- Aske Adelgaard: https://theanalyst.com/players/15148/aske-adelgaard
- Ricardo Pepi: https://theanalyst.com/players/8180/ricardo-pepi
- Anton Gaaei: https://theanalyst.com/players/9608/anton-gaaei
- Andrea Natali: https://theanalyst.com/players/16325/andrea-natali

### Correcciones — Hull, Millwall, Norwich, Portsmouth y Manchester United

- Brooke Norton-Cuffy: Millwall → Hull City; DOB 12-01-2004, edad 22, pie derecho. Premier League 10 PJ/350 min; Serie A 2 PJ/180 min y Coppa Italia 1 PJ/90 min/1 asistencia (Genoa).
- Romain Esse: Millwall cedido desde Crystal Palace; DOB 13-05-2005, edad 21, pie izquierdo. Se retiran sus estadísticas porque el resumen Opta (10 PJ/333 min/1 asistencia) contradice el historial de carrera (9 PJ/267 min/0 asistencias).
- Kellen Fisher: Norwich, DOB 05-05-2004, edad 22, pie derecho; Championship 8 PJ/484 min y League Cup 2 PJ/119 min.
- Jayden Meghoma: Portsmouth cedido desde Brentford; DOB 28-06-2006, edad 20, pie izquierdo; Championship 11 PJ/899 min.
- Harry Amass: Sheffield Wednesday → Manchester United; DOB 16-03-2007, edad 19, pie izquierdo; Champions League 2 PJ/29 min.

Fuentes:
- Brooke Norton-Cuffy: https://theanalyst.com/players/4701/brooke-norton-cuffy
- Romain Esse: https://theanalyst.com/players/925/romain-esse
- Kellen Fisher: https://theanalyst.com/players/968/kellen-fisher
- Jayden Meghoma: https://theanalyst.com/players/3838/jayden-meghoma
- Harry Amass: https://theanalyst.com/players/4181/harry-amass

### Correcciones — Championship, Ligue 1, Austria y Sunderland

- Amario Cozier-Duberry: se confirma Middlesbrough en préstamo desde Brighton; DOB 29-05-2005, edad 21; Championship 16 PJ/1.254 min/4 goles/7 asistencias.
- Mads Bidstrup: Salzburg → Olympique Lyonnais; DOB 25-02-2001, edad 25, pie derecho; Ligue 1 10 PJ/731 min/1 gol, Europa League 4 PJ/151 min, Champions 2 PJ/8 min.
- Chris Rigg: se corrige la competición a Premier League; DOB 18-06-2007, edad 19, pie izquierdo; Opta registra 6 PJ/283 min en Premier League y 2 PJ/134 min en Europa League.
- Karim Konaté: se confirma Salzburg, DOB 21-03-2004, edad 22 y pie derecho. No se cargan estadísticas porque el resumen de Opta y el desglose por competición muestran cifras no conciliadas.

Fuentes:
- Amario Cozier-Duberry: https://theanalyst.com/players/430/amario-cozier-duberry
- Mads Bidstrup: https://theanalyst.com/players/9234/mads-bidstrup
- Chris Rigg: https://theanalyst.com/players/5179/chris-rigg
- Karim Konaté: https://theanalyst.com/players/9213/karim-konate

### Correcciones — Serie B, Championship, Turquía y nuevas transferencias

- Tommaso Martinelli: se documentan DOB 06-01-2006, edad 20, Avellino, portero, pie derecho y cesión desde Fiorentina. No se importan estadísticas por discrepancia Opta 17 PJ/1.530 min frente a 16 PJ/1.440 min en la biografía.
- Kacper Tobiasz: Legia → Gaziantep FK; DOB 04-11-2002, edad 24, portero, pie izquierdo; 11 PJ/990 min en Süper Lig.
- Caspar Jander: Nürnberg → Southampton; DOB 23-03-2003, edad 23, pie derecho; 6 PJ/318 min en Championship. El rol específico MCD/MC sigue pendiente.
- Roony Bardghji: FC København → FC Barcelona; DOB 15-11-2005, edad 21.
- Sindre Walle Egeli: Nordsjælland → Ipswich Town; DOB 21-06-2006, edad 20, pie izquierdo; Premier League 2 PJ/19 min y EFL Cup 2 PJ/111 min/1 gol.

Fuentes:
- Tommaso Martinelli: https://theanalyst.com/players/4432/tommaso-martinelli
- Kacper Tobiasz: https://theanalyst.com/players/15383/kacper-tobiasz
- Caspar Jander: https://theanalyst.com/players/6778/caspar-jander
- Roony Bardghji: https://www.uefa.com/under21/teams/players/250165617--roony-bardghji/
- Barcelona squad: https://es.uefa.com/nationalassociations/teams/50080--barcelona/squad/
- Sindre Walle Egeli: https://theanalyst.com/players/6780/sindre-egeli
- Ipswich Town: https://www.itfc.co.uk/teams/

### Contraste UEFA — Sion, Beşiktaş y discrepancia de Darío Osorio

- Winsley Boteli: UEFA confirma FC Sion, DOB 05-07-2006, edad 20; 6 partidos, 443 minutos, 6 goles y 1 asistencia en Conference League.
- Semih Kılıçsoy: UEFA confirma DOB 15-08-2005, edad 21 y Beşiktaş; su plantilla UEFA de la Süper Lig confirma la pertenencia al equipo.
- Darío Osorio: se marca en conflicto y no se cambia el club. La ficha individual de UEFA Conference League indica Crystal Palace, mientras la plantilla UEFA Europa League de Midtjylland lo incluye en ese club. Requiere aclaración antes de corregir.

Fuentes:
- Winsley Boteli: https://www.uefa.com/uefaconferenceleague/clubs/players/250179741--winsley-boteli/
- Semih Kılıçsoy: https://www.uefa.com/under21/teams/players/250163518--semih-kilicsoy/
- Beşiktaş (Süper Lig): https://www.uefa.com/nationalassociations/teams/50157/squad/
- Darío Osorio individual: https://es.uefa.com/uefaconferenceleague/clubs/players/250181490--dario-osorio/
- Midtjylland UEFA squad: https://www.uefa.com/uefaeuropaleague/clubs/75795/squad/

### Correcciones adicionales — DFB Data Center

El registro oficial de la DFB permitió corregir cuatro movimientos que no estaban reflejados en la base:
- Finn Jeltsch: 1. FC Nürnberg → VfB Stuttgart; DOB 17-07-2006, edad 20; Bundesliga.
- Dennis Seimen: SC Paderborn → VfB Stuttgart; DOB 01-12-2005, edad 21; Bundesliga.
- Ibrahim Maza: Hertha BSC → Bayer 04 Leverkusen; DOB 24-11-2005, edad 21; Bundesliga.
- Max Weiß: Karlsruher SC → Burnley FC; DOB 15-06-2004, edad 22; Premier League.

Fuentes DFB:
- https://datencenter.dfb.de/en/data-center/people/402573/player
- https://datencenter.dfb.de/en/data-center/people/390269/player
- https://datencenter.dfb.de/en/data-center/people/402114/player
- https://datencenter.dfb.de/en/data-center/people/398445/player

### Actualización de transferencias — nueve perfiles

Se corrigieron nueve equipos/competiciones que habían quedado obsoletos:
- Mika Godts: Ajax → Paris Saint-Germain (Ligue 1). PSG confirma DOB 07-06-2005, edad 21, extremo y pie derecho. UEFA: 3 PJ, 256 min, 1 gol, 2 asistencias en Conference League.
- Kenneth Taylor: Ajax → SS Lazio (Serie A). Opta confirma DOB 16-05-2002, edad 24, pie izquierdo y 12 PJ/967 min/2 goles/2 asistencias.
- Malik Tillman: PSV → Bayer 04 Leverkusen (Bundesliga). Bayer confirma DOB 28-05-2002 y edad 24. Hay discrepancia de partidos (Bundesliga.com 12; Opta 11), por lo que no se importó estadística.
- David Møller Wolfe: AZ → Hamburger SV, cedido (Bundesliga). Premier League confirma la cesión y Opta confirma DOB 23-04-2002 y edad 24. Club propietario pendiente.
- Ruben van Bommel: AZ → PSV (Eredivisie). PSV confirma DOB 03-08-2004, edad 22 y rol de extremo izquierdo. Se corrigieron sus datos estadísticos a 10 PJ, 668 min, 2 goles y 3 asistencias según la ficha oficial PSV; se descartó una cifra agregada no equivalente.
- Paul Wanner: SV Elversberg → PSV (Eredivisie), según plantilla oficial.
- Oscar Gloukh: RB Salzburg → Ajax (Eredivisie), según plantilla oficial.
- Matteo Dams: PSV → Club Brugge (Jupiler Pro League), según plantilla oficial.
- Amar Dedić: RB Salzburg → Newcastle United (Premier League), según anuncio oficial del club.

Fuentes:
- PSG: https://www.psg.fr/en/content/mika-godts-joins-paris-saint-germain-psg-club-news-2026-2027
- UEFA: https://www.uefa.com/uefaconferenceleague/clubs/players/250154132--mika-godts/
- Opta (Taylor): https://theanalyst.com/players/7044/kenneth-taylor
- Bayer 04 (Tillman): https://www.bayer04.de/en-us/player/werkself/bayer-04-leverkusen/malik-tillman
- Premier League (Wolfe): https://www.premierleague.com/en/news/4705530/wolfe-heads-to-the-bundesliga
- Opta (Wolfe): https://theanalyst.com/players/6617/david-moller-wolfe
- PSV (Ruben van Bommel): https://www.psv.nl/en/teams/speler/ruben-van-bommel-5?season=2026-2027
- Eredivisie (PSV): https://eredivisie.nl/competitie/clubs/psv/
- Eredivisie (Ajax): https://eredivisie.nl/competitie/clubs/ajax/
- Pro League (Club Brugge): https://www.proleague.be/teams/club-brugge-4/squad
- Newcastle United: https://www.newcastleunited.com/en/news/newcastle-united-complete-amar-dedic-signing

### Contraste adicional — Serie B y clubes belgas

- Bjorn Meijer: se corrige Club Brugge → Sampdoria y Jupiler Pro League → Serie B. Sampdoria confirma DOB 18-03-2003; Pro League confirma pie izquierdo. Las estadísticas 2026/27 presentan diferencias entre proveedores y quedan sin importar.
- Raphael Onyedika: se corrige la competición a Bundesliga. Eintracht Frankfurt confirma DOB 19-04-2001, edad 25 y club; FBref identifica perfil CM/DM y Opta pie derecho. Los minutos de temporada discrepan entre Opta (1.149), biografía (1.075) y FBref (1.147); no se importa la línea estadística.
- Joel Ordóñez: Pro League confirma Club Brugge, DOB 21-04-2004, edad 22 y pie derecho.
- Matte Smets: plantilla oficial Pro League confirma KRC Genk y su inclusión en el grupo de defensores.
- Mario Stroeykens: partido oficial Pro League del 13-12-2026 confirma su participación con RSC Anderlecht.
- Jan Virgili y Nicolò Tresoldi: plantilla oficial Pro League 2026/27 confirma Club Brugge y su inclusión en el grupo de atacantes.

Fuentes:
- Sampdoria: https://www.sampdoria.it/player/202627-bjorn-meijer/
- Pro League (Bjorn Meijer): https://www.proleague.be/spillere/bjorn-meijer-79266
- Eintracht Frankfurt: https://en.eintracht.de/squad/raphael-onyedika/
- FBref: https://fbref.com/en/players/751a0fb5/Raphael-Onyedika
- Pro League (Joel Ordóñez): https://www.proleague.be/fr/joueurs/joel-ordonez-108887
- Pro League (KRC Genk): https://www.proleague.be/fr/equipes/krc-genk-6/squad
- Pro League (Anderlecht): https://www.proleague.be/wedstrijden/seizoen-2026-2027-jupiler-pro-league-14-rsc-anderlecht-vs-sporting-charleroi-713
- Pro League (Club Brugge): https://www.proleague.be/teams/club-brugge-4/squad

### Contraste adicional — PSV y Bayern

- Ryan Flamingo: Eredivisie confirma DOB 31-12-2002, edad 23, PSV y condición de defensor. Se incorpora la línea de temporada: 10 partidos, 5 titularidades, 535 minutos y 1 gol.
- Ismael Saibari: Bayern confirma el traspaso desde PSV, DOB 28-01-2001, edad 25 y pie derecho. Se actualiza a FC Bayern/Bundesliga y se importan estadísticas Opta: Bundesliga 8 PJ/362 min/2 goles/2 asistencias; Champions 3 PJ/130 min.

Fuentes:
- Eredivisie: https://eredivisie.nl/clubs/psv/spelers/ryan-flamingo/
- Bayern: https://app.fcbayern.com/en/teams/first-team/ismael-saibari
- Opta Analyst: https://theanalyst.com/players/7549/ismael-saibari

### Contraste adicional — Club Brugge y Brighton

- Kyriani Sabbe: Pro League confirma Club Brugge, edad 21 y pie derecho. No se cargan estadísticas por discrepancia entre la ficha indexada y la página abierta (12/933/1 frente a 13/1.023/2 en PJ/minutos/asistencias); se deja la discrepancia registrada.
- Maxim De Cuyper: la lista oficial de dorsales Premier League 2026/27 confirma Brighton; se actualizó la competición. El resto de sus campos sigue pendiente.

Fuentes:
- Pro League: https://www.proleague.be/spillere/kyriani-sabbe-109516
- Premier League: https://www.premierleague.com/en/news/4725682/all-20-premier-league-clubs-squad-numbers-for-202627-season


- Jorthy Mokio: DOB 29-02-2008, Ajax, 13 partidos, 11 titularidades, 920 minutos, 4 goles y 1 asistencia.
- Kees Smit: DOB 20-01-2006, AZ, 6 partidos, 4 titularidades, 373 minutos y 2 asistencias.
- Lucca Brughmans: Pro League oficial confirma DOB 27-06-2008, edad 18 y pie derecho. La ficha mantiene expresamente la discrepancia con otra fuente que mostraba 17-06-2008. Pro League registra 13 partidos y 1.170 minutos.

Fuentes oficiales:
- Jorthy Mokio: https://eredivisie.nl/clubs/ajax/spelers/jorthy-mokio/
- Kees Smit: https://eredivisie.nl/clubs/az/spelers/kees-smit/
- Lucca Brughmans: https://www.proleague.be/spillere/lucca-brughmans-122578


- Aaron Bouwman: Ajax confirma DOB 28-08-2007, edad 19, posición defensiva y 12 partidos de Eredivisie más 9 de Conference League.
- Givairo Read: Eredivisie confirma DOB 02-06-2006, Feyenoord, rol de lateral derecho y 16 partidos/16 titularidades/1.381 minutos/1 gol/6 asistencias.
- Joaquin Seys: Pro League confirma Club Brugge, edad 21, pie dominante izquierdo y 13 partidos/1.159 minutos/4 asistencias.

Fuentes oficiales:
- Ajax: https://www.ajax.nl/teams/ajax-1/aaron-bouwman
- Eredivisie: https://eredivisie.nl/clubs/feyenoord/spelers/givairo-read
- Eredivisie (rol de lateral derecho): https://eredivisie.nl/nieuws/talenten-vriendenloterij-eredivisie-2627/
- Pro League: https://www.proleague.be/spillere/joaquin-seys-117500


- Orri Óskarsson: LaLiga confirma Real Sociedad, fecha de nacimiento 29-08-2004, edad 22 y posición delantero. Se incorporó una línea oficial 2026/27: 14 partidos, 9 titularidades, 823 minutos, 4 goles y 1 asistencia.
- Ernest Poku: UEFA confirma Beşiktaş en sus plantillas 2026/27; se corrigió la competición doméstica a Süper Lig y se incorporó la línea europea: 4 partidos y 1 gol.
- Elias Jelert: la Ligue 1 identifica al jugador en la alineación de Le Havre en 2026/27; se corrigió la competición a Ligue 1. La evidencia es de alineación, no una ficha contractual completa.

Fuentes oficiales:
- LaLiga: https://www.laliga.com/es-GB/jugador/orri-oskarsson
- UEFA: https://www.uefa.com/uefaeuropaleague/clubs/50157/squad/
- Ligue 1: https://ligue1.com/en/articles/l1_article_5704-les-compositions-probables-ligue-1-2026-2027


Se contrastaron también los registros oficiales de plantilla de Bundesliga 2026/27. Se corrigieron club/competición y se añadieron fuentes para Jonas Urbig (Bayern), Maarten Vandevoordt (RB Leipzig), Sander Tangvik y Zakaria El Ouahdi (Hamburger SV), Jobe Bellingham y Konstantinos Karetsas (Borussia Dortmund), Assan Ouédraogo, Antonio Nusa y Johan Bakayoko (RB Leipzig), y Bilal El Khannouss (VfB Stuttgart). Fuente oficial: https://www.bundesliga.com/en/bundesliga/player

Además, Ousmane Diomande (Nottingham Forest) se contrastó en la lista oficial de plantillas de Premier League 2026/27. En conjunto, hay 20 fichas parciales con evidencia de club/competición. Fuente: https://www.premierleague.com/en/news/4725682/all-20-premier-league-clubs-squad-numbers-for-202627-season

### Contraste oficial de clubes — Premier League 2026/27

Se ha contrastado la plantilla/dorsales publicados por la Premier League el 22-09-2026 y se han actualizado competición y fuente de club de nueve perfiles: Christos Tzolis (Arsenal), Antoni Milambo (Brentford), Jorrel Hato y Geovany Quenda (Chelsea), Hugo Larsson y Shea Charles (Fulham), Brian Brobbey y Noah Sadiki (Sunderland), y Mateus Fernandes (Tottenham Hotspur). Fuente oficial: https://www.premierleague.com/en/news/4725682/all-20-premier-league-clubs-squad-numbers-for-202627-season

Estos nueve perfiles pasan a estado `partial`, confianza `medium`: solo se considera contrastado el equipo/plantilla y la competición. No se han rellenado fecha de nacimiento, posición o pie sin fuentes específicas. Este contraste corrige las etiquetas de competición que estaban desactualizadas en la ficha base.


Este bloque sustituye cualquier interpretación anterior sobre el estado de la base de datos. Se ha comprobado el proyecto Supabase real, no una copia local.

- `public.players`: 100 filas, IDs 1–100, sin huecos en ese rango, sin nombres duplicados normalizados y sin registros con ID >=101. No se ha borrado ningún jugador.
- Distribución actual: 10 registros por cada una de las 10 posiciones (POR, DFC, LD, LI, MCD, MC, MP, ED, EI y DC).
- Edades almacenadas: todas dentro de 18–25; esto es una validación de rango, no una certificación de las fechas de nacimiento.
- `player_audit`: 100 fichas. Estado actual tras contraste de plantilla oficial: 100 partial (confianza medium, con evidencia de club/competición y algunos campos adicionales), 0 pending, 0 conflict, 0 verified. La ausencia de DOB, posición, pie y fuentes individuales es deliberada: no se inventan.
- `player_season_stats`: 87 líneas con proveedor y URL de fuente, separadas por competición y ámbito, para Lucca Brughmans, Konstantinos Karetsas (Bundesliga y Champions), Brian Brobbey y Assan Ouédraogo (Bundesliga y Champions). No equivalen a una auditoría estadística completa de los 100.
- `evaluations`, `role_evaluations` y `matches`: 0 filas en la comprobación. No se han creado notas técnicas, tácticas o físicas ficticias ni partidos de relleno.
- Se corrigieron los equipos de los perfiles de la lista de cambios únicamente cuando el nombre exacto existía en la base de datos. Ejemplos comprobados: Aaron Bouwman → Ajax; Elias Jelert → Le Havre (cedido por Galatasaray); Sivert Mannsverk → AC Sparta Praha; Assan Ouédraogo → RB Leipzig; Konstantinos Karetsas → Borussia Dortmund; Brian Brobbey → Sunderland.
- Souffian El Karouani y Zak Sturge no aparecen en los 100 registros activos; no se ha sustituido ningún jugador ni se ha añadido uno nuevo por inferencia.
- Se aplicaron las migraciones `20261215143856_add_player_audit_and_season_stats`, `20261215154249_restrict_public_table_access`, `20261215154752_restrict_future_public_access` y `20261215155341_unique_player_names`. Las tablas nuevas están presentes, con RLS activado. Se revocaron todos los privilegios de tablas/secuencias a `anon` y `authenticated`; se comprobó que ambos roles no pueden leer `players` y que `service_role` sí conserva acceso.
- Los chequeos Supabase de salud no devuelven incidencias. El asesor de seguridad mantiene un aviso informativo de RLS sin políticas; al no existir privilegios públicos, los roles `anon` y `authenticated` no tienen acceso directo a las tablas. La app opera desde servidor con `service_role`.
- El esquema bootstrap `supabase/schema.sql` y las migraciones quedaron sincronizados en GitHub. Se añadió índice único case-insensitive y validación normalizada para impedir duplicados en altas/ediciones manuales. La app incorpora acceso mediante contraseña privada, formulario de auditoría, edición completa del perfil y CSV de importación flexible (1–500 registros). Los cambios de nombre/equipo/posición/pie invalidan automáticamente las verificaciones afectadas.

**Límite de cierre:** la auditoría individual de los 100 futbolistas sigue abierta. El despliegue actual exige añadir el secreto `[app] password = ...` en Streamlit Cloud; esa configuración no puede escribirse desde la conexión de GitHub/Supabase disponible. El repositorio conserva discrepancias de fuentes y datos pendientes; hasta que se contraste cada identidad, DOB, equipo, posición, pie y estadística con fuentes específicas, no deben marcarse como verificados ni asignarse valoraciones de rendimiento. La disponibilidad visual de la última versión de Streamlit no pudo confirmarse desde la herramienta de inspección externa.

## Resultado
- 100/100 filas revisadas estructuralmente.
- 10 jugadores por cada posición: POR, DFC, LD, LI, MCD, MC, MP, ED, EI y DC.
- 8 columnas físicas: una columna técnica `index` y los 7 campos de jugador requeridos por el importador.
- Las 100 edades declaradas en el CSV estaban dentro de 18–25; el contraste de fecha de nacimiento detectó que Souffian El Karouani tenía 26 años al corte y queda excluido del grupo elegible.
- Dos pies dominantes sin fuente: Lucca Brughmans y Mateus Mané. En el campo operativo `players.foot` constan como `Desconocida`, pero siguen sin validación en `player_audit`.
- 23 perfiles contrastados individualmente en la primera pasada; la segunda tabla elevó ese primer bloque a 31 nombres únicos. Las pasadas posteriores añadieron más perfiles y una sustitución; el total único actualizado debe recalcularse antes de cerrar la auditoría.
- No se han importado valoraciones a Supabase ni asignado notas técnicas sin evidencia.

## Correcciones y comprobaciones contrastadas
| Jugador | CSV | Resultado contrastado |
|---|---|---|
| Lucca Brughmans | KRC Genk | Genk; 13 partidos y 1.170 minutos (FotMob). |
| Tommaso Martinelli | US Avellino | Avellino; las cifras de temporada difieren entre Opta (17 apariciones en una sección y 16 en la biografía) y otras fuentes; no se importa una línea estadística. |
| Rome-Jayden Owusu-Oduro | AZ Alkmaar | Jong AZ en Eerste Divisie; 4 partidos, 360 minutos (FBref). |
| Jonas Urbig | 1. FC Köln | Bayern München (Opta Analyst). |
| Maarten Vandevoordt | KRC Genk | RB Leipzig (Bundesliga). |
| Sander Tangvik | Rosenborg BK | Hamburger SV (Bundesliga). |
| Ousmane Diomande | Sporting CP | Nottingham Forest (FBref). |
| Givairo Read | Feyenoord | Feyenoord; 15 partidos, 1.291 minutos, 5 asistencias (Opta Analyst). |
| Zakaria El Ouahdi | KRC Genk | Hamburger SV; salida confirmada en plantilla de Genk. |
| Elias Jelert | FC København | Le Havre (cedido por Galatasaray); Opta career history: 6 partidos, 432 minutos en Ligue 1. |
| Joaquin Seys | Club Brugge | Club Brugge; 13 partidos, 1.160 minutos, 4 asistencias (Opta Analyst). |
| Jorrel Hato | AFC Ajax | Chelsea (Soccerway). |
| Maxim De Cuyper | Club Brugge | Brighton; 14 partidos y más de 1.100 minutos (Futistik/FotMob). |
| Souffian El Karouani | FC Utrecht | Benfica (cedido por Al-Qadsiah; comunicado oficial del club). |
| Ryan Flamingo | PSV Eindhoven | PSV; 10 partidos y 534 minutos (Opta Analyst). |
| Raphael Onyedika | Club Brugge | Eintracht Frankfurt; Opta muestra 13/1.149 en la tarjeta y 12/1.075 en la biografía; discrepancia abierta, sin línea importada. |
| Noah Sadiki | Union SG | Sunderland; 14 partidos, 1.199 minutos (Opta Analyst). |
| Konstantinos Karetsas | KRC Genk | Borussia Dortmund; 9 partidos y 3 asistencias (Opta Analyst/Bundesliga). |
| Ernest Poku | AZ Alkmaar | Beşiktaş, cedido; 8 partidos, 287 minutos (FotMob). |
| Orri Óskarsson | FC København | Real Sociedad; 13 partidos, 734 minutos, 4 goles (Opta Analyst). |
| Brian Brobbey | AFC Ajax | Sunderland; Opta: 8 apariciones, 623 minutos, 3 goles y 0 asistencias en Premier League al 15-12-2026. |
| Ruud Nijstad | FC Twente | FC Twente; 18 años, 13 apariciones de liga (Eredivisie.tv/UEFA). |
| Zeno Debast | Sporting CP | Sporting CP (Opta Analyst). |

## Qué significa esta auditoría
La revisión estructural cubre los 100 registros. El primer bloque documentó 31 nombres únicos; las pasadas posteriores añadieron más perfiles, discrepancias y una sustitución de edad. El recuento único actualizado no debe inferirse sumando tablas, y los perfiles sin fuente individual siguen pendientes. No se ha entregado todavía un CSV definitivo con el estado individual de cada registro.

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


## Segunda pasada: contraste de plantillas y situación contractual — 15-12-2026
Se ha contrastado una selección adicional de nombres contra comunicados oficiales de clubes, plantillas UEFA y listados oficiales de liga. Estos controles permiten corregir equipo de competición, pero no equivalen a completar el scouting estadístico/técnico de los 100.

| Jugador | Club/equipo de competición a 15-12-2026 | Situación / evidencia |
|---|---|---|
| Lucca Brughmans | KRC Genk | Sigue en Genk durante 2026/27 tras acuerdo con Liverpool para incorporarse después de la temporada. Fuente oficial Liverpool. |
| Tommaso Martinelli | US Avellino | Cesión desde Fiorentina confirmada por Avellino. |
| Maarten Vandevoordt | RB Leipzig | Plantilla Bundesliga 2026/27. |
| Jonas Urbig | Bayern München | Plantilla UEFA/Bundesliga 2026/27. |
| Devyne Rensch | AS Roma | Plantilla UEFA 2026/27. |
| Ousmane Diomande | Nottingham Forest | Dorsales/plantilla oficial Premier League 2026/27. |
| Zakaria El Ouahdi | Hamburger SV | Traspaso confirmado por KRC Genk. |
| Jorrel Hato | Chelsea | Dorsales oficiales del Chelsea 2026/27. |
| Maxim De Cuyper | Brighton | Plantilla oficial Premier League 2026/27. |
| Souffian El Karouani | Benfica | Cesión desde Al-Qadsiah confirmada por Benfica. |
| Raphael Onyedika | Eintracht Frankfurt | Plantilla oficial de Eintracht. |
| Noah Sadiki | Sunderland | Plantilla oficial Premier League 2026/27. |
| Konstantinos Karetsas | Borussia Dortmund | Traspaso confirmado por Dortmund y Genk; estadísticas Opta. |
| Jobe Bellingham | Borussia Dortmund | Plantilla UEFA 2026/27. |
| Bilal El Khannouss | VfB Stuttgart | Plantilla Bundesliga 2026/27. |
| Johan Bakayoko | RB Leipzig | Plantilla Bundesliga 2026/27. |
| Antonio Nusa | RB Leipzig | Plantilla Bundesliga 2026/27. |
| Christos Tzolis | Arsenal | Plantilla oficial Premier League 2026/27. |
| Hugo Larsson | Fulham | Plantilla oficial Premier League 2026/27. |
| Mateus Fernandes | Tottenham Hotspur | Plantilla oficial Premier League 2026/27. |
| Shea Charles | Fulham | Plantilla oficial Premier League 2026/27. |
| Amario Cozier-Duberry | Middlesbrough | Cesión desde Brighton; listado de plantillas Premier League registra el movimiento y el destino. |
| Antoni Milambo | Brentford | Dorsales oficiales Brentford 2026/27. |
| Givairo Read | Feyenoord | Plantilla 2026/27 y participación de liga. |
| Nicolò Tresoldi | Club Brugge | Alineación oficial del club en Champions, octubre 2026. |

### Fuentes primarias y oficiales utilizadas
- [Liverpool — acuerdo por Lucca Brughmans y permanencia en Genk durante 2026/27](https://www.liverpoolfc.com/news/liverpool-agree-deal-sign-goalkeeper-lucca-brughmans)
- [US Avellino — Martinelli cedido por Fiorentina](https://www.usavellino1912.com/tommaso-martinelli-in-prestito-dalla-fiorentina/)
- [Bundesliga — plantillas 2026/27](https://www.bundesliga.com/en/bundesliga/news/bayern-munich-borussia-dortmund-rb-leipzig-stuttgart-champions-league-squads-39017)
- [UEFA — plantilla AS Roma](https://www.uefa.com/uefachampionsleague/clubs/50137/squad/)
- [Premier League — dorsales y plantillas 2026/27](https://www.premierleague.com/es/news/4725682)
- [KRC Genk — Zakaria El Ouahdi a Hamburger SV y Karetsas a Dortmund](https://www.krcgenk.be/en/news/4998/2)
- [Benfica — Souffian El Karouani, cedido por Al-Qadsiah](https://www.slbenfica.pt/es-es/agora/noticias/2026/09/01/futebol-benfica-el-karouani-reforco-contratacao)
- [Eintracht Frankfurt — plantilla 2026/27](https://en.eintracht.de/squad/)
- [Borussia Dortmund — fichaje de Karetsas](https://www.bvb.de/de/en/news/news-overview/news.html/2026/8/3/BVB-Signs-Konstantinos-Karetsas.html)
- [Chelsea — dorsales 2026/27](https://www.chelseafc.com/en/news/article/chelsea-squad-numbers-confirmed-for-the-2026-27-season)
- [Brentford — dorsales 2026/27](https://www.brentfordfc.com/en/news/first-team-2026-27-premier-league-squad-numbers-confirmed)
- [Inter — alineación oficial Club Brugge–Inter, octubre 2026](https://www.inter.it/en/news/team-news-inter-club-brugge-champions-league-26-27)
- [Opta Analyst — Lucca Brughmans](https://theanalyst.com/players/15023/lucca-brughmans)
- [Opta Analyst — Tommaso Martinelli](https://theanalyst.com/players/4432/tommaso-martinelli)
- [Opta Analyst — Konstantinos Karetsas](https://theanalyst.com/players/15021/konstantinos-karetsas)

### Discrepancias detectadas que impiden declarar el lote perfecto
- Lucca Brughmans: la página oficial de Genk indica fecha de nacimiento 17-06-2008, mientras que Opta muestra 27-06-2008. Debe resolverse contra documento federativo/registro del club antes de fijar el DOB definitivo. Edad a 15-12-2026: 18 en ambos casos.
- Souffian El Karouani: el CSV le asigna 25 años, pero su fecha de nacimiento 19-10-2000 implica 26 años a 15-12-2026. Corregir edad a 26 si el campo representa edad actual a fecha de corte.
- Las descripciones de notas del CSV están redactadas como afirmaciones de rendimiento y titularidad sin métrica ni enlace específico; no se han certificado como observaciones objetivas.
- El pie dominante de Lucca Brughmans y Mateus Mané continúa sin evidencia primaria en el lote.
- Las posiciones del CSV son posiciones de trabajo; deben contrastarse con el rol real y no sustituirse automáticamente por la etiqueta general del proveedor.

**Criterio de cierre:** un jugador solo se considera plenamente auditado cuando identidad/DOB, edad a fecha de corte, equipo actual, propietario/cesión, posición, pie dominante y estadísticas de la misma competición y temporada tienen fuentes identificables. La revisión de plantillas no valida por sí sola el resto de dimensiones.


## Mejoras técnicas del repositorio para trazabilidad e importación — 15-12-2026
Se añadieron al repositorio:
- `supabase/updates/player_audit_and_season_stats_2026-12-15.sql`: tablas `player_audit` y `player_season_stats`, con fecha de corte, equipo deportivo, club propietario, cesión, URLs de fuentes, estado/confianza, temporada, competición, proveedor, ámbito de muestra y métricas JSON.
- `supabase/updates/verified_stats_seed_2026-12-15.sql`: inserción idempotente de líneas verificadas para Lucca Brughmans (First Division A) y Konstantinos Karetsas (Bundesliga y Champions League), siempre separadas por competición.
- `src/db.py`: persistencia Supabase/SQLite, upserts idempotentes, validación de estadísticas no negativas y cargador JSON de auditoría/estadísticas por nombre de jugador.
- `app.py`: nueva interfaz para importar JSON de auditoría y estadísticas con fuentes.

### Orden de despliegue en Supabase
1. Ejecutar `player_audit_and_season_stats_2026-12-15.sql`.
2. Ejecutar `verified_club_corrections_2026-12-15.sql`.
3. Ejecutar `verified_stats_seed_2026-12-15.sql` cuando Brughmans y Karetsas estén registrados en `players`.

El seed estadístico solo añade tres líneas (Brughmans liga; Karetsas liga y Champions). No representa todavía las estadísticas completas de los 100. Si un jugador no existe en `players`, el SELECT de inserción no crea la línea, y el control final mostrará que falta.


## Tercera pasada: validación adicional y control de estadísticas — 15-12-2026

Se han contrastado cuatro perfiles adicionales y se han separado los casos con discrepancia estadística para evitar importar números no reconciliados:

| Jugador | Hallazgo verificado | Tratamiento |
|---|---|---|
| Aaron Bouwman | Ajax confirma DOB 28-08-2007, edad 19 a fecha de corte y equipo Ajax; perfil oficial registra 12 apariciones de Eredivisie y 9 de Conference League. | Corrección de club; estadísticas no importadas por discrepancia entre el resumen Opta y el relato del perfil. |
| Sivert Mannsverk | Sparta confirma traspaso permanente desde Ajax y lo incluye en su primer equipo; DOB 08-05-2002, 24 años y pie derecho corroborados por fuentes secundarias. | Corrección de club a AC Sparta Praha. |
| Assan Ouédraogo | Bundesliga confirma RB Leipzig, DOB 09-05-2006 y edad 20; FBref registra 1 aparición/34 minutos Bundesliga y 1 aparición/31 minutos Champions League. | Corrección de club y dos líneas estadísticas por competición. |
| Brian Brobbey | Opta confirma Sunderland, DOB 01-02-2002, 24 años, pie derecho y 8 apariciones/623 minutos/3 goles/0 asistencias en Premier League. | Corrección de club y línea estadística Premier League. |

### Discrepancias estadísticas abiertas — no importadas
- Raphael Onyedika: la tarjeta estadística de Opta muestra 13 partidos y 1.149 minutos, mientras que el texto biográfico del mismo perfil describe 12 partidos y 1.075 minutos. No se carga la línea hasta reconciliar el recuento.
- Zakaria El Ouahdi: Opta muestra 11 partidos y 809 minutos, mientras que la ficha de Bundesliga muestra 10 partidos y 719 minutos. Se conserva la fuente oficial de Bundesliga como referencia, pero no se carga una cifra única.
- Aaron Bouwman: Opta muestra 12 partidos/1.001 minutos en el bloque estadístico, pero su biografía narra 11/911; Ajax confirma 12 en Eredivisie y 9 en Conference League, pero no se ha reconciliado el agregado de minutos. No se importa su estadística.
- Lucca Brughmans: DOB sigue en conflicto entre fuentes del club y proveedor (10 días de diferencia); no fijar día exacto hasta confirmación documental.

Fuentes:
- [Ajax — ficha oficial Aaron Bouwman](https://english.ajax.nl/teams/ajax-1/aaron-bouwman)
- [Ajax — convocatoria europea de diciembre](https://english.ajax.nl/articles/ajax-travel-to-belgium-with-22-player-squad-for-stvv-away-clash/)
- [Sparta Praha — Mannsverk firma permanentemente](https://sparta.cz/en/novinky/44938-mannsverk-signs-permanently)
- [Sparta Praha — plantilla del primer equipo](https://sparta.cz/en/tymy/1-first-team/hraci)
- [Bundesliga — Assan Ouédraogo](https://www.bundesliga.com/en/player/assan-ouedraogo)
- [FBref — registros 2026/27 de Assan Ouédraogo](https://fbref.com/en/players/75e6fc2f/matchlogs/2026-2027/Assan-Ouedraogo-Match-Logs)
- [Opta — Brian Brobbey](https://theanalyst.com/players/6847/brian-brobbey)



## Sustitución del jugador fuera de rango de edad

Souffian El Karouani nació el 19-10-2000 y tenía 26 años a fecha 15-12-2026; por tanto, no cumple el filtro estricto 18–25. No debe permanecer en el lote objetivo de 100 elegibles. Candidato de sustitución para LI: **Zak Sturge (Millwall)**, nacido el 15-06-2004 (22 años), lateral izquierdo zurdo. Millwall confirma su posición y pertenencia al primer equipo; Opta registra 19 partidos, 1.546 minutos, 0 goles y 1 asistencia en Championship 2026/27 al corte consultado. Esta sustitución conserva la posición y el foco en una segunda división europea.

Fuentes:
- [Millwall — plantilla oficial, Zak Sturge como lateral izquierdo](https://www.millwallfc.co.uk/teams/)
- [Opta Analyst — Zak Sturge: DOB, edad, pie y estadísticas 2026/27](https://theanalyst.com/players/5708/zak-sturge)
- [Transfermarkt — Zak Sturge, perfil y fecha de nacimiento](https://www.transfermarkt.com/zak-sturge/profil/spieler/801472)



## Control previo de duplicados antes de cualquier limpieza

Se añadió `supabase/updates/duplicate_import_preflight_2026-12-15.sql`. Es estrictamente de solo lectura y muestra el total de jugadores, duplicados por nombre, registros desde ID 101 y el rango de IDs. Debe ejecutarse antes de eliminar registros. No se ha preparado ni ejecutado un DELETE automático porque primero hay que comprobar en la base real qué registros están duplicados y qué evaluaciones/historial cuelgan de ellos.


### Actualización de correcciones adicionales
- Elias Jelert: club de competición actualizado a Le Havre (cedido por Galatasaray), 23 años a fecha de corte. Opta muestra 6 apariciones/432 minutos en el historial por competición, mientras la tarjeta del perfil ofrece 7/522; se conserva el historial por competición y no se añade una línea al seed hasta reconciliar el resumen.
- [Opta Analyst — Elias Jelert](https://theanalyst.com/players/6804/elias-jelert)
- [Opta Analyst — historial de carrera de Elias Jelert](https://theanalyst.com/players/6804/elias-jelert/career)



### Mejoras finales de la aplicación

- Filtro de ámbito de mercado para separar 51 jugadores en ligas objetivo (segundas divisiones de grandes países y primeras divisiones menores), 48 que ya compiten en las cinco grandes primeras divisiones y 1 fuera de Europa (Saudi Pro League). Los perfiles que actualmente compiten en las grandes ligas se conservan como seguimiento, no se borran.


- Filtros en la base de jugadores por búsqueda, posición, competición, tramo de edad y estado de evaluación.
- Altas y ediciones manuales limitadas a edades 18–25, posiciones permitidas y etiquetas de pie normalizadas; errores de validación se muestran sin romper la interfaz.
- Prevención de duplicados por nombre normalizado tanto en altas como en ediciones, respaldada por índice único en PostgreSQL.
- Importación CSV flexible y exportaciones completas mantenidas.
- Acceso privado con contraseña obligatoria; la aplicación se bloquea de forma segura si falta el secreto `[app] password`.

## Cobertura final del lote — comprobación en Supabase (15-12-2026)

La auditoría se ha completado para los 100 registros a nivel de cobertura de fuente: las 100 fichas tienen al menos una fuente de club/equipo y estado `partial`. No se marca ninguna como `verified` porque la verificación completa requiere identidad, DOB, posición específica, pie dominante y club respaldados individualmente.

- 100 jugadores; IDs 1–100; 100 nombres únicos; 0 duplicados.
- 10 jugadores por cada posición (POR, DFC, LD, LI, MCD, MC, MP, ED, EI, DC).
- 100/100 fichas con fuente de club/equipo.
- 67/100 con DOB y edad a fecha de corte respaldadas.
- 49/100 con pie dominante y fuente.
- 10/100 con posición específica respaldada por fuente.
- 87 líneas estadísticas 2026/27 con proveedor y URL.
- 0 evaluaciones individuales, 0 evaluaciones por rol y 0 partidos. No se fabrican valoraciones técnicas sin observación/partido.
- 100 edades operativas entre 18 y 25; las edades de auditoría con DOB son coherentes con el corte 15-12-2026.
- Pie dominante normalizado en la base a `Derecha`, `Izquierda`, `Ambas`; 0 discrepancias entre `players.foot` y `player_audit.preferred_foot` cuando este último tiene fuente.
- 0 líneas estadísticas sin proveedor/URL, 0 minutos negativos y 0 casos de titularidades superiores a apariciones.

### Últimas correcciones de club e identidad

- Ben Doak: Bournemouth; DOB 11-11-2005, edad 21, pie derecho. No se importan estadísticas por diferencias de alcance entre fuentes.
- Ruud Nijstad: FC Twente; DOB 17-01-2008, edad 18, pie izquierdo; Eredivisie 13 PJ/1.125 min/1 gol y Conference League 4 PJ/360 min/1 gol.
- Georgiy Sudakov: Shakhtar → Benfica; DOB 01-09-2002, edad 24, pie ambidiestro.
- Darío Osorio: resuelto el conflicto anterior; Crystal Palace cedido por Midtjylland, DOB 24-01-2004, edad 22, pie izquierdo.
- André Gomes: Benfica → FC Alverca; DOB 20-10-2004, edad 22, portero; Liga Portugal 5 PJ/389 min.
- Yeremay Hernández: Deportivo, competición corregida a Primera División; DOB 10-12-2002. Se mantienen pendientes sus estadísticas por discrepancia de snapshots y se documenta la edad 23 que muestra Opta frente a 24 calculada por DOB al corte.
- Victor Froholdt, João Simões, Nicolás Raskin, Francesco Pio Esposito, Devyne Rensch y Antoñito Cordero: DOB, edad, equipo, pie dominante y estadísticas por competición cargadas con fuente Opta.
- Martin Baturina: Como, DOB 16-02-2003, edad 23, pie derecho; no se importan estadísticas por discrepancia de 13/702 frente a 14/748 en Serie A.

Fuentes de los últimos perfiles:
- Ben Doak: https://www.besoccer.com/player/ben-doak-902951
- Ruud Nijstad: https://fctwente.nl/nieuws/ruud-nijstad-verlengt-contract-bij-fc-twente
- Ruud Nijstad (UEFA): https://www.uefa.com/uefaconferenceleague/clubs/players/250197955--ruud-nijstad/
- Georgiy Sudakov (UEFA): https://www.uefa.com/uefaeuropaleague/clubs/players/250119181--georgiy-sudakov/
- Darío Osorio: https://www.cpfc.co.uk/teams/first-team/midfielder/dar-o-osorio/
- André Gomes: https://www.ligaportugal.pt/backoffice/assets/FC_Alverca_Casa_Pia_AC_Jornada_11_636e643705.pdf#page=9
- Yeremay Hernández: https://theanalyst.com/players/19209/yeremay-hernandez
- Victor Froholdt: https://theanalyst.com/players/10862/victor-froholdt
- João Simões: https://theanalyst.com/players/8652/joao-simoes
- Nicolás Raskin: https://theanalyst.com/players/9543/nicolas-raskin
- Francesco Pio Esposito: https://theanalyst.com/players/5847/francesco-pio-esposito
- Devyne Rensch: https://theanalyst.com/players/5526/devyne-rensch
- Antoñito Cordero: https://theanalyst.com/players/6185/antonito-cordero
- Martin Baturina: https://theanalyst.com/players/5854/martin-baturina



## Estado final de producción — 15-12-2026

Este apartado es la referencia definitiva para el estado actual y prevalece sobre notas históricas anteriores que hayan quedado superadas.

### Cobertura de plantilla y auditoría
- **100 jugadores** en Supabase, 100 nombres únicos, edades operativas entre 18 y 25 años y equipo/competición asignados.
- **100/100 fichas de auditoría** con fuente de club/equipo. Estado: 100 `partial`, 0 `verified`, 0 `pending`, 0 `conflict`. Ninguna ficha debe presentarse como completamente verificada.
- Cobertura individual: fecha de nacimiento 67/100; pie dominante con fuente 49/100; posición específica con fuente 10/100; fuente de club/equipo 100/100.
- 15 jugadores conservan discrepancias estadísticas documentadas entre snapshots/proveedores; en varios casos se seleccionó una fuente primaria más actual o un desglose por competición, conservando la diferencia como alerta. Además, 80 fichas mantienen al menos un campo pendiente, normalmente pie dominante, subposición o dato biográfico secundario.

### Estadísticas de temporada importadas
- **162 líneas estadísticas**, con proveedor y URL en todas ellas, correspondientes a los 100 jugadores.
- Desglose: 101 líneas de liga, 27 de copa, 26 de competiciones internacionales y 8 de alcance combinado.
- Validación: 0 fuentes/proveedores ausentes, 0 valores negativos y 0 titularidades superiores a partidos disputados.
- Las competiciones distintas se conservan separadas; no se suman para fabricar un total de liga.

### Dossiers y valoración inicial
- **100/100 informes de scouting** en `player_scouting_reports`, cada uno con rol propuesto, fortalezas documentadas, prioridades para revisar en vídeo, resúmenes técnico/táctico, limitaciones, estadísticas por competición y fuentes enlazadas.
- **93/100 jugadores** tienen un índice estadístico parcial calculado con la muestra disponible. **7/100** no tienen índice por ausencia de minutos de liga de primer equipo suficientes o por disponer solo de muestras de copa/reserva no comparables.
- **16 jugadores** están marcados como `insufficient_evidence`: incluye los 7 sin índice y 9 con muestras inferiores a 180 minutos. Esta etiqueta significa que hace falta más evidencia, no una valoración negativa.
- En jugadores de campo, el índice utiliza contribuciones de gol por 90 minutos comparadas con la muestra disponible de la misma posición; en porteros utiliza porcentaje de paradas o, si no está disponible, porterías a cero por partido. El resultado se reduce hacia 5 cuando la muestra es pequeña.
- El índice no está ajustado por fuerza de liga, posesión, rol exacto, calidad del rival ni contexto táctico. No equivale a una nota global, valoración de potencial o recomendación automática de fichaje. Los roles propuestos son hipótesis iniciales basadas en posición y notas de perfil.

### Valoraciones que permanecen pendientes de observación
La base de datos mantiene **0 evaluaciones técnicas observacionales, 0 evaluaciones de matriz por jugador y 0 partidos/observaciones registrados**. No se han inventado puntuaciones de técnica, táctica, físico, toma de decisiones o potencial donde no hay vídeo, tracking o informe presencial que las respalde. La matriz por posición está configurada por rol y cada jugador dispone de un rol de trabajo propuesto, pero las puntuaciones de los criterios observacionales deben completarse al analizar partidos.

### Correcciones y criterios de temporada aplicados
- **André Gomes:** equipo actualizado a Casa Pia AC; la línea 2026/27 corresponde a Primeira Liga, no a FC Alverca. Registro: 5 PJ, 389 min, 11 paradas, 1 portería a cero y 50% de paradas según Liga Portugal.
- **Max Weiß:** competición actualizada a EFL Championship 2026/27, no Premier League. Registro: 12 PJ, 1.080 min y 48,4% de paradas según Opta.
- **Rome-Jayden Owusu-Oduro:** se distingue AZ Alkmaar (club matriz) de Jong AZ (equipo de competición). Sus 4 PJ/360 min y 66,7% de paradas corresponden a Eerste Divisie con Jong AZ, no a Eredivisie con el primer equipo.
- **Tommaso Martinelli:** se adopta el snapshot corroborado por Opta overview, FBref y FotMob: Serie B, 17 PJ, 1.530 min, 51 paradas, 72,9% de paradas y 4 porterías a cero. Las fichas anteriores de 16/1.440 y 11/990 se conservan como snapshots desactualizados.
- **Raphael Onyedika:** se adopta 13 PJ/1.149 min/1 G en Bundesliga, corroborado por Opta stats y career history; la biografía anterior de 12/1.075 se considera desactualizada.
- **Nicolò Tresoldi:** se adopta el desglose Opta de 13 PJ/1.025 min/10 G/2 A en First Division A; se conserva una diferencia de minutos con xgEdge como alerta.
- **Mika Godts:** se adopta Opta overview/career history de 13 PJ/648 min/2 G/3 A; el stats breakdown anterior de 12/558 queda anotado.
- **Samu Aghehowa:** se adopta Opta overview/stats de 7 PJ/321 min/1 G/1 A en Primeira Liga; career history presenta un snapshot distinto y queda anotado.
- **Mateus Mané:** se adopta el desglose detallado Opta de 21 PJ/1.377 min/2 G/3 A en Championship; el overview anterior de 20/1.287 queda anotado.
- **Borja Sainz:** se adopta Opta overview/career history de 14 PJ/470 min/7 G/2 A en Primeira Liga; el breakdown anterior de 13/454/7/1 queda anotado.
- **Malik Tillman:** se adopta Opta overview/career history de 11 PJ/457 min/0 G/2 A en Bundesliga; el breakdown anterior de 12/463/1/2 queda anotado.
- **Georgiy Sudakov:** se adopta Opta career history y Liga Portugal oficial de 9 PJ/479 min/1 G/0 A en Primeira Liga; otros snapshots de 11/626 y 12/640 quedan documentados.
- **Martim Fernandes:** se adopta el desglose detallado Opta de 8 PJ/374 min/1 G en Primeira Liga; el overview de 9/454 queda anotado.
- **Jan Virgili:** se adopta Opta career history de 10 PJ/484 min/2 G/1 A en First Division A; el overview de 11/513 queda anotado.
- **Elias Jelert:** se adopta el registro actualizado de 7 PJ/520–522 min corroborado por Opta overview, FBref y TacticalInsights; el career history anterior de 6/432 queda anotado.
- **Finn Jeltsch, Zakaria El Ouahdi, David Møller Wolfe y Martin Baturina:** se adoptan los desgloses Opta actuales corroborados por overview/stats; los snapshots anteriores quedan anotados.
- **Romain Esse:** se adopta Opta overview/stats de 10 PJ/333 min/1 A en Championship; career history previo 9/267/0 queda anotado.
- **Winsley Boteli:** se incorpora Swiss Super League 16 PJ/893 min/7 G/4 A, además de su línea de Conference League.
- **Ben Doak:** se conserva el desglose Opta por competición (Premier League 10/103, Europa League 4/253 y League Cup 2/141); no se suman competiciones para generar una nota de liga.
- **Jugadores sin minutos suficientes:** Joel Ordóñez, Roony Bardghji y Roger Fernandes figuran con 0 apariciones de liga; Matteo Dams registra 1 aparición/0 minutos; Antoni Milambo no tiene minutos de Premier League; Harry Amass solo registra una muestra europea de 2/29; Sander Tangvik dispone de 2/180 en DFB Pokal, sin muestra de liga. Sus dossiers existen, pero no se les asigna un índice de rendimiento de liga.

### Seguridad y despliegue
- `player_scouting_reports` tiene RLS activado. `anon` y `authenticated` no tienen permiso de lectura; `service_role` conserva el acceso privado necesario.
- Las migraciones de Supabase están aplicadas.
- La última ejecución de GitHub Actions en `main` terminó correctamente; pruebas y compilación pasaron.
- La app genera dossiers faltantes al iniciar y permite recalcularlos desde **Informes de scouting** después de importar datos nuevos.
