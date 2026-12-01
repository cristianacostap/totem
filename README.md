# Tótem de preguntas

Kiosco educativo para chicas y chicos: una pantalla grande, un teclado y una voz. El chico pregunta
lo que quiera y el tótem arma una pequeña lección ilustrada, con varias páginas, voz, imágenes,
historia, actividad y temas para seguir. Cada respuesta avanza una aventura adaptada a sus gustos.

> Estado: prototipo funcional, probado en una AIO HP con Debian 13 y 4 GB de RAM. La instalación
> para terceros y el nombre definitivo todavía están en definición. La licencia es MIT.

## Qué hace

- Preguntas por texto o por voz (mantener `AltGr`), con transcripción antes de responder.
- Cada pregunta se convierte en una lección ilustrada de 5 a 8 páginas: qué es o por qué pasa,
  dónde vive, de qué se alimenta, quién lo estudió, una actividad, una curiosidad de futuro y
  temas para seguir. Nada de respuestas de una sola frase.
- La historia se cuenta como un cuento; la actividad es un quiz corto con opciones; el final
  propone temas relacionados y deja escribir otra pregunta.
- Respuestas en español rioplatense, pensadas para leerse en voz alta página por página.
- Dos compuertas de seguridad: se clasifica la pregunta antes de generar y la respuesta antes de
  mostrarla. Si algo no corresponde, contesta con un mensaje de bloqueo y no llama al generador.
- Motor de aventura: al empezar cada capítulo el modelo inventa una meta, un antagonista amable y
  una superficie de progreso (corazones, mapa, combustible o estrellas) a partir del perfil y de
  lo que el chico pregunta. Diez pasos por capítulo; al décimo sube el capítulo.
- Imágenes de Wikimedia Commons y Openverse, con filtro de licencia, caché local y una compuerta
  de visión que mira la imagen antes de mostrarla. Las imágenes ya vistas no se repiten.
- Asistente de primer arranque: nombre, edad, gustos y avatar (foto de la cámara o uno de doce
  animales dibujados). La foto queda en la máquina.
- Varios chicos en la misma casa: cada uno tiene perfil, avatar y progreso propios. El botón de
  perfil permite cambiar de chico o sacarse otra foto; agregar un chico nuevo pide el código de
  padres.
- Código de padres para proteger la configuración. Desde el asistente se cambian el perfil, la
  clave de DeepSeek, la de Fish Audio, la voz y la paleta; las claves se guardan locales y la API
  nunca devuelve su valor.
- Cuando una lección termina, el último tramo propone temas para seguir y deja un campo para
  preguntar otra cosa. El tótem recuerda el intercambio anterior, así un «sí» o un tema elegido
  continúa la charla en vez de empezar de cero.
- Si preguntan por Papá Noel, Santa Claus, los Reyes Magos, el Ratón Pérez o el hada de los
  dientes, no confirma ni niega: cuenta la tradición y propone hablarlo con los padres. Las
  preguntas sobre qué come un animal se responden con el dato real, sin bloquearlas.
- Botón de inicio para volver a la pantalla de preguntas desde una lección.
- Panel de Wi-Fi: si no hay internet, muestra las redes disponibles y permite conectarse; con
  internet se puede cambiar de red, ver las guardadas y olvidarlas.
- Voz: Fish Audio con caché en disco; el texto de cada página aparece cuando su audio está listo,
  para que se lean y escuchen juntos.

## Arquitectura

```
navegador en kiosco (Chromium)  ──►  FastAPI local (127.0.0.1:8090)
                                        ├── DeepSeek: respuestas y compuertas
                                        ├── Fish Audio: TTS y STT (opcional)
                                        ├── Wikimedia / Openverse: imágenes
                                        ├── perfil y progreso en ~/.cache/totem
                                        └── wpa_supplicant: Wi-Fi del sistema
```

El cerebro vive en la nube: la máquina hace kiosco, audio, caché y orquestación. No hay inferencia
local. Sin internet el tótem no puede responder; por eso el panel de Wi-Fi ocupa la pantalla
cuando falta la conexión.

## Probarlo en desarrollo

Requisitos: Linux, Python 3.11 o superior, Chromium y conexión a internet.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp config.example.yaml config.yaml
export DEEPSEEK_API_KEY="tu-clave"
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8090
```

Abrir `http://127.0.0.1:8090/`. La primera vez redirige al asistente (`/setup`), que pide crear
un código de padres de 4 a 8 dígitos. Para volver a abrirlo desde la pantalla principal:
`Ctrl+Shift+S` (pide el código). Si el código se pierde, borrar
`~/.cache/totem/parent.json` permite crear uno nuevo con acceso a la máquina.

Las claves no van en el repositorio. `config.yaml` y `.env` están ignorados; el perfil, la foto,
los ajustes, las claves y el progreso viven en `~/.cache/totem/`.

### Configuración

`config.example.yaml` documenta todas las opciones: modelo de lenguaje, motor de voz, STT,
paleta, cantidad de pasos por capítulo y fuentes de imágenes. La voz y el micrófono se eligen en
el asistente de primer arranque; no hay una voz por defecto en el producto.

## Estructura

```
app/            servidor FastAPI: cerebro, lecciones, compuertas, motor, perfiles, Wi-Fi
ui/             pantalla del tótem, libro por páginas, asistente, perfil y avatares SVG
templates/      prompts de clasificación
test/           pruebas del motor, el perfil, el cerebro, las lecciones y la red
design/         paletas y maquetas
scripts/        bootstrap del kiosco y migración de Wi-Fi
deploy/         unidades systemd y arranque del kiosco (adaptar rutas)
docs/RUNBOOK.md estado operativo de una instalación de referencia
DECISIONS.md    decisiones de producto y sus consecuencias
```

## Pruebas

```bash
.venv/bin/python -m unittest discover -s test -p 'test_*.py'
```

## Contribuir

Todos los cambios a `main` entran por Pull Request y necesitan una aprobación. Los PR creados
por el dueño del repositorio se aprueban automáticamente; los de terceros los revisa el dueño.
Ver [CONTRIBUTING.md](CONTRIBUTING.md).

## Licencia

MIT. Ver [LICENSE](LICENSE). Copyright (c) 2026 Cristian Acosta.

## Pendientes

- Nombre definitivo.
- Instalador reproducible para terceros (más allá del bootstrap actual).
- Pruebas de interfaz automatizadas dentro del repositorio.
- Rachas y logros visibles del motor de juego.
