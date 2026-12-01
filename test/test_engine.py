"""Pruebas del motor de juego y del perfil, sin red ni modelo real.

Se ejecutan con: .venv/bin/python -m unittest discover -s test -p 'test_*.py'
"""
from __future__ import annotations

import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from app import engine, profile, story


class FakeLLM:
    def __init__(self, raw: str):
        self.raw = raw
        self.messages = None

    async def chat(self, messages, **kwargs):
        self.messages = messages
        self.assert_json_mode = kwargs.get("json_mode", False)
        return self.raw


QUEST = {
    "goal": "VENCER AL RUIDO",
    "surface": "health",
    "unit": "GOLPES",
    "theme": "guerreras k-pop",
    "chapter_title": "LA ISLA DEL ECO",
    "villain": "EL RUIDO",
}


class StoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.state_path = Path(self.tmp.name) / "state.json"
        patcher = mock.patch.object(story, "STATE", self.state_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        story.configure({"story": {"steps_per_chapter": 10}})
        story.reset()

    def test_advance_and_rollover(self):
        for _ in range(9):
            self.assertFalse(story.advance(1)["chapter_complete"])
        final = story.advance(1)
        self.assertTrue(final["chapter_complete"])
        self.assertEqual(final["chapter"], 2)
        self.assertEqual(final["steps_done"], 0)
        self.assertTrue(story.needs_quest())

    def test_quest_persists_and_reset_clears_it(self):
        state = story.set_quest(QUEST)
        self.assertEqual(state["goal"], "VENCER AL RUIDO")
        self.assertEqual(state["surface"], "health")
        self.assertFalse(story.needs_quest())
        story.reset()
        self.assertTrue(story.needs_quest())
        self.assertEqual(story.progress()["percent"], 0)

    def test_bad_quest_is_ignored(self):
        story.set_quest({"goal": "X"})
        self.assertIsNone(story.load()["quest"])

    def test_state_survives_reload(self):
        story.set_quest(QUEST)
        story.advance(3)
        self.assertEqual(story.progress()["steps_done"], 3)
        self.assertEqual(story.progress()["chapter"], 1)


class EngineTest(unittest.TestCase):
    def test_valid_json(self):
        llm = FakeLLM(json.dumps(QUEST))
        got = asyncio.run(engine.new_quest(llm, {"child": {"name": "Luna"}}, chapter=2))
        self.assertEqual(got["goal"], "VENCER AL RUIDO")
        self.assertEqual(got["surface"], "health")

    def test_fenced_json_and_bad_surface(self):
        raw = "```json\n" + json.dumps({**QUEST, "surface": "laser"}) + "\n```"
        got = asyncio.run(engine.new_quest(FakeLLM(raw), {"child": {"name": "Luna"}}, chapter=1))
        self.assertEqual(got["goal"], "VENCER AL RUIDO")
        self.assertEqual(got["surface"], "map")

    def test_fallback_when_model_breaks(self):
        got = asyncio.run(engine.new_quest(FakeLLM("no es json"), {"child": {"name": "Luna"}}, chapter=1))
        self.assertTrue(got["goal"].startswith("LA AVENTURA DE LUNA"))
        self.assertEqual(got["surface"], "map")

    def test_interests_reach_model_verbatim(self):
        llm = FakeLLM(json.dumps(QUEST))
        cfg = {"child": {"name": "Luna", "age": 6, "interests": ["GUERRERAS K-POP", "MISTERIOS"]}}
        asyncio.run(engine.new_quest(llm, cfg, chapter=1))
        system, user = llm.messages[0]["content"], llm.messages[1]["content"]
        self.assertIn("GUERRERAS K-POP, MISTERIOS", user)
        self.assertIn("no los reinterpretes", user)
        self.assertIn("etiquetas literales", system)
        self.assertIn("género", system)


class ProfileTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        values = {
            "STORE": base / "profiles.json",
            "LEGACY_STORE": base / "profile.json",
            "PHOTOS": base / "avatars",
            "LEGACY_PHOTO": base / "avatar.jpg",
            "STATE_LEGACY": base / "state.json",
            "STATE_DIR": base / "state",
        }
        for name, value in values.items():
            patcher = mock.patch.object(profile, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_update_child_sanitizes(self):
        data, changed = profile.update_child({
            "name": "  Lu<na>  ", "age": 99, "interests": ["Dinos", "dinos", "espacio"],
            "avatar_icon": "zorro",
        })
        self.assertTrue(changed)
        self.assertEqual(data["name"], "Luna")
        self.assertEqual(data["age"], 12)
        self.assertEqual(data["interests"], ["Dinos", "espacio"])
        self.assertEqual(data["avatar"], {"kind": "icon", "id": "zorro"})
        self.assertEqual(profile.public()["complete"], True)

    def test_empty_name_rejected(self):
        with self.assertRaises(ValueError):
            profile.update_child({"name": "...", "age": 7})

    def test_unknown_icon_rejected(self):
        profile.update_child({"name": "Luna", "age": 7})
        self.assertIsNone(profile.set_icon("../zorro"))

    def test_photo_must_be_an_image(self):
        profile.update_child({"name": "Luna", "age": 7})
        with self.assertRaises(ValueError):
            profile.save_photo(b"not an image")

    def test_multiple_profiles_and_switch(self):
        profile.update_child({"name": "Luna", "age": 7})
        other, _ = profile.create_child({"name": "Mateo", "age": 9, "interests": ["espacio"]})
        self.assertNotEqual(other["id"], "p1")
        self.assertEqual(profile.active_id(), other["id"])
        self.assertEqual(profile.load()["name"], "Mateo")
        self.assertEqual(len(profile.list_public()), 2)
        profile.switch("p1")
        self.assertEqual(profile.load()["name"], "Luna")
        self.assertTrue(profile.list_public()[0]["active"])

    def test_valid_photo_is_saved_for_active_profile(self):
        from PIL import Image
        import io
        profile.update_child({"name": "Luna", "age": 7})
        buf = io.BytesIO()
        Image.new("RGB", (800, 600), "blue").save(buf, "JPEG")
        data = profile.save_photo(buf.getvalue())
        self.assertEqual(data["avatar"], {"kind": "photo"})
        path = profile.photo_path()
        self.assertTrue(path.is_file())
        self.assertTrue(profile.avatar_url(data).startswith("/avatar/p1"))


if __name__ == "__main__":
    unittest.main()
