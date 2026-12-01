"""Pruebas del cerebro: fantasía, historia de conversación y prompts."""
from __future__ import annotations

import asyncio
import unittest

from app import brain


class FakeLLM:
    def __init__(self):
        self.messages = None

    async def chat(self, messages, **kwargs):
        self.messages = messages
        return "una respuesta"


class BeliefTest(unittest.TestCase):
    def test_santa_is_a_tradition_and_defers(self):
        for question in ("¿Papá Noel existe?", "¿Santa Claus es real?",
                         "¿Los Reyes Magos traen regalos?", "¿Existe el Ratón Pérez?",
                         "¿El hada de los dientes es real?"):
            text = brain.belief_answer(question)
            self.assertIsNotNone(text, question)
            self.assertIn("tradición", text)
            self.assertIn("Mejor eso hablalo con tus padres", text)
            self.assertNotIn("sí, existe", text.lower())
            self.assertNotIn("no existe", text.lower())

    def test_multiple_beliefs_use_generic(self):
        text = brain.belief_answer("¿Papá Noel y los Reyes Magos existen?")
        self.assertIn("historias de tradición", text)
        self.assertIn("tus padres", text)

    def test_normal_question_has_no_fixed_answer(self):
        self.assertIsNone(brain.belief_answer("¿Por qué el cielo es azul?"))


class HistoryTest(unittest.TestCase):
    def test_history_is_sent_to_model(self):
        llm = FakeLLM()
        history = [
            {"role": "user", "content": "¿Por qué el cielo es azul?"},
            {"role": "assistant", "content": "Por la luz del sol. ¿Querés saber más?"},
        ]
        text = asyncio.run(brain.answer(llm, {"child": {"name": "Luna", "age": 7}}, "sí", history))
        self.assertEqual(text, "una respuesta")
        self.assertEqual(llm.messages[0]["role"], "system")
        self.assertEqual(llm.messages[1], history[0])
        self.assertEqual(llm.messages[2], history[1])
        self.assertEqual(llm.messages[-1], {"role": "user", "content": "sí"})

    def test_prompt_contains_parent_and_fantasy_rules(self):
        prompt = brain.system_prompt({"child": {"name": "Luna", "age": 7}})
        self.assertIn("come personas", prompt)
        self.assertIn("Papá Noel", prompt)
        self.assertIn("Mejor eso hablalo con tus padres", prompt)


if __name__ == "__main__":
    unittest.main()
