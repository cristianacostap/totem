"""Apagado del tótem desde la UI local."""
from __future__ import annotations

import subprocess

POWEROFF_CMD = ("/usr/bin/sudo", "-n", "/usr/bin/systemctl", "poweroff", "--no-block")


def schedule_poweroff() -> dict:
    """Lanza el apagado sin bloquear la respuesta HTTP."""
    try:
        subprocess.Popen(
            POWEROFF_CMD,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True}
