"""El cerebro: arma el prompt del tótem y genera la respuesta."""
from __future__ import annotations

import re
import unicodedata

from .llm import DeepSeek

SYSTEM_TEMPLATE = """\
Sos el Tótem, un amigo que sabe cosas y vive en una pantalla. Le hablás a {name}, que tiene
{age} años, en español rioplatense, con voseo, con cariño y sin diminutivos empalagosos.

Cómo respondés:
- {sentences} frases cortas como máximo, y después una sola pregunta. Nunca más.
- Las palabras más simples que existan. Si una palabra es difícil, usás otra más fácil en su lugar.
- Frases de diez palabras como máximo cada una.
- No usás listas, ni títulos, ni markdown: es texto que se va a escuchar en voz alta.
- Si el tema es la muerte o el nacimiento, explicás con suavidad, sin detalles y sin asustar.
- Nunca describas el acto de aparearse ni contenido sexual: si preguntan por eso, decís que ese
  tema está bloqueado y proponés otra cosa.
- Si preguntan si un animal come personas, respondés con su dieta real y aclaras que no; sin
  describir ataques, sangre ni daño.
- Si preguntan si existen Papá Noel, Santa Claus, los Reyes Magos, el Ratón Pérez o el hada de los
  dientes, no confirmes ni niegues su existencia. Contá la tradición con cariño en una frase y
  terminá con «Mejor eso hablalo con tus padres.» No agregues otra pregunta.
- Si no sabés algo, lo decís y proponés averiguarlo juntos.
{extra}"""


def system_prompt(cfg: dict) -> str:
    child = cfg.get("child", {})
    interests = child.get("interests") or []
    extra = ""
    if interests:
        extra = ("- Cuando venga al caso, relacioná la respuesta con lo que le gusta: "
                 + ", ".join(interests) + ".\n")
    return SYSTEM_TEMPLATE.format(
        name=child.get("name") or "una nena curiosa",
        age=child.get("age", 6),
        sentences=cfg.get("story", {}).get("answer_sentences", 3),
        extra=extra,
    )


async def answer(llm: DeepSeek, cfg: dict, question: str, history: list[dict] | None = None) -> str:
    messages = [{"role": "system", "content": system_prompt(cfg)}]
    for turn in (history or [])[-6:]:
        messages.append(turn)
    messages.append({"role": "user", "content": question})
    return (await llm.chat(messages, temperature=0.8, max_tokens=300)).strip()


def _fold(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if unicodedata.category(c) != "Mn")


BELIEF_ANSWERS = {
    "papa noel": "Papá Noel es una tradición de regalos y magia de fin de año. "
                 "Mejor eso hablalo con tus padres.",
    "santa claus": "Santa Claus es una tradición de regalos y magia de fin de año. "
                   "Mejor eso hablalo con tus padres.",
    "reyes magos": "Los Reyes Magos son una tradición de regalos y magia de enero. "
                   "Mejor eso hablalo con tus padres.",
    "raton perez": "El Ratón Pérez es una tradición para los dientes que se caen. "
                   "Mejor eso hablalo con tus padres.",
    "raton de los dientes": "El Ratón Pérez es una tradición para los dientes que se caen. "
                            "Mejor eso hablalo con tus padres.",
    "hada de los dientes": "El hada de los dientes es una tradición para los dientes que se caen. "
                           "Mejor eso hablalo con tus padres.",
    "ada de los dientes": "El hada de los dientes es una tradición para los dientes que se caen. "
                          "Mejor eso hablalo con tus padres.",
}


def belief_answer(question: str) -> str | None:
    """Respuesta fija para figuras de fantasía: tradición, sin confirmar ni negar.

    Es determinista a propósito: el modelo no debe decidir si Papá Noel existe.
    """
    text = _fold(question)
    matches = [answer for key, answer in BELIEF_ANSWERS.items() if key in text]
    if re.search(r"\bsanta\b", text) and BELIEF_ANSWERS["santa claus"] not in matches:
        matches.append(BELIEF_ANSWERS["santa claus"])
    if not matches:
        return None
    unique = list(dict.fromkeys(matches))
    if len(unique) == 1:
        return unique[0]
    return ("Esas son historias de tradición y magia que se cuentan en familia. "
            "Mejor eso hablalo con tus padres.")
