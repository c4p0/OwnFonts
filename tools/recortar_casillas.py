from PIL import Image
import os
import argparse

def split_image(image_path, output_folder, cols=8, rows=10):
    try:
        # Abrir la imagen original
        original_image = Image.open(image_path)
        width, height = original_image.size
        
        print(f"Imagen original: {width}x{height} píxeles")
        print(f"Dividiendo en {cols} columnas y {rows} filas...")
        
        # Calcular el ancho y alto de cada segmento
        segment_width = width // cols
        segment_height = height // rows
        
        print(f"Tamaño de cada segmento: {segment_width}x{segment_height} píxeles")
        
        # Crear la carpeta de salida si no existe
        os.makedirs(output_folder, exist_ok=True)
        
        # Dividir y guardar cada segmento
        for row in range(rows):
            for col in range(cols):
                # Calcular las coordenadas del segmento
                left = col * segment_width
                upper = row * segment_height
                right = left + segment_width
                lower = upper + segment_height
                
                # Cortar el segmento
                segment = original_image.crop((left, upper, right, lower))
                
                # Guardar el segmento
                segment_name = f"segment_{row+1:02d}_{col+1:02d}.png"
                segment_path = os.path.join(output_folder, segment_name)
                segment.save(segment_path)
                
                print(f"Guardado: {segment_path}")

    except Exception as e:
        print(f"Error: {e}")
        return False
    
    return True

if __name__ == "__main__":
    # Configurar el parser de argumentos
    parser = argparse.ArgumentParser(description='Dividir una imagen en una matriz de segmentos.')
    parser.add_argument('-i', '--input', required=True, help='Ruta de la imagen de entrada')
    parser.add_argument('-o', '--output', default='segmentos', help='Carpeta de salida (por defecto: segmentos)')
    parser.add_argument('-c', '--cols', type=int, default=8, help='Número de columnas (por defecto: 8)')
    parser.add_argument('-r', '--rows', type=int, default=10, help='Número de filas (por defecto: 10)')
    
    args = parser.parse_args()
    
    print("\nIniciando división de imagen...")
    print(f"Imagen de entrada: {args.input}")
    print(f"Carpeta de salida: {args.output}")
    print(f"Matriz: {args.cols} columnas x {args.rows} filas\n")
    
    # Ejecutar la división
    success = split_image(args.input, args.output, args.cols, args.rows)
    
    if success:
        print("\nProceso completado con éxito!")
    else:
        print("\nError durante el proceso de división")