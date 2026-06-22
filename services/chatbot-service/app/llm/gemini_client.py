"""Client de l'API Google Gemini (repli generatif de Groq).

Utilise l'endpoint compatible OpenAI de Gemini et reutilise la dataclass
LLMResponse de GroqClient pour que le LLMService traite les fournisseurs de
maniere uniforme. Configuration via .env : GEMINI_API_KEY (https://aistudio.google.com/apikey)
et GEMINI_MODEL optionnel. En cas de saturation (HTTP 503) du modele preview,
on retente automatiquement avec la variante legere stable.
"""
from __future__ import annotations
import os
import time
from typing import Optional

import httpx

from .groq_client import LLMResponse  # interface commune

GEMINI_MODELS = {
    "default": "gemini-3-flash-preview",   # Gemini 3 Flash (id API exact)
    "flash": "gemini-3-flash-preview",
    "flash-3.5": "gemini-3.5-flash",       # variante stable plus recente
    "flash-lite": "gemini-3.1-flash-lite",
    "pro": "gemini-2.5-pro",
}
_BASE = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"


class GeminiClient:
    """Client minimaliste pour l'API Google Gemini (endpoint compatible OpenAI)."""

    def __init__(self, api_key: Optional[str] = None, model: str = "default"):
        # Priorite : cle explicite (Settings/.env) > variable d'env GEMINI_API_KEY.
        # On ne retombe volontairement PAS sur GOOGLE_API_KEY (cles machine parasites).
        self.api_key = (api_key or os.environ.get("GEMINI_API_KEY", "")).strip()
        self.model = GEMINI_MODELS.get(model, model)
        self.available = bool(self.api_key)
        if not self.api_key:
            print("[Gemini] GEMINI_API_KEY non defini (fournisseur indispo)")

    def chat(self, system: str, user: str, history: Optional[list[dict]] = None,
             temperature: float = 0.7, max_tokens: int = 1024) -> LLMResponse:
        if not self.available:
            return LLMResponse(content="", model=self.model, provider="gemini",
                               error="Gemini non configure (cle API manquante)")
        messages = [{"role": "system", "content": system}]
        if history:
            messages.extend(history[-10:])
        messages.append({"role": "user", "content": user})
        # Le modele preview (gemini-3-flash-preview) sature parfois (HTTP 503) :
        # on retente automatiquement avec la variante legere stable.
        candidates = [self.model]
        if "flash-lite" not in self.model:
            candidates.append(GEMINI_MODELS["flash-lite"])
        last_err = "Gemini indisponible"
        for model in candidates:
            payload = {"model": model, "messages": messages,
                       "temperature": temperature, "max_tokens": max_tokens}
            start = time.perf_counter()
            try:
                r = httpx.post(_BASE, json=payload, timeout=25,
                               headers={"Authorization": f"Bearer {self.api_key}"})
                latency = int((time.perf_counter() - start) * 1000)
                if r.status_code != 200:
                    last_err = f"Gemini HTTP {r.status_code}: {r.text[:120]}"
                    continue
                data = r.json()
                content = (data.get("choices") or [{}])[0].get("message", {}).get("content", "") or ""
                usage = data.get("usage", {}) or {}
                return LLMResponse(content=content.strip(), model=model, provider="gemini",
                                   tokens_used=usage.get("total_tokens", 0), latency_ms=latency)
            except Exception as e:
                last_err = f"Erreur Gemini : {e}"
        return LLMResponse(content="", model=self.model, provider="gemini", error=last_err)

    def __repr__(self):
        return f"<GeminiClient model={self.model} status={'OK' if self.available else 'INDISPONIBLE'}>"
