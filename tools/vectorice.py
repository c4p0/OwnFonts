#!/usr/bin/env python3
import os
import sys
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image
from tqdm import tqdm
import re

def vectorize_with_inkscape(input_path, output_path, threshold=0.5):
    """Vectoriza la imagen usando Inkscape con configuración óptima"""
    try:
        cmd = [
            'inkscape',
            input_path,
            '--export-filename=' + output_path,
            '--export-type=svg',
            '--export-area-drawing',
            '--export-background-opacity=0',
            '--export-plain-svg',
            f'--export-threshold={threshold}',
            '--actions=select-all;path-trace'
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False

def optimize_svg(svg_path, original_size):
    """Optimiza el SVG: escala, unifica trazos y simplifica"""
    try:
        # Obtener dimensiones originales
        orig_width, orig_height = original_size
        
        # Calcular factor de escala
        scale = 1000 / max(orig_width, orig_height)
        new_width = orig_width * scale
        new_height = orig_height * scale
        
        # Parsear SVG
        tree = ET.parse(svg_path)
        root = tree.getroot()
        
        # 1. Unificar todos los paths
        paths = root.findall('.//{http://www.w3.org/2000/svg}path')
        if not paths:
            return False
        
        # Crear un solo path combinado
        combined_d = " ".join(p.get('d', '') for p in paths)
        combined_d = re.sub(r'\s+', ' ', combined_d).strip()
        
        # 2. Simplificar el path (reducir puntos)
        simplified_d = simplify_path(combined_d)
        
        # 3. Crear nuevo SVG optimizado
        for elem in list(root):
            root.remove(elem)
        
        root.set('width', f"{new_width:.2f}")
        root.set('height', f"{new_height:.2f}")
        root.set('viewBox', f"0 0 {new_width:.2f} {new_height:.2f}")
        
        # Añadir path unificado
        ET.SubElement(root, 'path', {
            'd': simplified_d,
            'fill': 'black',
            'stroke': 'none',
            'transform': f'scale({scale:.6f})'
        })
        
        tree.write(svg_path, encoding='utf-8', xml_declaration=True)
        return True
    except Exception as e:
        print(f"Error optimizando SVG: {str(e)}")
        return False

def simplify_path(path_data, tolerance=1.0):
    """Simplifica el path usando el algoritmo de Douglas-Peucker"""
    try:
        # Usar Inkscape para simplificar el path
        temp_svg = "/tmp/temp_simplify.svg"
        with open(temp_svg, 'w') as f:
            f.write(f'<svg><path d="{path_data}"/></svg>')
            
        cmd = [
            'inkscape',
            temp_svg,
            '--export-filename=' + temp_svg,
            '--export-plain-svg',
            '--actions=select-all;path-simplify;export-filename;export-do'
        ]
        subprocess.run(cmd, capture_output=True)
        
        # Leer el path simplificado
        tree = ET.parse(temp_svg)
        simplified = tree.find('.//{http://www.w3.org/2000/svg}path').get('d', '')
        os.unlink(temp_svg)
        return simplified
    except Exception:
        return path_data  # Si falla, devolver el original

def process_image(input_path, output_path, threshold=0.5):
    """Procesa una imagen completa"""
    try:
        # Obtener dimensiones originales
        with Image.open(input_path) as img:
            original_size = img.size
        
        # 1. Vectorización inicial
        if not vectorize_with_inkscape(input_path, output_path, threshold):
            return False
            
        # 2. Optimización avanzada
        if not optimize_svg(output_path, original_size):
            return False
            
        return True
    except Exception as e:
        print(f"Error procesando imagen: {str(e)}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Uso: python3 vectorize_advanced.py <carpeta> [umbral=0.5]")
        sys.exit(1)
    
    folder = sys.argv[1]
    threshold = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    
    if not os.path.isdir(folder):
        print(f"Error: {folder} no es un directorio válido")
        sys.exit(1)
    
    output_folder = os.path.join(folder, "SVG_Advanced")
    os.makedirs(output_folder, exist_ok=True)
    
    images = [f for f in os.listdir(folder) 
             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not images:
        print("No se encontraron imágenes válidas")
        return
    
    success = 0
    for img in tqdm(images, desc="Procesando"):
        input_img = os.path.join(folder, img)
        output_svg = os.path.join(output_folder, os.path.splitext(img)[0] + '.svg')
        
        if process_image(input_img, output_svg, threshold):
            success += 1
        elif os.path.exists(output_svg):
            os.remove(output_svg)
    
    print(f"\nProceso completado: {success}/{len(images)} exitosos")
    print(f"Resultados en: {output_folder}")

if __name__ == "__main__":
    main()
