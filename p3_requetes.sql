-- Projet 3 — Requêtes SQL (DuckDB) sur les tables exportées par Python

-- 1. Salaire médian affiché selon l'expérience demandée (offres hors freelance)
SELECT niveau,
       n                     AS offres_avec_salaire,
       med                   AS salaire_median_brut_annuel,
       q1 || ' – ' || q3     AS fourchette_q1_q3
FROM read_csv_auto('data/offres_salaires.csv')
WHERE niveau <> 'tous' AND niveau <> 'Non précisé'
ORDER BY med DESC, n DESC;

-- 2. Pour chaque outil : à quel point il est demandé aux débutants vs aux profils 5 ans et +
SELECT outil,
       ROUND(100.0 * SUM(nb) FILTER (WHERE niveau = 'Débutant accepté')
                   / MAX(n_offres) FILTER (WHERE niveau = 'Débutant accepté')) AS pct_debutant,
       ROUND(100.0 * SUM(nb) FILTER (WHERE niveau = '5 ans et +')
                   / MAX(n_offres) FILTER (WHERE niveau = '5 ans et +'))       AS pct_5ans_et_plus
FROM read_csv_auto('data/offres_outils_par_niveau.csv')
GROUP BY outil
ORDER BY pct_debutant DESC
LIMIT 8;
