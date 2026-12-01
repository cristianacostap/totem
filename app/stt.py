"""Reconocimiento de voz con Fish Audio (transcribe-1)."""
from __future__ import annotations

import os

import httpx

FISH_BASE = "https://api.fish.audio"


class ASRError(RuntimeError):
    pass


class FishASR:
    def __init__(self, cfg: dict):
        self.cfg = cfg.get("stt", {})
        self.model = self.cfg.get("model", "transcribe-1")
        self.language = self.cfg.get("language", "es")
        self.api_key = os.environ.get("FISH_AUDIO_API_KEY", "")

    @property
    def ready(self) -> bool:
        return bool(self.api_key)

    async def transcribe(self, data: bytes, filename: str = "audio.webm",
                         content_type: str = "audio/webm") -> dict:
        if not self.api_key:
            raise ASRError("falta FISH_AUDIO_API_KEY")
        headers = {"Authorization": f"Bearer {self.api_key}", "model": self.model}
        files = {"audio": (filename, data, content_type)}
        form = {"ignore_timestamps": "true"}
        async with httpx.AsyncClient(timeout=90) as client:
            r = await client.post(f"{FISH_BASE}/v1/asr", headers=headers,
                                  files=files, data=form)
        if r.status_code != 200:
            raise ASRError(f"asr {r.status_code}: {r.text[:160]}")
        body = r.json()
        return {"text": (body.get("text") or "").strip(),
                "language": body.get("language_code") or body.get("language") or "",
                "duration": body.get("duration")}
