#!/usr/bin/env python3
import os
import sys
import subprocess
from PIL import Image
import xml.etree.ElementTree as ET

def convert_to_svg(input_path, output_path):
    """Convierte imagen a SVG usando potrace"""
    try:
        # Convertir a BMP temporal
        bmp_path = f"/tmp/{os.path.basename(input_path)}.bmp"
        with Image.open(input_path) as img:
            img.convert('L') \
               .point(lambda x: 0 if x > 128 else 255, mode='1') \
               .save(bmp_path, format='BMP')
        
        # Vectorizar con potrace
        cmd = [
            'potrace',
            bmp_path,
            '-b', 'svg',
            '-o', output_path,
            '--group',
            '--flat',
            '--tight',
            '--alphamax', '1'
        ]
        subprocess.run(cmd, check=True)
        
        # Post-procesamiento
        post_process_svg(output_path, Image.open(input_path).size)
        return True
        
    except Exception as e:
        print(f"Error procesando {input_path}: {str(e)}")
        return False
    finally:
        if os.path.exists(bmp_path):
            os.remove(bmp_path)

def post_process_svg(svg_path, original_size):
    """Optimiza el SVG: escala, colores y estructura"""
    try:
        width, height = original_size
        scale = 1000 / max(width, height)
        
        tree = ET.parse(svg_path)
        root = tree.getroot()
        
        # Actualizar atributos de dimensiones
        root.set('width', f"{width*scale:.2f}px")
        root.set('height', f"{height*scale:.2f}px")
        root.set('viewBox', f"0 0 {width} {height}")
        
        # Unificar todos los paths
        paths = root.findall('.//{http://www.w3.org/2000/svg}path')
        if paths:
            combined_d = " ".join(p.get('d', '') for p in paths)
            
            # Reconstruir SVG limpio
            for elem in list(root):
                root.remove(elem)
            
            group = ET.SubElement(root, 'g', {
                'transform': f'scale({scale})',
                'fill': '#000000',
                'stroke': 'none'
            })
            ET.SubElement(group, 'path', {
                'd': combined_d
            })
        
        tree.write(svg_path, encoding='utf-8', xml_declaration=True)
    except Exception as e:
        print(f"Error optimizando SVG: {str(e)}")

def main():
    if len(sys.argv) < 2:
        print("Uso: python3 img_to_svg.py <directorio_con_imagenes>")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_dir = os.path.join(input_dir, "SVG_Output")
    
    os.makedirs(output_dir, exist_ok=True)
    
    success = 0
    for filename in os.listdir(input_dir):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, f"{os.path.splitext(filename)[0]}.svg")
            
            if convert_to_svg(input_path, output_path):
                success += 1
    
    print(f"\n✅ Conversión completada: {success} imágenes procesadas")
    print(f"📁 SVG guardados en: {output_dir}")

if __name__ == "__main__":
    main()