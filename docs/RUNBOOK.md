# RUNBOOK — operación de una instalación

Documento de estado operativo, no de decisiones. Describe una instalación de referencia y cómo
se llega a ella. Los valores entre `<...>` se reemplazan por los de la máquina real.

## Máquina de referencia

    hostname    <TOTEM_HOST>
    IP          <TOTEM_IP>/24 por <WLAN_IFACE>
    SO          Debian 13.8 (trixie), instalación netinst sin escritorio
    pantalla    panel interno 1600×900 (eDP-1)
    CPU         Intel Celeron J4005, 2 núcleos
    RAM         4 GB
    disco       SSD de 120 GB

Es una máquina de bajos recursos: el cerebro va en la nube y la máquina hace kiosco, audio,
caché y orquestación. No hay inferencia local.

## Acceso

    ssh <KIOSK_USER>@<TOTEM_IP>          (con la clave que corresponda)
    sudo                                 sin contraseña para el panel Wi-Fi

El panel Wi-Fi ejecuta `wpa_cli` con `sudo -n`. La instalación debe tener una regla NOPASSWD para
el usuario del kiosco; si no, el panel informa que no puede gestionar la red y el resto sigue
funcionando.

## Servicios

`cron`, `dbus`, `getty@tty1`, `ssh`, `journald`, `logind`, `timesyncd`, `udevd`,
`user@<UID>`, `wpa_supplicant`, `totem-app`.

## Stack instalado

`xserver-xorg`, `xinit`, `openbox`, `chromium` (paquete `.deb`), `x11-apps`, `netpbm`,
`pipewire` + `wireplumber`, `alsa-utils`, `python3-venv`, `curl`, `jq`, fuentes DejaVu/Liberation
y `fonts-noto-color-emoji`.

    Xorg :0        1600×900 en eDP-1, arranca desde consola
    openbox        sin decoraciones; el kiosco ocupa la pantalla completa

### Consumo medido

    Chromium en kiosco    448 MB PSS (RSS sumado engaña por páginas compartidas)
    Sistema con X + Chromium + servidor    737 MB de 3660
    Disponible             ~2.9 GB para servidor, caché y audio

## Aplicación

    código      <HOME_DEL_KIOSCO>/totem-app
    venv        <HOME_DEL_KIOSCO>/totem-venv
    puerto      127.0.0.1:8090
    arranque    uvicorn app.main:app --host 127.0.0.1 --port 8090
    reinicio    matar el proceso y dejar que systemd lo relance (Restart=always)

Rutas principales: `GET /api/health`, `GET /api/config`, `POST /api/ask`,
`GET /api/network[?scan=1]`, `POST /api/network/connect`, `POST /api/network/forget`,
`GET/POST /api/settings`, `GET /api/parent/status`, `POST /api/parent/login`,
`POST /api/parent/code`.

La UI se sirve en `/` y acepta `?q=...` para automatizar una pregunta en las pruebas.

**Trampa de DeepSeek**: el modo pensamiento viene encendido por defecto y consume el
`max_tokens`; con 300 tokens la respuesta vuelve vacía. El cliente manda
`thinking: {"type": "disabled"}` salvo que se pida lo contrario.

**Compuertas medidas** (pregunta → total): países 4.8 s, nacimiento 4.5 s, extinción 5.1 s,
apareamiento 0 ms (filtro determinista). Reparto típico: 1.4 s compuerta de entrada, 1.5–2.5 s
generación, 1–1.8 s compuerta de salida.

## Asistente de padres

    URL             /setup (la raíz redirige si el perfil está incompleto)
    perfiles        ~/.cache/totem/profiles.json (lista y perfil activo)
    fotos           ~/.cache/totem/avatars/<id>.jpg (512×512 JPEG; local)
    íconos          ui/icons/*.svg — doce animales
    código          ~/.cache/totem/parent.json (PBKDF2, sal, 200 000 iteraciones)
    ajustes         ~/.cache/totem/settings.json
    claves          ~/.cache/totem/secrets.json (modo 600)
    progreso        ~/.cache/totem/state/<id>.json
    reabrir         Ctrl+Shift+S o /setup

El primer acceso pide crear un **código de padres** de 4 a 8 dígitos. Ese código protege toda la
configuración: perfiles, claves de API, voz y paleta. La sesión dura 30 minutos; al reiniciar el
servicio se vuelve a pedir. Si el código se pierde, borrar `~/.cache/totem/parent.json` permite
crear uno nuevo (hace falta acceso a la máquina).

Puede haber varios chicos: `profiles.json` guarda lista y activo, cada uno con su avatar y su
archivo de progreso. El perfil viejo de una sola persona se migra a `p1` al arrancar. El botón del
avatar abre el panel de perfil: cambiar de chico o sacarse otra foto no pide código; agregar un
chico nuevo (`/setup?new=1`) o editar nombre y edad sí.

Pasos del asistente: nombre y edad; gustos (opcional, hasta 6); avatar; conexión y voz. El avatar
puede ser una foto de la cámara o uno de los doce animales. La cámara necesita el permiso de
Chromium; el kiosco arranca con `--use-fake-ui-for-media-stream` (ver `deploy/xinitrc`) para
conceder cámara y micrófono sin burbuja. Sin cámara, el paso cae solo a la grilla.

Las claves de DeepSeek y Fish Audio se guardan en `secrets.json`, nunca en el repositorio ni en
los logs. La API devuelve solo si están configuradas, nunca su valor. DeepSeek es obligatorio
para responder; Fish es opcional: sin él no hay voz ni transcripción.

## Motor de juego

    estado          ~/.cache/totem/state/<id>.json (uno por perfil)
    endpoints       GET /api/progress, GET /api/profile, POST /api/profile,
                    POST /api/profile/new, POST /api/profile/switch,
                    POST /api/avatar/photo, POST /api/avatar/icon,
                    POST /api/profile/avatar/photo, POST /api/profile/avatar/icon

El modelo genera la aventura al empezar cada capítulo: meta, superficie (`health` corazones,
`map` estrellas, `fuel` gotas, `stars` estrellas), unidad, tema y antagonista. El motor no conoce
palabras de ningún tema: solo pasos de diez. Cada respuesta no bloqueada avanza un paso; al
décimo sube el capítulo, se genera el siguiente y la pantalla muestra «¡CAPÍTULO N COMPLETO!».
Si el modelo no devuelve JSON válido, cae a una aventura genérica sin bloquear la respuesta.

## Voz (TTS)

    motor       Fish Audio
    endpoint    POST /api/speak {"text": "..."} → {"url": "/audio/<hash>.mp3"}
    caché       ~/.cache/totem/tts (servida en /audio)
    navegador   Chromium con --autoplay-policy=no-user-gesture-required

La voz se resuelve por nombre contra el catálogo de la cuenta (`GET /model?self=true`) y se
cachea por hash de texto + voz + modelo. Una frase ya dicha no vuelve a costar. No hay voz por
defecto en el repo: el asistente pide la clave, consulta la cuenta y ofrece la lista.

Verificado: una frase corta devuelve un MP3 y el navegador lo pide con `206 Partial Content`,
que es la señal de que está reproduciendo.

## Arranque automático

Cadena: `getty@tty1` con autologin del usuario del kiosco → `~/.bash_profile` →
`startx -- :0 vt1` → `~/.xinitrc` (openbox, espera a `/api/health`, Chromium en kiosco). El
servidor corre aparte como `totem-app.service` (habilitado, `Restart=always`). Si Chromium muere,
X termina, la consola vuelve a loguear y el ciclo arranca solo.

    unidades      /etc/systemd/system/totem-app.service
                  /etc/systemd/system/getty@tty1.service.d/autologin.conf
    sesión        ~/.bash_profile  ~/.xinitrc
    plantillas    deploy/

## Volumen

`GET/POST /api/volume` mueve el sink real por `wpctl`, así que afecta a todo el sistema y no
solo al reproductor. La UI tiene el control abajo a la derecha; el nivel queda en `localStorage`
y se reaplica al cargar.

## Interfaz

Todo el texto va en MAYÚSCULAS por CSS. En reposo: pregunta grande, campo con foco y tarjetas.
Cada respuesta es un libro de 5 a 7 páginas: título, texto, imagen lateral, navegación, quiz y
temas para seguir. No hay respuestas de una sola frase.

Al enviar una pregunta, aparece el título del libro y la primera página se prepara. El texto de
cada página espera a que su audio esté listo (`canplay`): texto y voz aparecen juntos. Si el TTS
falla, el texto se muestra igual; si el audio no está listo en 30 s, se abandona la espera. La
página de actividad marca la opción correcta; la final muestra temas y un campo para preguntar.
El botón de casa vuelve al reposo; el botón del avatar abre el panel de perfil.

**Contenido**: las preguntas sobre qué come un animal se responden con el dato real, aunque nombren
personas; no se bloquean por eso. Papá Noel, Santa Claus, Reyes Magos, Ratón Pérez y hada de los
dientes tienen respuesta fija: cuentan la tradición, no confirman ni niegan y proponen hablarlo con
los padres. Ver DECISIONS 25/26.

## Wi-Fi

    backend     wpa_supplicant + wpa_cli, con sudo -n
    interfaz    <WLAN_IFACE>
    config      /etc/wpa_supplicant/wpa_supplicant.conf (update_config=1, modo 600)
    ifupdown    /etc/network/interfaces → wpa-conf ...
    endpoints   GET /api/network[?scan=1] · POST /api/network/connect · POST /api/network/forget

El botón de Wi-Fi vive dentro del control de volumen. Si hay internet abre el panel; si no hay,
el panel es obligatorio, sin cierre, con el título «NECESITO INTERNET PARA FUNCIONAR». Lista las
redes guardadas y las visibles, permite conectar (con contraseña si la red es nueva y protegida),
olvidar una guardada que no esté en uso y actualizar el escaneo. Al conectar y comprobar internet,
vuelve sola a la pantalla principal.

Las contraseñas no se guardan en el perfil ni se escriben en logs; wpa_supplicant guarda la PSK
y el archivo queda en 600. La app nunca lee la PSK guardada. Si falta `wpa_cli` o permiso, el panel
lo informa y el resto sigue funcionando.

La migración desde `wpa-ssid`/`wpa-psk` la hace `scripts/migrate-wifi-conf.sh`, con backup de
`/etc/network/interfaces` y rollback si tras reiniciar networking no vuelve la IP y la ruta.

## Lecciones

    generador     app/lesson.py (JSON estricto, 5-7 páginas)
    contexto      app/wiki.py (resumen de Wikipedia en español, opcional)
    registro      ~/.cache/totem/lessons.jsonl (pregunta + lección + bloqueo)
    páginas       intro, where, food, detail, history, quiz, future, related
    imágenes      una image_query en inglés por página; /api/images busca y filtra

Cada lección se valida antes de mostrar: si el JSON no cumple la forma, cae a una página de
respaldo. La compuerta de salida revisa todo el texto en bloques de 1800 caracteres. El quiz
marca la correcta en el navegador y no consume tokens. La última página propone temas y permite
escribir otra pregunta; el historial de la conversación se manda al modelo.

El mapa de una página `where` depende de la búsqueda de Wikimedia; la calidad y el idioma del mapa
pueden variar y están en revisión.

## Imágenes y progreso

    GET  /api/images?q=<pregunta>&n=2   → {"images":[{url,full,credit,title}], "more": true|false}
    GET  /api/progress                  → {chapter,steps_done,steps_total,percent,goal,surface,unit,chapter_title}
    estado   ~/.cache/totem/state/<id>.json  (uno por perfil)
    caché    ~/.cache/totem/images  (servida en /img; las grandes como <clave>@full.jpg)
    perfiles ~/.cache/totem/profiles.json  (nombre, edad, gustos, avatar, activo)
    fotos    ~/.cache/totem/avatars/<id>.jpg

La búsqueda usa Wikimedia Commons con una frase en inglés que genera el modelo. Wikimedia
responde 403 a clientes Python por huella TLS: las llamadas y descargas van por `curl`.

Una imagen ya mostrada no se repite: `seen.json` guarda las últimas 400. Si no quedan, la API
devuelve lista vacía y la UI muestra «NO HAY MÁS IMÁGENES». Los veredictos de la compuerta de
visión se cachean por pregunta en `gates.json`. El campo `full` apunta a la versión de 1600 px.

## Micrófono

El micrófono interno puede llegar apagado en ALSA. Para habilitarlo:

    amixer -c 0 cset name='Capture Switch' on
    amixer -c 0 cset name='Capture Volume' 75%
    amixer -c 0 cset name='Internal Mic Boost' 1
    sudo alsactl store

Con eso el ruido de sala ronda los −22 dBFS. Los nombres de control dependen del códec.

## Problemas vistos

- Burbuja de traducción de Chromium: los flags `--disable-features=Translate,TranslateUI` no
  alcanzan. Se apaga con `translate.enabled=false` en las preferencias de Chromium.
- Emoji como cuadrado: falta `fonts-noto-color-emoji`.
- Miniaturas de Wikimedia armadas a mano devuelven HTTP 400. La miniatura correcta se pide a la
  API (`action=query&prop=imageinfo&iiurlwidth=960`) y se usa el `thumburl` devuelto.
- `wpctl` ausente en una máquina de prueba hace fallar el volumen; el resto de la app sigue.

## Próximo paso

Probar una instalación limpia con una clave real, medir el uso una tarde con un chico y decidir
si se agregan rachas y logros visibles. Después, licencia, instalador reproducible y matriz de
hardware soportado.
