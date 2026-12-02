"""Pruebas de la estructura de lecciones ilustradas, sin modelo real."""
from __future__ import annotations

import unittest

from app import lesson


RAW = {
    "title": "EL PICUDO ROJO",
    "subtitle": "UN VIAJE",
    "pages": [
        {"kind": "intro", "title": "QUÉ ES", "text": "Es un escarabajo.", "image_query": "red palm weevil"},
        {"kind": "where", "title": "DÓNDE VIVE", "text": "En Asia y el Mediterráneo.", "image_query": "distribution map"},
        {"kind": "history", "title": "HISTORIA", "text": "Un científico lo estudió."},
        {"kind": "quiz", "title": "¿LO ENTENDIMOS?", "text": "Dos preguntas.", "questions": [
            {"question": "¿Qué come?", "options": ["Palmeras", "Piedras", "Nubes"], "answer": 0, "explanation": "Come palmeras."},
            {"question": "¿Dónde vive?", "options": ["En el mar", "En Asia", "En la nieve"], "answer": 1, "explanation": "En Asia."},
        ]},
        {"kind": "future", "title": "MÁS ALLÁ", "text": "Hay otros escarabajos."},
        {"kind": "related", "title": "PARA SEGUIR", "text": "¿Querés saber más?", "topics": ["Las palmeras", "Los mapas"]},
    ],
}


class LessonTest(unittest.TestCase):
    def test_clean_valid(self):
        got = lesson.clean(RAW, "¿qué es el picudo rojo?")
        self.assertEqual(got["title"], "EL PICUDO ROJO")
        self.assertEqual(len(got["pages"]), 6)
        quiz = [p for p in got["pages"] if p["kind"] == "quiz"][0]
        self.assertEqual(len(quiz["questions"]), 2)
        self.assertEqual(quiz["questions"][0]["answer"], 0)

    def test_clean_adds_related_page(self):
        raw = {"pages": [{"kind": "intro", "title": "QUÉ ES", "text": "Hola."}]}
        got = lesson.clean(raw, "una pregunta")
        self.assertEqual(got["pages"][-1]["kind"], "related")
        self.assertTrue(got["pages"][-1]["topics"])

    def test_invalid_pages_returns_none(self):
        self.assertIsNone(lesson.clean({"pages": []}, "q"))
        self.assertIsNone(lesson.clean(None, "q"))

    def test_bad_quiz_is_dropped(self):
        raw = {"pages": [{"kind": "intro", "title": "X", "text": "Y"},
                         {"kind": "quiz", "title": "Q", "text": "T", "questions": [{"question": "?", "options": ["solo"]}]}]}
        got = lesson.clean(raw, "q")
        self.assertEqual([p["kind"] for p in got["pages"]], ["intro", "related"])

    def test_text_for_gate_includes_pages_and_quiz(self):
        got = lesson.clean(RAW, "q")
        text = lesson.text_for_gate(got)
        self.assertIn("Es un escarabajo.", text)
        self.assertIn("Palmeras", text)
        self.assertIn("Las palmeras", text)

    def test_single_page(self):
        got = lesson.single_page("TÍTULO", "Texto.")
        self.assertEqual(len(got["pages"]), 1)
        self.assertEqual(got["pages"][0]["text"], "Texto.")

    def test_audit_flags_forbidden_and_missing(self):
        raw = {"pages": [{"kind": "intro", "title": "X", "text": "Esto hace daño."}]}
        got = lesson.clean(raw, "q")
        warnings = lesson.audit(got)
        self.assertTrue(any("frase prohibida" in w for w in warnings))
        self.assertTrue(any("faltan páginas" in w for w in warnings))

    def test_lookup_uses_previous_for_si(self):
        history = [{"role": "user", "content": "¿Por qué el cielo es celeste?"},
                   {"role": "assistant", "content": "Por la luz."}]
        self.assertEqual(lesson._lookup_query("sí", history),
                         "¿Por qué el cielo es celeste?")
        self.assertEqual(lesson._lookup_query("Los mapas", history), "Los mapas")

    def test_prompt_requires_cause_for_extinct_animals(self):
        self.assertIn("una página detail explica esa causa", lesson.SYSTEM)
        self.assertIn("extinguieron o murieron no es violencia", lesson.SYSTEM)
        self.assertIn("«extinción» o «se extinguieron»", lesson.SYSTEM)
        self.assertIn("¿por qué no hay dinosaurios?", lesson.SYSTEM)

    def test_clean_keeps_eight_pages_when_adding_related(self):
        raw = {"pages": [{"kind": "detail", "title": f"P{i}", "text": "Texto."}
                         for i in range(8)]}
        got = lesson.clean(raw, "q")
        self.assertIsNotNone(got)
        self.assertEqual(len(got["pages"]), 8)
        self.assertEqual(got["pages"][-1]["kind"], "related")


if __name__ == "__main__":
    unittest.main()
