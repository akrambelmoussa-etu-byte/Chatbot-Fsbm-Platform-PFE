-- ============================================================================
--  09_scholar_research.sql — Base academique RECHERCHE (Google Scholar / OpenAlex)
--  Donnees reelles consultees le 2026-06-10. Genere par gen_scholar_sql.py.
--  Tables : professors (enrichie) + scholar_metrics + publications + co_authors
--           + research_domains + professor_domains.
-- ============================================================================
SET NAMES utf8mb4;

-- NB : table dediee research_professors (auto-suffisante, sans email fabrique).
--      Elle complete la table academique 'professors' sans la modifier ni dependre
--      de ses contraintes (email/matricule NOT NULL UNIQUE). Email : domaine verifie seul.
SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS professor_domains;
DROP TABLE IF EXISTS scholar_metrics;
DROP TABLE IF EXISTS publications;
DROP TABLE IF EXISTS co_authors;
DROP TABLE IF EXISTS research_domains;
DROP TABLE IF EXISTS research_professors;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE research_professors (
  id            INT PRIMARY KEY,
  nom           VARCHAR(120) NOT NULL,
  first_name    VARCHAR(80)  NULL,
  last_name     VARCHAR(80)  NULL,
  departement   VARCHAR(120) NULL,
  grade         VARCHAR(20)  NULL,
  specialite    VARCHAR(255) NULL,
  laboratoire   VARCHAR(180) NULL,
  email_domaine VARCHAR(80)  NULL,
  scholar_url   VARCHAR(255) NULL,
  openalex_id   VARCHAR(40)  NULL,
  role          VARCHAR(200) NULL,
  INDEX idx_rp_nom (nom),
  INDEX idx_rp_last (last_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE scholar_metrics (
  id            BIGINT AUTO_INCREMENT PRIMARY KEY,
  professor_id  INT NOT NULL,
  citations     INT NULL,
  h_index       INT NULL,
  i10_index     INT NULL,
  source        VARCHAR(40)  NOT NULL DEFAULT 'Google Scholar',
  updated_at    DATE NULL,
  CONSTRAINT fk_metrics_prof FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  INDEX idx_metrics_prof (professor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE publications (
  id            BIGINT AUTO_INCREMENT PRIMARY KEY,
  professor_id  INT NOT NULL,
  titre         VARCHAR(400) NOT NULL,
  annee         INT NULL,
  venue         VARCHAR(255) NULL,
  citations     INT NULL,
  lien          VARCHAR(255) NULL,
  CONSTRAINT fk_pub_prof FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  INDEX idx_pub_prof (professor_id),
  INDEX idx_pub_annee (annee),
  INDEX idx_pub_citations (citations)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE co_authors (
  id                    BIGINT AUTO_INCREMENT PRIMARY KEY,
  professor_id          INT NOT NULL,
  coauthor_name         VARCHAR(160) NOT NULL,
  nb_collaborations     INT NOT NULL DEFAULT 0,
  publications_communes TEXT NULL,
  CONSTRAINT fk_coauthor_prof FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  INDEX idx_coauthor_prof (professor_id),
  INDEX idx_coauthor_name (coauthor_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE research_domains (
  id   BIGINT AUTO_INCREMENT PRIMARY KEY,
  nom  VARCHAR(120) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE professor_domains (
  professor_id  INT NOT NULL,
  domain_id     BIGINT NOT NULL,
  PRIMARY KEY (professor_id, domain_id),
  CONSTRAINT fk_pd_prof   FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  CONSTRAINT fk_pd_domain FOREIGN KEY (domain_id)    REFERENCES research_domains(id)    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3) Domaines de recherche (referentiel)
INSERT INTO research_domains (nom) VALUES ('Analyse de sentiments'), ('Apprentissage automatique'), ('Apprentissage profond'), ('BERT'), ('Big data'), ('Chatbots'), ('Cloud computing'), ('Developpement informatique'), ('E-learning'), ('Fouille de donnees'), ('Gamification'), ('Gestion du trafic urbain'), ('Graphes neutrosophiques'), ('Intelligence artificielle'), ('Internet des objets (IoT)'), ('Moteurs de recherche'), ('NLP/TALN'), ('Orientation educative'), ('Reseaux'), ('Sante numerique'), ('Science des donnees'), ('Securite des reseaux'), ('Systemes intelligents'), ('Systemes tutoriels intelligents'), ('Theorie des graphes'), ('Web semantique');

-- 4) Enseignants-chercheurs + metriques + publications + co-auteurs + domaines

-- [1] Pr. El Habib Benlahmar
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (1, 'Pr. El Habib Benlahmar', 'El Habib', 'Benlahmar', 'Mathematiques et Informatique', 'PES', 'TALN, web semantique et apprentissage automatique', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', 'https://scholar.google.com/citations?user=upOdTrEAAAAJ&hl=fr', 'A5023525580', 'Encadrant de ce projet de fin d''etudes');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (1, 2791, 24, 61, 'Google Scholar', '2026-06-10');
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Machine learning algorithms for breast cancer prediction and diagnosis', 2021, 'Procedia Computer Science', 495);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'A review paper on artificial intelligence at the service of human resources management', 2020, 'Indonesian J. of Electrical Eng. and Computer Science', 196);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Topic modeling coherence: a comparative study between LDA and NMF models using COVID-19 corpus', 2020, 'International Journal of Advanced Trends in Computer Science', 109);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'A system for educational and vocational guidance in Morocco: Chatbot E-Orientation', 2020, 'Procedia Computer Science', 105);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Cross-platform mobile development approaches', 2014, 'IEEE Int. Colloquium on Information Science and Technology', 85);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Emotions recognition as innovative tool for improving students'' performance and learning approaches', 2020, 'Procedia Computer Science', 68);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Optimal control of an SIR model with delay in state and control variables', 2013, 'International Scholarly Research Notices', 63);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Breast cancer prediction and diagnosis through a new approach based on majority voting ensemble classifier', 2021, 'Procedia Computer Science', 59);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Perception layer security in the internet of things', 2020, 'Procedia Computer Science', 51);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (1, 'Load balancing in cloud computing using meta-heuristic algorithm', 2018, 'Journal of Information Processing Systems', 44);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Sanaa El Filali', 4, 'Machine learning algorithms for breast cancer prediction and diagnosis | Emotions recognition as innovative tool for improving students'' performance and learning approaches | Breast cancer prediction and diagnosis through a new approach based on majority voting ensemble classifier');
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Omar Zahour', 1, 'A system for educational and vocational guidance in Morocco: Chatbot E-Orientation');
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Kamal El Guemmat', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Mohamed Talea', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Ahmed Zellou', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Hicham Toumi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Fatima Zahra Fagroud', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Oumaima Hourrane', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (1, 'Lahbib Ajallouda', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 1, id FROM research_domains WHERE nom IN ('NLP/TALN', 'Web semantique', 'Apprentissage automatique', 'Apprentissage profond', 'Moteurs de recherche', 'Intelligence artificielle', 'Chatbots');

-- [2] Pr. Mohamed Talea
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (2, 'Pr. Mohamed Talea', 'Mohamed', 'Talea', 'Mathematiques et Informatique', 'PES', 'Theorie des graphes, systemes intelligents et reseaux', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', 'https://scholar.google.com/citations?user=3ztbunUAAAAJ&hl=fr', '', 'Professeur de l''enseignement superieur');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (2, 6794, 39, 122, 'Google Scholar', '2026-06-10');
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Single valued neutrosophic graphs', 2016, 'Journal of New Theory', 726);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Single valued neutrosophic graphs: degree, order and size', 2016, 'IEEE Int. Conference on Fuzzy Systems', 381);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Interval valued neutrosophic graphs', 2016, 'Critical Review / Infinite Study', 290);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Applying Dijkstra algorithm for solving neutrosophic shortest path problem', 2016, 'Int. Conf. on Advanced Mechatronic Systems', 249);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'An introduction to bipolar single valued neutrosophic graph theory', 2016, 'Applied Mechanics and Materials', 207);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Isolated single valued neutrosophic graphs', 2016, 'Neutrosophic Sets and Systems', 159);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Fusion of engineering insights and emerging trends: intelligent urban traffic management system', 2022, 'Information Fusion', 155);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Overview of road traffic management solutions based on IoT and AI', 2022, 'Procedia Computer Science', 149);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Decision-making method based on the interval valued neutrosophic graph', 2016, 'Future Technologies Conference', 144);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (2, 'Barriers to information technology adoption within small and medium enterprises: a systematic literature review', 2020, 'Int. Journal of Innovation and Technology Management', 138);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Said Broumi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Assia Bakali', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Florentin Smarandache', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Asmaa Ait Ouallane', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Ayoub Bahnasse', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Mortada Chouki', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'El Habib Benlahmar', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (2, 'Kamal El Guemmat', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 2, id FROM research_domains WHERE nom IN ('Theorie des graphes', 'Graphes neutrosophiques', 'Systemes intelligents', 'Reseaux', 'Internet des objets (IoT)', 'Gestion du trafic urbain');

-- [3] Pr. Sanaa El Filali
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (3, 'Pr. Sanaa El Filali', 'Sanaa', 'El Filali', 'Mathematiques et Informatique', 'PES', 'Internet des objets, intelligence artificielle et apprentissage automatique', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', 'https://scholar.google.com/citations?user=peesMqoAAAAJ&hl=fr', '', 'Professeure d''informatique');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (3, 1170, 13, 14, 'Google Scholar', '2026-06-10');
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Machine learning algorithms for breast cancer prediction and diagnosis', 2021, 'Procedia Computer Science', 495);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Smart irrigation system based on IoT and machine learning', 2022, 'Energy Reports', 189);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Emotions recognition as innovative tool for improving students'' performance and learning approaches', 2020, 'Procedia Computer Science', 68);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Breast cancer prediction and diagnosis through a new approach based on majority voting ensemble classifier', 2021, 'Procedia Computer Science', 59);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Perception layer security in the internet of things', 2020, 'Procedia Computer Science', 51);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Machine learning applications in supply chain management: deep learning model using optimized LSTM network for demand forecasting', 2022, 'Int. Journal of Intelligent Engineering & Systems', 41);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Implementation of smart irrigation using IoT and artificial intelligence', 2023, 'Mathematical Modeling and Computing', 31);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Impact of IoT devices in e-health: review on IoT in the COVID-19 context', 2021, 'Procedia Computer Science', 31);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'Overcome medical image data scarcity by data augmentation techniques: a review', 2022, 'Int. Conference on Microelectronics (ICM)', 24);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (3, 'IoT search engines: exploratory data analysis', 2020, 'Procedia Computer Science', 23);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'El Habib Benlahmar', 4, 'Machine learning algorithms for breast cancer prediction and diagnosis | Emotions recognition as innovative tool for improving students'' performance and learning approaches | Breast cancer prediction and diagnosis through a new approach based on majority voting ensemble classifier');
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Omar Zahour', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Kamal El Guemmat', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Mohamed Amine Naji', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Khaoula Aarika', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Mohamed Tabaa', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Cherkaoui Leghris', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Sara Ouahabi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Khadija Achtaich', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Mohamed Azouazi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (3, 'Ahmed Zellou', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 3, id FROM research_domains WHERE nom IN ('Internet des objets (IoT)', 'Intelligence artificielle', 'Apprentissage automatique', 'NLP/TALN', 'Sante numerique');

-- [4] Pr. Kamal El Guemmat
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (4, 'Pr. Kamal El Guemmat', 'Kamal', 'El Guemmat', 'Mathematiques et Informatique', 'PH', 'Science des donnees, e-learning et big data', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', 'https://scholar.google.com/citations?user=JtS68twAAAAJ&hl=fr', '', 'Chercheur');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (4, 402, 13, 15, 'Google Scholar', '2026-06-10');
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'Towards efficient irrigation management at field scale using new technologies', 2024, 'Agricultural Water Management', 40);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'Survey on the use of mobile learning based on mobile cloud computing', 2016, 'Int. J. of Interactive Mobile Technologies', 35);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'Towards developing a pocket therapist: an intelligent adaptive psychological support chatbot', 2021, 'Indonesian J. of Electrical Eng. and Computer Science', 34);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'A design of a multi-agent recommendation system using ontologies and rule-based reasoning', 2022, 'Int. Journal of Electrical & Computer Engineering', 22);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'A survey on routing protocols for vehicular ad-hoc networks', 2016, 'Indian Journal of Science and Technology', 20);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'A survey of distance learning in Morocco during COVID-19', 2021, 'Indonesian J. of Electrical Eng. and Computer Science', 19);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'Digital transformation in higher education: obstacle assessment and development of strategies', 2025, 'Engineering, Technology & Applied Science Research', 17);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'Predictive maintenance approaches: a systematic literature review', 2025, 'Journal of Industrial Engineering and Management', 15);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'IoT intrusion detection: a review of ML and DL-based approaches', 2024, 'Conference proceedings', 15);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (4, 'Clustering in vehicular ad-hoc network using artificial neural network', 2016, 'Int. Review on Computers & Software', 15);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'El Habib Benlahmar', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Mohamed Talea', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Sanaa El Filali', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Sara Ouahabi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Mohamed Azouazi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Mohamed Qbadou', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Khalifa Mansouri', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Hicham Toumi', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Zakaria Rimale', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (4, 'Abderrahim Tragha', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 4, id FROM research_domains WHERE nom IN ('Science des donnees', 'E-learning', 'Big data', 'Apprentissage automatique', 'Reseaux', 'Moteurs de recherche', 'Chatbots');

-- [5] Pr. Omar Zahour
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (5, 'Pr. Omar Zahour', 'Omar', 'Zahour', 'Mathematiques et Informatique', 'PH', 'Chatbots, orientation educative et TALN (BERT)', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'etu.univh2c.ma', 'https://scholar.google.com/citations?user=wUlKz4UAAAAJ&hl=fr', 'A5135956233', 'Chercheur (chatbots educatifs)');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (5, 182, 5, 4, 'Google Scholar', '2026-06-10');
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'A system for educational and vocational guidance in Morocco: Chatbot E-Orientation', 2020, 'Procedia Computer Science', 105);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'Towards a chatbot for educational and vocational guidance in Morocco', 2020, 'Int. Journal of Advanced Trends in Computer Science', 30);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'A comparative study of machine learning methods for automatic classification', 2020, 'Int. Association of Online Engineering', 14);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'Automatic classification of academic and vocational guidance questions', 2019, 'Int. Journal of Advanced Computer Science and Applications (IJACSA)', 11);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'Towards a system for predicting the category of educational questions using BERT', 2020, 'IJATCSE', 5);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'E-orientation: vers une modelisation des facteurs d''orientation scolaire', 2018, 'Conference TIM', 5);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'E-orientation: between prescription of theories and decision-making', 2016, 'Conference SITA', 5);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'Context-based word definition classification for Arabic', 2025, 'Int. Conf. on Innovative Research in Applied Science', 2);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'Intelligent automated resume analysis and ranking system', 2024, 'Int. Conference on Technology and Innovation Management', NULL);
INSERT INTO publications (professor_id, titre, annee, venue, citations) VALUES (5, 'Towards a system that predicts the category of educational questions using BERT', 2024, 'Engineering Applications of Artificial Intelligence', NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (5, 'El Habib Benlahmar', 1, 'A system for educational and vocational guidance in Morocco: Chatbot E-Orientation');
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (5, 'Sanaa El Filali', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (5, 'Oumaima Hourrane', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (5, 'Hafsa Ouchra', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (5, 'Zouheir Banou', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 5, id FROM research_domains WHERE nom IN ('Chatbots', 'NLP/TALN', 'BERT', 'Orientation educative', 'Apprentissage automatique', 'Intelligence artificielle');

-- [6] Pr. Sara Ouahabi
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (6, 'Pr. Sara Ouahabi', 'Sara', 'Ouahabi', 'Mathematiques et Informatique', 'PH', 'Cloud computing, securite des reseaux et e-learning', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', '', 'A5031413756', 'Responsable de la filiere Cybersecurite et Administration des Systemes et Reseaux');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (6, 149, 6, 4, 'OpenAlex', '2026-06-10');
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (6, 'Sanaa El Filali', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (6, 'Kamal El Guemmat', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (6, 'Mohamed Azouazi', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 6, id FROM research_domains WHERE nom IN ('Cloud computing', 'Securite des reseaux', 'NLP/TALN', 'E-learning', 'Analyse de sentiments');

-- [7] Pr. Khadija Achtaich
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (7, 'Pr. Khadija Achtaich', 'Khadija', 'Achtaich', 'Mathematiques et Informatique', 'PH', 'IoT, e-learning et intelligence artificielle pour l''education', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', '', 'A5039230215', 'Responsable de la filiere Administration Reseaux et Systemes');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (7, 95, 4, 3, 'OpenAlex', '2026-06-10');
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (7, 'Sanaa El Filali', 1, NULL);
INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) VALUES (7, 'El Habib Benlahmar', 1, NULL);
INSERT INTO professor_domains (professor_id, domain_id) SELECT 7, id FROM research_domains WHERE nom IN ('Internet des objets (IoT)', 'E-learning', 'Intelligence artificielle', 'Systemes tutoriels intelligents', 'Gamification');

-- [8] Pr. Nawal Sael
INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES
  (8, 'Pr. Nawal Sael', 'Nawal', 'Sael', 'Mathematiques et Informatique', 'PH', 'Developpement informatique et fouille de donnees', 'LTIM — Laboratoire Technologies de l''Information et Modelisation (FSBM)', 'univh2c.ma', '', '', 'Responsable de la filiere Developpement Informatique (Licence)');
INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) VALUES (8, NULL, NULL, NULL, '-', '2026-06-10');
INSERT INTO professor_domains (professor_id, domain_id) SELECT 8, id FROM research_domains WHERE nom IN ('Developpement informatique', 'Fouille de donnees');

-- Fin du script.
