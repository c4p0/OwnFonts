---
title: "Manual de uso"
description: "Como crear, axustar e instalar a túa fonte con OwnFonts, paso a paso."
layout: "legal"
translation_note: false
updated: "17 de decembro de 2026"
---

Con OwnFonts convertes a túa letra nunha fonte que podes instalar no teu equipo ou usar nunha web. Só necesitas unha impresora (ou unha tableta para debuxar sobre o PDF), un rotulador negro e un escáner ou o móbil. É de balde e non fai falta conta para crear unha fonte.

## 1. Escolle un modelo {#plantilla}

En «Escolle o teu modelo» hai modelos para seis escrituras: latina, grega, cirílica, xaponesa, chinesa e coreana. Para o alfabeto latino:

| Modelo | Para que |
|---|---|
| Maiúsculas | Rótulos e títulos: só maiúsculas, números e signos |
| Básico | Uso diario: maiúsculas, minúsculas, números, ñ e puntuación |
| Básico + símbolos | Textos con símbolos: o anterior máis @ # € % & e outros |
| Básico + diacríticos | Polaco, kurdo, neerlandés: ą ę ż ł, ç ê î û ş, è ë ï… |
| Completo | Máxima cobertura |

Canto máis caracteres debuxes, máis completa será a fonte. As letras con til ou diérese non fai falta debuxalas: compóñense soas coa letra e o acento que debuxes. Preme «Descargar PDF» e imprime todas as páxinas ao **100 %**, sen «axustar á páxina».

## 2. Énchea {#rellenar}

A sección «Como encher o modelo» da portada amósao cunha animación. En resumo:

- Cada cela ten tres liñas grises: a **base**, onde se apoian todas as letras; a do **medio**, que marca a altura das minúsculas; e a **superior**, que marca a das maiúsculas e os números.
- As letras con pau cara arriba (b, d, h, k, l, t) chegan á liña superior; as que baixan (g, j, p, q, y) pasan por debaixo da base.
- Usa rotulador ou bolígrafo **negro** con trazo firme. Debuxa dentro da cela, sen tocar os bordos nin o carácter impreso.
- Mantén o mesmo tamaño en todas as letras: así a fonte queda pareja.
- Se te equivocas, é mellor imprimir de novo esa páxina que riscar.

## 3. Escanéao e súbeo {#subir}

- Escanea cada páxina enteira, dereita e con boa luz. Co móbil, fai a foto desde arriba, sen sombras e sen recortar os bordos da folla.
- **PNG** é o formato máis rápido (arredor dun minuto); JPEG tamén serve e PDF tarda algo máis. Máximo 50 MB por ficheiro.
- En «Sube o teu modelo» escribe o «Nome da túa fonte», escolle o «Modelo que usaches» (o mesmo que imprimiches) e sube cada páxina na súa caixa. Se tes un PDF con todas as páxinas, súbeo na primeira e deixa as demais baleiras.
- Se o modelo non coincide ou non se recoñece unha páxina, OwnFonts avisarate: comproba que escolliches o modelo correcto e que a foto amosa a folla completa.

## 4. Descarga a túa fonte {#descargar}

Ao rematar verás a túa fonte escrita e os botóns de descarga:

- **TTF** ou **OTF** para instalala no teu equipo; **WOFF2** para usala nunha web.
- «Mostra en PDF»: unha folla coa túa fonte en varios tamaños e todos os seus caracteres.
- Se quedaron caracteres sen debuxar, indícase cales: verase con outra fonte.

A túa fonte queda gardada en OwnFonts e non caduca, pero non aparece en ningunha lista: descárgaa agora. Neste navegador tamén a verás no editor, en «Xeradas neste navegador». Cunha conta podes marcar «Gardar na miña conta» (privada, ata 20 fontes) para atopala en «As miñas fontes». «Compartir a miña fonte coa comunidade» publícaa coa licenza libre que escollas; sen iniciar sesión publícase como «Descoñecido» e non a poderás quitar ti (ver os [termos](../terminos/#compartidas)).

## 5. Próbaa {#probar}

En «Proba a túa fonte» escribe calquera texto e compara a túa fonte coas da comunidade e con fontes libres. Tamén podes cargar unha fonte do teu equipo con «Cargar fonte (.ttf, .otf, .woff)».

## 6. Axústaa no editor {#editor}

«Axusta a túa fonte» (experimental) modifica unha fonte xerada neste navegador, unha de «As miñas fontes» ou unha que subas desde o teu equipo. A vista previa actualízase ao mover cada control; se non, preme «Actualizar vista previa». As opcións están en seccións despregables:

- **Espazamento** e **Kerning**: o espazo entre letras e o axuste entre pares concretos (AV, To…). «Kerning automático» calcúlao só.
- **Efectos de estilo**: grosor, ancho, inclinación, suavizado, efecto bosquexo, contorno e grella para toda a fonte.
- **Corrixir unha letra**: sube, baixa, cambia de tamaño ou retoca a man unha letra concreta.
- **Ligaduras**: letras unidas cun debuxo propio (fi, th…), co seu modelo. Sen debuxar nada, en **Ligaduras sen modelo** xuntas dúas letras axustando a súa separación e altura.
- **Cursiva enlazada** e **Variantes de letras**: cos seus modelos, minúsculas que se unen entre si e versións alternativas de cada letra que se alternan ao escribir, para un aspecto máis natural.
- **Versións**: garda os axustes cun nome para volver a eles.

«Gardar cambios» aplica os axustes á túa fonte (sempre se parte do debuxo orixinal, así que non se perde nada). «Gardar como fonte nova» crea outra fonte en «As miñas fontes» e deixa a orixinal como estaba. Tamén podes descargar directamente o resultado en calquera formato.

## 7. Instálaa {#instalar}

- **Windows:** clic dereito no ficheiro TTF ou OTF → «Instalar».
- **macOS:** dobre clic no ficheiro → «Instalar» no Catálogo Tipográfico.
- **Linux:** dobre clic e «Instalar», ou copia o ficheiro en `~/.local/share/fonts`.
- **Web:** usa o WOFF2 cunha regra `@font-face` no teu CSS.

Despois de instalala, reinicia o programa no que a queiras usar. En móbiles e tabletas, instalar fontes depende do sistema e de cada aplicación.

## 8. Problemas frecuentes {#problemas}

- **Letras cortadas ou con manchas:** o trazo tocaba o bordo da cela ou a foto tiña sombras. Repite esa páxina.
- **Letras de tamaños distintos:** respecta as liñas de referencia; no editor, «Corrixir unha letra» permite corrixir unha letra solta.
- **Falta un carácter:** non estaba no modelo que usaches. Escolle un modelo máis completo.
- **A xeración tarda ou falla:** os PDF grandes tardan máis. Se falla, proba con PNG ou téntao de novo máis tarde.

## 9. Axuda {#ayuda}

Dúbidas, erros ou ideas? Abre unha incidencia no [repositorio de OwnFonts](https://github.com/c4p0/OwnFonts/issues). É pública: non escribas o teu correo nin outros datos persoais. As condicións de uso e a privacidade están nos [termos e condicións](../terminos/).
