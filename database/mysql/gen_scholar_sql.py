# -*- coding: utf-8 -*-
"""Genere 09_scholar_research.sql (base academique recherche) depuis docs/rapport/scholar_data.py."""
import os, sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "..", "docs", "rapport"))
import scholar_data as SD

OUT = os.path.join(HERE, "09_scholar_research.sql")


def q(s):
    return "'" + (s or "").replace("\\", "\\\\").replace("'", "''") + "'"


def build():
    L = []
    A = L.append
    A("-- ============================================================================")
    A("--  09_scholar_research.sql — Base academique RECHERCHE (Google Scholar / OpenAlex)")
    A(f"--  Donnees reelles consultees le {SD.CONSULTE}. Genere par gen_scholar_sql.py.")
    A("--  Tables : professors (enrichie) + scholar_metrics + publications + co_authors")
    A("--           + research_domains + professor_domains.")
    A("-- ============================================================================")
    A("SET NAMES utf8mb4;")
    A("")
    A("-- NB : table dediee research_professors (auto-suffisante, sans email fabrique).")
    A("--      Elle complete la table academique 'professors' sans la modifier ni dependre")
    A("--      de ses contraintes (email/matricule NOT NULL UNIQUE). Email : domaine verifie seul.")
    A("SET FOREIGN_KEY_CHECKS = 0;")
    for t in ("professor_domains", "scholar_metrics", "publications", "co_authors",
              "research_domains", "research_professors"):
        A(f"DROP TABLE IF EXISTS {t};")
    A("SET FOREIGN_KEY_CHECKS = 1;")
    A("")
    A("""CREATE TABLE research_professors (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
    A("")
    A("""CREATE TABLE scholar_metrics (
  id            BIGINT AUTO_INCREMENT PRIMARY KEY,
  professor_id  INT NOT NULL,
  citations     INT NULL,
  h_index       INT NULL,
  i10_index     INT NULL,
  source        VARCHAR(40)  NOT NULL DEFAULT 'Google Scholar',
  updated_at    DATE NULL,
  CONSTRAINT fk_metrics_prof FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  INDEX idx_metrics_prof (professor_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
    A("")
    A("""CREATE TABLE publications (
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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
    A("")
    A("""CREATE TABLE co_authors (
  id                    BIGINT AUTO_INCREMENT PRIMARY KEY,
  professor_id          INT NOT NULL,
  coauthor_name         VARCHAR(160) NOT NULL,
  nb_collaborations     INT NOT NULL DEFAULT 0,
  publications_communes TEXT NULL,
  CONSTRAINT fk_coauthor_prof FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  INDEX idx_coauthor_prof (professor_id),
  INDEX idx_coauthor_name (coauthor_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
    A("")
    A("""CREATE TABLE research_domains (
  id   BIGINT AUTO_INCREMENT PRIMARY KEY,
  nom  VARCHAR(120) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
    A("")
    A("""CREATE TABLE professor_domains (
  professor_id  INT NOT NULL,
  domain_id     BIGINT NOT NULL,
  PRIMARY KEY (professor_id, domain_id),
  CONSTRAINT fk_pd_prof   FOREIGN KEY (professor_id) REFERENCES research_professors(id) ON DELETE CASCADE,
  CONSTRAINT fk_pd_domain FOREIGN KEY (domain_id)    REFERENCES research_domains(id)    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
    A("")

    # 3) Domaines (distincts)
    A("-- 3) Domaines de recherche (referentiel)")
    domains = sorted({d for p in SD.PROFESSORS for d in p["domaines"]})
    vals = ", ".join(f"({q(d)})" for d in domains)
    A(f"INSERT INTO research_domains (nom) VALUES {vals};")
    A("")

    # 4) Seed par professeur (ids explicites)
    A("-- 4) Enseignants-chercheurs + metriques + publications + co-auteurs + domaines")
    A("")
    for p in SD.PROFESSORS:
        pid = p["id"]
        nom = p["nom"]
        A(f"-- [{pid}] {nom}")
        A("INSERT INTO research_professors (id, nom, first_name, last_name, departement, grade, "
          "specialite, laboratoire, email_domaine, scholar_url, openalex_id, role) VALUES")
        A(f"  ({pid}, {q(nom)}, {q(p['first'])}, {q(p['last'])}, {q(p['departement'])}, {q(p['grade'])}, "
          f"{q(p['specialite'])}, {q(p['laboratoire'])}, {q(p['email_domaine'])}, "
          f"{q(p['scholar_url'])}, {q(p['openalex_id'])}, {q(p['role'])});")
        cit = p["citations"] if p["citations"] is not None else "NULL"
        h = p["h_index"] if p["h_index"] is not None else "NULL"
        i10 = p["i10_index"] if p["i10_index"] is not None else "NULL"
        src = q(p["source_metrics"]) if p["source_metrics"] else "'-'"
        A(f"INSERT INTO scholar_metrics (professor_id, citations, h_index, i10_index, source, updated_at) "
          f"VALUES ({pid}, {cit}, {h}, {i10}, {src}, {q(SD.CONSULTE)});")
        for (titre, annee, venue, c) in p["publications"]:
            cc = c if c is not None else "NULL"
            A(f"INSERT INTO publications (professor_id, titre, annee, venue, citations) "
              f"VALUES ({pid}, {q(titre)}, {annee}, {q(venue)}, {cc});")
        for ca in p["co_auteurs"]:
            other = SD.find_prof(ca)
            common = SD.shared_publications(p, other) if other and other["id"] != pid else []
            nbc = len(common) if common else 1
            pc = " | ".join(c[0] for c in common[:3]) if common else None
            pc_sql = q(pc) if pc else "NULL"
            A(f"INSERT INTO co_authors (professor_id, coauthor_name, nb_collaborations, publications_communes) "
              f"VALUES ({pid}, {q(ca)}, {nbc}, {pc_sql});")
        if p["domaines"]:
            inlist = ", ".join(q(d) for d in p["domaines"])
            A(f"INSERT INTO professor_domains (professor_id, domain_id) "
              f"SELECT {pid}, id FROM research_domains WHERE nom IN ({inlist});")
        A("")

    A("-- Fin du script.")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    return len(L)


if __name__ == "__main__":
    n = build()
    print(f"OK 09_scholar_research.sql genere ({n} lignes).")
