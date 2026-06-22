# 🎓 FSBM Platform — Chatbot Intelligent & Référentiel Académique

> **Projet de Fin d'Études 2025/2026**
> Faculté des Sciences Ben M'Sick — Université Hassan II de Casablanca
> Filière Développement Informatique

---

## 👥 Équipe

| Membre | Rôle |
|--------|------|
| **AKRAM BELMOUSSA** | Architecte Backend & Intégration NLP |
| **ZAKARIA** | Frontend Angular & UX/UI |
| **NOUHAILA** | Base de Données & Contenu FAQ |

---

## 🏛️ Vue d'ensemble

Plateforme universitaire intelligente complète bâtie sur **architecture micro-services** :

```
┌────────────────────────────────────────────────────────────────┐
│                  Frontend Angular 17                │
└─────────────────────────┬──────────────────────────────────────┘
                          │ HTTP/JSON (via proxy.conf.json)
        ┌─────────────────┴─────────────────┐
        ▼                                   ▼
┌─────────────────┐                ┌──────────────────┐
│ chatbot-service │                │ academic-service │
│   FastAPI       │ ◀────HTTP────▶ │  FastAPI        │
│  NLP TF-IDF v2  │                │ Référentiel univ │
└────────┬────────┘                └─────────┬────────┘
         │                                   │
         └─────────────┬─────────────────────┘
                       ▼
                  MySQL 8.0
                  fsbm_db
```


- ✅ Architecture micro-services
- ✅ 2 micro-services FastAPI complets (chatbot + academic)
- ✅ MySQL : 16 tables, ~3000 étudiants, ~107 profs, 100+ modules
- ✅ MongoDB : 6 collections (reviews, feedbacks, sentiments…)
- ✅ NLP amélioré : TF-IDF n-grammes, mémoire conversationnelle, suggestions
- ✅ Dataset FAQ enrichi : 60+ intents (vs 24 initial)
- ✅ Frontend Angular 17 préservé + service academic.service.ts ajouté
- ✅ Logos FSBM + Département intégrés




---

## 📦 Stack technique

| Couche | Techno | Version |
|---|---|---|
| Frontend | Angular | 17.3 (standalone) |
| Backend | Python + FastAPI | 3.10+, FastAPI 0.110+ |
| ORM | SQLAlchemy async | 2.0+ |
| BDD relationnelle | MySQL | 8.0 |
| BDD documentaire | MongoDB | 7.0 |
| NLP | scikit-learn + NLTK | 1.4+ |
| Docs API | OpenAPI/Swagger | auto-générée |


## 📂 Structure du projet

```
chatbot-fsbm-platform/
├── README.md                         (ce fichier)
├── docs/
│   └── ARCHITECTURE.md               (architecture détaillée)
├── database/
│   ├── mysql/
│   │   ├── 01_schema.sql             (16 tables, contraintes, index)
│   │   ├── 02_seed_static.sql        (départements, filières, masters)
│   │   ├── 03_seed_modules.sql       (modules par filière)
│   │   └── 04_seed_data.sql          (auto-généré, ~720 KB)
│   ├── mongodb/
│   │   └── init.js                   (collections + seed reviews)
│   └── seed/
│       └── generate_data.py          (générateur Python)
├── services/
│   ├── chatbot-service/              
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── core/                 (config, memory, database)
│   │   │   ├── nlp/                  (classifier, preprocessor)
│   │   │   ├── models/               (Pydantic schemas)
│   │   │   └── routers/              (chat, intents, system)
│   │   ├── data/faq_dataset.json    (60+ intents)
│   │   └── requirements.txt
│   ├── academic-service/             
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── core/
│   │   │   ├── db/                   (SQLAlchemy session)
│   │   │   ├── models/entities.py    (ORM)
│   │   │   ├── schemas/              (Pydantic)
│   │   │   └── routers/              (8 routers complets)
│   │   └── requirements.txt

├── frontend/                         ✅ Angular 17 (préservé)
│   ├── src/app/
│   │   ├── components/               (chat-window, home-page, etc.)
│   │   ├── services/
│   │   │   ├── chat.service.ts       (existant)
│   │   │   └── academic.service.ts   ⭐ NOUVEAU
│   │   └── models/message.model.ts
│   ├── src/assets/logos/
│   │   ├── fsbm.png                  (logo officiel)
│   │   ├── fsbm-banner.png           (variante bannière)
│   │   └── dept-math-info.png        (logo département)
│   ├── proxy.conf.json               (mis à jour)
│   ├── angular.json
│   └── package.json
└── shared/python/                    (utilitaires partagés Phase 2)
```


## 🎨 Identité visuelle

| Élément | Valeur |
|---|---|
| Couleur primaire FSBM | `#1C3F6E` (bleu marine) |
| Couleur secondaire | `#265DAB` / `#3A7BD5` |
| Accent département Math-Info | `#16B5A6` (teal du logo) |
| Typographie | Inter / Segoe UI |
| Logo principal | `assets/logos/fsbm.png` |
| Logo département | `assets/logos/dept-math-info.png` |


## 📄 Licence

Projet académique — Faculté des Sciences Ben M'Sick — 2025/2026.
Code libre d'utilisation à des fins pédagogiques.
