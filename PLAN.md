# Tótem de preguntas — plan

## Objetivo

PC de bajos recursos convertida en tótem en modo kiosco para que una niña de 6 años
haga preguntas y reciba respuestas cortas, habladas, con imágenes, videos o gráficos,
en español rioplatense y en registro infantil. La respuesta debe cerrar con una
pregunta que invite a seguir explorando.

## Restricciones conocidas

- La máquina es una AIO HP TPC-Q028-20: pantalla 1600x900, sin táctil, con teclado y mouse.
- 4 GB de RAM; CPU de 2–4 núcleos (por confirmar con `lscpu` en la máquina real); disco 128 GB.
- Medio de instalación ya preparado: Ubuntu Server 26.04.1 LTS amd64 en USB Kingston 64 GB,
  escrito y verificado byte a byte contra el SHA256 oficial. Es un candidato, no una decisión:
  la distro base se elige en Q4.
- Con 4 GB no entra un LLM local de calidad utilizable: el cerebro va en la nube.
  La máquina hace kiosco, UI, audio y orquestación; no inferencia de lenguaje.

## Supuestos de trabajo (sin confirmar todavía)

- La niña habla español; interfaz y voz en español rioplatense.
- Hay internet razonablemente estable donde vivirá el tótem, pero solo durante las horas de uso.
- El tótem no navega libremente: solo fuentes habilitadas por nosotros.

## Alcance revisado (2026-11-30)

El proyecto deja de ser una instalación personal y pasa a ser software publicable:
Linux liviano, repositorio público en GitHub, instalable por terceros en PC viejas, pensado
para que chicos aprendan de forma didáctica. Consecuencias: el camino de instalación es una
funcionalidad de primera clase, la clave de API es de cada usuario, no hay rutas ni servicios
del homelab de la máquina de desarrollo, hace falta licencia, README, asistente de primer arranque y una
matriz de hardware soportado (sin GPU, 2–8 GB, pantallas desde 1366x768).

## Arquitectura tentativa (se cierra con las respuestas)

Distro base por decidir (Q6; Debian minimal es el candidato). Xorg sin escritorio + navegador
en kiosco apuntando a un servicio local (FastAPI) que: recibe la pregunta (texto o voz),
consulta al cerebro con herramientas, arma una tarjeta visual, pide una ilustración al
generador de imágenes y habla (TTS). Las actividades corren como módulos enchufables sobre un
motor de historia común: perfil de gustos → elenco → villano → progreso. Todo bajo systemd.

## Preguntas abiertas (en orden de bloqueo)

1. Ubicación, conectividad y acceso remoto.  RESUELTA — ver DECISIONS 1.
2. Pantalla y entrada física.  RESUELTA — AIO 1600x900, teclado y mouse (DECISIONS 2).
3. Alcance de distribución.  RESUELTA — B ahora; C y D en hoja de ruta (DECISIONS 3).
4. Elenco consistente.  DESCARTADA — el elenco se revocó; se adapta buscando imágenes (DECISIONS 6).
5. Proveedor de imágenes.  RESUELTA — búsqueda dinámica libre + compuerta de visión (DECISIONS 7).
6. Motor de juego.  RESUELTA — B+C: capítulos y superficie adaptable implementados (DECISIONS 8/20); rachas y logros en pantalla, pendientes.
7. Distro base.  RESUELTA — Debian 13.8 minimal, sin escritorio (DECISIONS 9).
8. Entrada de la niña.  RESUELTA — AltGr sostenida + botón en pantalla + teclado (DECISIONS 14/15).
9. Cerebro: agente delgado primero, Hermes medido después si hace falta (DECISIONS 10).
10. Voz TTS.  RESUELTA — Fish free en el tótem, Piper como default del repo (DECISIONS 11).
11. Seguridad y privacidad del contenido.  RESUELTA en lo estructural — dos compuertas + imagen (DECISIONS 16); falta el matiz de muerte/nacimiento.
12. Operación: arranque, watchdog, caída de red, actualizaciones.
13. Nombre, estructura del repo y tono del personaje. Licencia RESUELTA — MIT (DECISIONS 23).

## Convenciones

- Documentación del proyecto y conversación de trabajo: español rioplatense.

## Riesgos

- Sin enlace no hay nada: se descartó el modo offline a propósito, así que una red caída deja el
  tótem mudo y sin dibujos. Riesgo aceptado; en Q12 se decide qué ve la nena en ese caso.
- Costo variable por sesión: cada imagen generada se paga. Sin tope, una tarde de juego puede
  costar más que la máquina.
- Elenco inconsistente: si el personaje cambia de cara entre pantallas, la historia se rompe y
  el enganche se cae.
- Personajes reales: los ídolos K-pop no pasan los filtros de los generadores; el elenco tiene
  que ser ficcional, inspirado en el género.
- Contenido inadecuado si se permite búsqueda libre: se resuelve con fuentes en lista blanca.
- 4 GB de RAM y navegador: medir consumo real antes de sumar componentes.
