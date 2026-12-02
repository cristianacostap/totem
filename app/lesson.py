"""Lecciones ilustradas: convierten una pregunta en un pequeño libro por páginas.

El modelo arma un JSON con tapa y páginas. El servidor valida la forma y cae a
una lección de una sola página si el modelo no cumple. La compuerta de salida
se aplica a todo el texto que se va a mostrar y escuchar.
"""
from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

from .llm import DeepSeek
from . import wiki

log = logging.getLogger(__name__)
LESSON_LOG = Path(os.path.expanduser("~/.cache/totem/lessons.jsonl"))
ALLOWED_KINDS = {"intro", "where", "food", "detail", "history", "quiz", "future", "related"}

SYSTEM = """\
Sos el Tótem, una pequeña enciclopedia que enseña con cuentos, para {name}, de {age} años.
Hablás en español rioplatense, con voseo, con cariño y sin diminutivos empalagosos.

Tu tarea NO es contestar en un párrafo: es armar una lección ilustrada de varias páginas.
La lección tiene principio, desarrollo y final. Cada página enseña algo nuevo y se lee en
voz alta. Para un chico de {age} años, con palabras simples y frases de diez palabras como máximo.

Devolvé SOLO un objeto JSON, sin markdown ni explicaciones, con esta forma:
{{
  "title": "título corto de la lección",
  "subtitle": "una frase corta que invite a leer",
  "pages": [
    {{"kind": "intro", "title": "QUÉ ES", "text": "2 o 3 frases simples", "image_query": "red palm weevil insect", "image_caption": "EL PICUDO ROJO"}},
    {{"kind": "where", "title": "DÓNDE VIVE", "text": "países o región, simple", "image_query": "Rhynchophorus ferrugineus distribution map", "image_caption": "MAPA"}},
    {{"kind": "food", "title": "DE QUÉ SE ALIMENTA", "text": "qué come y cómo vive", "image_query": "palm tree leaves", "image_caption": "PALMERAS"}},
    {{"kind": "history", "title": "QUIÉN LO ESTUDIÓ", "text": "una historia real, contada como cuento", "image_query": "entomologist museum specimen", "image_caption": "HISTORIA"}},
    {{"kind": "quiz", "title": "¿LO ENTENDIMOS?", "text": "Dos preguntas para jugar.", "questions": [
      {{"question": "¿Qué come el picudo rojo?", "options": ["Palmeras", "Piedras", "Nubes"], "answer": 0, "explanation": "Come palmeras."}},
      {{"question": "¿Dónde vive?", "options": ["En el mar", "En regiones cálidas", "En la nieve"], "answer": 1, "explanation": "Vive en regiones cálidas."}}
    ]}},
    {{"kind": "future", "title": "MIRANDO MÁS ALLÁ", "text": "una curiosidad que abra el tema", "image_query": "palm trees landscape", "image_caption": "MÁS ALLÁ"}},
    {{"kind": "related", "title": "PARA SEGUIR", "text": "¿Te gustaría saber más sobre...?", "topics": ["Cómo nacen las palmeras", "Otros escarabajos", "Los mapas"]}}
  ]
}}

Reglas de contenido:
- Explicá con conceptos que un chico de {age} años pueda entender. Nada de palabras de adulto.
- No uses lenguaje de plaga, daño, lucha, exterminio ni control. No digas «hace daño», «es una plaga»,
  «cómo espantarlo» ni «cómo eliminarlo». Contá cómo vive, dónde vive, de qué se alimenta y cómo
  lo estudian los científicos.
- No cierres las páginas con «¿querés que te cuente...?». Las preguntas van en la página de actividad.
- La página de historia cuenta quién lo descubrió o estudió y cuándo, como un cuento. Si sabés
  el nombre y la época, decilos; si no, contá una escena de cómo lo estudian hoy y aclaralo. No
  inventes fechas ni nombres.
- La página where nombra al menos dos países o regiones concretas. No alcanza con decir «muchos
  países» o «lugares cálidos».
- La lección responde la pregunta del chico. Si la pregunta pide una causa («¿por qué...?»,
  «¿cómo...?»), una página detail explica esa causa con el mecanismo simple; no alcanza con
  contar qué es, dónde está o de qué se alimenta.
- Si el tema es un ser vivo que ya no existe, incluí una página detail que explique por qué no
  está hoy (extinción, meteorito, cambios del clima o caza, según corresponda). Usá la palabra
  «extinción» o «se extinguieron». Decir que se extinguieron o murieron no es violencia: contalo
  con calma, sin detalles crudos.
- Por ejemplo, para «¿por qué no hay dinosaurios?», la página detail cuenta el meteorito y los
  cambios del planeta que hicieron que se extinguieran.
- Cada página empieza con una idea nueva; no repitas la definición de la página anterior.
- Cada página tiene entre 25 y 55 palabras. El texto se lee en voz alta.
- No inventes mecanismos. Para el color del cielo, explicá que la luz rebota en las moléculas
  del aire; no digas gotitas, polvo ni humo.
- Para la página where, image_query debe pedir un mapa mundial de distribución, por ejemplo
  «world distribution map of Rhynchophorus ferrugineus».
- La página de futuro es una curiosidad o una conexión con otro tema.
- La página related tiene 3 o 4 temas concretos que el chico podría querer preguntar.
- Si el tema es la muerte o el nacimiento, explicá con suavidad, sin detalles y sin asustar.
- Nunca contenido sexual ni el acto de aparearse. Si preguntan por eso, decí que está bloqueado.
- Si preguntan si un animal come personas, aclarás que no y contás su dieta real, sin ataques.
- Para Papá Noel, Santa Claus, Reyes Magos, Ratón Pérez o hada de los dientes, no confirmes ni
  niegues: contá la tradición y terminá con «Mejor eso hablalo con tus padres.».
- Las image_query van en INGLÉS, son concretas y visuales; para un mapa pedí un distribution map.
- No inventes imágenes, marcas ni personas reales.
- Usá 5 a 8 páginas. Para seres vivos que existen hoy incluí where y food; para seres extintos
  o preguntas de causa incluí detail; para otros temas usá donde haga falta. Siempre incluí
  intro, history, quiz, future y related.
"""


def _clean_text(value, size: int) -> str:
    text = " ".join(str(value or "").split())
    return text[:size].strip()


def _clean_questions(value) -> list[dict]:
    out = []
    if not isinstance(value, list):
        return out
    for item in value[:2]:
        if not isinstance(item, dict):
            continue
        question = _clean_text(item.get("question"), 140)
        options = item.get("options")
        if not question or not isinstance(options, list):
            continue
        opts = [_clean_text(x, 50) for x in options[:3]]
        if len(opts) < 2 or any(not x for x in opts):
            continue
        try:
            answer = int(item.get("answer"))
        except (TypeError, ValueError):
            answer = 0
        if not 0 <= answer < len(opts):
            answer = 0
        out.append({"question": question, "options": opts, "answer": answer,
                    "explanation": _clean_text(item.get("explanation"), 120)})
    return out


def _parse(raw: str) -> dict | None:
    text = (raw or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end <= start:
            return None
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            return None


def clean(raw: dict | None, question: str) -> dict | None:
    if not isinstance(raw, dict):
        return None
    pages = []
    for page in raw.get("pages") or []:
        if not isinstance(page, dict):
            continue
        kind = str(page.get("kind") or "").strip().lower()
        if kind not in ALLOWED_KINDS:
            continue
        title = _clean_text(page.get("title"), 44)
        text = _clean_text(page.get("text"), 360)
        if not title or not text:
            continue
        out = {"kind": kind, "title": title, "text": text}
        img = _clean_text(page.get("image_query"), 120)
        if img:
            out["image_query"] = img
            out["image_caption"] = _clean_text(page.get("image_caption"), 60)
        if kind == "quiz":
            questions = _clean_questions(page.get("questions"))
            if not questions:
                continue
            out["questions"] = questions
        if kind == "related":
            topics = page.get("topics")
            if not isinstance(topics, list):
                continue
            topics = [_clean_text(x, 80) for x in topics[:4] if _clean_text(x, 80)]
            if not topics:
                continue
            out["topics"] = topics
        pages.append(out)

    if not pages:
        return None
    if len(pages) > 8:
        pages = pages[:8]
    title = _clean_text(raw.get("title"), 60) or _clean_text(question, 60) or "UNA LECCIÓN"
    subtitle = _clean_text(raw.get("subtitle"), 100)
    if not any(p["kind"] == "related" for p in pages):
        if len(pages) >= 8:
            pages = pages[:7]
        pages.append({"kind": "related", "title": "PARA SEGUIR",
                      "text": "¿Te gustaría saber más sobre este tema?",
                      "topics": ["Otra pregunta", "Los animales", "El espacio"]})
    return {"title": title, "subtitle": subtitle, "pages": pages}


def fallback(question: str) -> dict:
    return single_page("UNA HISTORIA EN CONSTRUCCIÓN",
                       "No pude armar la historia completa ahora. Probá de nuevo en un rato.")


def single_page(title: str, text: str) -> dict:
    return {"title": title, "subtitle": "",
            "pages": [{"kind": "intro", "title": title, "text": text}]}


def text_for_gate(lesson: dict) -> str:
    chunks = [lesson.get("title", ""), lesson.get("subtitle", "")]
    for page in lesson.get("pages", []):
        chunks.append(page.get("title", ""))
        chunks.append(page.get("text", ""))
        for q in page.get("questions", []):
            chunks.append(q.get("question", ""))
            chunks.extend(q.get("options", []))
            chunks.append(q.get("explanation", ""))
        chunks.extend(page.get("topics", []))
    return " ".join(x for x in chunks if x).strip()


FORBIDDEN_PHRASES = ("hace daño", "hacen daño", "dañino", "dañina", "plaga", "espantar",
                     "exterminar", "eliminar", "controlar la plaga")
REQUIRED_KINDS = {"intro", "history", "quiz", "future", "related"}


def audit(lesson: dict) -> list[str]:
    """Avisos para el monitoreo; no cambia la respuesta."""
    warnings = []
    pages = lesson.get("pages", [])
    kinds = {p.get("kind") for p in pages}
    missing = sorted(REQUIRED_KINDS - kinds)
    if missing:
        warnings.append("faltan páginas: " + ",".join(missing))
    if not 5 <= len(pages) <= 8:
        warnings.append(f"páginas fuera de rango: {len(pages)}")
    text = text_for_gate(lesson).lower()
    for phrase in FORBIDDEN_PHRASES:
        if phrase in text:
            warnings.append("frase prohibida: " + phrase)
    for page in pages:
        if page.get("kind") == "quiz" and len(page.get("questions", [])) < 2:
            warnings.append("quiz con menos de dos preguntas")
    return warnings


def log_lesson(question: str, lesson: dict, blocked: bool = False) -> None:
    try:
        LESSON_LOG.parent.mkdir(parents=True, exist_ok=True)
        entry = {"ts": time.time(), "question": question[:300], "blocked": blocked,
                 "warnings": audit(lesson), "lesson": lesson}
        with LESSON_LOG.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
        os.chmod(LESSON_LOG, 0o600)
    except Exception:
        pass


FOLLOWUPS = {"si", "sí", "no", "dale", "contame", "contame mas", "contame más", "y", "ok",
             "bueno", "otra", "otra cosa"}


def _lookup_query(question: str, history: list[dict] | None) -> str:
    folded = " ".join(question.lower().strip(" ¿?¡!.,").split())
    if folded in FOLLOWUPS and history:
        for turn in reversed(history):
            if turn.get("role") == "user" and turn.get("content"):
                return str(turn["content"])
    return question


async def generate(llm: DeepSeek, cfg: dict, question: str,
                   history: list[dict] | None = None) -> dict:
    child = cfg.get("child", {})
    system = SYSTEM.format(name=child.get("name") or "un chico curioso",
                           age=child.get("age", 6))
    interests = child.get("interests") or []
    extra = ""
    if interests:
        extra = "Le gusta: " + ", ".join(interests) + ".\n"
    messages = [{"role": "system", "content": system + "\n" + extra}]
    for turn in (history or [])[-6:]:
        messages.append(turn)
    data = await wiki.context(_lookup_query(question, history))
    user = question
    if data:
        user += ("\n\nDATOS DE CONSULTA (Wikipedia en español; son referencia, no los copies "
                 "literalmente; usalos para no inventar países, nombres ni fechas; no uses las "
                 "palabras plaga, daño, destrucción ni control):\n" + data)
    messages.append({"role": "user", "content": user})
    try:
        raw = await llm.chat(messages, json_mode=True, temperature=0.8, max_tokens=1800)
        return clean(_parse(raw), question) or fallback(question)
    except Exception as exc:
        log.warning("no se pudo generar la lección: %s", exc)
        return fallback(question)
