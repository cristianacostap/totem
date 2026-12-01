"""Wi-Fi del tótem, sin dependencias de escritorio.

Backend wpa_supplicant sobre ifupdown: habla con wpa_cli con sudo -n. El
tótem usa una sola interfaz inalámbrica; en una máquina sin wpa_cli el
estado se informa igual y can_manage queda en false.
"""
from __future__ import annotations

import logging
import os
import re
import socket
import subprocess
import threading
import time
from pathlib import Path

log = logging.getLogger(__name__)

WPA = "/usr/sbin/wpa_cli"
SUDO = "/usr/bin/sudo"
SCAN_TTL = 12.0
ONLINE_TIMEOUT = 1.5

_lock = threading.Lock()
_scan_cache: dict = {"at": 0.0, "networks": [], "state": "idle"}


def _detect_iface() -> str:
    env = os.environ.get("TOTEM_WIFI_IFACE")
    if env:
        return env
    try:
        for entry in Path("/sys/class/net").iterdir():
            if (entry / "wireless").exists():
                return entry.name
    except OSError:
        pass
    return "wlp1s0"


IFACE = _detect_iface()


def _run(args: list[str], timeout: float = 12.0) -> tuple[int, str, str]:
    if os.geteuid() == 0:
        cmd = [WPA, "-i", IFACE, *args]
    else:
        cmd = [SUDO, "-n", WPA, "-i", IFACE, *args]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return done.returncode, done.stdout, done.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, "", str(exc)


def _can_manage() -> bool:
    if not Path(WPA).is_file():
        return False
    rc, out, _ = _run(["status"])
    return rc == 0 and "wpa_state=" in out


def _status() -> dict:
    rc, out, _ = _run(["status"])
    if rc != 0:
        return {}
    data: dict[str, str] = {}
    for line in out.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            data[key.strip()] = value.strip()
    return data


def _clean_ssid(value: str) -> str:
    text = value.strip().replace("\\x00", "").strip("\x00").strip()
    if not text or any(ord(ch) < 32 for ch in text):
        return ""
    return text


def _saved() -> list[dict]:
    rc, out, _ = _run(["list_networks"])
    if rc != 0:
        return []
    items: list[dict] = []
    for line in out.splitlines()[1:]:
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        try:
            nid = int(parts[0])
        except ValueError:
            continue
        ssid = _clean_ssid(parts[1])
        if not ssid:
            continue
        flags = parts[3]
        items.append({
            "id": nid,
            "ssid": ssid,
            "current": "[CURRENT]" in flags,
            "disabled": "[DISABLED]" in flags,
        })
    return items


def _online() -> bool:
    for host, port in (("api.deepseek.com", 443), ("1.1.1.1", 443)):
        try:
            with socket.create_connection((host, port), timeout=ONLINE_TIMEOUT):
                return True
        except OSError:
            continue
    return False


def _scan(force: bool = False) -> tuple[list[dict], str]:
    with _lock:
        now = time.monotonic()
        if not force and now - _scan_cache["at"] < SCAN_TTL:
            return _scan_cache["networks"], "cached"
        rc, _, err = _run(["scan"], timeout=8)
        if rc != 0 and "FAIL-BUSY" not in err:
            return _scan_cache["networks"], "error"
        time.sleep(2.4)
        rc, out, err = _run(["scan_results"])
        if rc != 0:
            return _scan_cache["networks"], "error"
        found: dict[str, dict] = {}
        for line in out.splitlines()[1:]:
            parts = line.split("\t")
            if len(parts) < 5:
                continue
            ssid = _clean_ssid("\t".join(parts[4:]))
            if not ssid:
                continue
            flags = parts[3]
            try:
                signal = int(parts[2])
            except ValueError:
                signal = -99
            secure = any(mark in flags for mark in ("WPA", "RSN", "WEP"))
            old = found.get(ssid)
            if old is None or signal > old["signal"]:
                found[ssid] = {"ssid": ssid, "signal": signal, "secure": secure}
        networks = sorted(found.values(), key=lambda item: item["signal"], reverse=True)
        _scan_cache.update({"at": now, "networks": networks, "state": "ok"})
        return networks, _scan_cache["state"]


def snapshot(scan: bool = False) -> dict:
    status = _status()
    can_manage = bool(status)
    current = status.get("ssid", "")
    saved = _saved() if can_manage else []
    for item in saved:
        item["current"] = item["ssid"] == current
    if scan and can_manage:
        available, scan_state = _scan(force=True)
    else:
        available, scan_state = (_scan_cache["networks"], _scan_cache["state"]) if can_manage else ([], "unavailable")
    return {
        "online": _online(),
        "ssid": current,
        "ip": status.get("ip_address", ""),
        "wifi_state": status.get("wpa_state", ""),
        "can_manage": can_manage,
        "saved": saved,
        "available": available if can_manage else [],
        "scan": scan_state,
        "interface": IFACE,
    }


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def connect(ssid: str, password: str | None = None, secure: bool = True) -> dict:
    ssid = (ssid or "").strip()
    password = password or ""
    if not ssid or len(ssid.encode("utf-8")) > 32 or any(ord(ch) < 32 for ch in ssid):
        return {"ok": False, "error": "nombre de red inválido"}
    if password and (not (8 <= len(password) <= 63) or any(ord(ch) < 32 for ch in password)):
        return {"ok": False, "error": "la contraseña debe tener entre 8 y 63 caracteres"}

    status = _status()
    if not status:
        return {"ok": False, "error": "no puedo hablar con el Wi-Fi de esta computadora"}
    if status.get("ssid") == ssid and status.get("wpa_state") == "COMPLETED":
        return {"ok": True, "connected": True, "online": _online(), "ssid": ssid}

    saved = _saved()
    existing = next((item for item in saved if item["ssid"] == ssid), None)
    is_new = existing is None
    if is_new and secure and not password:
        return {"ok": False, "error": "esta red necesita contraseña"}

    if existing:
        nid = str(existing["id"])
    else:
        rc, out, _ = _run(["add_network"])
        if rc != 0:
            return {"ok": False, "error": "no pude agregar la red"}
        try:
            nid = out.strip().splitlines()[-1]
            int(nid)
        except (ValueError, IndexError):
            return {"ok": False, "error": "respuesta inesperada del Wi-Fi"}

    _run(["set_network", nid, "ssid", _quote(ssid)])
    if password:
        _run(["set_network", nid, "psk", _quote(password)])
        _run(["set_network", nid, "key_mgmt", "WPA-PSK"])
    elif not secure:
        _run(["set_network", nid, "key_mgmt", "NONE"])
    _run(["enable_network", nid])
    _run(["select_network", nid])

    connected = False
    deadline = time.monotonic() + 18
    while time.monotonic() < deadline:
        now = _status()
        if now.get("ssid") == ssid and now.get("wpa_state") == "COMPLETED":
            connected = True
            break
        time.sleep(1)

    if connected:
        _run(["save_config"])
        if os.geteuid() == 0:
            subprocess.run(["/bin/chmod", "600", "/etc/wpa_supplicant/wpa_supplicant.conf"],
                           capture_output=True)
        else:
            subprocess.run([SUDO, "-n", "/bin/chmod", "600",
                            "/etc/wpa_supplicant/wpa_supplicant.conf"], capture_output=True)
        online = False
        for _ in range(8):
            online = _online()
            if online:
                break
            time.sleep(1)
        return {"ok": True, "connected": True, "online": online, "ssid": ssid}

    if is_new:
        _run(["remove_network", nid])
        _run(["save_config"])
    return {"ok": False, "connected": False, "online": _online(),
            "error": "no pude conectarme. revisá la contraseña y la señal."}


def forget(network_id: int) -> dict:
    try:
        nid = int(network_id)
    except (TypeError, ValueError):
        return {"ok": False, "error": "red inválida"}
    saved = _saved()
    item = next((net for net in saved if net["id"] == nid), None)
    if item is None:
        return {"ok": False, "error": "esa red ya no está guardada"}
    if item["current"]:
        return {"ok": False, "error": "no puedo olvidar la red que está conectada"}
    rc, _, _ = _run(["remove_network", str(nid)])
    if rc != 0:
        return {"ok": False, "error": "no pude olvidar la red"}
    _run(["save_config"])
    return {"ok": True, "id": nid, "ssid": item["ssid"]}
