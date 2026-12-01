"""Genera la superficie narrativa del motor de juego.

El modelo elige, a partir del tema del chico, cómo se ve el progreso:
vida de un villano, mapa, combustible o estrellas. El servidor valida el
JSON y cae a una aventura genérica si el modelo falla: la pregunta nunca
se queda sin barra por culpa de la decoración.
"""
from __future__ import annotations

import json
import logging

from .llm import DeepSeek

log = logging.getLogger(__name__)

SURFACES = {"health", "map", "fuel", "stars"}

SYSTEM = """\
Sos el narrador de aventuras de un tótem para chicos de 5 a 10 años.
Te doy el nombre, la edad y los gustos de un chico, el número de capítulo y,
si existe, la aventura anterior. Inventá el capítulo que va a acompañar sus
preguntas durante las próximas diez respuestas.

Devolvé SOLO un objeto JSON, sin explicaciones, con estas claves exactas:
{
  "goal": "meta corta en mayúsculas, máximo 36 caracteres (ej: VENCER AL RUIDO)",
  "surface": "health" | "map" | "fuel" | "stars",
  "unit": "sustantivo plural corto para cada paso (ej: GOLPES, PISTAS, GOTAS)",
  "theme": "el gusto del chico que usa la aventura",
  "chapter_title": "nombre corto del capítulo (ej: LA ISLA DEL ECO)",
  "villain": "antagonista amable, nombre corto"
}

Reglas:
- Nada de violencia gráfica, muerte, sexo ni reproducción. Al antagonista se lo
  vence ayudando, resolviendo o aprendiendo; nunca hiriéndolo.
- Elegí la superficie que mejor represente el tema: health (vida del villano),
  map (mapa y etapas), fuel (combustible), stars (estrellas y pistas).
- Español rioplatense, palabras simples, sin emojis, sin marcas ni personajes reales.
- Si es un capítulo nuevo, continuá la aventura anterior sin repetir la misma meta.
- Los gustos son etiquetas literales del chico: cada una nombra algo concreto
  (una serie, un juego, un animal, un personaje). Usá ese referente exacto y no
  lo reemplaces por su género, rubro o una categoría parecida.
"""


def _clip(value, size: int, default: str = "") -> str:
    text = str(value or "").strip()
    if not text:
        text = default
    return text[:size]


def fallback(cfg: dict, chapter: int = 1) -> dict:
    name = _clip(cfg.get("child", {}).get("name"), 20, "LA EXPLORADORA")
    return {
        "goal": f"LA AVENTURA DE {name}".upper()[:36],
        "surface": "map",
        "unit": "PASOS",
        "theme": "aventura",
        "chapter_title": "EL CAMINO" if chapter <= 1 else f"CAPÍTULO {chapter}",
        "villain": "LA NIEBLA",
    }


def _parse(raw: str) -> dict | None:
    text = (raw or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            return None
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            return None


def _clean(data: dict | None, fallback_quest: dict) -> dict:
    if not isinstance(data, dict):
        return fallback_quest
    surface = str(data.get("surface") or "").strip().lower()
    if surface not in SURFACES:
        surface = fallback_quest["surface"]
    quest = {
        "goal": _clip(data.get("goal"), 36, fallback_quest["goal"]).upper(),
        "surface": surface,
        "unit": _clip(data.get("unit"), 14, fallback_quest["unit"]).upper(),
        "theme": _clip(data.get("theme"), 40, fallback_quest["theme"]),
        "chapter_title": _clip(data.get("chapter_title"), 36, fallback_quest["chapter_title"]).upper(),
        "villain": _clip(data.get("villain"), 28, fallback_quest["villain"]).upper(),
    }
    return quest


async def new_quest(llm: DeepSeek, cfg: dict, *, question: str = "", previous: dict | None = None,
                    chapter: int = 1) -> dict:
    child = cfg.get("child", {})
    interests = child.get("interests") or []
    fallback_quest = fallback(cfg, chapter)
    details = [
        f"Chico: {child.get('name') or 'sin nombre'}, {child.get('age', 6)} años.",
        f"Gustos (tal como los nombró, no los reinterpretes): {', '.join(interests) if interests else 'todavía no dijo ninguno'}.",
        f"Capítulo: {chapter}.",
    ]
    if previous:
        details.append(f"Aventura anterior: {previous.get('goal')} — {previous.get('chapter_title')}.")
    if question:
        details.append(f"Su última pregunta fue: «{question[:180]}».")
    details.append("Generá el capítulo ahora.")
    try:
        raw = await llm.chat(
            [{"role": "system", "content": SYSTEM},
             {"role": "user", "content": "\n".join(details)}],
            json_mode=True, temperature=0.9, max_tokens=300,
        )
        return _clean(_parse(raw), fallback_quest)
    except Exception as exc:  # la respuesta del chico no se pierde por la decoración
        log.warning("no se pudo generar la aventura: %s", exc)
        return fallback_quest
