#!/usr/bin/env python3
"""Escritura principal de una fuente (latino, griego, cirilico, japones, coreano, chino).

Uso: font_script.py <fuente .ttf/.otf/.woff/.woff2/.sfd>
Imprime el nombre de la escritura. Sirve para elegir el texto de muestra del editor.
"""
import re
import sys


def codepoints(path):
    if path.lower().endswith('.sfd'):
        with open(path, encoding='utf-8', errors='replace') as f:
            return {int(m.group(1)) for m in re.finditer(r'^Encoding: \d+ (\d+) ', f.read(), re.M)
                    if int(m.group(1)) > 0}
    from fontTools.ttLib import TTFont
    return set(TTFont(path, lazy=True).getBestCmap() or {})


def script_of(cps):
    count = lambda *ranges: sum(1 for c in cps if any(a <= c <= b for a, b in ranges))
    latin = count((0x41, 0x5A), (0x61, 0x7A))
    if count((0xAC00, 0xD7A3)) >= 100:
        return 'coreano'
    if count((0x3041, 0x30FF)) >= 60:
        return 'japones'
    if count((0x4E00, 0x9FFF)) >= 500:
        return 'chino'
    # Griego y cirílico: solo si la fuente no tiene el alfabeto latino completo
    if latin < 40:
        greek, cyr = count((0x391, 0x3C9)), count((0x410, 0x44F))
        if max(greek, cyr) >= 30:
            return 'griego' if greek >= cyr else 'cirilico'
    return 'latino'


if __name__ == '__main__':
    try:
        print(script_of(codepoints(sys.argv[1])))
    except Exception:
        print('latino')
