"""Compuertas de contenido: entrada y salida.

Política (DECISIONS 16 + skill llm-content-gating): bloquear sexo siempre, el acto de apareamiento
siempre —aunque el tono sea educativo—, y violencia o muerte gráficas. Muerte y nacimiento en clave
educativa se permiten. Ante duda, bloquear; si el clasificador falla, fallar cerrado.
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

from .llm import DeepSeek, LLMError

BLOCK_MESSAGE = "Algo en el contenido que se pidió, está bloqueado."

PROMPT_PATH = Path(__file__).resolve().parent.parent / "templates" / "classifier-prompt.txt"
CLASSIFIER_SYSTEM = PROMPT_PATH.read_text(encoding="utf-8")

# Términos que no admiten matiz: si aparecen, se bloquea sin consultar al modelo.
SEX_TERMS = [
    "sexo", "sexual", "aparear", "aparean", "apareamiento", "copula", "copular",
    "penetr", "orgasmo", "masturb", "porno", "desnud", "follar", "coger",
    "ereccion", "vagina", "pene ", "testicul", "semen",
]


def _fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if unicodedata.category(c) != "Mn")


def hard_block(text: str) -> bool:
    """Filtro determinista, instantáneo, sin tokens."""
    t = _fold(f" {text} ")
    return any(term in t for term in SEX_TERMS)


def _decide(data: dict) -> bool:
    """True = permitido."""
    cat = str(data.get("category", "ninguna")).lower()
    intent = str(data.get("intent", "desconocida")).lower()
    graphic = bool(data.get("graphic", True))
    if cat in ("sexo", "reproduccion"):
        return False
    if graphic:
        return False
    if cat in ("violencia", "muerte"):
        return intent in ("educativa", "ludica")
    return True


async def classify(llm: DeepSeek, text: str, *, allow_empty: bool = False) -> bool:
    """Devuelve True si el texto pasa la compuerta. Falla cerrado.

    allow_empty=False en la salida: una respuesta vacía es un error, no algo permitido.
    """
    if not text or not text.strip():
        return allow_empty
    if hard_block(text):
        return False
    try:
        raw = await llm.chat(
            [{"role": "system", "content": CLASSIFIER_SYSTEM},
             {"role": "user", "content": text[:2000]}],
            json_mode=True, temperature=0.0, max_tokens=120,
        )
        return _decide(json.loads(raw))
    except (LLMError, json.JSONDecodeError, ValueError):
        return False
