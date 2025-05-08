#!/usr/bin/env python3

## script para igualar rotacion, escala y perspectiva de foto respecto a referencia.jpg
## requiere opencv y numpy
## sudo apt install python3-numpy
## sudo apt install python3-opencv 
##### uso: python3 align_markers.py --input imagen.jpg --reference referencia.jpg  --output salida.jpg
#### by c4p0 

import cv2
import numpy as np
import argparse

def detect_and_match_features(img1, img2):
    """Detecta características y encuentra coincidencias entre dos imágenes."""
    # Crear el detector de características (SIFT o ORB)
    detector = cv2.SIFT_create()  # Cambiar a cv2.ORB_create() si SIFT no está disponible
    
    # Detectar puntos clave y descriptores
    keypoints1, descriptors1 = detector.detectAndCompute(img1, None)
    keypoints2, descriptors2 = detector.detectAndCompute(img2, None)
    
    # Crear el emparejador de características
    matcher = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True)
    matches = matcher.match(descriptors1, descriptors2)
    
    # Ordenar las coincidencias por distancia (mejores coincidencias primero)
    matches = sorted(matches, key=lambda x: x.distance)
    
    return keypoints1, keypoints2, matches

def compute_homography(img1, img2):
    """Calcula la homografía entre dos imágenes usando coincidencias de características."""
    keypoints1, keypoints2, matches = detect_and_match_features(img1, img2)
    
    if len(matches) < 4:
        print("Error: No se encontraron suficientes coincidencias para calcular la homografía.")
        return None
    
    # Extraer los puntos correspondientes
    src_pts = np.float32([keypoints1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([keypoints2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
    
    # Calcular la homografía usando RANSAC
    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    return H, mask

def align_images(img1, img2):
    """Alinea img1 con img2 usando la homografía calculada."""
    H, mask = compute_homography(img1, img2)
    if H is None:
        print("Error: No se pudo calcular la homografía.")
        return None
    
    # Aplicar la transformación de perspectiva
    height, width = img2.shape[:2]
    aligned_img = cv2.warpPerspective(img1, H, (width, height))
    return aligned_img

def main():
    parser = argparse.ArgumentParser(description="Alinea imágenes usando detección de características.")
    parser.add_argument("-i", "--input", required=True, help="Ruta de la imagen de entrada")
    parser.add_argument("-r", "--reference", required=True, help="Ruta de la imagen de referencia")
    parser.add_argument("-o", "--output", default="resultado.jpg", help="Ruta para guardar la imagen alineada")
    args = parser.parse_args()
    
    print("=== Procesamiento iniciado ===")
    
    try:
        # Cargar imágenes
        input_img = cv2.imread(args.input, cv2.IMREAD_COLOR)
        ref_img = cv2.imread(args.reference, cv2.IMREAD_COLOR)
        if input_img is None:
            raise ValueError(f"No se pudo cargar la imagen de entrada: {args.input}")
        if ref_img is None:
            raise ValueError(f"No se pudo cargar la imagen de referencia: {args.reference}")
        
        # Alinear imágenes
        aligned_img = align_images(input_img, ref_img)
        if aligned_img is not None:
            cv2.imwrite(args.output, aligned_img)
            print(f"✔ Resultado guardado en {args.output}")
        else:
            print("✖ Error en el alineamiento")
    
    except Exception as e:
        print(f"Error inesperado: {str(e)}")

if __name__ == "__main__":
    main()