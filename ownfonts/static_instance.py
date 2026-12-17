"""Convierte una fuente variable en estática (instancia por defecto), en el sitio.

Uso: static_instance.py <archivo.ttf|otf|woff|woff2>

FontForge no abre bien las fuentes variables (falla con «fvar», HVAR, STAT),
así que el editor trabaja con su instancia por defecto. Si la fuente no es
variable, no se toca. Sale con 0 si todo fue bien e imprime «static» o «variable».
"""
import sys

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    font = TTFont(path)
    if 'fvar' not in font:
        print('static')
        return
    location = {axis.axisTag: axis.defaultValue for axis in font['fvar'].axes}
    static = instancer.instantiateVariableFont(font, location, updateFontNames=False)
    for tag in ('STAT', 'DSIG'):
        if tag in static:
            del static[tag]
    static.save(path)
    print('variable')


if __name__ == '__main__':
    main()
