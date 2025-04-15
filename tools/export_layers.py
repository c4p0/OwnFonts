#!/usr/bin/env python3
import os
import argparse
from lxml import etree

def create_glyphr_compatible_svg(layer, output_path):
    """Crea un SVG optimizado para Glyphr Studio"""
    svg = etree.Element("svg",
        xmlns="http://www.w3.org/2000/svg",
        version="1.1",
        width="1000",
        height="1000",
        viewBox="0 0 1000 1000"
    )
    for path in layer.xpath(".//svg:path", namespaces={"svg": "http://www.w3.org/2000/svg"}):
        new_path = etree.Element("path", {
            "d": path.get("d"),
            "style": "fill:#000000;stroke:none"
        })
        svg.append(new_path)
    with open(output_path, "wb") as f:
        f.write(etree.tostring(svg, pretty_print=True, encoding="utf-8", xml_declaration=True))

def main():
    # Configuración por defecto
    default_input = "/home/user/Pictures/jorgequien/tipografia/JorgeQuien_plumin02.svg"
    default_output = "/home/user/Pictures/jorgequien/tipografia/exportedSVG_plumin/"

    parser = argparse.ArgumentParser(description='Exporta capas de Inkscape a SVG individuales.')
    parser.add_argument('-i', '--input', default=default_input, help='Ruta al SVG de entrada')
    parser.add_argument('-o', '--output', default=default_output, help='Directorio de salida')
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)
    namespaces = {
        "svg": "http://www.w3.org/2000/svg",
        "inkscape": "http://www.inkscape.org/namespaces/inkscape",
        "sodipodi": "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
    }

    try:
        tree = etree.parse(args.input)
        root = tree.getroot()
        layers = root.xpath("//svg:g[@inkscape:groupmode='layer' or @sodipodi:role='layer']", namespaces=namespaces)
        
        for layer in layers:
            layer_name = layer.get("{http://www.inkscape.org/namespaces/inkscape}label")
            if layer_name:
                output_path = os.path.join(args.output, f"{layer_name}.svg")
                create_glyphr_compatible_svg(layer, output_path)
                print(f"Exportado: {layer_name}.svg")
        
        print(f"\n✅ Se exportaron {len(layers)} glifos a:\n{args.output}")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    main()
