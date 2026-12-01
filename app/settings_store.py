"""Ajustes del tótem que no son perfil del chico ni estado del juego.

Los valores no secretos (paleta, voz) viven en settings.json; las claves de
API viven en secrets.json con permisos 600. El archivo de secretos se carga
antes de construir los clientes de DeepSeek y Fish.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

SETTINGS = Path(os.path.expanduser("~/.cache/totem/settings.json"))
SECRETS = Path(os.path.expanduser("~/.cache/totem/secrets.json"))

PALETTES = [
    "fiesta-cosmica",
    "expedicion-selva",
    "submarino-electrico",
    "taller-de-frutillas",
    "sol-de-aventura",
]


def _read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write(path: Path, data: dict, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False)
        os.chmod(tmp_name, mode)
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)


def load_secrets_into_env() -> None:
    data = _read(SECRETS)
    for env_name, key in (("DEEPSEEK_API_KEY", "deepseek_api_key"),
                          ("FISH_AUDIO_API_KEY", "fish_api_key")):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            os.environ[env_name] = value.strip()


def apply_to_config(cfg: dict) -> None:
    data = _read(SETTINGS)
    palette = data.get("palette")
    if palette in PALETTES:
        cfg.setdefault("theme", {})["palette"] = palette
    tts = cfg.setdefault("tts", {})
    voice_name = data.get("voice_name")
    if isinstance(voice_name, str) and voice_name.strip():
        tts["voice_name"] = voice_name.strip()
    voice_id = data.get("voice_id")
    if isinstance(voice_id, str) and voice_id.strip():
        tts["voice_id"] = voice_id.strip()


def public(cfg: dict) -> dict:
    tts = cfg.get("tts", {})
    return {
        "palette": cfg.get("theme", {}).get("palette", PALETTES[0]),
        "voice_name": tts.get("voice_name", ""),
        "voice_id": tts.get("voice_id", ""),
        "tts_engine": tts.get("engine", "fish"),
        "stt_engine": cfg.get("stt", {}).get("engine", "fish"),
        "deepseek_configured": bool(os.environ.get(cfg.get("brain", {}).get("api_key_env", "DEEPSEEK_API_KEY"))),
        "fish_configured": bool(os.environ.get("FISH_AUDIO_API_KEY")),
    }


def _set_secret(env_name: str, file_key: str, value: str) -> None:
    value = value.strip()
    if not value:
        return
    data = _read(SECRETS)
    data[file_key] = value
    _write(SECRETS, data, 0o600)
    os.environ[env_name] = value


def update(cfg: dict, payload: dict) -> dict:
    """Aplica y persiste los campos presentes; devuelve el estado público."""
    data = _read(SETTINGS)
    palette = payload.get("palette")
    if palette in PALETTES:
        data["palette"] = palette
        cfg.setdefault("theme", {})["palette"] = palette
    voice_name = payload.get("voice_name")
    if isinstance(voice_name, str) and voice_name.strip():
        data["voice_name"] = voice_name.strip()
        data.pop("voice_id", None)
        tts = cfg.setdefault("tts", {})
        tts["voice_name"] = voice_name.strip()
        tts["voice_id"] = ""
    voice_id = payload.get("voice_id")
    if isinstance(voice_id, str) and voice_id.strip():
        data["voice_id"] = voice_id.strip()
        cfg.setdefault("tts", {})["voice_id"] = voice_id.strip()
    if data:
        _write(SETTINGS, data, 0o600)

    deepseek_key = payload.get("deepseek_key")
    if isinstance(deepseek_key, str) and deepseek_key.strip():
        _set_secret("DEEPSEEK_API_KEY", "deepseek_api_key", deepseek_key)
    fish_key = payload.get("fish_key")
    if isinstance(fish_key, str) and fish_key.strip():
        _set_secret("FISH_AUDIO_API_KEY", "fish_api_key", fish_key)
    return public(cfg)
