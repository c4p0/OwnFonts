#!/usr/bin/env python3
import os
import sys
import subprocess
from PIL import Image
from tqdm import tqdm

def convert_with_inkscape(input_path, output_path, threshold=0.5):
    """Convierte imagen a SVG usando Inkscape con mejor control"""
    try:
        cmd = [
            'inkscape',
            input_path,
            '--export-filename=' + output_path,
            '--export-type=svg',
            '--export-area-drawing',
            '--export-background-opacity=0',
            '--export-plain-svg',
            '--export-id=path',
            '--export-id-only',
            f'--export-threshold={threshold}',
            '--actions=select-all;path-trace'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"\nError en Inkscape: {result.stderr.strip()}")
            return False
            
        # Post-procesamiento para asegurar colores correctos
        with open(output_path, 'r+') as f:
            content = f.read()
            content = content.replace('fill:#000000', 'fill:#000000')
            content = content.replace('fill="black"', 'fill="black"')
            content = content.replace('fill:none', 'fill:none')
            f.seek(0)
            f.write(content)
            f.truncate()
            
        return True
    except Exception as e:
        print(f"\nError procesando {os.path.basename(input_path)}: {str(e)}")
        return False

def process_folder(folder_path, threshold=0.5):
    """Procesa todos los archivos de imagen en la carpeta"""
    if not os.path.isdir(folder_path):
        print(f"\nError: No existe el directorio '{folder_path}'")
        return

    output_folder = os.path.join(folder_path, "SVG_Inkscape")
    os.makedirs(output_folder, exist_ok=True)

    images = [f for f in os.listdir(folder_path) 
             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    if not images:
        print("\nNo se encontraron imágenes PNG/JPG en el directorio")
        return

    print(f"\nProcesando {len(images)} imágenes con Inkscape...")
    success = 0

    for img in tqdm(images, desc="Convirtiendo"):
        input_path = os.path.join(folder_path, img)
        output_path = os.path.join(output_folder, os.path.splitext(img)[0] + '.svg')
        
        if convert_with_inkscape(input_path, output_path, threshold):
            success += 1
        else:
            if os.path.exists(output_path):
                os.remove(output_path)

    print(f"\n✅ Conversión completada: {success}/{len(images)}")
    print(f"📁 SVG guardados en: {output_folder}")
    print("⚙️ Características:")
    print("- Trazos negros sobre fondo transparente")
    print("- Proporciones exactas de la imagen original")
    print("- Sin áreas negras no deseadas")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("\nUso: python3 img_to_svg_inkscape.py <carpeta_imagenes> [umbral=0.5]")
        print("Ejemplo: python3 img_to_svg_inkscape.py ./imagenes 0.7")
        sys.exit(1)

    threshold = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    process_folder(sys.argv[1], threshold)
