#!/usr/bin/env python
"""
Script para Inkscape que importa múltiples archivos SVG
y los coloca en capas con el nombre del archivo original.
Versión corregida con manejo de namespaces y sintaxis.
"""
import os
import inkex
from lxml import etree

class ImportSVGToLayers(inkex.EffectExtension):
    def add_arguments(self, pars):
        pars.add_argument("--input_dir", type=str, help="Directorio con archivos SVG")

    def effect(self):
        # Obtener el directorio desde los argumentos
        input_dir = self.options.input_dir
        
        if not os.path.isdir(input_dir):
            inkex.errormsg(f"El directorio no existe: {input_dir}")
            return

        # Obtener el elemento raíz del documento actual
        svg = self.document.getroot()
        
        # Definir namespaces (necesario para atributos inkscape:)
        ns = {
            'inkscape': 'http://www.inkscape.org/namespaces/inkscape',
            'svg': 'http://www.w3.org/2000/svg'
        }
        
        # Crear un grupo principal para organizar las capas
        main_layer = etree.SubElement(svg, "g", {
            "{http://www.inkscape.org/namespaces/inkscape}label": "SVG Importados",
            "{http://www.inkscape.org/namespaces/inkscape}groupmode": "layer"
        })
        
        # Iterar sobre los archivos SVG en el directorio (CORRECCIÓN: paréntesis balanceados)
        for filename in sorted(os.listdir(input_dir)):
            if filename.lower().endswith(".svg"):
                filepath = os.path.join(input_dir, filename)
                layer_name = os.path.splitext(filename)[0]  # Nombre sin extensión
                
                # Crear una nueva capa
                new_layer = etree.SubElement(
                    main_layer,
                    "g",
                    {
                        "{http://www.inkscape.org/namespaces/inkscape}label": layer_name,
                        "{http://www.inkscape.org/namespaces/inkscape}groupmode": "layer"
                    }
                )
                
                # Importar el SVG
                try:
                    with open(filepath, "rb") as f:
                        svg_content = f.read()
                        imported_svg = etree.fromstring(svg_content)
                        new_layer.append(imported_svg)
                except Exception as e:
                    inkex.errormsg(f"Error al importar {filename}: {str(e)}")

if __name__ == "__main__":
    ImportSVGToLayers().run()
