"""Marca de origen de las fuentes generadas con OwnFonts.

OwnFonts - tipografías hechas a mano, de c4p0 (https://github.com/c4p0/OwnFonts).
Huella de la obra: ownfonts-c4p0-f057ced487ad12da

Cada fuente lleva en su tabla «name» quién la fabricó (OwnFonts), dónde está el
código y desde qué sitio se generó. La licencia exige conservar esta marca
(término adicional según la sección 7(b) de la AGPL; ver LICENSING.md).
Las fuentes son de quien las dibuja: la marca no reclama derechos sobre ellas.
"""
import os
import socket
from urllib.parse import urlparse

SOURCE_URL = 'https://github.com/c4p0/OwnFonts'
FINGERPRINT = 'ownfonts-c4p0-f057ced487ad12da'
LANG = 'English (US)'


def site_url():
    """URL pública del sitio que genera la fuente (OWNFONTS_SITE_URL, PUBLIC_URL o el nombre del equipo)."""
    url = (os.environ.get('OWNFONTS_SITE_URL') or os.environ.get('PUBLIC_URL') or '').strip().rstrip('/')
    return url or f'http://{socket.getfqdn()}'


def site_host():
    return urlparse(site_url()).netloc or site_url()


def stamp(font):
    """Escribe la marca de OwnFonts en una fuente de FontForge (antes de generarla)."""
    url = site_url()
    mark = {
        'Manufacturer': 'OwnFonts',
        'Vendor URL': url,
        'Descriptor': f'Created with OwnFonts ({SOURCE_URL}) at {url} [{FINGERPRINT}]',
    }
    names = [n for n in font.sfnt_names if not (n[0] == LANG and n[1] in mark)]
    names += [(LANG, k, v) for k, v in mark.items()]
    font.sfnt_names = tuple(names)
    font.os2_vendor = 'OWNF'
