"""Graba en una fuente compartida la licencia libre que eligió su autor.

Uso: license_mark.py [--keep-copyright] <ofl|cc0|cc-by|apache> <autor> <archivo.ttf|otf|woff2>...

--keep-copyright: versión modificada de una fuente libre. Se antepone el aviso
de quien la modificó y se conserva el copyright de la original, como exigen la
OFL y la licencia Apache.

Escribe en la tabla «name» el aviso de copyright (ID 0), la descripción de la
licencia (ID 13) y su URL (ID 14), en los registros de Windows y de Mac. Así la
licencia viaja con el archivo, como pide la OFL. No toca la marca de OwnFonts.
"""
import datetime
import sys

from fontTools.ttLib import TTFont

LICENSES = {
    'ofl': ('This Font Software is licensed under the SIL Open Font License, Version 1.1. '
            'This license is available with a FAQ at: https://openfontlicense.org',
            'https://openfontlicense.org'),
    'cc0': ('To the extent possible under law, the author has waived all copyright and related or '
            'neighboring rights to this font (CC0 1.0 Universal).',
            'https://creativecommons.org/publicdomain/zero/1.0/'),
    'cc-by': ('This font is licensed under the Creative Commons Attribution 4.0 International '
              'License (CC BY 4.0).',
              'https://creativecommons.org/licenses/by/4.0/'),
    'apache': ('Licensed under the Apache License, Version 2.0. '
               'You may obtain a copy of the License at http://www.apache.org/licenses/LICENSE-2.0',
               'https://www.apache.org/licenses/LICENSE-2.0'),
}


def copyright_line(key, author):
    year = datetime.date.today().year
    if key == 'cc0':
        return f'Dedicated to the public domain by {author} ({year}), CC0 1.0'
    return f'Copyright (c) {year} {author}'


def mark(path, key, author, keep_copyright=False):
    description, url = LICENSES[key]
    font = TTFont(path)
    name = font['name']
    line = copyright_line(key, author)
    if keep_copyright:
        original = name.getDebugName(0)
        # Volver a grabar el mismo archivo no repite el aviso (pero se conserva
        # la cadena de autores si la original ya era una versión modificada)
        prefix = f'{line} (modifications). '
        while original and original.startswith(prefix):
            original = original[len(prefix):]
        if original:
            line = f'{line} (modifications). {original}'
    texts = {0: line, 13: description, 14: url}
    for name_id, text in texts.items():
        name.setName(text, name_id, 3, 1, 0x409)
        name.setName(text, name_id, 1, 0, 0)
    font.save(path)


def main():
    args = sys.argv[1:]
    keep = bool(args) and args[0] == '--keep-copyright'
    if keep:
        args = args[1:]
    if len(args) < 3 or args[0] not in LICENSES:
        sys.exit(__doc__)
    key, author = args[0], args[1].strip()[:100] or 'the author'
    for path in args[2:]:
        mark(path, key, author, keep)


if __name__ == '__main__':
    main()
