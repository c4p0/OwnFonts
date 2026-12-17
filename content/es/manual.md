---
title: "Manual de uso"
description: "Cómo crear, ajustar e instalar tu fuente con OwnFonts, paso a paso."
layout: "legal"
translation_note: false
updated: "17 de diciembre de 2026"
---

Con OwnFonts conviertes tu letra en una fuente que puedes instalar en tu equipo o usar en una web. Solo necesitas una impresora (o una tableta para dibujar sobre el PDF), un rotulador negro y un escáner o el móvil. Es gratis y no hace falta cuenta para crear una fuente.

## 1. Elige una plantilla {#plantilla}

En «Elige tu plantilla» hay plantillas para seis escrituras: latina, griega, cirílica, japonesa, china y coreana. Para el alfabeto latino:

| Plantilla | Para qué |
|---|---|
| Mayúsculas | Rótulos y títulos: solo mayúsculas, números y signos |
| Básica | Uso diario: mayúsculas, minúsculas, números, ñ y puntuación |
| Básica + símbolos | Textos con símbolos: la anterior más @ # € % & y otros |
| Básica + diacríticos | Polaco, kurdo, neerlandés: ą ę ż ł, ç ê î û ş, è ë ï… |
| Completa | Máxima cobertura |

Cuantos más caracteres dibujes, más completa será la fuente. Las letras con tilde, diéresis u otros acentos no hace falta dibujarlas: se componen solas con la letra y el acento que dibujes. Pulsa «Descargar PDF» e imprime todas las páginas al **100 %**, sin «ajustar a la página».

## 2. Rellénala {#rellenar}

La sección «Cómo rellenar la plantilla» de la portada lo muestra con una animación. En resumen:

- Cada celda tiene tres líneas grises: la **base**, donde se apoyan todas las letras; la del **medio**, que marca la altura de las minúsculas; y la **superior**, que marca la de mayúsculas y números.
- Las letras con palo hacia arriba (b, d, h, k, l, t) llegan a la línea superior; las que bajan (g, j, p, q, y) pasan por debajo de la base.
- Usa rotulador o bolígrafo **negro** con trazo firme. Dibuja dentro de la celda, sin tocar los bordes ni el carácter impreso.
- Mantén el mismo tamaño en todas las letras: así la fuente queda pareja.
- Si te equivocas, es mejor imprimir esa página de nuevo que tachar.

## 3. Escanéala y súbela {#subir}

- Escanea cada página entera, derecha y con buena luz. Con el móvil, hazla desde arriba, sin sombras y sin recortar los bordes de la hoja.
- **PNG** es el formato más rápido (cerca de un minuto); JPEG también sirve y PDF tarda algo más. Máximo 50 MB por archivo.
- En «Sube tu plantilla» escribe el «Nombre de tu fuente», elige la «Plantilla que usaste» (la misma que imprimiste) y sube cada página en su casilla. Si tienes un PDF con todas las páginas, súbelo en la primera y deja las demás vacías.
- Si la plantilla no coincide o una página no se reconoce, OwnFonts te lo dirá: revisa que elegiste la plantilla correcta y que la foto muestra la hoja completa.

## 4. Descarga tu fuente {#descargar}

Al terminar verás tu fuente escrita y los botones de descarga:

- **TTF** u **OTF** para instalarla en tu equipo; **WOFF2** para usarla en una página web.
- «Muestra en PDF»: una hoja con tu fuente a varios tamaños y todos sus caracteres.
- Si quedaron caracteres sin dibujar, se indica cuáles: se verán con otra fuente.

Tu fuente queda guardada en OwnFonts y no caduca, pero no aparece en ninguna lista: descárgala ahora. En este navegador también la verás en el editor, en «Generadas en este navegador». Con una cuenta puedes marcar «Guardar en mi cuenta» (privada, hasta 20 fuentes) para encontrarla en «Mis fuentes». «Compartir mi fuente con la comunidad» la publica con la licencia libre que elijas; sin iniciar sesión se publica como «Desconocido» y no podrás quitarla tú (ver los [términos](../terminos/#compartidas)).

## 5. Pruébala {#probar}

En «Prueba tu fuente» escribe cualquier texto y compara tu fuente con las de la comunidad y con fuentes libres. También puedes cargar una fuente de tu equipo con «Cargar fuente (.ttf, .otf, .woff)».

## 6. Ajústala en el editor {#editor}

«Ajusta tu fuente» (experimental) modifica una fuente generada en este navegador, una de «Mis fuentes» o una que subas desde tu equipo. La vista previa se actualiza al mover cada control; si no, pulsa «Actualizar vista previa». Las opciones están en secciones desplegables:

- **Espaciado** y **Kerning**: el espacio entre letras y el ajuste entre pares concretos (AV, To…). «Kerning automático» lo calcula solo.
- **Efectos de estilo**: grosor, ancho, inclinación, suavizado, efecto boceto, contorno y rejilla para toda la fuente.
- **Corregir una letra**: sube, baja, cambia de tamaño o retoca a mano una letra concreta.
- **Ligaduras**: letras unidas con un dibujo propio (fi, th…), con su plantilla. Sin dibujar nada, en **Ligaduras sin plantilla** juntas dos letras ajustando su separación y altura.
- **Cursiva enlazada** y **Variantes de letras**: con sus plantillas, minúsculas que se unen entre sí y versiones alternativas de cada letra que se turnan al escribir, para un aspecto más natural.
- **Versiones**: guarda los ajustes con un nombre para volver a ellos.

«Guardar cambios» aplica los ajustes a tu fuente (siempre se parte del dibujo original, así que nada se pierde). «Guardar como fuente nueva» crea otra fuente en «Mis fuentes» y deja la original como estaba. También puedes descargar directamente el resultado en cualquier formato.

## 7. Instálala {#instalar}

- **Windows:** clic derecho en el archivo TTF u OTF → «Instalar».
- **macOS:** doble clic en el archivo → «Instalar» en Catálogo Tipográfico.
- **Linux:** doble clic y «Instalar», o copia el archivo en `~/.local/share/fonts`.
- **Web:** usa el WOFF2 con una regla `@font-face` en tu CSS.

Después de instalarla, reinicia el programa en el que quieras usarla. En móviles y tabletas, instalar fuentes depende del sistema y de cada aplicación.

## 8. Problemas frecuentes {#problemas}

- **Letras cortadas o con manchas:** el trazo tocaba el borde de la celda o la foto tenía sombras. Repite esa página.
- **Letras de tamaños distintos:** respeta las líneas de referencia; en el editor, «Corregir una letra» permite corregir una letra suelta.
- **Falta un carácter:** no estaba en la plantilla que usaste. Elige una plantilla más completa.
- **La generación tarda o falla:** los PDF grandes tardan más. Si falla, prueba con PNG o vuelve a intentarlo más tarde.

## 9. Ayuda {#ayuda}

¿Dudas, errores o ideas? Abre una incidencia en el [repositorio de OwnFonts](https://github.com/c4p0/OwnFonts/issues). Es pública: no escribas tu email ni otros datos personales. Las condiciones de uso y la privacidad están en los [términos y condiciones](../terminos/).
