"""Orchestrateur du pipeline RAG + LLM avec cascade de repli.

Point d'entree unique pour generer une reponse. Chaque niveau est independant :
si une cle API manque ou echoue, on passe au suivant.

Cascade de priorite :
  1. Resolveur de regles + base reelle (Scholar) -> deterministe, sans hallucination
  2. Groq (LLaMA 3.3 70B) -> rapide, gratuit, qualite excellente
  3. Gemini (Flash) -> repli generatif si Groq indisponible
  4. TF-IDF -> reponse pre-ecrite du dataset (toujours disponible)
"""

from __future__ import annotations
import os
from typing import Optional
from dataclasses import dataclass, asdict

from .groq_client import GroqClient
from .rag import RAGRetriever, build_rag_prompt


@dataclass
class GeneratedResponse:
    """Reponse finale du LLMService apres RAG."""
    content: str
    provider: str         # "groq" | "hf" | "tfidf"
    model: str
    intent_detected: str
    confidence: float
    language: str
    contexts_used: list[dict]
    history_length: int
    latency_ms: int
    tokens_used: int = 0
    error: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)


class LLMService:
    """
    Orchestrateur du pipeline RAG + LLM avec fallback.

    Usage :
        service = LLMService(classifier=existing_classifier)
        response = service.generate(
            message="Kifash ntsajjel master IADS ?",
            history=[...],
            gender="F",
            name="Fatima",
        )
        print(response.content)
    """

    def __init__(
        self,
        classifier,
        groq_api_key: Optional[str] = None,
        hf_api_key: Optional[str] = None,
        gemini_api_key: Optional[str] = None,
        groq_model: str = "default",
        gemini_model: str = "default",
        rag_top_k: int = 3,
        primary: Optional[str] = None,
    ):
        """
        Args:
            classifier: MultilingualClassifier deja entraine (sert au RAG)
            groq_api_key: cle Groq (sinon lue depuis env GROQ_API_KEY)
            hf_api_key: cle HF (sinon lue depuis env HF_API_KEY)
            gemini_api_key: cle Gemini (sinon lue depuis env GEMINI_API_KEY)
            groq_model: modele Groq (defaut = llama-3.3-70b-versatile)
            gemini_model: modele Gemini (defaut = gemini-3-flash)
            rag_top_k: nombre de passages a recuperer
            primary: fournisseur prefere ('groq' | 'gemini' | 'hf'), sinon env LLM_PRIMARY ou 'groq'
        """
        from .gemini_client import GeminiClient
        self.classifier = classifier
        self.retriever = RAGRetriever(classifier)
        self.groq = GroqClient(api_key=groq_api_key, model=groq_model)
        self.gemini = GeminiClient(api_key=gemini_api_key, model=gemini_model)
        # HuggingFace retire de la cascade (Groq + Gemini suffisent ; repli local = resolveur/TF-IDF)
        self.rag_top_k = rag_top_k
        self.primary = (primary or os.environ.get("LLM_PRIMARY") or "groq").lower()

    # Fournisseurs generatifs, dans l'ordre de preference (HuggingFace retire).
    def _provider_order(self, requested: Optional[str] = None) -> list[str]:
        pref = (requested or self.primary or "groq").lower()
        if pref not in ("groq", "gemini"):
            pref = "groq"
        return [pref] + [p for p in ("groq", "gemini") if p != pref]

    def _client(self, name: str):
        return {"groq": self.groq, "gemini": self.gemini}.get(name)

    def is_llm_available(self) -> bool:
        """True si au moins un fournisseur LLM generatif est utilisable."""
        return self.groq.available or self.gemini.available

    def status(self) -> dict:
        """Etat des fournisseurs (pour /api/llm/status)."""
        primary = next((p for p in self._provider_order()
                        if self._client(p) and self._client(p).available), "resolver")
        return {
            "groq": {"available": self.groq.available, "model": self.groq.model},
            "gemini": {"available": self.gemini.available, "model": self.gemini.model},
            "fallback_tfidf": True,
            "primary": primary,
            # Cascade de priorite : du plus fiable au moins fiable.
            "providers": ["resolver", "groq", "gemini", "tfidf"],
        }

    # Pipeline complet
    def generate(
        self,
        message: str,
        history: Optional[list[dict]] = None,
        forced_language: Optional[str] = None,
        gender: Optional[str] = None,
        name: Optional[str] = None,
        temperature: float = 0.6,
        provider: Optional[str] = None,
    ) -> GeneratedResponse:
        """
        Genere une reponse en passant par le pipeline :
          1. Detection langue + intent + confidence (classifier existant)
          2. RAG : top-K contextes pertinents
          3. Resolveur de regles : si une reponse deterministe existe, on la sert
          4. Sinon, build prompt RAG puis appel LLM (Groq -> Gemini)
          5. Repli final : reponse TF-IDF pre-ecrite

        Args:
            message: question utilisateur
            history: tours precedents [{role, content}]
            forced_language: forcer langue (sinon auto)
            gender: 'M' / 'F' / None
            name: prenom utilisateur si connu
            temperature: creativite (0=deterministe, 1=creatif)

        Returns:
            GeneratedResponse
        """
        # Etape 1 : Classifier existant (detecte intent + langue)
        clf_result = self.classifier.predict(
            message, top_k=self.rag_top_k * 2, forced_language=forced_language
        )
        lang = clf_result["language"]
        intent = clf_result["intent"]
        confidence = clf_result["confidence"]
        fallback_response = clf_result["response"]  # reponse TF-IDF pre-ecrite

        # Etape 2 : RAG retrieval (top-K passages)
        contexts = self.retriever.retrieve(message, lang=lang, top_k=self.rag_top_k)

        # PRIORITE 1 : le RESOLVEUR (le plus fiable)
        # Reponse DETERMINISTE, sourcee, dans la BONNE LANGUE, avec tous les liens
        # Google Scholar — sans hallucination ni troncature. On la sert des qu'elle
        # existe (recherche, faits institutionnels, ou questions procedurales fiables),
        # avant meme d'appeler un modele generatif.
        try:
            from app.nlp.resolver import resolve as _resolve_rules
            _rule = _resolve_rules(message, lang, self.classifier,
                                   tfidf_conf=confidence, tfidf_intent=intent)
        except Exception:
            _rule = None
        if _rule:
            return GeneratedResponse(
                content=_rule["response"], provider="resolver", model="regles + base reelle (Scholar)",
                intent_detected=_rule["intent"], confidence=_rule["confidence"], language=lang,
                contexts_used=contexts, history_length=len(history or []), latency_ms=8,
            )

        # Etape 3 : Build prompt RAG
        system_prompt, user_prompt = build_rag_prompt(
            user_message=message,
            contexts=contexts,
            lang=lang,
            gender=gender,
            name=name,
        )

        # Etape 4 : fournisseurs LLM dans l'ordre de preference
        # (provider demande -> primaire -> les autres ; ex. 'gemini' ou 'groq')
        max_tok = {"groq": 1536, "gemini": 1536}
        for provider_name in self._provider_order(provider):
            client = self._client(provider_name)
            if not client or not client.available:
                continue
            r = client.chat(
                system=system_prompt, user=user_prompt, history=history,
                temperature=temperature, max_tokens=max_tok.get(provider_name, 1024),
            )
            if r.success and r.content:
                return GeneratedResponse(
                    content=r.content, provider=provider_name, model=r.model,
                    intent_detected=intent, confidence=confidence, language=lang,
                    contexts_used=contexts, history_length=len(history or []),
                    latency_ms=r.latency_ms, tokens_used=getattr(r, "tokens_used", 0),
                )
            print(f"[LLMService] {provider_name} echec ({r.error}), fournisseur suivant...")

        # Etape 5 : repli final = TF-IDF pre-ecrit
        return GeneratedResponse(
            content=fallback_response,
            provider="tfidf",
            model="tf-idf-cosine",
            intent_detected=intent,
            confidence=confidence,
            language=lang,
            contexts_used=contexts,
            history_length=len(history or []),
            latency_ms=10,
            error="LLM indisponible, reponse pre-ecrite servie",
        )
