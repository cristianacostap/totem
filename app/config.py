"""Carga de configuración del tótem."""
from __future__ import annotations

import os
from pathlib import Path

import yaml

DEFAULTS = {
    "child": {"name": "", "age": 6, "interests": []},
    "language": "es-AR",
    "theme": {"palette": "fiesta-cosmica", "title": "Club Curioso"},
    "story": {"frame": "auto", "steps_per_chapter": 10, "answer_sentences": 2},
    "brain": {"provider": "deepseek", "model": "deepseek-flash",
              "api_key_env": "DEEPSEEK_API_KEY", "base_url": "https://api.deepseek.com"},
    "tts": {"engine": "fish", "model": "s2.1-pro-free", "voice_name": "",
            "voice_id": "", "cache_phrases": True},
    "stt": {"engine": "fish", "model": "transcribe-1", "language": "es",
            "max_seconds": 8, "push_to_talk_key": "altgr"},
    "images": {"sources": ["wikimedia", "openverse"], "max_width": 960,
               "vision_gate": True, "cache_dir": "~/.cache/totem/images"},
    "kiosk": {"resolution": "1600x900", "browser": "chromium", "url": "http://127.0.0.1:8090"},
}


def _merge(base: dict, extra: dict) -> dict:
    out = dict(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(path: str | os.PathLike | None = None) -> dict:
    path = Path(path or os.environ.get("TOTEM_CONFIG", "config.yaml"))
    cfg = DEFAULTS
    if path.is_file():
        cfg = _merge(DEFAULTS, yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    return cfg
