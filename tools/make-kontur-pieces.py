#!/usr/bin/env python3
"""Erzeugt das eigene Figurenset „Kontur“ (assets/pieces/kontur/*.svg).

Kräftige, runde Konturen, langgezogener Springerkopf, Kugelkrone mit Band.
Alle Formen sind hier von Hand als Vektorpfade beschrieben (Raster 45 × 45, wie bei den Lichess-Sets),
damit die Figuren in jeder Größe gestochen scharf bleiben.
Aufruf: python3 tools/make-kontur-pieces.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'assets' / 'pieces' / 'kontur'

# Sockel und Rock, die mehrere Figuren teilen
BASE = '<rect x="10.5" y="35" width="24" height="5" rx="2.4"/>'
SKIRT = '<path d="M14.6 35.2C15.6 31.6 16 28.8 16 26.6H29C29 28.8 29.4 31.6 30.4 35.2Z"/>'
BAND = '<rect x="14.2" y="22.6" width="16.6" height="4.6" rx="1.6"/>'
BAND_MARKS = 'M17.6 24.9H19.4M25.6 24.9H27.4M22.5 23.8V26M21.4 24.9H23.6'

PIECES = {
    'P': {
        'shape': '<circle cx="22.5" cy="13.6" r="5.2"/>'
                 '<path d="M19.4 19.6H25.6C25.6 25 30.4 29.4 30.4 35.2H14.6C14.6 29.4 19.4 25 19.4 19.6Z"/>'
                 '<rect x="17.4" y="18.2" width="10.2" height="3.4" rx="1.7"/>'
                 '<rect x="12" y="35" width="21" height="5" rx="2.4"/>',
        'detail': '',
    },
    'R': {
        'shape': BASE +
                 '<path d="M15 35.2L16.4 20.4H28.6L30 35.2Z"/>'
                 '<path d="M13 8.6H17.4V11.8H20.3V8.6H24.7V11.8H27.6V8.6H32V19.4C32 20.3 31.3 21 30.4 21H14.6C13.7 21 13 20.3 13 19.4Z"/>',
        'detail': 'M14.4 16.2H30.6M16.6 31.4H28.4',
    },
    'B': {
        'shape': BASE +
                 '<path d="M18.4 30.2C18.2 32.6 16 34.2 13.6 35.2H31.4C29 34.2 26.8 32.6 26.6 30.2Z"/>'
                 '<rect x="16.2" y="27.4" width="12.6" height="3.6" rx="1.8"/>'
                 '<path d="M22.5 8.8C17.6 12.8 15.6 17.6 16.2 22.4C16.6 25.8 19.2 27.8 22.5 27.8C25.8 27.8 28.4 25.8 28.8 22.4C29.4 17.6 27.4 12.8 22.5 8.8Z"/>'
                 '<circle cx="22.5" cy="6.6" r="2.3"/>',
        'detail': 'M22.5 15.2V22.4M19.4 18.6H25.6',
    },
    'N': {
        # Kopf mit langer, flacher Schnauze nach links, Hals nach rechts unten
        'shape': BASE +
                 '<path d="M30.8 35.2C31.4 28 33.8 21 31 14.8C29.4 11.4 26.4 9.6 22.4 9.6L21.2 6.2C20.6 5.3 19.5 5.6 19.2 6.6L18.4 9.8'
                 'C14 10.2 8.4 10.8 5.4 11.6C3.4 12.2 2.8 15.6 4.2 17.2C5 18.2 6.4 18.6 8 18.4L16.4 18'
                 'C18.6 17.9 19.8 19.4 19.4 21.8C18.6 26.4 15.4 30.4 15 35.2Z"/>',
        'detail': 'M27.8 14.2C29.8 19.4 29.8 25.6 28.6 31.6M4.6 15.4H8.8',
        'dx': 1.4,  # lange Schnauze: etwas nach rechts, damit sie nicht am Feldrand klebt
        'eye': (17, 12.8),
        'nostril': (6.4, 13.6),
    },
    'Q': {
        'shape': BASE + SKIRT + BAND +
                 '<path d="M14.2 22.8L10.4 12.6L15.6 17.6L17 9.6L20.6 16.4L22.5 8L24.4 16.4L28 9.6L29.4 17.6L34.6 12.6L30.8 22.8Z"/>'
                 '<circle cx="10.2" cy="11.6" r="2"/><circle cx="16.8" cy="8.6" r="2"/><circle cx="22.5" cy="6.8" r="2.1"/>'
                 '<circle cx="28.2" cy="8.6" r="2"/><circle cx="34.8" cy="11.6" r="2"/>',
        'detail': BAND_MARKS,
    },
    'K': {
        'shape': BASE + SKIRT + BAND +
                 '<path d="M14.6 22.8C10.2 20.8 9.2 15.2 12.6 13.2C15.6 11.4 19.6 13 22.5 16.4C25.4 13 29.4 11.4 32.4 13.2C35.8 15.2 34.8 20.8 30.4 22.8Z"/>'
                 '<path d="M21.4 4.6H23.6V7.4H26.2V9.6H23.6V13.6H21.4V9.6H18.8V7.4H21.4Z"/>',
        'detail': BAND_MARKS + 'M22.5 16.6V22.4',
    },
}

INK = '#141414'


def svg(color, piece):
    p = PIECES[piece]
    white = color == 'w'
    fill = 'url(#g)' if white else 'url(#d)'
    line = INK if white else '#f4f4f4'
    grad = ('<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e4e4e4"/></linearGradient>'
            if white else
            '<linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a3a3a"/><stop offset="1" stop-color="#161616"/></linearGradient>')
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 45 45"><defs>{grad}<g id="s">{p["shape"]}</g></defs>',
             f'<g transform="translate({22.5 + p.get("dx", 0)} 40) scale(1.08) translate(-22.5 -40)">']
    if not white:
        # heller Rand, damit schwarze Figuren auch auf dunklen Feldern klar abgesetzt sind
        parts.append('<use href="#s" fill="none" stroke="#f4f4f4" stroke-width="3.4" stroke-linejoin="round"/>')
    parts.append(f'<use href="#s" fill="{fill}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')
    if p['detail']:
        parts.append(f'<path d="{p["detail"]}" fill="none" stroke="{line}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>')
    if 'eye' in p:
        x, y = p['eye']
        parts.append(f'<ellipse cx="{x}" cy="{y}" rx="1.25" ry="1.05" fill="{line}"/>')
        x, y = p['nostril']
        parts.append(f'<circle cx="{x}" cy="{y}" r="0.75" fill="{line}"/>')
    parts.append('</g></svg>')
    return ''.join(parts) + '\n'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for color in 'wb':
        for piece in PIECES:
            (OUT / f'{color}{piece}.svg').write_text(svg(color, piece))
    print(f'12 Figuren nach {OUT} geschrieben')


if __name__ == '__main__':
    main()
