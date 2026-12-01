"""Perfiles de los chicos: nombre, edad, gustos y avatar.

El índice vive fuera de config.yaml para que el asistente lo escriba sin tocar
el archivo comentado del producto. Cada chico tiene su propio archivo de
progreso; la foto nunca sale de la máquina.
"""
from __future__ import annotations

import io
import json
import os
import re
import shutil
import time
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
STORE = Path(os.path.expanduser("~/.cache/totem/profiles.json"))
LEGACY_STORE = Path(os.path.expanduser("~/.cache/totem/profile.json"))
PHOTOS = Path(os.path.expanduser("~/.cache/totem/avatars"))
LEGACY_PHOTO = Path(os.path.expanduser("~/.cache/totem/avatar.jpg"))
STATE_LEGACY = Path(os.path.expanduser("~/.cache/totem/state.json"))
STATE_DIR = Path(os.path.expanduser("~/.cache/totem/state"))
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
    "id": None,
    "name": "",
    "age": 6,
    "interests": [],
    "avatar": None,
    "updated_at": 0,
}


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


def _photo_path(profile_id: str) -> Path:
    return PHOTOS / f"{profile_id}.jpg"


def photo_path(profile_id: str | None = None) -> Path:
    return _photo_path(profile_id or active_id() or "anon")


def _normalize_profile(raw: dict, profile_id: str | None = None) -> dict:
    if not isinstance(raw, dict):
        raw = {}
    pid = str(raw.get("id") or profile_id or "")
    data = {
        "id": pid,
        "name": _clean_name(raw.get("name")),
        "age": _clean_age(raw.get("age")),
        "interests": _clean_interests(raw.get("interests")),
        "updated_at": int(raw.get("updated_at") or 0),
        "avatar": None,
    }
    avatar = raw.get("avatar")
    if isinstance(avatar, dict):
        if avatar.get("kind") == "icon" and avatar.get("id") in ICONS_BY_ID:
            data["avatar"] = {"kind": "icon", "id": avatar["id"]}
        elif avatar.get("kind") == "photo" and pid and _photo_path(pid).is_file():
            data["avatar"] = {"kind": "photo"}
    return data


def _write_index(index: dict) -> None:
    STORE.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "active": index.get("active"),
        "profiles": [_normalize_profile(p) for p in index.get("profiles", []) if p.get("id")],
    }
    tmp = STORE.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(STORE)


def _migrate_legacy_state(profile_id: str) -> None:
    target = STATE_DIR / f"{profile_id}.json"
    if target.exists() or not STATE_LEGACY.is_file():
        return
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(STATE_LEGACY, target)


def _read_index() -> dict:
    if STORE.is_file():
        try:
            data = json.loads(STORE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    elif LEGACY_STORE.is_file():
        try:
            legacy = json.loads(LEGACY_STORE.read_text(encoding="utf-8"))
        except Exception:
            legacy = {}
        profile = _normalize_profile(legacy, "p1")
        if isinstance(legacy.get("avatar"), dict) and legacy["avatar"].get("kind") == "photo":
            if LEGACY_PHOTO.is_file():
                PHOTOS.mkdir(parents=True, exist_ok=True)
                shutil.copy2(LEGACY_PHOTO, _photo_path("p1"))
                profile["avatar"] = {"kind": "photo"}
        _migrate_legacy_state("p1")
        data = {"active": "p1" if profile["name"] else None,
                "profiles": [profile] if profile["name"] else []}
        _write_index(data)
    else:
        data = {"active": None, "profiles": []}

    profiles = []
    for item in data.get("profiles", []) if isinstance(data, dict) else []:
        if isinstance(item, dict) and item.get("id"):
            profiles.append(_normalize_profile(item))
    active = data.get("active") if isinstance(data, dict) else None
    if active not in {p["id"] for p in profiles}:
        active = profiles[0]["id"] if profiles else None
    return {"active": active, "profiles": profiles}


def _find(index: dict, profile_id: str | None) -> dict | None:
    if not profile_id:
        return None
    return next((p for p in index["profiles"] if p["id"] == profile_id), None)


def _set_active(index: dict, profile_id: str) -> None:
    index["active"] = profile_id


def _save_profile(profile: dict) -> dict:
    index = _read_index()
    profile = _normalize_profile(profile, profile.get("id"))
    profile["updated_at"] = int(time.time())
    existing = _find(index, profile["id"])
    if existing is None:
        index["profiles"].append(profile)
    else:
        existing.update(profile)
    _set_active(index, profile["id"])
    _write_index(index)
    return profile


def active_id() -> str | None:
    return _read_index().get("active")


def load() -> dict:
    index = _read_index()
    active = _find(index, index.get("active"))
    return active or dict(DEFAULT)


def list_profiles() -> list[dict]:
    return _read_index()["profiles"]


def list_public() -> list[dict]:
    index = _read_index()
    active = index.get("active")
    out = []
    for item in index["profiles"]:
        out.append({
            "id": item["id"],
            "name": item["name"],
            "age": item["age"],
            "avatar_url": avatar_url(item),
            "active": item["id"] == active,
        })
    return out


def switch(profile_id: str) -> dict | None:
    index = _read_index()
    profile = _find(index, profile_id)
    if profile is None:
        return None
    _set_active(index, profile_id)
    _write_index(index)
    return profile


def create_child(payload: dict) -> tuple[dict, bool]:
    index = _read_index()
    clean_name = _clean_name(payload.get("name"))
    if not clean_name:
        raise ValueError("falta el nombre")
    used = {p["id"] for p in index["profiles"]}
    number = 1
    while f"p{number}" in used:
        number += 1
    profile = {
        "id": f"p{number}",
        "name": clean_name,
        "age": _clean_age(payload.get("age")),
        "interests": _clean_interests(payload.get("interests")),
        "avatar": None,
        "updated_at": int(time.time()),
    }
    icon = payload.get("avatar_icon")
    if icon in ICONS_BY_ID:
        profile["avatar"] = {"kind": "icon", "id": icon}
    index["profiles"].append(profile)
    _set_active(index, profile["id"])
    _write_index(index)
    return profile, True


def update_child(payload: dict) -> tuple[dict, bool]:
    index = _read_index()
    active = _find(index, index.get("active"))
    if active is None:
        return create_child(payload)
    old = (active["name"], active["age"], tuple(active["interests"]))
    clean_name = _clean_name(payload.get("name"))
    if not clean_name:
        raise ValueError("falta el nombre")
    active["name"] = clean_name
    active["age"] = _clean_age(payload.get("age"))
    active["interests"] = _clean_interests(payload.get("interests"))
    icon = payload.get("avatar_icon")
    if icon in ICONS_BY_ID:
        active["avatar"] = {"kind": "icon", "id": icon}
    active["updated_at"] = int(time.time())
    _write_index(index)
    new = (active["name"], active["age"], tuple(active["interests"]))
    return active, old != new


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
    index = _read_index()
    if index["profiles"]:
        return
    child = cfg.get("child", {})
    name = _clean_name(child.get("name"))
    if not name:
        return
    create_child({
        "name": name,
        "age": child.get("age"),
        "interests": child.get("interests"),
    })


def set_icon(icon_id: str) -> dict | None:
    if icon_id not in ICONS_BY_ID:
        return None
    data = load()
    if not data.get("id"):
        return None
    data["avatar"] = {"kind": "icon", "id": icon_id}
    return _save_profile(data)


def save_photo(raw: bytes) -> dict:
    if not raw or len(raw) > MAX_PHOTO:
        raise ValueError("foto vacía o demasiado grande")
    data = load()
    if not data.get("id"):
        raise ValueError("primero creá el perfil")
    try:
        image = Image.open(io.BytesIO(raw))
        image = ImageOps.exif_transpose(image).convert("RGB")
        image = ImageOps.fit(image, (512, 512), method=Image.Resampling.LANCZOS)
    except Exception as exc:
        raise ValueError("la foto no se pudo leer") from exc
    PHOTOS.mkdir(parents=True, exist_ok=True)
    path = _photo_path(data["id"])
    image.save(path, "JPEG", quality=88, optimize=True)
    os.chmod(path, 0o600)
    data["avatar"] = {"kind": "photo"}
    return _save_profile(data)


def avatar_url(data: dict | None = None, profile_id: str | None = None) -> str | None:
    data = data or load()
    pid = profile_id or data.get("id") or active_id()
    avatar = data.get("avatar")
    if not avatar:
        return None
    if avatar.get("kind") == "icon":
        return f"/icons/{avatar['id']}.svg"
    if avatar.get("kind") == "photo" and pid and _photo_path(pid).is_file():
        return f"/avatar/{pid}?v={data.get('updated_at', 0)}"
    return None


def public(data: dict | None = None) -> dict:
    data = data or load()
    return {
        "id": data.get("id"),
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
