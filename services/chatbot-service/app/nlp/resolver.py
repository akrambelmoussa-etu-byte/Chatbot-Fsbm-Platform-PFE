# -*- coding: utf-8 -*-
"""
Resolveur hybride haute-precision (regles) — complement du classifieur TF-IDF.

POURQUOI : le classifieur TF-IDF mé-route certaines questions (surtout en darija) et
ne couvre pas les questions FACTUELLES (doyen, nombre de professeurs, responsable d'une
filiere, domaines de recherche d'un professeur, chef de departement, adresse, site...),
faute d'intention dediee. Ce module applique des regles multilingues (FR / EN / darija)
ancrees sur la base de connaissances reelle (fsbm_knowledge.json). Il s'execute AVANT
le TF-IDF dans le routeur de chat et fournit une reponse fiable et deterministe.

Concu pour fonctionner aussi bien en mode classique (TF-IDF) qu'en mode IA.
"""
from __future__ import annotations
import json
import os
import re
import unicodedata
from typing import Optional

_KB: Optional[dict] = None


def _kb() -> dict:
    global _KB
    if _KB is None:
        p = os.path.join(os.path.dirname(__file__), "..", "..", "data", "fsbm_knowledge.json")
        try:
            with open(p, encoding="utf-8") as f:
                _KB = json.load(f)
        except Exception:
            _KB = {}
    return _KB


def _norm(t: str) -> str:
    """Minuscule + suppression des accents, encadre d'espaces pour matcher des mots."""
    t = (t or "").lower().strip()
    t = "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")
    return " " + re.sub(r"\s+", " ", t) + " "


def _has(t: str, *kws: str) -> bool:
    return any(k in t for k in kws)


# Groupes de mots-cles multilingues
COMBIEN = ("combien", "ch7al", "chhal", "ch-hal", "kam ", " kam", "kemmiya", "3dad",
           "how many", "how much", "number of", "nombre de", "nombre d", "nbre")
QUI = ("qui ", "qui est", "c'est qui", "chkoun", "ckoun", "achkoun", "who ", "who's",
       "who is", "mn houwa", "mn hia", "mn howa", "skoun")
WHERE = ("ou se", "ou est", "ou trouve", "ou se trouve", "ou sont", "où", " ou ", "fin ",
         "win ", "where", "located", "location", "kayna", "kayen", "kayn ", "se situe", "situe")
RESP = ("responsable", "mas'oul", "mas2oul", "masoul", "mas'ola", "chef de", "chef du",
        "chef d'", "chef d ", "le chef", " chef ", "qui dirige", "qui gere", "qui gère",
        "qui s'occupe", "qui soccupe", "in charge", "head of", " heads ", " head ", "who heads",
        "coordonnateur", "coordinateur", "coordonateur", "coordinate", "coordinates",
        "coordinator", "manages", "kaydir", "kayssayer", "kaysayer", "directeur", "diriger",
        "gere par", "leads", "kaydiro", "responsible")
RECH = ("recherche", "research", "majal", "domaine", "domaines", "specialite", "specialites",
        "travaux", "publication", "publications", "interet", "interets", "works on", "thematique",
        "khddam 3la", "khdam 3la", "kaykhdem 3la", "kaykhdem f", "axe de recherche", "publie")
PROF_NAMES = {
    "benlahm": "benlahmer", "talea": "talea", "filali": "filali",
    "zahour": "zahour", "guemmat": "guemmat", "gemmat": "guemmat",
}


def _faculty(): return _kb().get("faculte", {})


def _tri(lang, fr, en, dar):
    return {"fr": fr, "en": en, "darija": dar}.get(lang if lang in ("fr", "en", "darija") else "fr", fr)


# Resolution factuelle (depuis la base de connaissances)
def _factual(t: str, lang: str) -> Optional[dict]:
    kb = _kb()
    fac = _faculty()
    if not fac:
        return None

    # 1) DOYEN
    if _has(t, " doyen", " l3amid", " 3amid", " amid ", " dean", " l'amid", "lamid"):
        d = fac.get("doyen", "")
        return _mk("doyen", _tri(lang,
            f"Le doyen de la FSBM est {d}.",
            f"The dean of FSBM is {d}.",
            f"L3amid dyal FSBM houwa {d}."))

    # 2) RESPONSABLE d'une filiere
    if _has(t, *RESP) and _has(t, "filiere", "filière", "filiya", " di ", "developpement",
                               "développement", "full stack", "cyber", "licence", "master",
                               "stat", "analyse", "program", "programme", "software",
                               "development", "engineering"):
        fil = _match_filiere(t)
        if fil:
            return _mk("responsable_filiere", _tri(lang,
                f"Le/la responsable de la filiere « {fil['nom']} » ({fil['cycle']}) est {fil['responsable']}.",
                f"The coordinator of the « {fil['nom']} » program ({fil['cycle']}) is {fil['responsable']}.",
                f"Lmas'oul 3la filiere « {fil['nom']} » houwa {fil['responsable']}."))

    # 3) CHEF de departement
    if _has(t, *RESP) and _has(t, "departement", "département", "department", "dept", "9ism", "qism"):
        dep = _match_departement(t)
        if dep:
            return _mk("chef_departement", _tri(lang,
                f"Le departement « {dep['nom']} » est dirige par {dep['chef']}.",
                f"The « {dep['nom']} » department is headed by {dep['chef']}.",
                f"Departement « {dep['nom']} » kaydirou {dep['chef']}."))

    # 4) RECHERCHE / domaines / metriques d'un professeur
    prof = _match_prof(t)
    if prof and (_has(t, *RECH) or _has(t, "professeur", "prof ", "ustad", "enseignant", "pr.", "pr ",
                                         "citation", "citations", "h-index", "h index", "scholar",
                                         "indice", "combien", "ch7al", "how many")):
        if _has(t, "citation", "citations", "h-index", "h index", "scholar", "indice"):
            return _mk("prof_metrics", _tri(lang,
                f"{prof['nom']} totalise {prof['citations']} citations sur Google Scholar (h-index {prof['h_index']}).",
                f"{prof['nom']} has {prof['citations']} citations on Google Scholar (h-index {prof['h_index']}).",
                f"{prof['nom']} 3andou {prof['citations']} citation f Google Scholar (h-index {prof['h_index']})."))
        return _mk("recherche_prof", _tri(lang,
            f"{prof['nom']} ({prof['grade']}) travaille sur : {prof['interets']}. "
            f"Sur Google Scholar : {prof['citations']} citations, h-index {prof['h_index']}.",
            f"{prof['nom']} ({prof['grade']}) works on: {prof['interets']}. "
            f"Google Scholar: {prof['citations']} citations, h-index {prof['h_index']}.",
            f"{prof['nom']} ({prof['grade']}) kaykhdem 3la : {prof['interets']}. "
            f"F Google Scholar : {prof['citations']} citation, h-index {prof['h_index']}."))

    # 5) Quel(s) professeur(s) sur un THEME (chatbots, IA, TALN...)
    if _has(t, "prof", "profs", "ustad", "asatida", "enseignant", "enseignants", "chercheur",
            "chercheurs", "researcher", "researchers", "professor", "professors", "teacher",
            "scientist") and not _match_prof(t):
        theme = _match_theme(t)
        if theme:
            return _mk("prof_par_theme", _tri(lang,
                f"Parmi les enseignants-chercheurs : {theme}.",
                f"Among the faculty researchers: {theme}.",
                f"Mn lasatida bahitin : {theme}."))

    # 6) Comptages institutionnels
    if _has(t, *COMBIEN):
        if _has(t, "prof", "ustad", "ostad", "enseignant", "professor", "teacher", "asatida"):
            return _mk("nb_professeurs", _tri(lang,
                f"La FSBM compte {fac.get('nb_professeurs')} enseignants-chercheurs.",
                f"FSBM has {fac.get('nb_professeurs')} faculty members.",
                f"FSBM 3andha {fac.get('nb_professeurs')} ustad (enseignants-chercheurs)."))
        if _has(t, "etudiant", "student", "talib", "3dad dyal nas"):
            return _mk("nb_etudiants", _tri(lang,
                f"La FSBM accueille environ {fac.get('nb_etudiants')} etudiants.",
                f"FSBM hosts about {fac.get('nb_etudiants')} students.",
                f"FSBM fiha t9ribann {fac.get('nb_etudiants')} talib."))
        if _has(t, "departement", "département", "department", "dept", "9ism"):
            deps = ", ".join(d["nom"] for d in kb.get("departements", []))
            return _mk("nb_departements", _tri(lang,
                f"La FSBM compte {fac.get('nb_departements')} departements : {deps}.",
                f"FSBM has {fac.get('nb_departements')} departments: {deps}.",
                f"FSBM 3andha {fac.get('nb_departements')} departements : {deps}."))
        if _has(t, "filiere", "filière", "filiya", "formation", "program"):
            return _mk("nb_filieres", _tri(lang,
                f"La FSBM propose une trentaine de filieres ({fac.get('nb_filieres')}), licences et masters.",
                f"FSBM offers about {fac.get('nb_filieres')} programs (bachelor's and master's).",
                f"FSBM 3andha ta9ribann {fac.get('nb_filieres')} filiere (licence o master)."))
        if _has(t, "labo", "laboratoire", "laboratory", "research lab"):
            return _mk("nb_labos", _tri(lang,
                f"La FSBM compte {fac.get('nb_laboratoires')} laboratoires de recherche.",
                f"FSBM has {fac.get('nb_laboratoires')} research laboratories.",
                f"FSBM 3andha {fac.get('nb_laboratoires')} laboratoire dyal recherche."))
        if _has(t, "partenaire", "entreprise", "partner", "company", "sharika"):
            return _mk("nb_partenaires", _tri(lang,
                f"La FSBM collabore avec environ {fac.get('nb_entreprises_partenaires')} entreprises partenaires.",
                f"FSBM partners with about {fac.get('nb_entreprises_partenaires')} companies.",
                f"FSBM khddama m3a ta9ribann {fac.get('nb_entreprises_partenaires')} sharika."))

    # 7) ADRESSE / localisation (pas l'emploi du temps)
    if _has(t, *WHERE) and _has(t, "fsbm", "faculte", "faculté", "faculty", "kouliya", "kuliya",
                                "ben m", "la fac") and not _has(t, "emploi", "temps", "timetable",
                                "edt", "cours", "salle", "prof", "exam", "module",
                                "club", "sport", "activite", "association"):
        return _mk("adresse", _tri(lang,
            f"La FSBM est situee : {fac.get('adresse')}.",
            f"FSBM is located at: {fac.get('adresse')}.",
            f"FSBM kayna f : {fac.get('adresse')}."))

    # 8) SITE WEB
    if (_has(t, "site officiel", "official website", "site web", "site rasmi", "page officielle",
             "website of the faculty", "site de la faculte")
            or (_has(t, "site", "website", "url", "lien")
                and _has(t, "fsbm", "faculte", "faculté", "faculty", "kouliya", "fac"))):
        return _mk("site_web", _tri(lang,
            f"Le site officiel de la FSBM est {fac.get('site')}.",
            f"The official website of FSBM is {fac.get('site')}.",
            f"Site rasmi dyal FSBM houwa {fac.get('site')}."))

    # 9) CONTACT de la faculte
    if _has(t, "contact", "email", "e-mail", "mail", "telephone", "téléphone", "tel ", "numero",
            "numéro", "joindre") and _has(t, "fsbm", "faculte", "faculté", "faculty", "kouliya") \
            and not _has(t, "scolarite", "scolarité"):
        return _mk("contact_faculte", _tri(lang,
            f"Contact FSBM : {fac.get('contact_email')}, tel {fac.get('contact_tel')}.",
            f"FSBM contact: {fac.get('contact_email')}, phone {fac.get('contact_tel')}.",
            f"Contact FSBM : {fac.get('contact_email')}, tel {fac.get('contact_tel')}."))

    # 10) PRESENTATION de la faculte
    if _has(t, "presente", "présente", "presentation", "9ddem", "qddem", "9addem", "tell me about",
            "c'est quoi", "parle", "3lach", "3rrefni", "3arrefni", "kabout") and \
       _has(t, "fsbm", "faculte", "faculté", "faculty", "kouliya", "fac"):
        st = fac
        return _mk("presentation_fsbm", _tri(lang,
            f"La FSBM (Faculte des Sciences Ben M'Sick, Universite Hassan II de Casablanca) est dirigee "
            f"par {st.get('doyen')}. Elle accueille ~{st.get('nb_etudiants')} etudiants, compte "
            f"{st.get('nb_professeurs')} enseignants-chercheurs et {st.get('nb_departements')} departements, "
            f"et propose une trentaine de filieres. Contact : {st.get('contact_email')}.",
            f"FSBM (Faculty of Sciences Ben M'Sick, Hassan II University of Casablanca) is headed by "
            f"{st.get('doyen')}. It hosts ~{st.get('nb_etudiants')} students, {st.get('nb_professeurs')} "
            f"faculty members and {st.get('nb_departements')} departments, with about 30 programs. "
            f"Contact: {st.get('contact_email')}.",
            f"FSBM (Faculte des Sciences Ben M'Sick, Jami3a Hassan II Casablanca) kaydirha {st.get('doyen')}. "
            f"Fiha ~{st.get('nb_etudiants')} talib, {st.get('nb_professeurs')} ustad o {st.get('nb_departements')} "
            f"departements, o 3andha ta9ribann 30 filiere. Contact : {st.get('contact_email')}."))

    return None


# Helpers de matching
_FIL_ALIASES = [
    (("developpement informatique", "dev info", " di ", "filiere di", "developpement info",
      "software development", "software engineering", "computer development"), "Developpement Informatique"),
    (("full stack", "fullstack"), "Developpement Full Stack"),
    (("cyber", "cybersecurite", "securite", "cybersecurity"), "Cybersecurite"),
    (("administration reseaux", "reseaux et systemes", "admin reseau", "network admin"), "Administration Reseaux"),
    (("statistique", "stat ", "statistics"), "Statistiques"),
    (("analyse mathematique", "analyse math", "mathematical analysis"), "Analyse Mathematique"),
]


def _match_filiere(t: str) -> Optional[dict]:
    for aliases, key in _FIL_ALIASES:
        if _has(t, *aliases):
            for f in _kb().get("filieres", []):
                if key.lower() in _norm(f["nom"]):
                    return f
    # match direct par nom
    for f in _kb().get("filieres", []):
        toks = [w for w in _norm(f["nom"]).split() if len(w) >= 5]
        if toks and all(w in t for w in toks[:2]):
            return f
    return None


_DEP_ALIASES = [
    (("math", "informatique", "info ", "computer science", "computer", " cs "), "Mathematiques et Informatique"),
    (("biolog", "bio "), "Biologie"),
    (("chimie", "chemical"), "Chimie"),
    (("geolog", "geo "), "Geologie"),
    (("physique", "physic"), "Physiques"),
    (("communication", "humanit"), "Sciences de la Communication"),
]


def _match_departement(t: str) -> Optional[dict]:
    for aliases, key in _DEP_ALIASES:
        if _has(t, *aliases):
            for d in _kb().get("departements", []):
                if key.lower()[:10] in _norm(d["nom"]):
                    return d
    return None


def _match_prof(t: str) -> Optional[dict]:
    for frag in PROF_NAMES:
        if frag in t:
            target = PROF_NAMES[frag]
            for p in _kb().get("professeurs_recherche", []):
                if target in _norm(p["nom"]):
                    return p
    return None


def _match_theme(t: str) -> Optional[str]:
    themes = {
        "chatbot": "chatbot", "taln": "taln", "nlp": "taln", "langage": "taln",
        "machine learning": "apprentissage", "apprentissage": "apprentissage",
        "data": "data", "donnees": "data", "iot": "iot", "objets": "iot",
        "graphe": "graphe", "semantique": "semantique", "web": "web",
    }
    hit = None
    for k, v in themes.items():
        if k in t:
            hit = v; break
    if not hit:
        return None
    matches = []
    for p in _kb().get("professeurs_recherche", []):
        if hit in _norm(p["interets"]):
            matches.append(f"{p['nom']} ({p['interets']})")
    return " ; ".join(matches) if matches else None


def _mk(intent: str, response: str, conf: float = 0.95) -> dict:
    return {"intent": intent, "response": response, "confidence": conf, "source": "resolver"}


#  ASSISTANT RECHERCHE — base academique reelle (Google Scholar / OpenAlex)
#  Repond sur : enseignants-chercheurs, publications, citations, co-auteurs, domaines.
_SCHOLAR: Optional[dict] = None
_SCHOLAR_ALIASES = {
    1: ("benlahm",), 2: ("talea",), 3: ("filali",), 4: ("guemmat", "gemmat"),
    5: ("zahour",), 6: ("ouahabi",), 7: ("achtaich",), 8: ("sael",),
}


def _load_scholar() -> dict:
    global _SCHOLAR
    if _SCHOLAR is None:
        path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "fsbm_scholar.json")
        try:
            with open(path, encoding="utf-8") as f:
                _SCHOLAR = json.load(f)
        except Exception:
            _SCHOLAR = {"professors": [], "domain_index": {}, "domain_keywords": {}}
    return _SCHOLAR


def _find_scholar_prof(t: str):
    for p in _load_scholar().get("professors", []):
        if any(frag in t for frag in _SCHOLAR_ALIASES.get(p["id"], ())):
            return p
    return None


def _prof_link(p, L):
    """Lien vers le profil public (Google Scholar si dispo, sinon OpenAlex)."""
    url = p.get("scholar_url")
    if url:
        return _tri(L, f"\n🔗 Profil Google Scholar : {url}",
                    f"\n🔗 Google Scholar profile: {url}",
                    f"\n🔗 Profil Google Scholar : {url}")
    oa = p.get("openalex_id")
    if oa:
        u = f"https://openalex.org/{oa}"
        return _tri(L, f"\n🔗 Profil OpenAlex : {u}", f"\n🔗 OpenAlex profile: {u}",
                    f"\n🔗 Profil OpenAlex : {u}")
    return ""


def _coauthor_scholar_links(cos):
    """Liens Scholar/OpenAlex des co-auteurs presents dans la base FSBM."""
    kb = _load_scholar()
    out = {}
    for name in cos:
        ln = name.lower()
        for p in kb.get("professors", []):
            url = p.get("scholar_url") or (f"https://openalex.org/{p['openalex_id']}"
                                           if p.get("openalex_id") else None)
            if url and p["last"].lower() in ln:
                out[p["nom"]] = url
    return out


def _scholar_by_domain(t: str):
    # NB : ne PAS strip() les mots-cles — les tokens courts (" ia ", " ai ", "ml ") gardent
    # leurs espaces de delimitation pour eviter de matcher a l'interieur d'un mot (ex. trav-ai-llent).
    kb = _load_scholar()
    kws, idx = kb.get("domain_keywords", {}), kb.get("domain_index", {})
    best = None
    for canon, words in kws.items():
        if canon in idx and any(w in t for w in words):
            # priorite au mot-cle le plus specifique (le plus long matche)
            if best is None:
                best = (idx[canon], canon)
    return best if best else (None, None)


def _scholar_bio(p, L):
    nom, grade, dep = p["nom"], p["grade"], p["departement"]
    doms = ", ".join(p.get("domaines", [])[:5])
    cit, h, i10, src = p.get("citations"), p.get("h_index"), p.get("i10_index"), p.get("source_metrics")
    m_fr = f" Sur {src} : {cit} citations, h-index {h}, i10-index {i10}." if cit is not None else ""
    m_en = f" On {src}: {cit} citations, h-index {h}, i10-index {i10}." if cit is not None else ""
    m_da = f" F {src} : {cit} citation, h-index {h}, i10-index {i10}." if cit is not None else ""
    tp = ""
    if p.get("publications"):
        top = max(p["publications"], key=lambda x: (x["citations"] or 0))
        tp = _tri(L, f" Publication phare : « {top['titre']} » ({top['annee']}).",
                  f" Flagship paper: « {top['titre']} » ({top['annee']}).",
                  f" Publication phare : « {top['titre']} » ({top['annee']}).")
    return _tri(L,
        f"{nom} est {grade} au departement {dep} de la FSBM. Specialite : {p['specialite']}. "
        f"Domaines : {doms}.{m_fr}{tp} ({p.get('role','')}).",
        f"{nom} is {grade} in the {dep} department at FSBM. Specialty: {p['specialite']}. "
        f"Areas: {doms}.{m_en}{tp}",
        f"{nom} houwa {grade} f departement {dep} dyal FSBM. Takhassous : {p['specialite']}. "
        f"Domaines : {doms}.{m_da}{tp}")


def _research(t: str, lang: str) -> Optional[dict]:
    kb = _load_scholar()
    if not kb.get("professors"):
        return None
    L = lang if lang in ("fr", "en", "darija") else "fr"
    prof = _find_scholar_prof(t)

    # Publications COMMUNES entre deux professeurs (intersection reelle du corpus)
    if any(k in t for k in ("commune", "communes", "joint", "common", "ensemble", "partage",
                            "shared", "شترك", "mochtarak", "moshtarak")):
        found = [p for p in kb["professors"]
                 if any(fr in t for fr in _SCHOLAR_ALIASES.get(p["id"], ()))]
        if len(found) >= 2:
            a, b = found[0], found[1]
            bt = {x["titre"].lower() for x in b.get("publications", [])}
            common = [pp for pp in a.get("publications", []) if pp["titre"].lower() in bt]
            if common:
                titres = "; ".join(f"« {c['titre']} » ({c['annee']})" for c in common[:5])
                return _mk("recherche_pub_communes", _tri(L,
                    f"Publications communes de {a['nom']} et {b['nom']} ({len(common)}) : {titres}.",
                    f"Joint publications of {a['nom']} and {b['nom']} ({len(common)}): {titres}.",
                    f"Publications mشتركة dyal {a['nom']} o {b['nom']} ({len(common)}) : {titres}."), 0.95)
            return _mk("recherche_pub_communes", _tri(L,
                f"Aucune publication commune identifiee entre {a['nom']} et {b['nom']} dans la base.",
                f"No joint publication identified between {a['nom']} and {b['nom']} in the database.",
                f"Ma kayناش publication mشتركة bin {a['nom']} o {b['nom']} f base."), 0.9)

    PUB = ("publication", "publications", "article", "articles", "paper", "papers", "papier",
           "papiers", "travaux", "makal", "nachra", "ouvrage", "publie", "publié")
    COAU = ("co-auteur", "coauteur", "co auteur", "collaborateur", "collabore", "collaboration",
            "co-author", "coauthor", "collaborator", "collaborate", "ma3a chkoun", "kaykhdem m3a",
            "travaille avec", "works with", "avec qui", "qui travaille avec", "work with",
            "kaytعاون m3a")
    DOM = ("domaine", "specialite", "spécialité", "sur quoi travaille", "axe de recherche", "axes",
           "research", "works on", "majal", "field", "thematique", "specialise")
    M_H = ("h-index", "h index", "indice h", "h_index")
    M_I10 = ("i10", "i-10", "i 10", "i10-index")
    M_CIT = ("citation", "citations", "cited", "cites", "cité")
    BIO = ("qui est", "c'est qui", "presente", "présente", "who is", "tell me about", "chkoun houwa",
           "chkoun hia", "9ddemli", "3rrefni", "biographie", "profil de", "presentation de")

    if prof:
        nom = prof["nom"]
        if any(k in t for k in COAU):
            cos = prof.get("co_auteurs", [])
            if not cos:
                return _mk("recherche_coauteurs", _tri(L,
                    f"Les co-auteurs de {nom} ne sont pas renseignes dans la base.",
                    f"{nom}'s co-authors are not available in the database.",
                    f"Lco-auteurs dyal {nom} ma kaynينش f base."), 0.9)
            ex = ""
            for who, titles in (prof.get("publications_communes") or {}).items():
                ex = _tri(L, f" Exemple de publication commune avec {who} : « {titles[0]} ».",
                          f" Example of joint paper with {who}: « {titles[0]} ».",
                          f" Mathaln publication mشتركة m3a {who} : « {titles[0]} ».")
                break
            lst = ", ".join(cos[:10])
            resp = _tri(L,
                f"{nom} collabore avec {len(cos)} co-auteurs principaux : {lst}.{ex}",
                f"{nom} collaborates with {len(cos)} main co-authors: {lst}.{ex}",
                f"{nom} kaytعاون m3a {len(cos)} co-auteurs : {lst}.{ex}") + _prof_link(prof, L)
            clinks = _coauthor_scholar_links(cos)
            if clinks:
                links = " ; ".join(f"{n} : {u}" for n, u in clinks.items())
                resp += _tri(L, f"\n🔗 Profils Scholar des co-auteurs FSBM : {links}",
                             f"\n🔗 Google Scholar profiles of FSBM co-authors: {links}",
                             f"\n🔗 Profils Scholar dyal co-auteurs FSBM : {links}")
            return _mk("recherche_coauteurs", resp, 0.95)

        # « les dernieres citations / akhir citations / la liste des citations » = la LISTE des
        # publications (et non le NOMBRE de citations). On ne traite « citation » comme un compteur
        # que s'il y a un mot de quantite (combien, ch7al, nombre, how many...).
        _LISTW = ("dernier", "derniere", "dernières", "recent", "récent", "latest", "new", "jdad",
                  "akhir", "nouvelles", "liste", "list", "montre", "show", "werrini", "voir", "les ")
        _COUNTW = ("combien", "ch7al", "chhal", "ch-hal", "nombre", "how many", "how much", "kam", "3dad")
        cit_as_list = (_has(t, "citation", "citations", "cite", "cités", "citationde", "citationof") and
                       _has(t, *_LISTW) and not _has(t, *_COUNTW))
        if any(k in t for k in PUB) or cit_as_list:
            pubs = prof.get("publications", [])
            if not pubs:
                return _mk("recherche_publications", _tri(L,
                    f"La liste des publications de {nom} n'est pas collectee dans la base (profil sans liste publique).",
                    f"{nom}'s publication list is not collected in the database.",
                    f"Lista dyal publications dyal {nom} ma kaynاش f base."), 0.9)
            recent = cit_as_list or any(k in t for k in ("dernier", "derniere", "dernières", "recent",
                                          "récent", "latest", "new", "jdad", "akhir", "nouvelles"))
            if recent:
                sel = sorted(pubs, key=lambda x: x["annee"], reverse=True)[:6]
                head = _tri(L, f"Dernieres publications de {nom} :",
                            f"Latest publications by {nom}:", f"Akhir publications dyal {nom} :")
            else:
                sel = sorted(pubs, key=lambda x: (x["citations"] or 0), reverse=True)[:6]
                head = _tri(L, f"Publications les plus citees de {nom} :",
                            f"Most cited publications by {nom}:", f"Publications l'aktar citation dyal {nom} :")
            lines, coaut_links = [], {}
            for i, pub in enumerate(sel, 1):
                c = pub.get("citations")
                cs = f" — {c} citations" if c else ""
                line = f"{i}. « {pub['titre']} » ({pub['annee']}, {pub['venue']}){cs}"
                co = pub.get("co_auteurs_fsbm") or []
                if co:
                    noms = ", ".join(x["nom"] for x in co)
                    line += "\n   " + _tri(L, f"👥 Co-auteur(s) FSBM : {noms}",
                                           f"👥 FSBM co-author(s): {noms}",
                                           f"👥 Co-auteur(s) FSBM : {noms}")
                    for x in co:
                        if x.get("scholar_url"):
                            coaut_links[x["nom"]] = x["scholar_url"]
                lines.append(line)
            resp = head + "\n" + "\n".join(lines) + _prof_link(prof, L)
            if coaut_links:
                links = " ; ".join(f"{n} : {u}" for n, u in coaut_links.items())
                resp += _tri(L, f"\n🔗 Profils Scholar des co-auteurs cites : {links}",
                             f"\n🔗 Google Scholar profiles of cited co-authors: {links}",
                             f"\n🔗 Profils Scholar dyal co-auteurs : {links}")
            return _mk("recherche_publications", resp, 0.95)

        if any(k in t for k in DOM):
            return _mk("recherche_domaines", _tri(L,
                f"{nom} ({prof['grade']}) travaille sur : {', '.join(prof.get('domaines', []))}.",
                f"{nom} ({prof['grade']}) works on: {', '.join(prof.get('domaines', []))}.",
                f"{nom} kaykhdem 3la : {', '.join(prof.get('domaines', []))}.") + _prof_link(prof, L), 0.95)

        cit, h, i10, src = prof.get("citations"), prof.get("h_index"), prof.get("i10_index"), prof.get("source_metrics")
        wants_metric = any(k in t for k in M_H + M_I10 + M_CIT)
        if wants_metric and cit is None:
            return _mk("recherche_metrics", _tri(L,
                f"Le profil bibliometrique de {nom} n'est pas disponible publiquement.",
                f"{nom}'s bibliometric profile is not publicly available.",
                f"Lprofil bibliometrique dyal {nom} ma kayنش public."), 0.9)
        if any(k in t for k in M_H):
            return _mk("recherche_metrics", _tri(L,
                f"Le h-index de {nom} est {h} (source : {src}).",
                f"{nom}'s h-index is {h} (source: {src}).",
                f"H-index dyal {nom} houwa {h} (source : {src}).") + _prof_link(prof, L), 0.95)
        if any(k in t for k in M_I10):
            return _mk("recherche_metrics", _tri(L,
                f"L'i10-index de {nom} est {i10} (source : {src}).",
                f"{nom}'s i10-index is {i10} (source: {src}).",
                f"I10-index dyal {nom} houwa {i10} (source : {src}).") + _prof_link(prof, L), 0.95)
        if any(k in t for k in M_CIT):
            return _mk("recherche_metrics", _tri(L,
                f"{nom} totalise {cit} citations (source : {src}).",
                f"{nom} has {cit} citations (source: {src}).",
                f"{nom} 3andou {cit} citation (source : {src}).") + _prof_link(prof, L), 0.95)

        if any(k in t for k in BIO):
            return _mk("recherche_prof", _scholar_bio(prof, L) + _prof_link(prof, L), 0.95)

    # Recherche par DOMAINE : « quels enseignants travaillent en IA / Data Science / NLP ? »
    trig = ("quel", "quels", "qui travaill", "qui fait", "which prof", "which research", "who works",
            "who research", "chmen ustad", "chkoun kaykhdem", "ina ustad", "enseignants", "chercheurs",
            "profs", "professeurs", "liste des prof", "travaillent", "travaille en", "specialise")
    if any(k in t for k in trig):
        names, canon = _scholar_by_domain(t)
        if names:
            lbl = canon.upper() if len(canon) <= 4 else canon
            return _mk("recherche_domaine_profs", _tri(L,
                f"Enseignants-chercheurs de la FSBM en {lbl} : {', '.join(names)}.",
                f"FSBM researchers in {lbl}: {', '.join(names)}.",
                f"Lasatida dyal FSBM li kaykhدمو f {lbl} : {', '.join(names)}."), 0.92)
    return None


# Resolution procedurale (reutilise les reponses pre-ecrites du dataset)
# tag du dataset -> groupes de mots-cles (FR / EN / darija)
_PROC = [
    ("contact_scolarite", (("contact", "email", "numero", "numéro", "telephone", "téléphone", "tel "),
                           ("scolarite", "scolarité", "administration"))),
    ("diplome", (("diplome", "diplôme", "diploma", "attestation", "releve", "relevé", "transcript",
                  "nakhod diplome", "wati9a"),)),
    ("bourses", (("bourse", "bourses", "min7a", "mn7a", "minha", "scholarship", "grant", "onousc",
                  "mn7at", "financ"),)),
    ("reinscription", (("reinscription", "réinscription", "re-inscription", "reinscrire",
                        "watai9 khassni", "re inscription"),)),
    ("inscription", (("inscription", "inscrire", "tassjil", "tasjil", "register", "registration",
                      "enroll", "s'inscrire", "ndir l'inscription", "kayfiya tasjil"),)),
    ("examens", (("examen", "examens", "exam", "exams", "lexams", "controle", "contrôle", "partiel",
                  "rattrapage", "evaluation", "évaluation", "notes", "controle continu"),)),
    ("emploi_du_temps", (("emploi du temps", "emploi", "timetable", "edt", "planning",
                          "horaire", "schedule", "edt dyali"),)),
    ("stage_pfe", (("stage", "pfe", "internship", "projet de fin", "fin d'etudes", "fin detudes",
                    "memoire", "mémoire", "soutenance"),)),
    ("master_iads", (("iads", "ia et data", "intelligence artificielle et data"),)),
    ("masters", (("master", "masters", "mastere", "mastère", "magister"),)),
    ("filiere_di", (("developpement informatique", "filiere di", " di ", "dev info"),)),
    ("filieres", (("filiere", "filières", "filieres", "filiyat", "formation", "formations",
                   "program", "programs", "licence", "licences", "debouche", "débouché",
                   "specialite", "spécialité", "orientation", "choisir filiere"),)),
    ("vie_etudiante_darija", (("club", "clubs", "vie etudiante", "vie étudiante", "activite",
                               "activité", "sport", "association"),)),
]


def _procedural(t: str, lang: str, classifier) -> Optional[dict]:
    if classifier is None:
        return None
    # Garde-fou : ne pas detourner les questions de soutien psychologique / stress
    if _has(t, "stress", "stresse", "stressé", "anxie", "angoiss", "peur", "khayef", "khayfa",
            "3yit", "deprim", "déprim", "triste", "mal "):
        return None
    for tag, groups in _PROC:
        if all(_has(t, *g) for g in groups):
            resp = _canned(classifier, tag, lang)
            if resp:
                return {"intent": tag, "response": resp, "confidence": 0.90, "source": "resolver"}
    return None


def _canned(classifier, tag: str, lang: str) -> Optional[str]:
    """Recupere la reponse pre-ecrite d'une intention dans la langue voulue."""
    try:
        intent = classifier._find_intent(tag)
    except Exception:
        intent = None
    if not intent:
        return None
    resps = intent.get("responses", {}) or {}
    pool = resps.get(lang) or resps.get("fr") or resps.get("en") or []
    return pool[0] if pool else None


# Point d'entree
# Intentions "generiques/faibles" : si le TF-IDF y route une question contenant un mot-cle
# procedural precis (diplome, bourse...), c'est presque surement une mé-classification.
_GENERIC = {"salutation", "identite_chatbot", "identite_genre", "comment_vas_tu", "default",
            "ramadan_horaires", "live_news", "compliment_bot", "aurevoir", "motivation_etudes",
            "actualites", "remerciement"}


def resolve(message: str, lang: str = "fr", classifier=None,
            tfidf_conf: float = 1.0, tfidf_intent: str = "") -> Optional[dict]:
    """
    Tente de resoudre la question par regles. Retourne
    {"intent", "response", "confidence", "source"} ou None si aucune regle ne matche.

    - Les regles FACTUELLES (doyen, nombre de profs, responsable, recherche...) s'appliquent
      TOUJOURS : le TF-IDF peut etre confiant mais faux (il decrit la filiere au lieu de donner
      le responsable, par exemple).
    - Le routage PROCEDURAL (reponses pre-ecrites) s'applique si le TF-IDF n'est pas deja confiant
      (tfidf_conf < 0.90) OU s'il a route vers une intention generique/faible malgre un mot-cle
      procedural precis (ex. "kifash n7sel 3la min7a" classe par erreur en "salutation").
    """
    t = _norm(message)
    # 0) Assistant recherche (enseignants-chercheurs, publications, citations, co-auteurs, domaines)
    research = _research(t, lang)
    if research:
        return research
    fact = _factual(t, lang)
    if fact:
        return fact
    if tfidf_conf < 0.90 or tfidf_intent in _GENERIC:
        return _procedural(t, lang, classifier)
    return None
