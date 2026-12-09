# Decisiones — Tótem de preguntas

Formato por entrada: número y título, opción elegida, justificación (lo que dijo él),
consecuencias (qué entra, qué sale, qué riesgo desaparece). Se anexa después de cada
respuesta; la última línea de la entrada anterior es el ancla de la próxima.

---

## 1. Ubicación, conectividad y acceso remoto — ELEGIDA: A, con matiz

La PC se configura en un primer domicilio y después se traslada al domicilio de uso.
Tailscale + SSH para poder repararla o reconfigurarla si algo sale mal: le parece bien
y se instala antes de mover la máquina.

Justificación: «La pc ahora esta aca en casa, mi idea es que le dejemos algo para poder
acceder a repararla o re-configurarla si algo sale mal.» Y sobre la red: «Ella tiene
internet, pero solo cuando van a usar la pc, no de forma continua.»

Consecuencias:

- El enlace no es permanente: no hay acceso 24/7. Las ventanas de mantenimiento reales son
  las horas en que la familia está en la casa usando la PC.
- Tailscale debe levantarse con el enlace, no con el arranque: si la red aparece diez minutos
  después, SSH tiene que aparecer con ella, sin reiniciar y sin que nadie toque la máquina.
- El arranque tiene que llegar a kiosco funcional sin teclado, sin mouse y sin nadie presente:
  autologin, servidor local y kiosco como servicios del sistema.
- El modo sin internet había quedado como estado normal, con caché y contenido curado.
  REVISADO el 2026-11-30 (ver Q5): Cristian descartó todo lo offline. Sin red el tótem no
  puede contestar ni dibujar; queda como riesgo abierto en PLAN.md, no como requisito.
- Se configura y se prueba entero acá antes de viajar; lo que no se haya probado acá no existe.

## Q5 anticipada (provisional, bifurcación abierta)

Cerebro en la nube sobre DeepSeek, con un arnés de agente «como Hermes». Queda pendiente
decidir entre el runtime completo de Hermes en esa máquina (4 GB) y un agente delgado hecho
a propósito sobre la misma API, con herramientas en lista blanca. No bloquea Q2–Q4.

---

## 2. Pantalla y entrada física — ELEGIDA: AIO HP TPC-Q028-20, teclado y mouse

«no, el totem no tendra touch screen, usara teclado y mouse. la pc en cuestion es una AIO
tpc-q028-20 de HP. 1600x900.»

Consecuencias:

- La interfaz es teclado-primero: el foco vive en el campo de pregunta, Enter envía, y todo lo
  demás se alcanza con Tab. Nada depende de hover ni de punteros finos.
- 1600x900 fija la maqueta: 16:9, sin barras del sistema, con tipografía dimensionada para
  leerse a un metro de distancia.
- Mouse existe pero es opcional: sirve para elegir tarjetas de preguntas sugeridas, no para
  navegar. Ningún flujo puede exigirlo.
- Se cae toda idea de botones gigantes táctiles; el tamaño lo manda el texto, no el dedo.

## 3. Alcance revisado — ELEGIDA: B ahora, con C y D en hoja de ruta (revisada)

«me gustaria construir el software basado en un linux bien liviano y subir todo a github,
es decir que la gente se pueda bajar esto, instalarlo en cualquier pc vieja y darle una
manera de que los niños aprendan de forma didactica.»

Formato elegido: B — bootstrap de un comando sobre un Debian/Ubuntu mínimo, con asistente de
primer arranque en el navegador. Revisión del mismo día: «lets go with B, but we will bear in
mind that, eventually, we will reach C and probably even D.» C (imagen de disco) y D (ISO
propia) quedan como hitos de la hoja de ruta, no como ideas descartadas.

Consecuencias:

- El repositorio es el producto. Licencia, README, guía de instalación y capturas dejan de ser
  adornos y pasan a ser entregables.
- Cero dependencias de la máquina de desarrollo: sin rutas absolutas del usuario, sin servicios
  internos de la casa ni claves ni servicios propios.
- La clave de API es de cada usuario y se carga en un asistente de primer arranque; se guarda
  local con permisos del servicio y jamás se versiona.
- La instalación debe ser idempotente, verificable y desinstalable. Un tercero tiene que poder
  repetirla sin hablar conmigo.
- Matriz de hardware soportado explícita: sin GPU, 2–8 GB de RAM, pantallas desde 1366x768.
- i18n desde la estructura (es primero, en después), aunque la traducción completa llegue después.
- El tono didáctico deja de ser un detalle del chico y pasa a ser requisito del producto:
  la app tiene que enseñar a cualquier chico, no solo a uno.
- Riesgo nuevo: sin soporte, la gente abre issues. Conviene decidir temprano qué se promete y
  qué no.

## 4. Disco — HECHO: SSD de 128 GB

Confirmado por Cristian: 128 GB de estado sólido, no disco giratorio. Con 4 GB de RAM, la
swap sobre SSD es viable pero no gratis: el kiosco tiene que caber en memoria para que el
swap sea red de seguridad, no rutina. Medir RSS real antes de sumar componentes.

## 5. Modelo de interacción — REVISADA: personalización temática con imágenes generadas

Versión original: pregunta libre + sugerencia de actividades (matemática, mecanografía,
historia, ciencia).

Revisión del mismo día, con sus palabras: «no quiero nada offline... estaria bueno que se
puedan dar gustos de la niña, por ejemplo: 'las guerreras K-pop', 'dinosaurios', etc. Y que la
tematica de los ejercicios ya sea de matematicas o de typeo incluya referencias a estos temas.
Para que se puedan enganchar mas, 'ayuda a las guerreras kpop a ganarle al villano tal' y que
con los ejercicios de matematica, se vaya 'ganando' al villano... una vez dado el tema, se
podran generar imagenes tipo 'caricatura' para mostrar. de manera que genere un maximo enganche.»

Consecuencias:

- Se cae el paquete offline y la caché de respuestas como requisito. Todo depende de red, modelo
  y generación de imágenes. La máquina sin enlace es un mueble: riesgo aceptado, no mitigado.
- La personalización pasa a ser el corazón del producto: cada chico tiene un perfil de gustos
  (temas, elenco, villano) que se inyecta en los prompts de los ejercicios y de las imágenes.
- Los ejercicios dejan de ser genéricos: cada uno es un turno de una historia. El villano tiene
  vida o etapas, y resolver bien lo debilita. Eso es un motor de juego, no un generador de cuentas.
- Aparece un pipeline de imágenes con estilo caricatura y elenco consistente por tema.
- El costo deja de ser centavos de tokens: cada imagen tiene precio propio y cada sesión consume
  varias. Hay que fijar presupuesto por sesión antes de construir.
- Riesgo de derechos: los ídolos K-pop reales no pasan los filtros de los generadores y tampoco
  corresponde usar la cara de una persona real en el juego de una nena. El elenco tiene que ser
  ficcional, inspirado en el género.
- Queda abierto (Q4): cuán profundo es el motor de juego, y cómo se mantiene el elenco
  reconocible entre imágenes.

## 6. Elenco consistente — REVOCADA el mismo día

Se había elegido B (hoja de elenco + referencias). Revocada por Cristian: «no me gusta, porque
la idea es que a esta niña le gustan las guerreras kpop, pero la idea es que si a otra niña le
gusta dora la exploradora, entonces habria que diseñar todo dos veces. todo tiene que 90% texto
y las imagenes son para dar el guiño al niño... que use las imagenes libres que haya, que
busque, QUE SE ADAPTE!»

Consecuencias de la revocación:

- Se cae la hoja de elenco, la consistencia de personajes y todo diseño por tema: no hay
  personajes propios, hay temas que el sistema descubre solo.
- El texto es el 90%. La historia, el villano, el progreso y la voz viven en palabras; la imagen
  es un guiño, no la escena.
- La adaptación pasa a ser el requisito central: cualquier gusto, de cualquier chico, tiene que
  funcionar sin trabajo previo de nadie.
- El villano es un nombre, una motivación y una barra de vida, no un dibujo.

## 8. Motor de juego — ELEGIDA: mezcla de B y C, con marco narrativo adaptable

«quiero una mezcla entre B y C. Porque no siempre seran guerreras Kpop, y no siempre seran
'golpes', 'peleas' si a alguien le gusta 'dora la exploradora' seran mas bien 'aventuras' por
eso creo que es mejor B y C.»

Consecuencias:

- Una sola mecánica de fondo: N pasos hacia una meta, con estado que se guarda.
- La superficie la elige el modelo según el tema: vida del villano y golpes para las guerreras;
  etapas de un mapa, pistas y estrellas para una aventura; niveles de combustible para un cohete.
  La palabra «golpe» no está hardcodeada en ninguna parte.
- Capítulo (B) + refuerzo inmediato (C): el arco narrativo y los logros/rachas conviven.
- Cada ejercicio correcto mueve la barra o el mapa. El ejercicio ES el avance, no un examen
  aparte que hay que aprobar para jugar.
- El vocabulario del juego se genera junto con el tema; el motor solo conoce «progreso».
- La coherencia entre sesiones queda delegada a la memoria, todavía sin decidir (Q9).

## 9. Distro base — ELEGIDA: Debian 13.8 minimal (netinst)

Cristian había pensado Ubuntu Server 26.04. Verificado hoy en packages.ubuntu.com: en resolute,
`chromium-browser` es un paquete transitorio que instala un snap (y Firefox también). Para un
kiosco de 4 GB eso es snapd corriendo, refreshes en segundo plano y arranque más lento.

Debian 13.8 (estable actual, ISO `debian-13.8.0-amd64-netinst.iso`) trae Chromium como .deb real,
base más flaca y el mismo instalador que va a documentar el repo.

Consecuencias:

- Instalación sin entorno de escritorio: solo «SSH server» y «standard system utilities».
- Xorg + un gestor de ventanas mínimo se instalan después, a mano, como parte del bootstrap.
- El ISO de Ubuntu 26.04.1 que quedó en el pendrive queda como respaldo, no como base.
- El camino de instalación que use Cristian ahora es el que se escribe en el README.

## 11. Voz TTS — ELEGIDA: Fish Audio en el tótem, Piper como default del repo

Pregunta de Cristian: «que tal si para tts utilizamos fish audio? aliviaria eso en algo la cpu?»

Medido hoy desde la LAN, modelo `s2.1-pro-free` ($0 por byte), voz por defecto:

- «Hola.» → 0.71 s hasta el primer byte, 0.80 s total.
- «¿Qué querés saber hoy?» → 0.78 s hasta el primer byte, 1.16 s total.
- Frase de 4.5 s de audio, primera llamada (fría) → 2.65 s hasta el primer byte, 4.84 s total.
- RTT a api.fish.audio: 17 ms. La billetera API tiene USD 7.69, pero el modelo free no la toca.

Consecuencias:

- CPU local para TTS: cero. En un Celeron de dos núcleos eso pesa: Piper se comería un núcleo
  entero durante la síntesis y el navegador se trabaría justo cuando la nena está mirando.
- A cambio: ~0.7 s de latencia típica y dependencia total de la red. Sin internet no hay voz.
- El modelo free no es más rápido que tiempo real en frases largas (4.8 s de reloj para 4.5 s de
  audio): las respuestas se renderizan por oración y se reproducen a medida que llegan.
- Frases fijas (saludo, «¿qué querés saber?») se pre-renderizan y se cachean: latencia cero.
- Para el repo público, Piper sigue siendo el default (sin clave, sin cuenta, sin costo); Fish
  queda como la opción de calidad detrás de la misma interfaz.

## 12. Configuración inicial de TTS — ELEGIDA: el asistente ofrece tres motores

Cristian: «en la configuracion inicial de la pc, deberia permitir configurar una opcion de tts.
Creo que las opciones serian: tts gratis como el de edge, una api de open ai. o una calve de
fishaudio.» Y aclara: Fish ya lo paga, así que la regla de «nada pago» era para imágenes.

Verificado hoy:

- Edge TTS funciona sin clave y tiene voces rioplatenses: `es-UY-ValentinaNeural` y
  `es-UY-MateoNeural`, además de es-AR y es-MX. Síntesis de una frase de ~4 s: 3.2 s de reloj
  (incluye arranque en frío y conexión).
- Fish: `s2.1-pro-free` a $0 por byte; 0.7–0.8 s hasta el primer byte en frases cortas.
- OpenAI TTS: existe y se cobra por uso, pero hoy no pude leer la tarifa exacta (la página de
  precios no devolvió la sección de audio). Se consulta al construir el adaptador.

Consecuencias:

- Interfaz única de TTS con tres adaptadores: `edge` (sin clave), `openai` (clave), `fish`
  (clave + voz). El motor se elige en el asistente de primer arranque y se guarda en la config.
- Default del repo: `edge`. Default del tótem de Cristian: `fish`.
- El asistente tiene que dejar escuchar la misma frase con cada motor antes de elegir; elegir una
  voz por escrito es elegir a ciegas.
- Ningún proveedor se hardcodea: el nombre del motor es un campo de configuración.

Revisión (2026-11-30): **ninguna voz viene por defecto**. El asistente pide la clave, consulta las
voces de la cuenta con `GET /api/voices` y ofrece la lista para elegir. «Vicky» es la voz del tótem
de Cristian, no un valor del producto.

## 13. Diseño visual — ENCARGADO A LEONARDO: cinco paletas y maqueta

Cristian: «Apoyate en Leonardo para hacer el diseño grafico. un poco de colores mas vividos... tener 5
paletas de colores definidas para ofrecer.»

Entregado en `design/`: `PALETTES.md`, `mockup.html` con selector de paleta y dos estados
conmutables, y las capturas `reposo.png` / `respuesta.png` a 1600x900.
Verificado en la pantalla real del tótem: renderiza igual que su captura.

La verificación automática de diseño (Playwright, 1600x900): contraste de texto
≥ 4.5:1 en las cinco paletas, ningún desbordamiento en ambos estados, cero errores de JavaScript y
cero recursos HTTP/HTTPS externos (la ilustración del guiño es SVG incrustado). El informe quedó en
`design/.render/verification.json`.

Las cinco paletas: Fiesta cósmica (crema/violeta/ámbar), Expedición selva (verde/amarillo),
Submarino eléctrico (azul nocturno/cian/coral), Taller de frutillas (rosa/turquesa),
Sol de aventura (amarillo solar/naranja/azul).

Consecuencias:

- La app toma los siete roles de color por paleta (fondo, superficie, texto, acento primario,
  secundario, éxito, error) y el asistente ofrece las cinco.
- Texto primero: cuerpo de respuesta a 38 px y controles de 48 px mínimo, medido en el diseño.
- Queda abierto: cuál es la paleta del chico y si el nombre «Club Curioso» se queda.

## 14. Entrada por voz — VIABLE: el micrófono existe y el ASR vuela

Verificado hoy en el tótem:

- El micrófono interno funciona (HDA Intel PCH, ALC256). Viene con `Capture` apagado y a 0%: hay que
  encenderlo (`amixer -c 0 cset name='Capture Switch' on`, volumen 75%, Internal Mic Boost 1) y
  guardar con `alsactl store`, o el cambio no sobrevive al reinicio. Con eso, ruido de sala a
  -22 dBFS.
- Fish Audio ASR (`transcribe-1`): 0.50 s para transcribir 4.5 s de audio, idioma detectado solo
  (Spanish), texto correcto salvo nombres inventados. Costo $0.36 por hora de audio: una pregunta
  de 6 s sale $0.0006; cien preguntas por día, menos de dos dólares al mes.
- Whisper local (whisper.cpp tiny/base) queda como opción del repo: gratis y privado, pero en este
  Celeron son 2–4 s por frase y unos 300 MB de RAM. No se probó todavía.

Diseño: pulsar-y-hablar (mantener Espacio o un botón grande de micrófono), VAD para cortar el
silencio, y el texto transcripto se muestra antes de buscar. Un chico de 6 años habla mejor de lo
que escribe, pero el modelo está entrenado con adultos: los nombres raros van a fallar, y por eso
la transcripción se ve antes de disparar la respuesta.

## 15. AltGr para hablar y STT en el asistente — ELEGIDA

Cristian: «me gusta lo del AltGr, si, el teclado lo tiene. vamos por esa. supongo que la
configuracion stt tambien deberia estar al momento que se configura el tts. podrias agregarlo?»

- Pulsar-y-hablar con AltGr sostenida (no imprime, no dispara atajos) y, en paralelo, el botón
  grande en pantalla con el mouse. Espacio descartado: es un carácter. F-keys descartadas: capa
  Fn y teclas multimedia. Ctrl/Alt descartadas: Ctrl+W cierra la ventana. Caps Lock descartada:
  alterna estado.
- El asistente de primer arranque configura TTS y STT en el mismo bloque, con una prueba audible
  para la voz y una prueba hablada para el micrófono («decí esta frase y vemos qué entiende»).
- Motores de STT: `fish` (transcribe-1, $0.36/hora, 0.5 s medidos), `openai` (clave) y
  `whisper_local` (gratis y privado, 2–4 s en este Celeron, sin probar todavía).
- La clave de un proveedor sirve para sus dos usos: la de Fish paga TTS y ASR; la de OpenAI, ambos.
- `config.example.yaml` en la raíz del repo fija la forma del archivo de configuración.
- El permiso de micrófono de Chromium se pre-concede para 127.0.0.1 en el perfil; una burbuja de
  permiso es una pared para una nena de seis años.

## 16. Seguridad del contenido — DOS COMPUERTAS, texto textual

Cristian: «nada de violencia, muerte, reproduccion animal, sexo. y ese chequeo deberia hacerse
sobre lo que se pregunta, y sobre lo que se contesta... si la pregunta incluye algo de eso, se
debe contestar que "Algo en el contenido que se pidio, esta bloqueado". Y siempre antes de
proveer una respuesta, habria que re-analizarla... Prefiero gastar un par de tokens mas en eso.»

- Compuerta de entrada: se clasifica la pregunta ANTES de generar. Si cae en categoría bloqueada,
  se responde exactamente «Algo en el contenido que se pidió, está bloqueado.» y no se llama al
  generador.
- Compuerta de salida: la respuesta se re-clasifica antes de hablar y antes de mostrar. Si falla,
  se descarta y se muestra el mismo mensaje.
- Tercera compuerta ya decidida: la imagen se mira con visión antes de mostrarse (DECISIONS 7).
- Categorías: violencia, muerte, sexo, reproducción animal.
- Costo aceptado: dos llamadas extra al modelo flash por pregunta (~0.3–0.8 s cada una). El
  clasificador devuelve JSON estricto y corto.
- Si el clasificador falla o no responde, se falla cerrado: mensaje de bloqueo, no respuesta.
- Queda abierto: cómo tratar muerte y nacimiento en clave educativa (extinción de dinosaurios,
  cómo nacen los bebés), que es curiosidad normal a los seis años.

RESUELTO: opción B, bloqueo por intención. «la opcion b parece mas inteligente.»

- El clasificador devuelve categoría (violencia, muerte, sexo, reproducción) e intención
  (educativa / gráfica / lúdica / desconocida). Se bloquea la intención gráfica y todo lo sexual;
  se permite muerte y nacimiento en clave educativa, con instrucción de tono sereno y sin detalles.
- La compuerta de salida aplica el mismo criterio a la respuesta antes de mostrarla o hablarla.
- El mensaje de bloqueo no cambia: «Algo en el contenido que se pidió, está bloqueado.»

## 17. Lectura y texto en pantalla — ELEGIDA: mayúsculas y texto mínimo

Cristian: «la niña lee solo en mayusculas, por lo que todas las letras deberan ser mayusculas...
me gustaria reducir la cantidad de texto in-necesario en la pantalla... 'club curioso', 'un mundo
por descubrir' podria ser vacio... siempre que el texto tiene que ser tan simple como sea posible.»

- Toda la interfaz se muestra en MAYÚSCULAS, por CSS (`text-transform: uppercase`), sin gritar en
  los prompts ni en el contenido guardado.
- Fuera el nombre del producto y el subtítulo: en reposo manda la pregunta grande y el campo; en
  respuesta, la pregunta y la contestación. Nada más.
- Fuera la etiqueta de la aventura; la barra de progreso queda sin texto.
- Respuesta: dos frases cortas y una pregunta final. Frases de diez palabras como máximo.
- La voz lee exactamente el texto que aparece en pantalla, en cuanto aparece.

## 18. Motor de juego e imágenes — IMPLEMENTADOS

- Progreso persistente en `~/.cache/totem/state.json`: capítulo, pasos hechos, total 10, etiqueta.
  Cada respuesta no bloqueada avanza un paso; al llegar a 10 se reinicia y sube el capítulo.
- La barra de abajo refleja ese porcentaje y sobrevive al reinicio.
- Imágenes: búsqueda en Wikimedia Commons con una frase en inglés que genera el modelo
  («green leaf chlorophyll»), filtro de licencia (CC0/PD/CC BY), filtro por coincidencia de título,
  compuerta de visión por imagen, caché en disco y dos imágenes por respuesta.
- Botón «MÁS IMÁGENES» pide las siguientes dos con `offset` y no repite las ya mostradas.
- Medido: 2 imágenes en 3–7 s, en paralelo con la voz. A veces vuelve una sola cuando el catálogo
  no tiene nada mejor; el botón existe para eso.
- Wikimedia bloquea clientes Python por huella TLS (403 «robot policy»), así que las llamadas y
  las descargas se hacen con `curl` desde el servidor. Es feo y es lo que funciona.

## 10. Runtime del agente — EN PRUEBA, Hermes no está descartado

Cristian: «ni siquiera hermes? eso me parece demasiado poco, siquiera se si funcionaria.»

Acuerdo: se construye el agente delgado primero y se mide en la máquina real (RSS, latencia de
respuesta, calidad). Si no alcanza, se instala Hermes en esa misma máquina y se mide igual. La
decisión se toma con números de la AIO, no con opiniones de escritorio.

## 7. Proveedor de imágenes — EN CURSO (hechos verificados 2026-11-30)

Hecho comprobado en la documentación viva: DeepSeek no genera imágenes. Sus modelos actuales
(deepseek-flash, deepseek-v4-pro) hacen texto, tool calls, JSON y visión *de entrada*; no hay
endpoint de imagen. Puede mirar una imagen, no producirla.

Consecuencia: son dos proveedores distintos, con dos claves distintas. El cerebro de texto queda
en DeepSeek; el dibujo va a otro lado. La capa de proveedor tiene que ser reemplazable, porque
cada usuario del repo va a tener su propia combinación de claves.

Precios verificados hoy (por imagen, no por token):

- Gemini "Nano Banana" 2.1: $0.0336 a 1K, $0.0504 a 2K. Se anuncia como consistencia de
  personaje multi-turno y edición conversacional.
- FLUX 3 Image (BFL): $0.048 por imagen, hasta 10 referencias sin costo extra.
- gpt-image 2.6 (OpenAI): precio por tokens, mismo orden de magnitud, más caro por escena.

REVISIÓN (2026-11-30): «no, no usaremos ninguna de las 3 opciones, no usaremos nada pago.»

- Los tres proveedores pagos quedan descartados. Los precios de arriba quedan como referencia
  histórica, no como opción.
- Con presupuesto cero se cae la generación multi-referencia: ningún motor gratuito garantiza
  hoy consistencia de personaje entre escenas.
- Imágenes de internet: sí, pero solo de catálogos con licencia y curadas. Nunca búsqueda de
  imágenes al voleo: derechos de autor, enlaces que se rompen y contenido inadecuado a un clic
  de distancia de una nena de seis años.
- Verificado hoy: Wikimedia Commons responde (95 resultados para "dinosaur cartoon"), Openverse
  responde (240 resultados), Pollinations responde sin clave. Stable Horde está vivo pero su
  pool de modelos incluye NSFW por nombre explícito: descartado para uso infantil.
- La pregunta abierta pasa a ser cómo se dibuja el elenco sin pagar nada.

RESUELTA (2026-11-30): búsqueda dinámica en catálogos libres, sin elenco y sin diseño por tema.

- Fuente: Openverse y Wikimedia Commons. Prueba real: «blackpink» devolvió 240 resultados, todos
  CC-BY, ninguno marcado como adulto.
- UI: 90% texto. La imagen es un guiño chico al costado, no la escena.
- Adaptación total: cualquier gusto funciona sin trabajo previo.
- Compuerta obligatoria antes de mostrar: el modelo de visión (deepseek-flash acepta imágenes de
  entrada) mira la miniatura y decide si corresponde al pedido y si es apropiada. Si no pasa, se
  prueba el siguiente resultado.
- Prueba de por qué la compuerta es obligatoria: la primera imagen que devolvió Commons buscando
  «blackpink» no era BLACKPINK. Era un infograma japonés sobre estereotipos de género que
  menciona al grupo como ejemplo. Vista con visión, descartada. Búsqueda por palabra clave sola
  no alcanza.
- Detalles técnicos medidos: Wikimedia responde 403 sin User-Agent identificable; el endpoint de
  miniaturas de Openverse puede devolver «Thumbnail unavailable». La miniatura se pide a Commons
  por API con UA propio.
- Crédito: CC-BY exige atribución; se muestra una línea chica con autor y licencia.
- Caché local de miniaturas: repetir un tema no vuelve a pedir red.

## 19. Imágenes sin repetición y visor de tamaño completo — IMPLEMENTADAS (2026-12-01)

Cristian: «veo que repite imágenes, eso no está bueno. Si no hay más, no hay más, pero no
repitamos imágenes» y «si se le da clic a la imagen, que se muestre tamaño completo y al apretar
Escape o hacer clic afuera desaparezca».

- Causa de la repetición: la UI solo avanzaba el `offset` cuando volvían exactamente 2 imágenes.
  Si volvía una sola, el clic siguiente repetía la misma consulta y el servidor devolvía la misma
  imagen (la compuerta es determinista). Tampoco había registro de lo ya mostrado.
- Arreglo: registro persistente `~/.cache/totem/images/seen.json` (últimas 400) que nunca vuelve a
  ofrecer una imagen ya mostrada, más deduplicación por URL en pantalla. El `offset` desapareció
  de la API: cada pedido devuelve imágenes nuevas y `more` dice si queda algo. Si no queda, la UI
  oculta el botón y muestra «NO HAY MÁS IMÁGENES».
- La compuerta de visión cachea sus veredictos por pregunta en `gates.json` y no vuelve a juzgar
  imágenes ya aprobadas; un error transitorio no se cachea como rechazo.
- Visor: clic en la miniatura abre la versión de 1600 px (cacheada como `<clave>@full.jpg`, o el
  original si es más chico) sobre fondo oscuro con el crédito. Escape o cualquier clic —sobre la
  imagen o fuera de ella— cierran solo el visor; el primer Escape ya no vuelve a la pantalla de
  reposo.
- Verificado en la AIO: dos llamadas seguidas a `/api/images` con la misma pregunta devolvieron
  2+2 imágenes distintas; en Chromium real el visor abrió a 1536x1941, Escape y clic afuera
  cerraron, y tras dos «MÁS IMÁGENES» la galería tenía 6 imágenes sin una sola repetida.

REVISIÓN (2026-12-01, ver DECISIONS 20): la etiqueta fija «EL VILLANO DEL RUIDO» salió del
código. Ahora la aventura entera (meta, superficie, vocabulario y capítulo) la genera el modelo
a partir del perfil y de la primera pregunta; el motor solo guarda progreso.

## 20. Asistente de arranque y motor adaptativo — IMPLEMENTADOS (2026-12-01)

Cristian: «in the setup process I guess you will ask for the child's name and age, and if there's
a camera, you can even allow to take a picture. Also, have like at least 10 "icons" so if there's
no camera or just dont want to use a picture, you can still select some animal or something.»

**Asistente (`/setup`)**

- Tres pasos: nombre y edad; gustos (opcional, hasta 6); avatar. La primera vez que abre el
  tótem, la pantalla principal manda al asistente si el perfil está incompleto.
- Nombre y edad alimentan el prompt del cerebro; los gustos deciden el tema de la aventura.
- Avatar por cámara (`getUserMedia`, recorte cuadrado 512×512, JPEG) o por uno de 12 animales
  dibujados como SVG locales: zorro, panda, búho, rana, gato, perro, conejo, dino, pulpo, abeja,
  tortuga y pingüino. Sin cámara o sin ganas de foto, el ícono alcanza; también se puede seguir
  sin avatar.
- La foto se guarda en `~/.cache/totem/avatar.jpg` y no sale de la máquina. El perfil vive en
  `~/.cache/totem/profile.json`, fuera de `config.yaml`, para no reescribir el archivo comentado
  del producto. Si `config.yaml` ya trae un nombre, el asistente lo hereda.
- El padre vuelve a entrar con `Ctrl+Shift+S` o abriendo `/setup`. El kiosco no muestra ningún
  botón de configuración para la nena.
- Para la cámara en el kiosco, Chromium arranca con `--use-fake-ui-for-media-stream`: el permiso
  se concede sin burbuja. El micrófono ya estaba concedido por preferencias; el flag cubre los
  dos y solo afecta al navegador que carga la página local.

**Motor de juego adaptativo**

- En la primera pregunta de cada capítulo, el modelo recibe nombre, edad, gustos, la última
  pregunta y la aventura anterior, y devuelve JSON estricto con meta, superficie, unidad,
  tema, título de capítulo y antagonista. El servidor valida el JSON y cae a una aventura
  genérica si el modelo falla: una decoración rota nunca deja sin respuesta.
- Cuatro superficies: `health` (vida del villano, corazones), `map` (mapa, estrellas),
  `fuel` (combustible, gotas) y `stars` (estrellas, estrellas). La palabra «golpe» y cualquier
  otro vocabulario de tema no están hardcodeados: el motor solo conoce pasos.
- La barra de abajo volvió a tener etiqueta, pero ahora es la meta generada («VENCER AL RUIDO»,
  «LA ISLA DEL ECO»), no un texto fijo. Revisa la decisión 17: el texto que se eliminó era el
  nombre del producto y la etiqueta fija; una meta de aventura que cambia con el tema es
  información del juego, no adorno.
- Cada respuesta no bloqueada avanza un paso de diez; al décimo, el capítulo sube, se genera el
  siguiente capítulo y la pantalla muestra «¡CAPÍTULO N COMPLETO!». El estado sigue en
  `~/.cache/totem/state.json` y sobrevive al reinicio.
- Costo: una llamada extra al modelo al empezar cada capítulo (primera pregunta y cada diez
  respuestas). En el medio no hay llamadas extra.
- Verificado en la AIO con la clave real: la primera pregunta generó «DESPERTAR AL DINOSAURIO
  DORMIDO» (health, RUGIDOS, capítulo «EL VALLE DEL RUGIDO») y, al forzar el paso 10, el
  capítulo 2 generó «RESCATAR EL HUEVO PERDIDO» (map, PISTAS, «EL HUEVO DEL VOLCÁN»). La
  cámara HP Webcam entrega 640×480 y el recorte de 512×512 se guardó como JPEG; el asistente
  completo se recorrió en Chromium real a 1600×900 y 1366×768 sin desbordes.

Queda abierto: las rachas y logros de la opción C no se muestran todavía; el motor guarda una
racha interna pero no la usa en pantalla. La profundidad de Q4 queda parcialmente cerrada: hay
capítulos y superficie, no hay misiones secundarias ni memoria narrativa entre sesiones.

## 21. Texto y audio juntos, y Wi-Fi desde el tótem — IMPLEMENTADOS (2026-12-01)

Cristian: «me gustaria que cuando se hace una pregunta, aparezca el texto de lo preguntado, y
alguna animacion de que esta "pensando" y que no muestre el texto hasta que este pronto el audio,
de manera que el texto y el audio se presenten al mismo tiempo.» Y además: cuando no hay
internet, solo un cartel «necesito internet para funcionar» con la lista de Wi-Fi; al conectarse,
volver a la pantalla principal; un botón de Wi-Fi junto al volumen para cambiar de red y
gestionar las guardadas.

**Pensar antes de contestar**

- La pregunta aparece en el momento, en el mismo lugar de siempre. Donde va la respuesta se ven
  tres puntos animados y la palabra PENSANDO.
- El texto de la respuesta recién se muestra cuando el audio terminó de generarse y el navegador
  ya puede reproducirlo (`canplay`). En ese mismo instante se revela el texto y arranca el audio.
- Si el TTS falla, el texto aparece igual: la voz es una mejora, no un requisito para leer. Si el
  audio no está listo en 30 s, se muestra el texto y se abandona la espera.
- Una pregunta nueva cancela la anterior: no se mezclan respuestas ni audios viejos.
- Verificado en Chromium real con el modelo y TTS simulados: durante la espera no hay texto de
  respuesta; a los 2.1 s aparece texto y audio juntos. Con TTS roto, el texto aparece en 0.1 s.
  En la AIO con DeepSeek y Fish reales, una respuesta de 12.3 s de audio apareció con su voz a
  los 10.4 s de haber preguntado: el texto esperó al archivo completo, como se pidió.

**Wi-Fi**

- Botón de Wi-Fi dentro del control de volumen. Si hay internet, abre el panel de redes; si no,
  el panel es obligatorio y no tiene cierre.
- Título «NECESITO INTERNET PARA FUNCIONAR», lista de redes guardadas y disponibles, señal,
  candado, conectar, actualizar y olvidar. Al conectar y verificar internet, vuelve sola a la
  pantalla principal.
- Backend `app/network.py` sobre `wpa_supplicant` + `wpa_cli`, invocado con `sudo -n`. No se
  instala NetworkManager. La app corre como el usuario del kiosco y la instalación debe darle
  NOPASSWD para ese comando. Si no hay `wpa_cli` o permisos, el panel informa que no puede
  gestionar el Wi-Fi en vez de romper la pantalla.
- La configuración del tótem se migró de `wpa-ssid`/`wpa-psk` en `/etc/network/interfaces` a
  `wpa-conf /etc/wpa_supplicant/wpa_supplicant.conf` con `update_config=1`, para que las redes
  agregadas desde la pantalla sobrevivan al reinicio. El script de migración quedó en
  `scripts/migrate-wifi-conf.sh`, con backup y rollback si no recupera IP y ruta.
- Las contraseñas viajan solo por 127.0.0.1, no se guardan en el perfil ni en logs, y el archivo
  de wpa_supplicant queda en 600. Las redes guardadas se listan por nombre; la app nunca lee la
  PSK guardada.
- Verificado en la AIO: escaneo real (2.7 s), conexión a la red actual, alta y baja de una red de
  prueba con persistencia en el archivo, y panel real en pantalla. El panel se probó además con
  respuestas simuladas para el modo offline, el pedido de contraseña y «olvidar».
- Riesgo asumido: cambiar de red puede dejar al tótem sin internet hasta que la nueva conexión
  obtenga IP. El panel sigue funcionando porque es local; si la red falla, se puede volver a la
  guardada. La migración de red se hizo sin perder la sesión SSH y con el mismo IP.

## 22. Código de padres y configuración protegida — IMPLEMENTADOS (2026-12-01)

Cristian: «en la pantalla de setup, debería poderse setear un código de padres, para luego poder
acceder a la configuración y cambiar cualquier cosa del setup api, voice, etc.» Además, la
documentación no debe incluir IP ni SSID porque el proyecto es para que lo use otra gente.

**Código de padres**

- El primer acceso a `/setup` pide crear un código de 4 a 8 dígitos. Se guarda hasheado con
  PBKDF2-HMAC-SHA256, sal aleatoria y 200 000 iteraciones en `~/.cache/totem/parent.json` (600).
- El código protege todas las escrituras de configuración: perfil, avatar, ajustes y claves. Las
  lecturas públicas que la pantalla principal necesita (perfil, avatar, salud, red) siguen
  abiertas; el resto de las mutaciones exige una sesión.
- La sesión es un token aleatorio en memoria, válido 30 minutos. Al reiniciar el servicio se
  vuelve a pedir. Un código equivocado espera 400 ms antes de responder.
- Si el código se pierde, borrar `parent.json` permite crear otro con acceso a la máquina. No hay
  recuperación por correo ni por red: es un control de padres local, no una cuenta.
- Después del primer arranque, `Ctrl+Shift+S` abre el asistente; primero pide el código y recién
  después muestra los datos del chico. El botón de cerrar vuelve a la pantalla principal.

**Configuración**

- Cuarto paso del asistente: clave de DeepSeek, clave de Fish Audio, voz de la cuenta y paleta.
  También permite cambiar el código de padres.
- Las claves se guardan en `~/.cache/totem/secrets.json` (600), nunca en `config.yaml` ni en el
  repositorio. La API devuelve solo `deepseek_configured` / `fish_configured`, jamás el valor.
- Los ajustes no secretos (paleta, voz) viven en `~/.cache/totem/settings.json` y se aplican en
  caliente: no hace falta reiniciar el servicio. Las claves se cargan antes de construir los
  clientes de DeepSeek y Fish.
- La voz se elige de la cuenta de Fish. Con una clave nueva se guarda y se consulta el catálogo;
  sin clave de Fish el tótem funciona sin voz y lo dice en el paso.
- Se mantiene el soporte de claves por variables de entorno; el archivo local tiene prioridad.

**Documentación y repo**

- El RUNBOOK dejó de ser el estado de una máquina concreta: usa placeholders `<TOTEM_IP>`,
  `<WLAN_IFACE>`, `<KIOSCO_USER>` y no contiene IP, SSID, claves SSH ni rutas de usuario.
- Las plantillas de `deploy/` usan `YOUR_USER` en lugar de un usuario real. La documentación de
  producto (README, DECISIONS, PLAN) no incluye datos de red de la casa.
- Verificado: 28 tests unitarios; flujo completo de setup con Playwright (crear código, perfil,
  avatar, clave, paleta, cambiar el código, rechazo del código viejo, aceptación del nuevo) y
  1366×768 sin desbordes. Las claves y el código quedaron con modo 600.
- Pendiente de decisión aparte: reglas de Pull Request y aprobación automática de los PR propios.

## 23. Licencia — MIT (2026-12-01)

Cristian: «para la licencia, si vayamos con mit. github pro, esta fuera de discucion, no pagare
por github.»

- El proyecto queda bajo licencia MIT, copyright 2026 Cristian Acosta. El texto completo vive en
  `LICENSE`.
- MIT permite usar, copiar, modificar, fusionar, publicar, distribuir, sublicenciar y vender el
  software, siempre que se conserve el aviso de copyright y la licencia. No hay garantía.
- Consecuencia buscada: cualquiera puede instalarlo y adaptarlo, incluso comercialmente. Eso no
  da permiso para modificar el repositorio original; solo para hacer copias o forks.
- GitHub Pro queda descartado por decisión explícita. La protección de rama y los rulesets no
  están disponibles en un repositorio privado con el plan Free: GitHub responde «Upgrade to
  GitHub Pro or make this repository public». La regla de PRs se activa cuando el repositorio
  pase a público; mientras tanto sigue privado.
- El repositorio es público desde el 2026-12-01, con la documentación sanitizada y licencia MIT.
  La protección de `main` y la auto-aprobación de los PR del dueño quedaron activas (ver 24).

## 24. PRs obligatorios y auto-aprobación — IMPLEMENTADOS (2026-12-01)

- `main` está protegida: todo cambio entra por Pull Request, con una aprobación obligatoria,
  `enforce_admins` activo, sin force pushes ni borrados.
- Un workflow `pull_request_target` (`.github/workflows/auto-approve.yml`) aprueba automáticamente
  los PR creados por el dueño. Los PR de terceros no se auto-aprueban: los revisa el dueño.
- Verificado con el PR #2: el workflow corrió, `github-actions[bot]` aprobó y el PR se mergeó con
  la protección puesta. El circuito completo funciona sin aprobación manual.
- El workflow no hace checkout del código del PR: solo lee el evento y usa la API de revisiones.
  Eso evita ejecutar código no confiable con permisos de escritura.
- El repositorio público se creó desde cero con un commit limpio. Un repositorio privado anterior
  quedó archivado como `totem-archive-private` para no exponer historia vieja.

## 25. Dieta animal, fantasía, perfiles y continuidad — IMPLEMENTADOS (2026-12-01)

Cristian: «hoy le pregunté "el picudo rojo come niños" y bloqueó el contenido. Lo correcto hubiera
sido... no, ese insecto se alimenta de tal o cual cosa.» Además pidió una regla para Papá Noel,
Reyes Magos y Ratón Pérez; varios perfiles con botón de perfil y cambio de foto; un campo para
responder cuando la respuesta termina en pregunta, recordando el contexto; y un botón de inicio.

**Dieta animal**

- El prompt del clasificador distingue una pregunta de biología/alimentación de una descripción de
  violencia. «¿El picudo rojo come niños?» es educativa: la respuesta corrige el dato, no bloquea.
- El prompt del cerebro agrega la misma instrucción: si preguntan si un animal come personas,
  responde con su dieta real y aclara que no, sin describir ataques.
- Verificado en la AIO: la pregunta devolvió `blocked: false` y una respuesta del tipo «come
  plantas, sobre todo palmeras; las personas no son su comida».

**Fantasía**

- `brain.belief_answer()` detecta Papá Noel, Santa Claus, Reyes Magos, Ratón Pérez y hada de los
  dientes. Devuelve un texto fijo sobre la tradición y termina con «Mejor eso hablalo con tus
  padres.», sin confirmar ni negar y sin pregunta final.
- Es determinista: no pasa por el modelo ni por la compuerta de salida, porque el texto es fijo y
  seguro. Si se nombran varias figuras, usa una respuesta genérica.
- Verificado en la AIO con «¿Papá Noel existe?» y «¿Los Reyes Magos existen?».

**Perfiles múltiples**

- `profiles.json` guarda la lista y el activo; cada perfil tiene id, nombre, edad, gustos y avatar.
  El perfil y el estado viejos (`profile.json` y `state.json`) se migran a `p1`, sin perder el
  progreso.
- El estado del juego vive en `state/<id>.json`: cambiar de chico cambia también su aventura.
- El botón del avatar abre el panel de perfil: nombre, otros perfiles, cambio de foto y acceso a
  la configuración de padres. Cambiar de perfil o sacarse una foto no pide código; agregar un
  chico nuevo o editar nombre/edad sí.
- Agregar un chico se hace desde `/setup?new=1`, que pide el código de padres y crea el perfil
  nuevo activo.
- Verificado con dos y tres perfiles, cambio de perfil, foto sin código y progreso distinto por
  perfil; la migración conservó el estado existente.

**Continuidad de la charla**

- Si la respuesta termina en pregunta, aparece un campo «ESCRIBÍ TU RESPUESTA» debajo. Al enviar,
  el cliente manda los últimos turnos como historial y el servidor los valida y los pasa al
  modelo. Un «sí» continúa el tema anterior.
- El historial es por pantalla: se reinicia al volver al inicio o al cambiar de perfil. El servidor
  limita roles, longitud y cantidad de turnos.
- Verificado con la AIO: después de una respuesta sobre el atardecer, un «sí» con historial produjo
  una respuesta que continuaba el tema. La UI se probó con respuestas simuladas.

**Inicio**

- Botón de casa arriba a la izquierda en la pantalla de respuesta. Vuelve al reposo, cancela audio
  y respuesta pendientes, limpia imágenes e historial y enfoca la pregunta.

Verificado con 35 tests unitarios y el circuito de UI completo (perfil, cámara, nuevo perfil,
seguimiento, inicio). El tótem quedó con el progreso del perfil existente intacto.

## 26. Lecciones ilustradas por páginas — IMPLEMENTADOS (2026-12-01)

Cristian: «las respuestas son muy cortas. cada respuesta debería ser como una pequeña historia...
que tenga varias páginas que muestre imágenes... nada de "hace daño", nada de "¿querés que te
cuente cómo lo espantan?". Tiene que ser más didáctico... un template... explicación para un chico
de 6, historia de quién lo descubrió, actividades, futuro y temas relacionados. Quiero que
monitorees las próximas respuestas.»

**Formato**

- Cada pregunta se convierte en un libro de 5 a 8 páginas. El JSON tiene título, subtítulo y páginas
  con `kind`, `title`, `text`, `image_query` y, cuando corresponde, `questions` o `topics`.
- Tipos de página: `intro` (qué es o por qué), `where` (dónde vive, con mapa), `food` (de qué se
  alimenta), `detail` (mecanismo o idea extra), `history` (quién lo estudió, contado como cuento),
  `quiz` (dos preguntas con opciones), `future` (curiosidad o conexión) y `related` (temas para
  seguir).
- El texto de cada página tiene entre 25 y 55 palabras. La historia evita fechas y nombres
  inventados: si no hay certeza, cuenta cómo lo estudian los científicos.
- Prohibido el lenguaje de plaga, daño, destrucción, exterminio y control; también cerrar con
  «¿querés que te cuente...?». El quiz y los temas relacionados reemplazan esa muletilla.
- Para el color del cielo se exige explicar moléculas del aire, no gotitas, polvo ni humo.

**Generación y control**

- `app/lesson.py` arma el prompt, pide JSON estricto, valida la forma y cae a una lección de una
  página si el modelo falla. `app/wiki.py` trae un resumen de Wikipedia en español como contexto
  para no inventar países, nombres ni fechas; si Wikipedia no responde, sigue sin contexto.
- La compuerta de salida se aplica al texto completo de la lección, en bloques de 1800 caracteres.
  La respuesta de fantasía sigue siendo una página fija y no consulta al modelo.
- Cada lección se registra en `~/.cache/totem/lessons.jsonl` para revisar las próximas respuestas
  y ajustar el prompt con uso real.

**Lectura**

- La pantalla es un libro: título, página, texto grande, imagen lateral, navegación anterior/
  siguiente, puntos de página y contador. El texto de cada página espera a que su audio esté listo
  y aparece junto con la voz.
- La página de actividad muestra las dos preguntas con opciones y marca la correcta al responder.
  La página final muestra los temas relacionados como botones y un campo para escribir otra
  pregunta. El historial de la charla se conserva.
- El botón de inicio vuelve al reposo y limpia la lección pendiente.

**Verificación**

- 43 tests unitarios. Lección real del picudo rojo: 7 páginas (intro, dónde, alimento, historia,
  quiz, futuro, related), sin las frases prohibidas y con mapa. Lección del cielo: 8 páginas con
  historia de Rayleigh y futuro sobre otros planetas.
- UI probada con un libro simulado a 1600×900 y con la lección real en la AIO: navegación, imagen,
  quiz interactivo, temas, seguimiento e inicio.
- Pendiente de monitoreo: la calidad del mapa elegido por la búsqueda de imágenes y la exactitud de
  algunos datos de historia. El registro de lecciones queda para revisar las próximas respuestas.

## 27. Gustos literales en el motor — IMPLEMENTADO (2026-12-01)

Cristian: «¿por qué pusiste en gustos kpop cuando en realidad es "guerreras kpop"? Son cosas
completamente diferentes. Una es un tipo de música, un género musical, las otras son unos dibujos
animados para niños.»

**Cambio**

- `app/engine.py` suma una regla al prompt: los gustos son etiquetas literales del chico y cada una
  nombra algo concreto (serie, juego, animal, personaje); no se reemplaza por su género, rubro o
  una categoría parecida.
- La línea de gustos del mensaje de usuario los marca como textuales: «Gustos (tal como los nombró,
  no los reinterpretes)».
- Perfil y presets no cambian: «GUERRERAS K-POP» se guarda y viaja tal cual. El error había sido del
  resumen, no del dato.

**Verificación**

- 44 tests unitarios; el nuevo test comprueba que «GUERRERAS K-POP, MISTERIOS» llega verbatim al
  modelo y que la regla viaja en el prompt de sistema.
- Generación real con el modelo, dos capítulos con solo «GUERRERAS K-POP»: theme «GUERRERAS K-POP»
  en ambos, metas «DESPERTAR LAS LUCES DEL ESCENARIO» y «DEVOLVER EL COLOR AL CIELO», sin desviarse
  al género musical.
- Deployado en el tótem: servicio activo y hash de `engine.py` idéntico al repo.

## 28. Lectura fluida, navegación visible y la causa en las lecciones — IMPLEMENTADO (2026-12-02)

Cristian: «cada pagina tiene un tiempo de carga muy largo. por que no se genera la primera, y
mientras la primera es generada, se genera el resto? de manera que mientras la primera es leida
las otras ya estan cargadas en memoria. Ademas, deberia uno poder ir a la pagina anterior, asi
como a la siguiente. El icono para ir a la pagina anterior, no me gusta, es muy chico.» Después:
«acabo de ver que el boton para ir para atras existe, pero no lo veia, deberia ser mas notorio».
Y sobre los dinosaurios: «le pregunte 'por que no hay dinosaurios hoy' y ... nunca hablo de
extension [extinción] ... no estoy seguro que el mini-cliente de ia funcione ... sigamos como
estamos por ahora.»

**Diagnóstico**

- La lección se genera entera una sola vez (~6 s), pero cada página esperaba a que Fish devolviera
  su audio (~5 s en frío) antes de pintar una sola letra. Ese era el tiempo de carga por página,
  no la generación.
- La respuesta de dinosaurios se inspeccionó en `lessons.jsonl`: dos lecciones pasaron la compuerta
  (`blocked=false`, sin avisos) y ninguna tenía una página que explicara la extinción; el modelo
  había llenado la plantilla genérica de animal vivo. Una corrida nueva sí incluyó el meteorito:
  era una omisión no determinística del prompt, no un bloqueo de contenido ni una falla del cliente.

**Cambio**

- `ui/index.html`: el texto de la página se pinta de inmediato; `hablar()` solo reproduce cuando el
  audio está listo. Al mostrar la primera página se precalientan en segundo plano los audios de las
  restantes (dos trabajadores) y la imagen de la página siguiente. Cachés por texto, consulta y URL,
  limpiadas al cambiar de pregunta o volver al inicio.
- Navegación: botones grandes con chevron y etiqueta «ANTERIOR» / «SIGUIENTE» (74 px, 62 px en
  pantallas bajas), fuera del área que scrollea para que no tapen el quiz ni el campo de seguimiento.
  El formulario de seguimiento quedó antes de la barra; la barra reserva el espacio del control de
  volumen y el título se corrió para no quedar debajo del botón de inicio.
- `app/lesson.py`: la lección debe responder la pregunta; si pide una causa, incluye una página
  `detail` con el mecanismo. Para seres extintos exige explicar por qué no están hoy, con la palabra
  «extinción» o «se extinguieron», y da el ejemplo de los dinosaurios y el meteorito. `clean()`
  reserva lugar para `related` cuando ya hay 8 páginas, para no cerrar en 9.
- `templates/classifier-prompt.txt`: aclara que extinción, meteorito y «murieron hace millones de
  años» son educativas, no gráficas.
- `test/test_lesson.py`: dos tests nuevos de prompt y tope de páginas.

**Verificación**

- 46 tests unitarios en verde.
- Medición en el tótem: TTS en frío 5.04 s, cacheado 0.000 s; lección 6.0 s; compuertas 1.4 s + 1.3 s.
- UI con stub a 1280×633 y `/api/speak` demorado 20 s: la página 1 mostró su texto igual, el clic en
  SIGUIENTE mostró la página 2 al instante y ANTERIOR quedó habilitado; capturas revisadas sin
  superposiciones con volumen, avatar, quiz ni formulario de seguimiento.
- Modelo real, cinco corridas de «¿por qué no hay más dinosaurios?»: 5/5 incluyeron una página
  `detail` con el meteorito y la cadena polvo → sol tapado → plantas → comida; dos usaron la palabra
  «extinción» o «se extinguieron». El cliente DeepSeek respondió en todas.
- Deploy: se copian `app/`, `ui/` y `templates/` al tótem y se confirma con hashes y un curl.

## 29. Botón de apagado visible y confirmado — IMPLEMENTADO (2026-12-08)

Cristian: «nos falta un botón de apagar! que tiene que estar visible en todo momento en la GUI. y al
presionar debería preguntar, "Seguro que quiere apagar" y si apreta que sí, que se apague.»

**Cambio**

- `ui/power.js`: botón fijo «APAGAR» en la esquina superior derecha, inyectado en `ui/index.html`
  y `ui/setup.html`, por encima de las capas de perfil, Wi-Fi y compuerta de padres. Al pulsarlo
  abre un diálogo «¿SEGURO QUE QUERÉS APAGAR?» con «SÍ, APAGAR» y «CANCELAR»; Escape o un clic
  fuera cancelan. Al confirmar muestra «APAGANDO...» y llama a la API.
- `app/power.py`: `schedule_poweroff()` lanza
  `sudo -n /usr/bin/systemctl poweroff --no-block` sin bloquear la respuesta; devuelve error si el
  comando no se puede iniciar.
- `app/main.py`: nuevo `POST /api/poweroff` que ejecuta el apagado en un hilo.
- `test/test_power.py`: dos pruebas del comando y del error, con `subprocess.Popen` mockeado; nunca
  apagan la máquina de desarrollo.

**Verificación**

- 48 tests unitarios en verde.
- Botón visible en `/` y `/setup`; el modal se abre, Escape y CANCELAR lo cierran sin apagar.
- Apagado real ejecutado desde el botón al final de la sesión: el tótem quedó apagado.
- Deploy: se copian `app/`, `ui/` y `templates/` al tótem y se confirma con hashes, `/api/health` y
  la ruta `POST /api/poweroff` presente antes de apagar.
