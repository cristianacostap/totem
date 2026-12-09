"""Pruebas del apagado, sin apagar la máquina."""
from __future__ import annotations

import unittest
from unittest import mock

from app import power


class PoweroffTest(unittest.TestCase):
    def test_lanza_el_comando_esperado(self):
        with mock.patch.object(power.subprocess, "Popen") as popen:
            out = power.schedule_poweroff()
        self.assertTrue(out["ok"])
        popen.assert_called_once()
        self.assertEqual(popen.call_args.args[0], power.POWEROFF_CMD)

    def test_reporta_error_del_sistema(self):
        with mock.patch.object(power.subprocess, "Popen", side_effect=OSError("sudo no disponible")):
            out = power.schedule_poweroff()
        self.assertFalse(out["ok"])
        self.assertIn("sudo no disponible", out["error"])
