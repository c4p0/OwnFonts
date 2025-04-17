from PIL import Image
import os
import argparse

def recortar_casillas(imagen_entrada):
    img = Image.open(imagen_entrada)
    
    # --- Bordes de la matriz ---
    izquierdo = 358.11383
    derecho = 2121.88282
    superior = 289.62497
    inferior = 3217.71318

    # --- Dimensiones totales y por casilla ---
    ancho_total = derecho - izquierdo
    alto_total = inferior - superior
    ancho_casilla = ancho_total / 8
    alto_casilla = alto_total / 10

    # --- Crear carpeta de salida ---
    os.makedirs('casillas', exist_ok=True)

    # --- Recortar cada casilla ---
    for fila in range(10):
        for columna in range(8):
            # Calcular coordenadas
            x_inicio = izquierdo + columna * ancho_casilla
            y_inicio = superior + fila * alto_casilla
            x_fin = x_inicio + ancho_casilla
            y_fin = y_inicio + alto_casilla

            # Redondear y recortar
            box = (round(x_inicio), round(y_inicio), round(x_fin), round(y_fin))
            casilla = img.crop(box)
            casilla.save(f'casillas/casilla_{fila+1}_{columna+1}.png')

    print("✓ ¡Casillas recortadas uniformemente en 'casillas/'!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Recorta una matriz en 8x10 casillas sin márgenes.')
    parser.add_argument('-i', '--imagen', required=True, help='Ruta a la imagen de entrada')
    args = parser.parse_args()
    recortar_casillas(args.imagen)