#!/usr/bin/env python3

## script para recortar 80 celdas de una imagen
## requiere opencv y numpy
## sudo apt install python3-numpy
## sudo apt install python3-opencv 

#### by c4p0 


import os
import cv2
import numpy as np
from PIL import Image

def recortar_matriz_imagen(imagen_path, directorio_salida='celdas_recortadas', referencia_svg='referencia.svg'):
    # Crear directorio de salida
    os.makedirs(directorio_salida, exist_ok=True)
    
    # Parámetros basados en el SVG de referencia
    columnas = 8
    filas = 10
    margen = 20
    grosor_linea = 2
    ancho_celda = 75
    alto_celda = 100
    
    # Calcular dimensiones totales esperadas
    ancho_total = columnas * ancho_celda + (columnas - 1) * grosor_linea + 2 * margen
    alto_total = filas * alto_celda + (filas - 1) * grosor_linea + 2 * margen
    
    # Cargar la imagen
    imagen = cv2.imread(imagen_path)
    if imagen is None:
        raise ValueError("No se pudo cargar la imagen. Verifica la ruta.")
    
    # Convertir a escala de grises para procesamiento
    gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
    
    # 1. Detección de esquinas (marcas de referencia)
    # Umbral adaptativo para encontrar áreas oscuras (marcas)
    _, thresh = cv2.threshold(gris, 100, 255, cv2.THRESH_BINARY_INV)
    
    # Encontrar contornos
    contornos, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filtrar contornos por área (para encontrar solo las marcas grandes)
    marcas = []
    for cnt in contornos:
        area = cv2.contourArea(cnt)
        if area > 100:  # Ajustar según el tamaño de las marcas
            marcas.append(cnt)
    
    if len(marcas) < 4:
        print("Advertencia: No se detectaron las 4 marcas de esquina. Usando dimensiones predeterminadas.")
        # Usar recorte basado en proporciones si no se detectan marcas
        esquinas = {
            'superior_izquierda': (margen, margen),
            'superior_derecha': (margen + columnas * (ancho_celda + grosor_linea) - grosor_linea, margen),
            'inferior_izquierda': (margen, margen + filas * (alto_celda + grosor_linea) - grosor_linea),
            'inferior_derecha': (margen + columnas * (ancho_celda + grosor_linea) - grosor_linea, 
                                margen + filas * (alto_celda + grosor_linea) - grosor_linea)
        }
    else:
        # Ordenar las marcas para identificar esquinas
        marcas_ordenadas = sorted(marcas, key=lambda c: cv2.boundingRect(c)[0] + cv2.boundingRect(c)[1])
        esquinas = {
            'superior_izquierda': tuple(cv2.boundingRect(marcas_ordenadas[0])[0:2]),
            'superior_derecha': tuple(cv2.boundingRect(marcas_ordenadas[1])[0:2]),
            'inferior_izquierda': tuple(cv2.boundingRect(marcas_ordenadas[2])[0:2]),
            'inferior_derecha': tuple(cv2.boundingRect(marcas_ordenadas[3])[0:2])
        }
    
    # 2. Recortar cada celda
    for fila in range(filas):
        for columna in range(columnas):
            # Calcular coordenadas basadas en las marcas detectadas o en las proporciones
            if len(marcas) >= 4:
                # Usar homografía para transformación precisa si se detectaron marcas
                pts_src = np.array([
                    esquinas['superior_izquierda'],
                    esquinas['superior_derecha'],
                    esquinas['inferior_derecha'],
                    esquinas['inferior_izquierda']
                ], dtype=np.float32)
                
                pts_dst = np.array([
                    [margen, margen],
                    [margen + columnas * (ancho_celda + grosor_linea) - grosor_linea, margen],
                    [margen + columnas * (ancho_celda + grosor_linea) - grosor_linea, 
                     margen + filas * (alto_celda + grosor_linea) - grosor_linea],
                    [margen, margen + filas * (alto_celda + grosor_linea) - grosor_linea]
                ], dtype=np.float32)
                
                h, _ = cv2.findHomography(pts_src, pts_dst)
                imagen_transformada = cv2.warpPerspective(imagen, h, (int(ancho_total), int(alto_total)))
                
                x = margen + columna * (ancho_celda + grosor_linea)
                y = margen + fila * (alto_celda + grosor_linea)
                celda = imagen_transformada[int(y):int(y+alto_celda), int(x):int(x+ancho_celda)]
            else:
                # Recorte simple basado en proporciones (si no se detectan marcas)
                relacion_ancho = imagen.shape[1] / ancho_total
                relacion_alto = imagen.shape[0] / alto_total
                
                x = int((margen + columna * (ancho_celda + grosor_linea)) * relacion_ancho)
                y = int((margen + fila * (alto_celda + grosor_linea)) * relacion_alto)
                ancho = int(ancho_celda * relacion_ancho)
                alto = int(alto_celda * relacion_alto)
                
                celda = imagen[y:y+alto, x:x+ancho]
            
            # Guardar la celda recortada
            nombre_archivo = f"celda_{fila+1}_{columna+1}.png"
            ruta_completa = os.path.join(directorio_salida, nombre_archivo)
            cv2.imwrite(ruta_completa, celda)
    
    print(f"Se han generado {columnas * filas} archivos en el directorio '{directorio_salida}'")

# Ejemplo de uso
recortar_matriz_imagen('../images/referencia.jpg')  # Cambiar por tu archivo JPG/PNG
