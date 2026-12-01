"""Perfil del chico: nombre, edad, gustos y avatar.

Vive fuera de config.yaml para que el asistente pueda escribirlo sin tocar el
archivo comentado del producto. La foto nunca sale de la máquina.
"""
from __future__ import annotations

import io
import json
import os
import re
import time
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
STORE = Path(os.path.expanduser("~/.cache/totem/profile.json"))
PHOTO = Path(os.path.expanduser("~/.cache/totem/avatar.jpg"))
ICONS_DIR = ROOT / "ui" / "icons"

ICONS = [
    ("zorro", "ZORRO"),
    ("panda", "PANDA"),
    ("buho", "BÚHO"),
    ("rana", "RANA"),
    ("gato", "GATO"),
    ("perro", "PERRO"),
    ("conejo", "CONEJO"),
    ("dino", "DINO"),
    ("pulpo", "PULPO"),
    ("abeja", "ABEJA"),
    ("tortuga", "TORTUGA"),
    ("pinguino", "PINGÜINO"),
]
ICONS_BY_ID = dict(ICONS)
MAX_PHOTO = 6 * 1024 * 1024
NAME_RE = re.compile(r"[^\w\s'.-]", re.UNICODE)

DEFAULT = {
    "name": "",
    "age": 6,
    "interests": [],
    "avatar": None,
    "updated_at": 0,
}


def load() -> dict:
    try:
        data = json.loads(STORE.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    out = dict(DEFAULT)
    if isinstance(data, dict):
        out.update({k: data.get(k, DEFAULT[k]) for k in DEFAULT})
    if not isinstance(out.get("interests"), list):
        out["interests"] = []
    out["interests"] = [str(x)[:30] for x in out["interests"] if str(x).strip()][:6]
    if not isinstance(out.get("age"), int):
        try:
            out["age"] = int(out["age"])
        except (TypeError, ValueError):
            out["age"] = 6
    avatar = out.get("avatar")
    if not isinstance(avatar, dict):
        avatar = None
    if avatar and avatar.get("kind") == "icon" and avatar.get("id") not in ICONS_BY_ID:
        avatar = None
    if avatar and avatar.get("kind") == "photo" and not PHOTO.is_file():
        avatar = None
    out["avatar"] = avatar
    return out


def save(profile: dict) -> dict:
    profile = dict(profile)
    profile["updated_at"] = int(time.time())
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
    return profile


def apply_to_config(cfg: dict) -> dict:
    data = load()
    child = cfg.setdefault("child", {})
    if data["name"]:
        child["name"] = data["name"]
    child["age"] = data["age"]
    child["interests"] = data["interests"]
    return cfg


def seed_from_config(cfg: dict) -> None:
    """Si alguien editó config.yaml a mano, el asistente no le pide todo de nuevo."""
    data = load()
    if data["name"]:
        return
    child = cfg.get("child", {})
    name = _clean_name(child.get("name"))
    if not name:
        return
    data["name"] = name
    data["age"] = _clean_age(child.get("age"))
    data["interests"] = _clean_interests(child.get("interests"))
    save(data)


def _clean_name(value) -> str:
    text = " ".join(str(value or "").split())
    text = NAME_RE.sub("", text).strip(" .-")
    return text[:24]


def _clean_age(value) -> int:
    try:
        age = int(value)
    except (TypeError, ValueError):
        age = 6
    return max(3, min(12, age))


def _clean_interests(value) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        text = " ".join(str(item).split())[:30]
        if text and text.lower() not in {x.lower() for x in out}:
            out.append(text)
    return out[:6]


def update_child(payload: dict) -> tuple[dict, bool]:
    data = load()
    old = (data["name"], data["age"], tuple(data["interests"]))
    clean_name = _clean_name(payload.get("name"))
    if not clean_name:
        raise ValueError("falta el nombre")
    data["name"] = clean_name
    data["age"] = _clean_age(payload.get("age"))
    data["interests"] = _clean_interests(payload.get("interests"))
    icon = payload.get("avatar_icon")
    if icon in ICONS_BY_ID:
        data["avatar"] = {"kind": "icon", "id": icon}
    data = save(data)
    new = (data["name"], data["age"], tuple(data["interests"]))
    return data, old != new


def set_icon(icon_id: str) -> dict | None:
    if icon_id not in ICONS_BY_ID:
        return None
    data = load()
    data["avatar"] = {"kind": "icon", "id": icon_id}
    return save(data)


def save_photo(raw: bytes) -> dict:
    if not raw or len(raw) > MAX_PHOTO:
        raise ValueError("foto vacía o demasiado grande")
    try:
        image = Image.open(io.BytesIO(raw))
        image = ImageOps.exif_transpose(image).convert("RGB")
        image = ImageOps.fit(image, (512, 512), method=Image.Resampling.LANCZOS)
    except Exception as exc:
        raise ValueError("la foto no se pudo leer") from exc
    PHOTO.parent.mkdir(parents=True, exist_ok=True)
    image.save(PHOTO, "JPEG", quality=88, optimize=True)
    data = load()
    data["avatar"] = {"kind": "photo"}
    return save(data)


def avatar_url(data: dict | None = None) -> str | None:
    data = data or load()
    avatar = data.get("avatar")
    if not avatar:
        return None
    if avatar.get("kind") == "icon":
        return f"/icons/{avatar['id']}.svg"
    if avatar.get("kind") == "photo" and PHOTO.is_file():
        return f"/avatar?v={data.get('updated_at', 0)}"
    return None


def public(data: dict | None = None) -> dict:
    data = data or load()
    return {
        "name": data["name"],
        "age": data["age"],
        "interests": data["interests"],
        "avatar_url": avatar_url(data),
        "complete": bool(data["name"]),
    }


def icons() -> list[dict]:
    return [
        {"id": icon_id, "label": label, "url": f"/icons/{icon_id}.svg"}
        for icon_id, label in ICONS
        if (ICONS_DIR / f"{icon_id}.svg").is_file()
    ]
