

CREATE TABLE IF NOT EXISTS etudiants (
    id INT(11) NOT NULL AUTO_INCREMENT,
    nom VARCHAR(100) NOT NULL,
    prenom VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    telephone VARCHAR(30) DEFAULT NULL,
    date_creation TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    motdepasse_hash VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS inscriptions (
    id INT(11) NOT NULL AUTO_INCREMENT,
    etudiant_id INT(11) NOT NULL,
    filiere VARCHAR(150) NOT NULL,
    niveau VARCHAR(30) NOT NULL,
    annee_academique VARCHAR(20) NOT NULL,
    date_inscription TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    statut VARCHAR(30) DEFAULT 'En attente',
    PRIMARY KEY (id),
    KEY etudiant_id (etudiant_id),
    CONSTRAINT inscriptions_ibfk_1
        FOREIGN KEY (etudiant_id) REFERENCES etudiants(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS dossiers (
    id INT(11) NOT NULL AUTO_INCREMENT,
    inscription_id INT(11) NOT NULL,
    nom_fichier VARCHAR(255) NOT NULL,
    chemin_fichier VARCHAR(500) NOT NULL,
    date_depot TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY inscription_id (inscription_id),
    CONSTRAINT dossiers_ibfk_1
        FOREIGN KEY (inscription_id) REFERENCES inscriptions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
