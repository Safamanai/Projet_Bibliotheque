-- ════════════════════════════════════════
--  Bibliothèque Numérique — Schéma MySQL
-- ════════════════════════════════════════

CREATE DATABASE IF NOT EXISTS bibliotheque
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE bibliotheque;

CREATE TABLE IF NOT EXISTS livres (
  id_livre             INT AUTO_INCREMENT PRIMARY KEY,
  titre                VARCHAR(255) NOT NULL,
  auteur               VARCHAR(255) NOT NULL,
  categorie            VARCHAR(100) DEFAULT 'Roman',
  annee_publication    YEAR,
  quantite_disponible  INT DEFAULT 1,
  statut               ENUM('disponible','emprunté','réservé') DEFAULT 'disponible',
  created_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Données d'exemple
INSERT INTO livres (titre, auteur, categorie, annee_publication, quantite_disponible, statut) VALUES
  ('Les Misérables',           'Victor Hugo',           'Roman',          1862, 3, 'disponible'),
  ('Notre-Dame de Paris',      'Victor Hugo',           'Roman',          1831, 2, 'emprunté'),
  ('Le Comte de Monte-Cristo', 'Alexandre Dumas',       'Roman',          1844, 4, 'disponible'),
  ('Les Trois Mousquetaires',  'Alexandre Dumas',       'Roman',          1844, 2, 'réservé'),
  ('Madame Bovary',            'Gustave Flaubert',      'Roman',          1857, 1, 'disponible'),
  ('Germinal',                 'Émile Zola',            'Roman',          1885, 3, 'disponible'),
  ('L\'Assommoir',             'Émile Zola',            'Roman',          1877, 2, 'emprunté'),
  ('Le Petit Prince',          'Antoine de Saint-Exupéry', 'Général',     1943, 5, 'disponible'),
  ('Voyage au centre de la Terre', 'Jules Verne',       'Science-Fiction',1864, 2, 'disponible'),
  ('20 000 lieues sous les mers',  'Jules Verne',       'Science-Fiction',1870, 1, 'réservé'),
  ('1984',                     'George Orwell',         'Science-Fiction',1949, 3, 'disponible'),
  ('La Ferme des animaux',     'George Orwell',         'Roman',          1945, 2, 'disponible'),
  ('L\'Étranger',              'Albert Camus',          'Philosophie',    1942, 4, 'disponible'),
  ('La Peste',                 'Albert Camus',          'Philosophie',    1947, 3, 'emprunté'),
  ('Le Seigneur des Anneaux',  'J.R.R. Tolkien',        'Fantastique',    1954, 2, 'disponible');
