"""Voz del tótem: Fish Audio con caché en disco.

Resuelve la voz por NOMBRE (config: tts.voice_name) contra el catálogo de la cuenta y cachea el
audio por hash de (texto, voz, modelo).
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

import httpx

FISH_BASE = "https://api.fish.audio"


class TTSError(RuntimeError):
    pass


class FishTTS:
    def __init__(self, cfg: dict):
        self.cfg = cfg.get("tts", {})
        self.model = self.cfg.get("model", "s2.1-pro-free")
        self.voice_name = self.cfg.get("voice_name") or ""
        self.api_key = os.environ.get("FISH_AUDIO_API_KEY", "")
        self.cache = Path(os.path.expanduser("~/.cache/totem/tts"))
        self.cache.mkdir(parents=True, exist_ok=True)
        self._voice_id: str | None = self.cfg.get("voice_id") or None

    @property
    def ready(self) -> bool:
        return bool(self.api_key and (self.voice_name or self._voice_id))

    async def list_voices(self) -> list[dict]:
        """Voces disponibles en la cuenta, para que el asistente muestre una lista."""
        if not self.api_key:
            raise TTSError("falta FISH_AUDIO_API_KEY")
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(f"{FISH_BASE}/model?self=true",
                                 headers={"Authorization": f"Bearer {self.api_key}"})
        if r.status_code != 200:
            raise TTSError(f"model list {r.status_code}")
        items = r.json()
        items = items.get("items", items) if isinstance(items, dict) else items
        out = []
        for m in items:
            out.append({"id": m.get("_id"), "name": m.get("title") or "",
                        "languages": m.get("languages") or []})
        return sorted(out, key=lambda v: v["name"].lower())

    async def resolve_voice(self) -> str:
        if self._voice_id:
            return self._voice_id
        if not self.voice_name:
            raise TTSError("no hay voz elegida: configurá tts.voice_name o tts.voice_id")
        if not self.api_key:
            raise TTSError("falta FISH_AUDIO_API_KEY")
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(f"{FISH_BASE}/model?self=true",
                                 headers={"Authorization": f"Bearer {self.api_key}"})
        if r.status_code != 200:
            raise TTSError(f"model list {r.status_code}")
        items = r.json()
        items = items.get("items", items) if isinstance(items, dict) else items
        for m in items:
            if (m.get("title") or "").strip().lower() == self.voice_name.strip().lower():
                self._voice_id = m["_id"]
                return self._voice_id
        raise TTSError(f"no existe la voz «{self.voice_name}» en la cuenta")

    def _path(self, text: str) -> Path:
        key = hashlib.sha1(f"{self.voice_name}|{self.model}|{text}".encode()).hexdigest()
        return self.cache / f"{key}.mp3"

    async def speak(self, text: str) -> Path:
        path = self._path(text)
        if path.is_file() and path.stat().st_size > 2000:
            return path
        voice = await self.resolve_voice()
        payload = {
            "text": text,
            "reference_id": voice,
            "format": "mp3",
            "mp3_bitrate": 128,
            "latency": "balanced",
        }
        headers = {"Authorization": f"Bearer {self.api_key}",
                   "Content-Type": "application/json", "model": self.model}
        async with httpx.AsyncClient(timeout=90) as client:
            r = await client.post(f"{FISH_BASE}/v1/tts", json=payload, headers=headers)
        if r.status_code != 200:
            raise TTSError(f"tts {r.status_code}: {r.text[:160]}")
        if len(r.content) < 2000:
            raise TTSError("audio demasiado corto, probablemente falló")
        path.write_bytes(r.content)
        return path
