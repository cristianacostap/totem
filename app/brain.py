"""El cerebro: arma el prompt del tótem y genera la respuesta."""
from __future__ import annotations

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
