from PIL import Image
import os

def recortar_casillas(imagen_path, salida_dir="casillas"):
    os.makedirs(salida_dir, exist_ok=True)
    imagen = Image.open(imagen_path)

    # Coordenadas de la matriz (sin márgenes)
    izquierda = 358.11383
    derecha = 2121.88282
    superior = 289.62497
    inferior = 3217.71318

    # Número de casillas
    columnas = 8
    filas = 10

    # Dimensiones fijas para cada casilla (ajustar manualmente si es necesario)
    ancho_casilla = 221  # Aproximación por defecto (220 o 221)
    alto_casilla = 293   # Aproximación por defecto (293)

    # Grosor estimado de líneas (calculado para evitar solapamientos)
    grosor_linea_vertical = (derecha - izquierda - columnas * ancho_casilla) / (columnas - 1)
    grosor_linea_horizontal = (inferior - superior - filas * alto_casilla) / (filas - 1)

    print(f"Ancho casilla: {ancho_casilla}px | Alto casilla: {alto_casilla}px")
    print(f"Grosor línea vertical: {grosor_linea_vertical:.2f}px | Horizontal: {grosor_linea_horizontal:.2f}px")

    for fila in range(filas):
        for columna in range(columnas):
            x_inicio = int(izquierda + columna * (ancho_casilla + grosor_linea_vertical))
            y_inicio = int(superior + fila * (alto_casilla + grosor_linea_horizontal))
            x_fin = x_inicio + ancho_casilla
            y_fin = y_inicio + alto_casilla

            casilla = imagen.crop((x_inicio, y_inicio, x_fin, y_fin))
            nombre_archivo = f"casilla_{fila+1}_{columna+1}.jpg"
            casilla.save(os.path.join(salida_dir, nombre_archivo))

    print(f"Casillas recortadas en '{salida_dir}'.")

if __name__ == "__main__":
    imagen_path = "../images/referencia300dpi.jpg"  # Asegurar que es 2480×3508px
    recortar_casillas(imagen_path)