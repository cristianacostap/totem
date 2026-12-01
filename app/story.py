"""Motor de juego: progreso persistente de la aventura.

El motor solo conoce «progreso»: capítulo, pasos y una meta. La superficie
(barra de vida, mapa, combustible, estrellas) y el vocabulario los genera el
modelo a partir del tema del chico; acá no hay ninguna palabra de un tema
particular hardcodeada.
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

STATE_DIR = Path(os.path.expanduser("~/.cache/totem/state"))
STATE_LEGACY = Path(os.path.expanduser("~/.cache/totem/state.json"))
STATE = STATE_DIR / "p1.json"
CURRENT_PROFILE = "p1"

DEFAULT_QUEST = {
    "goal": "UNA GRAN AVENTURA",
    "surface": "map",
    "unit": "PASOS",
    "theme": "aventura",
    "chapter_title": "EL COMIENZO",
    "villain": "LA NIEBLA",
}

DEFAULT = {
    "chapter": 1,
    "steps_done": 0,
    "steps_total": 10,
    "quest": None,
    "quest_stale": True,
    "streak": 0,
}

STEPS_TOTAL = 10


def use_profile(profile_id: str | None) -> None:
    """Cambia el archivo de progreso al del chico activo."""
    global STATE, CURRENT_PROFILE
    CURRENT_PROFILE = profile_id or "anon"
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATE = STATE_DIR / f"{CURRENT_PROFILE}.json"
    if not STATE.exists() and CURRENT_PROFILE == "p1" and STATE_LEGACY.is_file():
        shutil.copy2(STATE_LEGACY, STATE)


def current_profile() -> str:
    return CURRENT_PROFILE


def configure(cfg: dict) -> None:
    """Toma el largo de capítulo de la configuración (una vez al arrancar)."""
    global STEPS_TOTAL
    try:
        total = int(cfg.get("story", {}).get("steps_per_chapter", 10))
    except (TypeError, ValueError):
        total = 10
    STEPS_TOTAL = max(4, min(20, total))
    state = load()
    if state["steps_total"] != STEPS_TOTAL:
        state["steps_total"] = STEPS_TOTAL
        if state["steps_done"] >= STEPS_TOTAL:
            state["steps_done"] = STEPS_TOTAL - 1
        save(state)


def _valid_quest(value) -> dict | None:
    if not isinstance(value, dict):
        return None
    out = {}
    for key in ("goal", "surface", "unit", "theme", "chapter_title", "villain"):
        item = value.get(key)
        if not isinstance(item, str) or not item.strip():
            return None
        out[key] = item.strip()[:48]
    return out


def load() -> dict:
    try:
        data = json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    out = dict(DEFAULT)
    for key in DEFAULT:
        if key in data:
            out[key] = data[key]
    try:
        out["chapter"] = max(1, int(out["chapter"]))
        out["steps_done"] = max(0, int(out["steps_done"]))
        out["steps_total"] = max(4, int(out["steps_total"]))
        out["streak"] = max(0, int(out["streak"]))
    except (TypeError, ValueError):
        out.update({"chapter": 1, "steps_done": 0, "steps_total": STEPS_TOTAL, "streak": 0})
    if not isinstance(out.get("quest"), dict):
        out["quest"] = None
    if not isinstance(out.get("quest_stale"), bool):
        out["quest_stale"] = True
    return out


def save(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")


def _view(state: dict) -> dict:
    quest = state.get("quest") or DEFAULT_QUEST
    total = state["steps_total"]
    return {
        "chapter": state["chapter"],
        "steps_done": state["steps_done"],
        "steps_total": total,
        "percent": round(100 * state["steps_done"] / total) if total else 0,
        "streak": state["streak"],
        "goal": quest["goal"],
        "surface": quest["surface"],
        "unit": quest["unit"],
        "theme": quest["theme"],
        "chapter_title": quest["chapter_title"],
        "villain": quest["villain"],
    }


def progress() -> dict:
    return _view(load())


def advance(amount: int = 1) -> dict:
    state = load()
    state["steps_done"] += max(0, int(amount))
    state["streak"] += 1
    chapter_complete = False
    while state["steps_done"] >= state["steps_total"]:
        state["steps_done"] -= state["steps_total"]
        state["chapter"] += 1
        state["quest_stale"] = True
        chapter_complete = True
    save(state)
    out = _view(state)
    out["chapter_complete"] = chapter_complete
    return out


def set_quest(quest: dict) -> dict:
    state = load()
    clean = _valid_quest(quest)
    if clean:
        state["quest"] = clean
        state["quest_stale"] = False
        save(state)
    return _view(state)


def needs_quest() -> bool:
    state = load()
    return state["quest"] is None or state["quest_stale"]


def reset() -> dict:
    state = dict(DEFAULT)
    state["quest"] = None
    state["quest_stale"] = True
    state["steps_total"] = STEPS_TOTAL
    save(state)
    return _view(state)
