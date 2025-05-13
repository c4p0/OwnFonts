#!/usr/bin/env python3

def generar_cuadricula_perfecta(
    columnas=8,
    filas=10,
    grosor_linea=1,          # px (grosor de las líneas divisorias)
    margen=50,               # px (espacio alrededor de la matriz)
    division_superior=60,    # px (distancia desde el borde superior de cada celda)
    distancias_px=[52, 64, 108, 64],  # líneas de referencia
    archivo_salida="Matrix8x10_2400x4000_perfect.svg"
):
    # Dimensiones totales deseadas
    ancho_total = 2400
    alto_total = 4000

    # Calcular dimensiones de celdas (ajustando para incluir líneas)
    espacio_util_ancho = ancho_total - 2 * margen
    espacio_util_alto = alto_total - 2 * margen

    # Asegurar divisibilidad perfecta
    ancho_celda = (espacio_util_ancho - (columnas - 1) * grosor_linea) // columnas
    alto_celda = (espacio_util_alto - (filas - 1) * grosor_linea) // filas

    # Recalcular espacio útil para evitar desbordes
    espacio_util_ancho = columnas * ancho_celda + (columnas - 1) * grosor_linea
    espacio_util_alto = filas * alto_celda + (filas - 1) * grosor_linea

    # Ajustar márgenes para centrar la matriz
    margen_ajustado_x = (ancho_total - espacio_util_ancho) // 2
    margen_ajustado_y = (alto_total - espacio_util_alto) // 2

    # Ajustar proporciones de las líneas de referencia y división superior
    # Escalar las distancias originales proporcionalmente al nuevo alto de celda
    alto_celda_original = 100  # Alto original de celda en el script base
    escala = alto_celda / alto_celda_original

    division_superior_ajustada = int(division_superior * escala)
    distancias_px_ajustadas = [int(d * escala) for d in distancias_px]

    # Posiciones de referencia ajustadas
    posiciones_ref = [division_superior_ajustada]
    for distancia in distancias_px_ajustadas:
        posiciones_ref.append(posiciones_ref[-1] + distancia)

    # Capas SVG
    capa_referencias = []
    capa_principal = []

    # Marco exterior
    capa_principal.append(
        f'<rect x="{margen_ajustado_x}" y="{margen_ajustado_y}" '
        f'width="{espacio_util_ancho}" height="{espacio_util_alto}" '
        f'fill="none" stroke="black" stroke-width="{grosor_linea}"/>'
    )

    # Líneas verticales internas
    for i in range(1, columnas):
        x = margen_ajustado_x + i * (ancho_celda + grosor_linea)
        capa_principal.append(
            f'<rect x="{x}" y="{margen_ajustado_y}" width="{grosor_linea}" height="{espacio_util_alto}" fill="black"/>'
        )

    # Líneas horizontales internas
    for j in range(1, filas):
        y = margen_ajustado_y + j * (alto_celda + grosor_linea)
        capa_principal.append(
            f'<rect x="{margen_ajustado_x}" y="{y}" width="{espacio_util_ancho}" height="{grosor_linea}" fill="black"/>'
        )

    # Divisiones horizontales principales (1px de grosor)
    for j in range(filas):
        y = margen_ajustado_y + j * (alto_celda + grosor_linea) + division_superior_ajustada
        capa_principal.append(
            f'<rect x="{margen_ajustado_x}" y="{y}" width="{espacio_util_ancho}" height="1" fill="black"/>'
        )

    # Líneas de referencia continuas por fila (ajustadas proporcionalmente)
    for j in range(filas):
        y_base = margen_ajustado_y + j * (alto_celda + grosor_linea)
        for ref_y in posiciones_ref[1:]:
            if ref_y < alto_celda:
                capa_referencias.append(
                    f'<line x1="{margen_ajustado_x}" y1="{y_base + ref_y}" '
                    f'x2="{margen_ajustado_x + espacio_util_ancho}" y2="{y_base + ref_y}" '
                    'stroke="rgb(100,100,100)" stroke-width="0.5" stroke-dasharray="2,2"/>'
                )

    # Generar SVG
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 {ancho_total} {alto_total}"
     preserveAspectRatio="xMidYMid meet">
     <rect width="100%" height="100%" fill="white"/>
     <!-- Capa de referencias -->
     <g id="referencias">
     {"".join(capa_referencias)}
     </g>
     <!-- Capa principal -->
     <g id="principal">
     {"".join(capa_principal)}
     </g>
</svg>'''

    with open(archivo_salida, "w") as f:
        f.write(svg)

# Generar la matriz
generar_cuadricula_perfecta(
    columnas=8,
    filas=10,
    grosor_linea=2,
    margen=50,
    division_superior=15,
    distancias_px=[12.9, 16.72, 26.67, 15.57],
    archivo_salida="Matrix8x10_2400x4000_perfectMarco1.svg"
)