"""Pruebas del código de padres y de los ajustes persistentes."""
from __future__ import annotations

import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from app import parent, settings_store


class ParentTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Path(self.tmp.name) / "parent.json"
        patcher = mock.patch.object(parent, "STORE", self.store)
        patcher.start()
        self.addCleanup(patcher.stop)
        parent._sessions.clear()
        self.addCleanup(parent._sessions.clear)

    def test_create_verify_and_sessions(self):
        self.assertFalse(parent.configured())
        parent.set_code("1234")
        self.assertTrue(parent.configured())
        self.assertTrue(parent.verify("1234"))
        self.assertFalse(parent.verify("9999"))
        token = parent.unlock("1234")
        self.assertIsNotNone(token)
        self.assertTrue(parent.valid(token))
        self.assertFalse(parent.valid("otro"))
        stored = json.loads(self.store.read_text())
        self.assertNotIn("1234", json.dumps(stored))

    def test_change_requires_current(self):
        parent.set_code("1234")
        with self.assertRaises(ValueError):
            parent.set_code("5678", current="0000")
        parent.set_code("5678", current="1234")
        self.assertTrue(parent.verify("5678"))

    def test_change_with_valid_session_can_force(self):
        parent.set_code("1234")
        parent.set_code("5678", force=True)
        self.assertTrue(parent.verify("5678"))

    def test_invalid_code_rejected(self):
        with self.assertRaises(ValueError):
            parent.set_code("12")
        with self.assertRaises(ValueError):
            parent.set_code("abcd")


class SettingsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.settings = base / "settings.json"
        self.secrets = base / "secrets.json"
        for name, value in (("SETTINGS", self.settings), ("SECRETS", self.secrets)):
            patcher = mock.patch.object(settings_store, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.env = mock.patch.dict(os.environ, {"DEEPSEEK_API_KEY": "", "FISH_AUDIO_API_KEY": ""})
        self.env.start()
        self.addCleanup(self.env.stop)

    def cfg(self):
        return {"theme": {"palette": "fiesta-cosmica"},
                "tts": {"engine": "fish", "voice_name": "", "voice_id": ""},
                "stt": {"engine": "fish"},
                "brain": {"api_key_env": "DEEPSEEK_API_KEY"}}

    def test_update_persists_palette_and_voice(self):
        cfg = self.cfg()
        out = settings_store.update(cfg, {"palette": "expedicion-selva", "voice_name": "Vicky"})
        self.assertEqual(out["palette"], "expedicion-selva")
        self.assertEqual(out["voice_name"], "Vicky")
        self.assertEqual(cfg["tts"]["voice_name"], "Vicky")
        self.assertEqual(stat.S_IMODE(self.settings.stat().st_mode), 0o600)
        again = self.cfg()
        settings_store.apply_to_config(again)
        self.assertEqual(again["theme"]["palette"], "expedicion-selva")
        self.assertEqual(again["tts"]["voice_name"], "Vicky")

    def test_keys_are_saved_0600_and_not_returned(self):
        cfg = self.cfg()
        out = settings_store.update(cfg, {"deepseek_key": "sk-deepseek-test",
                                          "fish_key": "fish-test-key"})
        self.assertTrue(out["deepseek_configured"])
        self.assertTrue(out["fish_configured"])
        self.assertNotIn("sk-deepseek-test", json.dumps(out))
        data = json.loads(self.secrets.read_text())
        self.assertEqual(data["deepseek_api_key"], "sk-deepseek-test")
        self.assertEqual(stat.S_IMODE(self.secrets.stat().st_mode), 0o600)
        self.assertEqual(os.environ["DEEPSEEK_API_KEY"], "sk-deepseek-test")
        self.assertEqual(os.environ["FISH_AUDIO_API_KEY"], "fish-test-key")

    def test_load_secrets_into_env(self):
        self.secrets.write_text(json.dumps({"deepseek_api_key": "sk-x", "fish_api_key": "fish-y"}))
        os.environ["DEEPSEEK_API_KEY"] = ""
        os.environ["FISH_AUDIO_API_KEY"] = ""
        settings_store.load_secrets_into_env()
        self.assertEqual(os.environ["DEEPSEEK_API_KEY"], "sk-x")
        self.assertEqual(os.environ["FISH_AUDIO_API_KEY"], "fish-y")

    def test_bad_palette_ignored(self):
        cfg = self.cfg()
        out = settings_store.update(cfg, {"palette": "inventada"})
        self.assertEqual(out["palette"], "fiesta-cosmica")


if __name__ == "__main__":
    unittest.main()
