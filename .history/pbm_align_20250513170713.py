#!/usr/bin/env python3

import cv2
import numpy as np
import argparse
import os
import sys

def detect_and_match_features(img1, img2):
    """Detecta características y encuentra coincidencias entre dos imágenes."""
    detector = cv2.SIFT_create()
    keypoints1, descriptors1 = detector.detectAndCompute(img1, None)
    keypoints2, descriptors2 = detector.detectAndCompute(img2, None)
    matcher = cv2.BFMatcher(cv2.NORM_L2, crossCheck=True)
    matches = matcher.match(descriptors1, descriptors2)
    matches = sorted(matches, key=lambda x: x.distance)
    return keypoints1, keypoints2, matches

def compute_homography(img1, img2):
    """Calcula la homografía entre dos imágenes."""
    keypoints1, keypoints2, matches = detect_and_match_features(img1, img2)
    if len(matches) < 4:
        sys.stderr.write("Error: No se encontraron suficientes coincidencias para calcular la homografía.\n")
        return None
    src_pts = np.float32([keypoints1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([keypoints2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, 5.0)
    return H, mask

def align_images(img1, img2):
    """Alinea img1 con img2 usando homografía."""
    H, mask = compute_homography(img1, img2)
    if H is None:
        sys.stderr.write("Error: No se pudo calcular la homografía.\n")
        return None
    height, width = img2.shape[:2]
    aligned_img = cv2.warpPerspective(img1, H, (width, height))
    return aligned_img

def save_as_pbm(image, filename):
    """Guarda una imagen binaria como PBM (formato binario P4)."""
    height, width = image.shape
    with open(filename, 'wb') as f:
        # Encabezado PBM: 'P4' + ancho + alto (en ASCII)
        header = f"P4\n{width} {height}\n".encode('ascii')
        f.write(header)
        # Datos de píxeles (1 bit por píxel, empaquetados en bytes)
        packed_bits = np.packbits(np.where(image > 0, 0, 1), axis=1)  # PBM usa 1=blanco, 0=negro
        f.write(packed_bits.tobytes())

def main():
    parser = argparse.ArgumentParser(description="Alinea imágenes usando detección de características.")
    parser.add_argument("-i", "--input", required=True, help="Ruta de la imagen de entrada")
    parser.add_argument("-r", "--reference", required=True, help="Ruta de la imagen de referencia")
    parser.add_argument("-o", "--output", required=True, help="Carpeta para guardar las imágenes alineadas (PBM)")
    args = parser.parse_args()
    
    sys.stderr.write("=== Procesamiento iniciado ===\n")
    
    try:
        # Cargar imágenes
        input_img = cv2.imread(args.input, cv2.IMREAD_COLOR)
        ref_img = cv2.imread(args.reference, cv2.IMREAD_COLOR)
        if input_img is None or ref_img is None:
            raise ValueError("Error al cargar las imágenes.")
        
        # Alinear imágenes
        aligned_img = align_images(input_img, ref_img)
        if aligned_img is not None:
            # Convertir a escala de grises
            gray_img = cv2.cvtColor(aligned_img, cv2.COLOR_BGR2GRAY)
            # Umbralizar para obtener imagen binaria (1 bit)
            _, binary_img = cv2.threshold(gray_img, 120, 255, cv2.THRESH_BINARY)
            # Generar nombre de archivo de salida (reemplaza cualquier extensión por .pbm)
            base_name = os.path.basename(args.input)
            file_name_without_ext = os.path.splitext(base_name)[0]
            output_filename = os.path.join(args.output, f"resultado_{file_name_without_ext}.pbm")
            # Guardar como PBM
            save_as_pbm(binary_img, output_filename)
            sys.stderr.write(f"✔ Resultado guardado en {output_filename} (PBM)\n")
        else:
            sys.stderr.write("✖ Error en el alineamiento\n")
    
    except Exception as e:
        sys.stderr.write(f"Error inesperado: {str(e)}\n")

if __name__ == "__main__":
    main()