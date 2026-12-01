"""Imágenes de Wikimedia Commons: búsqueda, filtro de licencia, compuerta de visión y caché.

Regla del proyecto: una imagen que ya se mostró no se vuelve a mostrar. El registro vive en
seen.json y sobrevive reinicios. Si no quedan imágenes nuevas, se devuelve una lista vacía:
mejor sin imagen que con la misma de antes.
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import io
import json
import os
import re
import subprocess
import unicodedata
import urllib.parse
from pathlib import Path

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
UA = "totem-kids/0.1 (aplicacion infantil; contacto: el dueno del totem)"

FULL_WIDTH = 1600          # ancho de la versión grande para el visor
SEEN_MAX = 400             # cuántas imágenes recordamos como "ya vistas"
GATE_MAX = 1200            # cuántos veredictos de visión guardamos
BATCH = 5                  # imágenes que se miran en paralelo por tanda


def _curl_json(url: str, params: dict) -> dict:
    """Wikimedia bloquea clientes Python por huella TLS; curl pasa. Se usa curl."""
    qs = urllib.parse.urlencode(params)
    out = subprocess.run(["curl", "-sS", "-A", UA, "--max-time", "25", f"{url}?{qs}"],
                         capture_output=True)
    try:
        return json.loads(out.stdout.decode("utf-8", "replace"))
    except Exception:
        return {}


def _curl_bytes(url: str) -> bytes:
    out = subprocess.run(["curl", "-sS", "-L", "-A", UA, "--max-time", "30", url],
                         capture_output=True)
    return out.stdout


STOPWORDS = {
    "que", "qué", "como", "cómo", "por", "para", "porque", "cuando", "cuándo", "donde", "dónde",
    "cuanto", "cuánto", "cuanta", "cuánta", "cuantos", "cuántos", "cual", "cuál", "quien", "quién",
    "son", "es", "ser", "esta", "está", "estan", "están", "hay", "tiene", "tienen", "hace", "hacen",
    "los", "las", "el", "la", "un", "una", "unos", "unas", "de", "del", "al", "en", "y", "o", "a",
    "con", "sin", "se", "su", "sus", "mi", "me", "te", "le", "les", "lo", "mas", "más", "pero",
    "muy", "tu", "tus", "yo", "ella", "el", "nos", "vos", "sabes", "sabés", "puede", "pueden",
}

ALLOWED_LICENSES = ("cc0", "public domain", "cc by", "cc-by", "pd")


def _fold(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower())
                   if unicodedata.category(c) != "Mn")


def keywords(question: str, limit: int = 3) -> str:
    words = re.findall(r"[a-záéíóúüñ]+", _fold(question))
    keep = [w for w in words if w not in STOPWORDS and len(w) > 2]
    if not keep:
        keep = words[:limit]
    return " ".join(keep[:limit])


def _cache_dir() -> Path:
    p = Path(os.path.expanduser("~/.cache/totem/images"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def _key(thumb: str) -> str:
    return hashlib.sha1(thumb.encode()).hexdigest()[:16]


def _thumb_ext(thumb: str) -> str:
    return ".png" if thumb.lower().endswith(".png") else ".jpg"


def _read_json(name: str, default):
    p = _cache_dir() / name
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default


def _write_json(name: str, data) -> None:
    p = _cache_dir() / name
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _seen() -> list[str]:
    """Claves de imágenes ya mostradas. En el primer arranque adopta la caché existente,
    así las imágenes que ya vio la nena no reaparecen al actualizar el código."""
    p = _cache_dir() / "seen.json"
    if p.exists():
        data = _read_json("seen.json", [])
        return [str(x) for x in data] if isinstance(data, list) else []
    keys = {f.name.split("@")[0].rsplit(".", 1)[0]
            for f in _cache_dir().glob("*.*") if f.suffix in (".jpg", ".png")}
    return sorted(k for k in keys if k)


def _seen_add(keys: list[str]) -> None:
    cur = _seen()
    known = set(cur)
    cur.extend(k for k in keys if k not in known)
    _write_json("seen.json", cur[-SEEN_MAX:])


def _gate_key(question: str, key: str) -> str:
    return hashlib.sha1(f"{_fold(question)}|{key}".encode()).hexdigest()[:20]


def _gates() -> dict:
    data = _read_json("gates.json", {})
    return data if isinstance(data, dict) else {}


def _gate_set(items: dict) -> None:
    cur = _gates()
    cur.update(items)
    if len(cur) > GATE_MAX:
        for k in list(cur)[: len(cur) - GATE_MAX]:
            cur.pop(k, None)
    _write_json("gates.json", cur)


async def search(query: str, limit: int = 24) -> list[dict]:
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": query, "gsrnamespace": "6", "gsrlimit": str(limit),
        "prop": "imageinfo", "iiprop": "url|mime|size|extmetadata",
        "iiurlwidth": "960",
    }
    data = await asyncio.to_thread(_curl_json, COMMONS_API, params)
    pages = (data.get("query") or {}).get("pages") or {}
    out = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        mime = ii.get("mime", "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        if (ii.get("width") or 0) < 500:
            continue
        meta = ii.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName", {}).get("value") or "").lower()
        if not any(a in lic for a in ALLOWED_LICENSES):
            continue
        thumb = ii.get("thumburl") or ii.get("url")
        if not thumb:
            continue
        artist = re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value") or "").strip()
        out.append({
            "title": p.get("title", ""),
            "thumb": thumb,
            "license": meta.get("LicenseShortName", {}).get("value") or "",
            "artist": artist[:60],
            "page": ii.get("descriptionurl") or "",
            "width": ii.get("width"),
        })
    return out


def _shrink(data: bytes, max_px: int = 360) -> bytes | None:
    try:
        from PIL import Image
    except ImportError:
        return data
    try:
        im = Image.open(io.BytesIO(data))
        im = im.convert("RGB")
        im.thumbnail((max_px, max_px))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=82)
        return buf.getvalue()
    except Exception:
        return None


async def _gate(llm, image_bytes: bytes, question: str) -> bool | None:
    """True/False = veredicto; None = no se pudo juzgar (red, JSON roto). No se cachea."""
    small = _shrink(image_bytes)
    if small is None:
        return None
    b64 = base64.b64encode(small).decode()
    prompt = (f'La nena preguntó: «{question}». ¿Esta imagen es educativa, tiene relación con esa '
              'pregunta y es apropiada para una nena de 6 años? Aceptá fotos de naturaleza, '
              'animales, plantas, fósiles, museos e ilustraciones si tienen que ver con el tema. '
              'Rechazá solo lo que sea inapropiado o no tenga nada que ver. '
              'Respondé SOLO JSON: {"ok": true|false}')
    try:
        raw = await llm.chat(
            [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64}},
            ]}],
            json_mode=True, temperature=0.0, max_tokens=40,
        )
        verdict = json.loads(raw).get("ok")
        return bool(verdict) if verdict is not None else None
    except Exception:
        return None


QUERY_SYSTEM = """\
Convertí la pregunta de una nena en una frase de búsqueda de imágenes para Wikimedia Commons.
Respondé SOLO JSON: {"query": "3 o 4 palabras en INGLÉS, concretas y visuales"}.
Ejemplos: "¿por qué las plantas son verdes?" -> {"query": "green leaf chlorophyll"}
"¿cuántos países hay?" -> {"query": "world map countries"}.
No expliques nada."""


async def search_query(llm, question: str) -> str:
    """Frase de búsqueda en inglés; si falla, cae a las palabras de la pregunta."""
    try:
        raw = await llm.chat(
            [{"role": "system", "content": QUERY_SYSTEM},
             {"role": "user", "content": question}],
            json_mode=True, temperature=0.0, max_tokens=40,
        )
        q = (json.loads(raw).get("query") or "").strip()
        if q:
            return q
    except Exception:
        pass
    return keywords(question)


def _cached_bytes(cand: dict) -> bytes | None:
    for ext in (".jpg", ".png"):
        p = _cache_dir() / (cand["key"] + ext)
        try:
            if p.exists() and p.stat().st_size >= 3000:
                return p.read_bytes()
        except OSError:
            pass
    return None


async def _thumb_bytes(cand: dict) -> bytes:
    data = _cached_bytes(cand)
    if data is not None:
        return data
    return await asyncio.to_thread(_curl_bytes, cand["thumb"])


async def _full_urls(cands: list[dict]) -> list[str]:
    """Versiones grandes (1600 px) cacheadas en disco para el visor de tamaño completo.
    Una sola consulta a la API para todas y descargas en paralelo."""
    cache = _cache_dir()
    outs: list[str | None] = []
    need: list[dict] = []
    for cand in cands:
        found = None
        for ext in (".jpg", ".png"):
            p = cache / f"{cand['key']}@full{ext}"
            try:
                if p.exists() and p.stat().st_size >= 3000:
                    found = f"/img/{p.name}"
                    break
            except OSError:
                pass
        outs.append(found)
        if found is None:
            need.append(cand)
    if not need:
        return [x or "" for x in outs]

    big: dict[str, str] = {}
    params = {"action": "query", "format": "json",
              "titles": "|".join(c["title"] for c in need),
              "prop": "imageinfo", "iiprop": "url", "iiurlwidth": str(FULL_WIDTH)}
    data = await asyncio.to_thread(_curl_json, COMMONS_API, params)
    for p in ((data.get("query") or {}).get("pages") or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        url = ii.get("thumburl") or ii.get("url")
        if url:
            big[p.get("title", "")] = url

    blobs = await asyncio.gather(*[
        asyncio.to_thread(_curl_bytes, big.get(c["title"], c["thumb"])) for c in need
    ])
    pos = {id(c): i for i, c in enumerate(cands)}
    for cand, blob in zip(need, blobs):
        url = f"/img/{cand['cache_name']}"
        src = big.get(cand["title"], cand["thumb"])
        if len(blob) >= 3000:
            ext = ".png" if src.lower().endswith(".png") else ".jpg"
            p = cache / f"{cand['key']}@full{ext}"
            try:
                p.write_bytes(blob)
                url = f"/img/{p.name}"
            except OSError:
                pass
        outs[pos[id(cand)]] = url
    return [x or "" for x in outs]


def _prepare(candidates: list[dict], seen: set[str], gates: dict, question: str) -> list[dict]:
    """Filtra repetidas/ya vistas/rechazadas y deja los datos que usa la selección."""
    qid = _fold(question)[:200]
    out, titles = [], set()
    for c in candidates:
        key = _key(c["thumb"])
        title = c["title"].lower()
        if key in seen or title in titles:
            continue
        titles.add(title)
        c = dict(c)
        c["key"] = key
        c["cache_name"] = key + _thumb_ext(c["thumb"])
        c["gk"] = _gate_key(qid, key)
        if gates.get(c["gk"]) is False:
            continue
        out.append(c)
    return out


def _order(candidates: list[dict], query: str) -> list[dict]:
    q_tokens = [t for t in re.findall(r"[a-z]+", query.lower()) if len(t) > 3]

    def matches(c: dict) -> bool:
        title = c["title"].lower()
        return any(tok in title for tok in q_tokens) if q_tokens else True

    return ([c for c in candidates if matches(c)] +
            [c for c in candidates if not matches(c)])


async def _pick(llm, pool: list[dict], question: str, want: int,
                gates: dict) -> list[dict]:
    """Devuelve hasta `want` imágenes que pasan la compuerta, sin marcar como vistas."""
    known = [c for c in pool if gates.get(c["gk"]) is True]
    unknown = [c for c in pool if gates.get(c["gk"]) is None]
    out: list[dict] = []

    for cand in known:                      # ya aprobadas antes: ni se vuelven a mirar
        if len(out) >= want:
            return out
        data = await _thumb_bytes(cand)
        if not data or len(data) < 3000:
            continue
        p = _cache_dir() / cand["cache_name"]
        try:
            if not p.exists():
                p.write_bytes(data)
        except OSError:
            continue
        if p.exists():
            out.append(cand)

    for i in range(0, len(unknown), BATCH):
        if len(out) >= want:
            break
        batch = unknown[i:i + BATCH]
        blobs = await asyncio.gather(*[_thumb_bytes(c) for c in batch])
        oks = await asyncio.gather(*[_gate(llm, b, question) for b in blobs])
        verdicts = {}
        for cand, content, passed in zip(batch, blobs, oks):
            if not content or len(content) < 3000:
                passed = None
            if passed is None:              # fallo transitorio: se reintenta en otra pasada
                continue
            verdicts[cand["gk"]] = passed
            if not passed:
                continue
            p = _cache_dir() / cand["cache_name"]
            try:
                if not p.exists():
                    p.write_bytes(content)
            except OSError:
                pass
            out.append(cand)
            if len(out) >= want:
                break
        if verdicts:
            _gate_set(verdicts)
            gates.update(verdicts)
    return out


async def find_images(llm, question: str, n: int = 2) -> tuple[list[dict], bool]:
    """Busca imágenes nuevas para la pregunta. Devuelve (imágenes, hay_más)."""
    query = await search_query(llm, question)
    seen = set(_seen())
    gates = _gates()

    pools: list[dict] = []
    for q in [query, keywords(question)]:
        if not q:
            continue
        cands = await search(q, limit=24)
        pools.extend(cands)
        if len(_prepare(pools, seen, gates, question)) >= n + 2:
            break

    prepared = _prepare(pools, seen, gates, question)
    if not prepared:
        return [], False
    ordered = _order(prepared, query)
    chosen = await _pick(llm, ordered, question, n, gates)

    # si no alcanzó, abrir el embudo con el término más fuerte de la frase
    extra_pool: list[dict] = []
    if len(chosen) < n:
        q_tokens = [t for t in re.findall(r"[a-z]+", query.lower()) if len(t) > 3]
        if q_tokens:
            broad = await search(q_tokens[0], limit=24)
            known = {c["key"] for c in prepared}
            extra = _prepare(broad, seen, gates, question)
            extra = [c for c in extra if c["key"] not in known]
            extra = [c for c in extra if all(c["key"] != x["key"] for x in chosen)]
            extra_pool = extra
            chosen += await _pick(llm, extra, question, n - len(chosen), gates)

    out = []
    picked = chosen[:n]
    fulls = await _full_urls(picked)
    for cand, full in zip(picked, fulls):
        credit = " · ".join(x for x in (cand["artist"], cand["license"]) if x)
        out.append({
            "url": f"/img/{cand['cache_name']}",
            "full": full or f"/img/{cand['cache_name']}",
            "credit": credit,
            "title": cand["title"],
        })
    if picked:
        _seen_add([c["key"] for c in picked])

    shown = set(seen) | {c["key"] for c in picked}
    more = (len(chosen) > len(picked)
            or any(c["key"] not in shown and gates.get(c["gk"]) is not False for c in ordered)
            or any(c["key"] not in shown and gates.get(c["gk"]) is not False
                   for c in extra_pool))
    return out, more
