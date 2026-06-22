"""
Routes /api/research/* — Assistant de recherche scientifique (Google Scholar / OpenAlex).

Expose la base academique reelle de la FSBM : enseignants-chercheurs, metriques
bibliometriques, publications, co-auteurs et domaines de recherche.

Les donnees proviennent de data/fsbm_scholar.json (genere depuis docs/rapport/scholar_data.py,
source unique). La meme base est persistee en SQL via database/mysql/09_scholar_research.sql.
"""
from __future__ import annotations
import json
import os
import unicodedata
from functools import lru_cache

from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/api/research", tags=["research"])

_DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "fsbm_scholar.json")


@lru_cache(maxsize=1)
def _load() -> dict:
    try:
        with open(_DATA_PATH, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"professors": [], "domain_index": {}, "domain_keywords": {}, "_meta": {}}


def _norm(s: str) -> str:
    s = (s or "").lower().strip()
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def _summary(p: dict) -> dict:
    return {
        "id": p["id"], "nom": p["nom"], "grade": p["grade"], "departement": p["departement"],
        "specialite": p["specialite"], "citations": p["citations"], "h_index": p["h_index"],
        "i10_index": p["i10_index"], "source_metrics": p["source_metrics"],
        "domaines": p["domaines"], "nb_publications": len(p.get("publications", [])),
        "nb_co_auteurs": len(p.get("co_auteurs", [])), "scholar_url": p.get("scholar_url"),
    }


@router.get("/professors", summary="Lister les enseignants-chercheurs (base recherche)")
async def list_professors(domaine: str | None = Query(None, description="Filtrer par domaine")):
    kb = _load()
    profs = kb.get("professors", [])
    if domaine:
        nd = _norm(domaine)
        profs = [p for p in profs if any(nd in _norm(d) for d in p.get("domaines", []))]
    return {"total": len(profs), "source": kb.get("_meta", {}).get("sources", []),
            "consulte": kb.get("_meta", {}).get("consulte"),
            "professors": [_summary(p) for p in profs]}


@router.get("/professors/{pid}", summary="Profil complet d'un enseignant-chercheur")
async def get_professor(pid: int):
    p = next((x for x in _load().get("professors", []) if x["id"] == pid), None)
    if not p:
        raise HTTPException(404, "Enseignant introuvable")
    return p


@router.get("/professors/{pid}/publications", summary="Publications d'un enseignant")
async def get_publications(pid: int, sort: str = Query("citations", pattern="^(citations|annee)$"),
                           limit: int = Query(10, ge=1, le=50)):
    p = next((x for x in _load().get("professors", []) if x["id"] == pid), None)
    if not p:
        raise HTTPException(404, "Enseignant introuvable")
    pubs = list(p.get("publications", []))
    if sort == "annee":
        pubs.sort(key=lambda x: x.get("annee") or 0, reverse=True)
    else:
        pubs.sort(key=lambda x: x.get("citations") or 0, reverse=True)
    return {"professor_id": pid, "nom": p["nom"], "total": len(pubs), "publications": pubs[:limit]}


@router.get("/professors/{pid}/coauthors", summary="Co-auteurs et publications communes")
async def get_coauthors(pid: int):
    p = next((x for x in _load().get("professors", []) if x["id"] == pid), None)
    if not p:
        raise HTTPException(404, "Enseignant introuvable")
    return {"professor_id": pid, "nom": p["nom"],
            "nb_co_auteurs": len(p.get("co_auteurs", [])),
            "co_auteurs": p.get("co_auteurs", []),
            "publications_communes": p.get("publications_communes", {})}


@router.get("/domains", summary="Domaines de recherche et enseignants associes")
async def list_domains():
    di = _load().get("domain_index", {})
    return {"total": len(di), "domaines": [{"nom": k, "enseignants": v} for k, v in di.items()]}


@router.get("/domains/{nom}/professors", summary="Enseignants travaillant dans un domaine")
async def professors_by_domain(nom: str):
    kb = _load()
    di, kw = kb.get("domain_index", {}), kb.get("domain_keywords", {})
    nd = _norm(nom)
    # match direct sur la cle, sinon via les mots-cles
    for canon, names in di.items():
        if nd in _norm(canon) or any(_norm(w) in nd or nd in _norm(w) for w in kw.get(canon, [])):
            return {"domaine": canon, "total": len(names), "enseignants": names}
    raise HTTPException(404, f"Aucun enseignant trouve pour le domaine '{nom}'")


@router.get("/stats", summary="Statistiques de la base recherche")
async def stats():
    kb = _load()
    return {**kb.get("_meta", {}).get("stats", {}),
            "sources": kb.get("_meta", {}).get("sources", []),
            "consulte": kb.get("_meta", {}).get("consulte")}
