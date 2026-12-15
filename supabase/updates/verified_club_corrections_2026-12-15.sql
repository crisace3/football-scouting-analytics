-- Correcciones de club contrastadas en fuentes públicas (corte 15-12-2026).
-- Ejecutar en Supabase SQL Editor después de revisar los nombres en public.players.
-- Este script actualiza únicamente team; no modifica edades, posiciones ni evaluaciones.

BEGIN;

UPDATE public.players
SET team = CASE name
    WHEN 'Maarten Vandevoordt' THEN 'RB Leipzig'
    WHEN 'Sander Tangvik' THEN 'Hamburger SV'
    WHEN 'Ousmane Diomande' THEN 'Nottingham Forest'
    WHEN 'Zakaria El Ouahdi' THEN 'Hamburger SV'
    WHEN 'Jorrel Hato' THEN 'Chelsea'
    WHEN 'Maxim De Cuyper' THEN 'Brighton'
    WHEN 'Souffian El Karouani' THEN 'Benfica (cedido por Al-Qadsiah)'
    WHEN 'Raphael Onyedika' THEN 'Eintracht Frankfurt'
    WHEN 'Noah Sadiki' THEN 'Sunderland'
    WHEN 'Konstantinos Karetsas' THEN 'Borussia Dortmund'
    WHEN 'Ernest Poku' THEN 'Beşiktaş (cedido)'
    WHEN 'Orri Óskarsson' THEN 'Real Sociedad'
    WHEN 'Brian Brobbey' THEN 'Sunderland'
    WHEN 'Jorthy Mokio' THEN 'Ajax'
    WHEN 'Bilal El Khannouss' THEN 'Stuttgart'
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
    'Gianluca Prestianni','Oskar Pietuszewski','Francesco Pio Esposito','Yeremay Hernández'
);

-- Comprueba cuántos registros coinciden antes de confirmar.
SELECT name, team FROM public.players
WHERE name IN (
    'Maarten Vandevoordt','Sander Tangvik','Ousmane Diomande','Zakaria El Ouahdi',
    'Jorrel Hato','Maxim De Cuyper','Souffian El Karouani','Raphael Onyedika',
    'Noah Sadiki','Konstantinos Karetsas','Ernest Poku','Orri Óskarsson',
    'Brian Brobbey','Jorthy Mokio','Bilal El Khannouss','Jobe Bellingham',
    'Gianluca Prestianni','Oskar Pietuszewski','Francesco Pio Esposito','Yeremay Hernández'
)
ORDER BY name;

COMMIT;
