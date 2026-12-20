-- Projet 2 — Requêtes SQL (DuckDB) sur les tables exportées par Python
-- Lancer : duckdb < code/p2_requetes.sql   (depuis le dossier du projet)

-- 1. Secteurs qui ont le plus progressé entre 2015 et 2025, avec leur survie à 5 ans
SELECT
    secteur,
    y2015                                         AS creations_2015,
    y2025                                         AS creations_2025,
    ROUND(100.0 * (y2025 - y2015) / y2015)        AS evolution_pct,
    ROUND(100 * s5)                               AS survie_5ans_pct
FROM read_csv_auto('data/entreprises_secteurs.csv')
WHERE y2015 >= 90
ORDER BY evolution_pct DESC
LIMIT 6;

-- 2. "Croissance ET solidité" : secteurs au-dessus de la médiane sur les deux critères
WITH s AS (
    SELECT secteur, (y2025 - y2015) / y2015 AS croissance, s5
    FROM read_csv_auto('data/entreprises_secteurs.csv')
    WHERE y2015 >= 90
)
SELECT secteur,
       ROUND(100 * croissance) AS croissance_pct,
       ROUND(100 * s5)         AS survie_5ans_pct
FROM s
WHERE croissance > (SELECT MEDIAN(croissance) FROM s)
  AND s5         > (SELECT MEDIAN(s5) FROM s)
ORDER BY s5 DESC;
