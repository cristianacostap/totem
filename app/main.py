"""Servidor local del tótem: sirve la UI, responde preguntas y habla."""
from __future__ import annotations

import asyncio
import os
import re
import subprocess
import time
from pathlib import Path

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import brain, engine, images, lesson as lessons, network, parent, power, profile, safety, settings_store, story
from .config import load_config
from .llm import DeepSeek, LLMError
from .stt import ASRError, FishASR
from .tts import FishTTS, TTSError

settings_store.load_secrets_into_env()
ROOT = Path(__file__).resolve().parent.parent
cfg = load_config()
settings_store.apply_to_config(cfg)
profile.seed_from_config(cfg)
profile.apply_to_config(cfg)
story.use_profile(profile.active_id())
story.configure(cfg)
app = FastAPI(title="Tótem")

try:
    llm: DeepSeek | None = DeepSeek(cfg)
except LLMError:
    llm = None

tts = FishTTS(cfg)
asr = FishASR(cfg)


def parent_guard(x_parent_token: str | None = Header(default=None)) -> None:
    if not parent.valid(x_parent_token):
        raise HTTPException(status_code=401, detail="código de padres requerido")


def clean_history(value) -> list[dict]:
    if not isinstance(value, list):
        return []
    out = []
    for turn in value[-6:]:
        if not isinstance(turn, dict):
            continue
        role = turn.get("role")
        content = str(turn.get("content") or "").strip()[:800]
        if role in ("user", "assistant") and content:
            out.append({"role": role, "content": content})
    return out


@app.get("/api/health")
async def health() -> dict:
    return {"ok": llm is not None, "model": cfg["brain"]["model"],
            "palette": cfg["theme"]["palette"], "tts": tts.ready,
            "stt": asr.ready, "voice": cfg["tts"].get("voice_name", ""),
            "profile": profile.public()["complete"]}


@app.get("/api/config")
async def public_config() -> dict:
    child = cfg.get("child", {})
    return {
        "palette": cfg["theme"]["palette"],
        "age": child.get("age", 6),
        "name": child.get("name", ""),
        "avatar_url": profile.avatar_url(),
        "push_to_talk_key": cfg["stt"]["push_to_talk_key"],
    }


@app.get("/setup")
async def setup_page() -> FileResponse:
    return FileResponse(ROOT / "ui" / "setup.html")


@app.get("/api/parent/status")
async def parent_status() -> dict:
    return {"configured": parent.configured()}


@app.post("/api/parent/login")
async def parent_login(payload: dict) -> JSONResponse:
    code = str(payload.get("code") or "")
    token = parent.unlock(code)
    if not token:
        await asyncio.sleep(0.4)
        return JSONResponse({"ok": False, "error": "código incorrecto"}, status_code=403)
    return JSONResponse({"ok": True, "token": token})


@app.post("/api/parent/code")
async def parent_set_code(payload: dict,
                          x_parent_token: str | None = Header(default=None)) -> JSONResponse:
    code = str(payload.get("code") or "")
    current = str(payload.get("current") or "")
    try:
        if parent.configured() and not parent.valid(x_parent_token):
            parent.set_code(code, current=current)
        else:
            parent.set_code(code, force=True)
    except ValueError as exc:
        return JSONResponse({"ok": False, "error": str(exc)}, status_code=400)
    return JSONResponse({"ok": True, "token": parent.new_session()})


@app.get("/api/settings")
async def get_settings(_: None = Depends(parent_guard)) -> dict:
    return settings_store.public(cfg)


@app.post("/api/settings")
async def set_settings(payload: dict, _: None = Depends(parent_guard)) -> JSONResponse:
    global llm
    deepseek_key = payload.get("deepseek_key")
    fish_key = payload.get("fish_key")
    result = settings_store.update(cfg, payload)
    if isinstance(deepseek_key, str) and deepseek_key.strip():
        try:
            llm = DeepSeek(cfg)
        except LLMError:
            llm = None
    if isinstance(fish_key, str) and fish_key.strip():
        tts.api_key = os.environ.get("FISH_AUDIO_API_KEY", "")
        asr.api_key = os.environ.get("FISH_AUDIO_API_KEY", "")
        tts._voice_id = None
    if payload.get("voice_name") or payload.get("voice_id"):
        tts.voice_name = cfg["tts"].get("voice_name", "")
        tts._voice_id = cfg["tts"].get("voice_id") or None
    return JSONResponse(result)


@app.get("/api/profile")
async def get_profile() -> dict:
    data = profile.public()
    data["profiles"] = profile.list_public()
    return data


@app.post("/api/profile")
async def set_profile(payload: dict, _: None = Depends(parent_guard)) -> JSONResponse:
    try:
        data, child_changed = profile.update_child(payload)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    profile.apply_to_config(cfg)
    active = profile.active_id()
    if active and story.current_profile() != active:
        story.use_profile(active)
        story.reset()
    elif child_changed:
        story.reset()
    return JSONResponse({"profile": profile.public(data), "reset": child_changed})


@app.post("/api/profile/new")
async def new_profile(payload: dict, _: None = Depends(parent_guard)) -> JSONResponse:
    try:
        data, _changed = profile.create_child(payload)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    profile.apply_to_config(cfg)
    story.use_profile(data["id"])
    story.reset()
    story.configure(cfg)
    return JSONResponse({"profile": profile.public(data), "progress": story.progress(),
                         "profiles": profile.list_public()})


@app.post("/api/profile/switch")
async def switch_profile(payload: dict) -> JSONResponse:
    data = profile.switch(str(payload.get("id") or ""))
    if data is None:
        return JSONResponse({"error": "perfil desconocido"}, status_code=404)
    profile.apply_to_config(cfg)
    story.use_profile(data["id"])
    story.configure(cfg)
    out = profile.public(data)
    out["profiles"] = profile.list_public()
    out["progress"] = story.progress()
    return JSONResponse(out)


@app.post("/api/profile/avatar/photo")
async def child_avatar_photo(photo: UploadFile = File(...)) -> JSONResponse:
    raw = await photo.read(profile.MAX_PHOTO + 1)
    try:
        data = profile.save_photo(raw)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    return JSONResponse({"profile": profile.public(data)})


@app.post("/api/profile/avatar/icon")
async def child_avatar_icon(payload: dict) -> JSONResponse:
    data = profile.set_icon(str(payload.get("id") or ""))
    if data is None:
        return JSONResponse({"error": "ícono desconocido"}, status_code=400)
    return JSONResponse({"profile": profile.public(data)})


@app.get("/api/avatars")
async def avatars() -> dict:
    return {"icons": profile.icons()}


@app.post("/api/avatar/icon")
async def set_avatar_icon(payload: dict, _: None = Depends(parent_guard)) -> JSONResponse:
    data = profile.set_icon(str(payload.get("id") or ""))
    if data is None:
        return JSONResponse({"error": "ícono desconocido"}, status_code=400)
    return JSONResponse({"profile": profile.public(data)})


@app.post("/api/avatar/photo")
async def set_avatar_photo(photo: UploadFile = File(...),
                           _: None = Depends(parent_guard)) -> JSONResponse:
    raw = await photo.read(profile.MAX_PHOTO + 1)
    try:
        data = profile.save_photo(raw)
    except ValueError as exc:
        return JSONResponse({"error": str(exc)}, status_code=400)
    return JSONResponse({"profile": profile.public(data)})


@app.get("/avatar")
async def avatar_file() -> FileResponse:
    path = profile.photo_path()
    if not path.is_file():
        return JSONResponse({"error": "sin foto"}, status_code=404)
    return FileResponse(path, media_type="image/jpeg",
                        headers={"Cache-Control": "no-store"})


@app.get("/avatar/{profile_id}")
async def avatar_file_for(profile_id: str) -> FileResponse:
    path = profile.photo_path(profile_id)
    if not path.is_file():
        return JSONResponse({"error": "sin foto"}, status_code=404)
    return FileResponse(path, media_type="image/jpeg",
                        headers={"Cache-Control": "no-store"})


@app.get("/api/voices")
async def voices(_: None = Depends(parent_guard)) -> JSONResponse:
    """Lista las voces de la cuenta para que el asistente elija una."""
    try:
        items = await tts.list_voices()
    except TTSError as exc:
        return JSONResponse({"error": str(exc)}, status_code=502)
    return JSONResponse({"voices": items})


@app.post("/api/ask")
async def ask(payload: dict) -> JSONResponse:
    question = (payload.get("question") or "").strip()
    if not question:
        return JSONResponse({"error": "pregunta vacía"}, status_code=400)
    if llm is None:
        page = lessons.single_page("SIN CEREBRO", "EL TÓTEM NO TIENE CEREBRO CONFIGURADO.")
        return JSONResponse({"blocked": False, "lesson": page, "answer": page["pages"][0]["text"],
                             "error": "sin clave"}, status_code=500)

    t0 = time.perf_counter()
    if not await safety.classify(llm, question, allow_empty=True):
        page = lessons.single_page("CONTENIDO BLOQUEADO", safety.BLOCK_MESSAGE)
        return JSONResponse({"blocked": True, "lesson": page, "answer": safety.BLOCK_MESSAGE,
                             "timings": {"safety_in": round((time.perf_counter() - t0) * 1000)}})
    t1 = time.perf_counter()

    history = clean_history(payload.get("history"))
    belief = brain.belief_answer(question)
    if belief:
        lesson = lessons.single_page("UNA TRADICIÓN", belief)
        blocked = False
        t2 = time.perf_counter()
        t3 = t2
    else:
        lesson = await lessons.generate(llm, cfg, question, history=history)
        t2 = time.perf_counter()
        gate_text = lessons.text_for_gate(lesson)
        allowed = True
        for i in range(0, len(gate_text), 1800):
            if not await safety.classify(llm, gate_text[i:i + 1800], allow_empty=False):
                allowed = False
                break
        if not allowed:
            lesson = lessons.single_page("CONTENIDO BLOQUEADO", safety.BLOCK_MESSAGE)
            blocked = True
        else:
            blocked = False
        t3 = time.perf_counter()

    lessons.log_lesson(question, lesson, blocked=blocked)
    if blocked:
        return JSONResponse({
            "blocked": True,
            "lesson": lesson,
            "answer": lesson["pages"][0]["text"],
            "timings": {"safety_in": round((t1 - t0) * 1000),
                        "lesson": round((t2 - t1) * 1000),
                        "safety_out": round((t3 - t2) * 1000)},
        })

    state = story.advance(1)
    chapter_complete = bool(state.pop("chapter_complete", False))
    quest_ms = None
    if story.needs_quest():
        q0 = time.perf_counter()
        quest = await engine.new_quest(llm, cfg, question=question,
                                       previous=state, chapter=state["chapter"])
        state = story.set_quest(quest)
        quest_ms = round((time.perf_counter() - q0) * 1000)
    state["chapter_complete"] = chapter_complete
    timings = {"safety_in": round((t1 - t0) * 1000),
               "lesson": round((t2 - t1) * 1000),
               "safety_out": round((t3 - t2) * 1000),
               "total": round((time.perf_counter() - t0) * 1000)}
    if quest_ms is not None:
        timings["quest"] = quest_ms

    return JSONResponse({
        "blocked": False,
        "lesson": lesson,
        "answer": lesson["pages"][0]["text"],
        "progress": state,
        "timings": timings,
    })


@app.get("/api/progress")
async def progress() -> JSONResponse:
    return JSONResponse(story.progress())


@app.get("/api/images")
async def get_images(q: str, n: int = 2, offset: int = 0) -> JSONResponse:
    """Imágenes nuevas para la pregunta. `offset` queda aceptado por compatibilidad y se ignora:
    el servidor nunca repite una imagen ya mostrada; cuando no quedan, devuelve lista vacía."""
    if not q.strip():
        return JSONResponse({"images": [], "more": False})
    try:
        found, more = await images.find_images(llm, q, n=max(1, min(4, n)))
    except Exception as exc:  # nunca romper la respuesta por una imagen
        return JSONResponse({"images": [], "more": False, "error": str(exc)[:120]})
    return JSONResponse({"images": found, "more": more})


@app.post("/api/stt")
async def stt(audio: UploadFile = File(...)) -> JSONResponse:
    data = await audio.read()
    if not data:
        return JSONResponse({"error": "audio vacío"}, status_code=400)
    try:
        out = await asr.transcribe(data, filename=audio.filename or "audio.webm",
                                   content_type=audio.content_type or "audio/webm")
    except ASRError as exc:
        return JSONResponse({"error": str(exc)}, status_code=502)
    return JSONResponse(out)


@app.post("/api/speak")
async def speak(payload: dict) -> JSONResponse:
    text = (payload.get("text") or "").strip()
    if not text:
        return JSONResponse({"error": "texto vacío"}, status_code=400)
    try:
        path = await tts.speak(text)
    except TTSError as exc:
        return JSONResponse({"error": str(exc)}, status_code=502)
    return JSONResponse({"url": f"/audio/{path.name}", "bytes": path.stat().st_size})


def _wpctl_env() -> dict:
    env = dict(os.environ)
    env.setdefault("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}")
    return env


def _volume_get() -> dict:
    out = subprocess.run(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"],
                         capture_output=True, text=True, env=_wpctl_env()).stdout
    m = re.search(r"Volume:\s+([0-9.]+)", out)
    level = int(round(float(m.group(1)) * 100)) if m else None
    return {"level": level, "muted": "MUTED" in out}


def _volume_set(level: int) -> dict:
    level = max(0, min(100, int(level)))
    subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"],
                   capture_output=True, env=_wpctl_env())
    subprocess.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{level}%"],
                   capture_output=True, env=_wpctl_env())
    return _volume_get()


@app.get("/api/volume")
async def volume() -> JSONResponse:
    return JSONResponse(await asyncio.to_thread(_volume_get))


@app.post("/api/volume")
async def set_volume(payload: dict) -> JSONResponse:
    try:
        level = int(payload.get("level"))
    except (TypeError, ValueError):
        return JSONResponse({"error": "nivel inválido"}, status_code=400)
    return JSONResponse(await asyncio.to_thread(_volume_set, level))


@app.post("/api/poweroff")
async def poweroff() -> JSONResponse:
    result = await asyncio.to_thread(power.schedule_poweroff)
    return JSONResponse(result, status_code=200 if result.get("ok") else 500)


@app.get("/api/network")
async def network_status(scan: int = 0) -> JSONResponse:
    return JSONResponse(await asyncio.to_thread(network.snapshot, bool(scan)))


@app.post("/api/network/connect")
async def network_connect(payload: dict) -> JSONResponse:
    ssid = (payload.get("ssid") or "").strip()
    if not ssid:
        return JSONResponse({"ok": False, "error": "falta la red"}, status_code=400)
    password = payload.get("password") or ""
    secure = bool(payload.get("secure", True))
    result = await asyncio.to_thread(network.connect, ssid, password, secure)
    return JSONResponse(result, status_code=200 if result.get("ok") else 400)


@app.post("/api/network/forget")
async def network_forget(payload: dict) -> JSONResponse:
    try:
        network_id = int(payload.get("id"))
    except (TypeError, ValueError):
        return JSONResponse({"ok": False, "error": "red inválida"}, status_code=400)
    result = await asyncio.to_thread(network.forget, network_id)
    return JSONResponse(result, status_code=200 if result.get("ok") else 400)


IMG_DIR = Path.home() / ".cache/totem/images"
IMG_DIR.mkdir(parents=True, exist_ok=True)
AUDIO_DIR = Path.home() / ".cache/totem/tts"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/img", StaticFiles(directory=str(IMG_DIR)), name="img")
app.mount("/audio", StaticFiles(directory=str(AUDIO_DIR)), name="audio")
app.mount("/", StaticFiles(directory=str(ROOT / "ui"), html=True), name="ui")
