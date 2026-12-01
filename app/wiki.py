"""Contexto breve desde Wikipedia en español para no inventar datos.

Es una ayuda, no una copia: el modelo recibe un resumen corto y se le pide
explicarlo con sus palabras. Si Wikipedia no responde, la lección sigue sin
contexto.
"""
from __future__ import annotations

import asyncio
import json
import subprocess
import urllib.parse

API = "https://es.wikipedia.org/w/api.php"
REST = "https://es.wikipedia.org/api/rest_v1/page/summary/"
UA = "totem-kids/0.1 (aplicacion infantil)"


def _curl_json(url: str, params: dict | None = None) -> dict:
    target = url
    if params:
        target += "?" + urllib.parse.urlencode(params)
    try:
        done = subprocess.run(["curl", "-sS", "-A", UA, "-L", "--max-time", "12", target],
                              capture_output=True)
        return json.loads(done.stdout.decode("utf-8", "replace"))
    except Exception:
        return {}


async def context(question: str) -> str:
    search = await asyncio.to_thread(_curl_json, API, {
        "action": "query", "format": "json", "list": "search",
        "srsearch": question[:200], "srlimit": "1", "srnamespace": "0",
    })
    hits = ((search.get("query") or {}).get("search") or [])
    if not hits:
        return ""
    title = hits[0].get("title") or ""
    if not title:
        return ""
    summary = await asyncio.to_thread(_curl_json, REST + urllib.parse.quote(title))
    extract = (summary.get("extract") or "").strip()
    if not extract:
        return ""
    return ("Wikipedia, «" + title + "»: " + extract)[:1400]
