-- Correcciones de club contrastadas en fuentes públicas (corte 15-12-2026).
-- Ejecutar en Supabase SQL Editor después de revisar los nombres en public.players.
-- Actualiza team y, cuando procede, age a fecha de corte 15-12-2026. No modifica posiciones ni evaluaciones.

BEGIN;

UPDATE public.players
SET age = CASE name
    WHEN 'Souffian El Karouani' THEN 26
    WHEN 'Zak Sturge' THEN 22
    ELSE age
END,
team = CASE name
    WHEN 'Maarten Vandevoordt' THEN 'RB Leipzig'
    WHEN 'Sander Tangvik' THEN 'Hamburger SV'
    WHEN 'Ousmane Diomande' THEN 'Nottingham Forest'
    WHEN 'Zakaria El Ouahdi' THEN 'Hamburger SV'
    WHEN 'Jorrel Hato' THEN 'Chelsea'
    WHEN 'Maxim De Cuyper' THEN 'Brighton'
    WHEN 'Souffian El Karouani' THEN 'Benfica (cedido por Al-Qadsiah)'
    WHEN 'Lucca Brughmans' THEN 'KRC Genk'
    WHEN 'Tommaso Martinelli' THEN 'US Avellino (cedido por Fiorentina)'
    WHEN 'Devyne Rensch' THEN 'AS Roma'
    WHEN 'Johan Bakayoko' THEN 'RB Leipzig'
    WHEN 'Antonio Nusa' THEN 'RB Leipzig'
    WHEN 'Christos Tzolis' THEN 'Arsenal'
    WHEN 'Hugo Larsson' THEN 'Fulham'
    WHEN 'Mateus Fernandes' THEN 'Tottenham Hotspur'
    WHEN 'Shea Charles' THEN 'Fulham'
    WHEN 'Amario Cozier-Duberry' THEN 'Middlesbrough (cedido)'
    WHEN 'Antoni Milambo' THEN 'Brentford'
    WHEN 'Givairo Read' THEN 'Feyenoord'
    WHEN 'Raphael Onyedika' THEN 'Eintracht Frankfurt'
    WHEN 'Noah Sadiki' THEN 'Sunderland'
    WHEN 'Konstantinos Karetsas' THEN 'Borussia Dortmund'
    WHEN 'Ernest Poku' THEN 'Beşiktaş (cedido)'
    WHEN 'Orri Óskarsson' THEN 'Real Sociedad'
    WHEN 'Brian Brobbey' THEN 'Sunderland'
    WHEN 'Jorthy Mokio' THEN 'Ajax'
    WHEN 'Bilal El Khannouss' THEN 'Stuttgart'
    WHEN 'Sivert Mannsverk' THEN 'AC Sparta Praha'
    WHEN 'Aaron Bouwman' THEN 'Ajax'
    WHEN 'Assan Ouédraogo' THEN 'RB Leipzig'
    WHEN 'Zak Sturge' THEN 'Millwall'
    WHEN 'Jobe Bellingham' THEN 'Borussia Dortmund'
    WHEN 'Gianluca Prestianni' THEN 'Benfica'
    WHEN 'Oskar Pietuszewski' THEN 'FC Porto'
    WHEN 'Francesco Pio Esposito' THEN 'Inter'
    WHEN 'Yeremay Hernández' THEN 'Deportivo La Coruña'
    ELSE team
END
WHERE name IN (
    'Maarten Vandevoordt','Sander Tangvik','Ousmane Diomande','Zakaria El Ouahdi',
    'Jorrel Hato','Maxim De Cuyper','Souffian El Karouani','Raphael Onyedika',
    'Noah Sadiki','Konstantinos Karetsas','Ernest Poku','Orri Óskarsson',
    'Brian Brobbey','Jorthy Mokio','Bilal El Khannouss','Jobe Bellingham',
    'Gianluca Prestianni','Oskar Pietuszewski','Francesco Pio Esposito','Yeremay Hernández',
    'Sivert Mannsverk','Aaron Bouwman','Assan Ouédraogo','Zak Sturge',
    'Lucca Brughmans','Tommaso Martinelli','Devyne Rensch','Johan Bakayoko','Antonio Nusa',
    'Christos Tzolis','Hugo Larsson','Mateus Fernandes','Shea Charles','Amario Cozier-Duberry',
    'Antoni Milambo','Givairo Read'
);

-- Comprueba cuántos registros coinciden antes de confirmar.
SELECT name, age, team FROM public.players
WHERE name IN (
    'Maarten Vandevoordt','Sander Tangvik','Ousmane Diomande','Zakaria El Ouahdi',
    'Jorrel Hato','Maxim De Cuyper','Souffian El Karouani','Raphael Onyedika',
    'Noah Sadiki','Konstantinos Karetsas','Ernest Poku','Orri Óskarsson',
    'Brian Brobbey','Jorthy Mokio','Bilal El Khannouss','Jobe Bellingham',
    'Gianluca Prestianni','Oskar Pietuszewski','Francesco Pio Esposito','Yeremay Hernández',
    'Lucca Brughmans','Tommaso Martinelli','Devyne Rensch','Johan Bakayoko','Antonio Nusa',
    'Christos Tzolis','Hugo Larsson','Mateus Fernandes','Shea Charles','Amario Cozier-Duberry',
    'Antoni Milambo','Givairo Read'
)
ORDER BY name;

COMMIT;
