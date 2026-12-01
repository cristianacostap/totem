# Cinco mundos para explorar

Paletas configurables: los siete roles conservan el mismo nombre en todas las opciones. Hex sRGB; sin transparencias en texto ni controles. El mockup permite probar las cinco en el selector «Colores».

| Nombre / ID | Fondo | Superficie | Texto | Acento primario | Acento secundario | Éxito | Error |
|---|---|---|---|---|---|---|---|
| Fiesta cósmica / cosmos | #FFF8EB | #FFFFFF | #292344 | #6441C8 | #FFB548 | #24734C | #B53345 |
| Expedición selva / selva | #E8F5D9 | #FFFFFF | #183E2B | #216442 | #F6C945 | #286D38 | #AD283D |
| Submarino eléctrico / oceano | #071F3B | #123453 | #F0FAFF | #78E4F4 | #FF9472 | #86E3A5 | #FFADB7 |
| Taller de frutillas / frutilla | #FFE9EF | #FFF9FC | #4A1932 | #AE2357 | #75D9D0 | #256744 | #AC2925 |
| Sol de aventura / sol | #FFF1A8 | #FFFCED | #382C21 | #A34412 | #5364D9 | #356C31 | #AE2444 |

## Emoción

- Fiesta cósmica: curiosidad alegre; crema, violeta y ámbar para preguntar sin miedo.
- Expedición selva: energía de exploradora; verdes y amarillo para descubrir la naturaleza.
- Submarino eléctrico: asombro inmersivo; azul nocturno, cian y coral, con luminosidad contenida.
- Taller de frutillas: calidez juguetona; rosa intenso y turquesa para imaginar y crear.
- Sol de aventura: optimismo activo; amarillo solar, naranja tostado y azul para animarse a probar.

## Aplicación y legibilidad

- Texto sobre fondo y superficie. Acento primario para acciones, bordes y foco. Secundario para decoración, nunca como texto sobre superficie.
- Texto de botones primarios: blanco (#FFFFFF), excepto océano, que usa su fondo (#071F3B). Los acentos secundarios usan el color de texto de la paleta, excepto sol, que usa blanco.
- Éxito y error se usan como texto sobre superficie, acompañados siempre por palabras o iconos, nunca por color solo.
- Foco visible: contorno de 3 px de acento primario, separado 4 px del control. Campo inicial con borde permanente y foco real al cargar.
- Fuentes del sistema; cuerpo de respuesta de 38 px y controles de al menos 48 px de alto. Sin animaciones, audio, fuentes web ni recursos externos.
- La imagen es una ilustración SVG original incrustada, pequeña y complementaria: toda la información está en el texto. Su paleta sigue los mismos tokens.
- Es una maqueta, no un servicio de respuestas: tres preguntas sugeridas tienen respuestas locales; una consulta distinta muestra un aviso explícito de demostración. Las actividades abren una muestra local sin servicios conectados.

## Navegación del mockup

- Botón superior o F2: alternar reposo / respuesta.
- Tab y Mayús+Tab: recorrer controles. Enter: enviar el campo o activar un botón enfocado. Escape: cerrar actividades.
- Las tarjetas completan la pregunta y abren su respuesta local.
- Selector «Colores»: aplica las cinco paletas sin recargar.
- Capturas reproducibles: abrir `mockup.html?estado=reposo` o `mockup.html?estado=respuesta` a 1600 × 900.
