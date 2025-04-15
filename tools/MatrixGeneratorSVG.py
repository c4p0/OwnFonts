def generar_cuadricula_final_px(
    columnas=8,
    filas=10,
    ancho_celda=75,    # px (medida exacta)
    alto_celda=100,    # px (medida exacta)
    grosor_linea=2,    # px
    margen=20,         # px
    division_superior=15,  # px desde el borde superior
    distancias_px=[12.9, 16.72, 26.67, 15.57],  # distancias entre líneas de referencia
    archivo_salida="cuadricula_75x100_perfecta.svg"
):
    # Calcular dimensiones totales
    ancho_total = columnas * ancho_celda + (columnas - 1) * grosor_linea + 2 * margen
    alto_total = filas * alto_celda + (filas - 1) * grosor_linea + 2 * margen
    
    # Calcular posiciones absolutas desde el borde superior
    posiciones_ref = [division_superior]
    for distancia in distancias_px:
        posiciones_ref.append(posiciones_ref[-1] + distancia)
    
    # Capas SVG
    capa_referencias = []
    capa_principal = []
    
    # Marco exterior (grosor igual a las líneas internas)
    capa_principal.append(
        f'<rect x="{margen}" y="{margen}" '
        f'width="{ancho_total - 2*margen}" height="{alto_total - 2*margen}" '
        f'fill="none" stroke="black" stroke-width="{grosor_linea}"/>'
    )
    
    # Líneas verticales internas
    for i in range(1, columnas):
        x = margen + i * (ancho_celda + grosor_linea)
        capa_principal.append(
            f'<rect x="{x}" y="{margen}" width="{grosor_linea}" height="{alto_total - 2*margen}" fill="black"/>'
        )
    
    # Líneas horizontales internas
    for j in range(1, filas):
        y = margen + j * (alto_celda + grosor_linea)
        capa_principal.append(
            f'<rect x="{margen}" y="{y}" width="{ancho_total - 2*margen}" height="{grosor_linea}" fill="black"/>'
        )
    
    # Divisiones horizontales principales (1px de grosor)
    for j in range(filas):
        y = margen + j * (alto_celda + grosor_linea) + division_superior
        capa_principal.append(
            f'<rect x="{margen}" y="{y}" width="{ancho_total - 2*margen}" height="1" fill="black"/>'
        )
    
    # Líneas de referencia continuas por fila (en capa inferior)
    for j in range(filas):
        y_base = margen + j * (alto_celda + grosor_linea)
        
        for ref_y in posiciones_ref[1:]:
            if ref_y < alto_celda:  # Solo si cabe en la celda
                capa_referencias.append(
                    f'<line x1="{margen}" y1="{y_base + ref_y}" '
                    f'x2="{margen + ancho_total - 2*margen}" y2="{y_base + ref_y}" '
                    'stroke="rgb(100,100,100)" stroke-width="0.5" stroke-dasharray="2,2"/>'
                )
    
    # SVG con viewBox y capas ordenadas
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

# Generar la cuadrícula
generar_cuadricula_final_px(
    columnas=8,
    filas=10,
    ancho_celda=75,
    alto_celda=100,
    grosor_linea=2,
    margen=20,
    division_superior=15,
    distancias_px=[12.9, 16.72, 26.67, 15.57],
    archivo_salida="Matrix8x10-cuadricula_75x100.svg"
)