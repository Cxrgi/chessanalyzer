"""Zeichnet ein Figurenset aus einem Brett-Screenshot nach (Startstellung, 8×8) und speichert es als SVG (viewBox 45).

So entstand das Set „Skizze“ (assets/pieces/skizze). Nur die weißen Figuren werden nachgezeichnet;
die schwarzen entstehen daraus durch Farbtausch (Linien weiß, Flächen schwarz).
Aufruf: pip install potracer; python3 tools/trace-pieces.py screenshot.jpg assets/pieces/skizze 80 0.35 0.15
Brettlage (X0, Y0, SQ) und Feldwahl (PICK) passen zum ursprünglichen Screenshot.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import potrace

SRC, OUT = sys.argv[1], Path(sys.argv[2])
BLACK_T = float(sys.argv[3]) if len(sys.argv) > 3 else 80   # Helligkeit unterhalb = schwarze Fläche
BLUR = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35     # Glättung in Quellpixeln
UP = 10
X0, Y0, SQ = 48, 37, 84.25
# Nur die weißen Figuren werden nachgezeichnet; die schwarzen entstehen daraus (gleiche Form, Farben getauscht)
PICK = {'R': (7, 7), 'N': (7, 1), 'B': (7, 5), 'Q': (7, 3), 'K': (7, 4), 'P': (6, 0)}
THIN = float(sys.argv[5]) if len(sys.argv) > 5 else 0.15   # wie viel feiner die weißen Linien der schwarzen Figuren werden
PAD = 3  # Quellpixel Rand um jedes Feld

img = np.asarray(Image.open(SRC).convert('RGB')).astype(float)
LUM = img @ np.array([0.299, 0.587, 0.114])


def gauss(a, s):
    if s <= 0:
        return a
    r = int(3 * s + 1)
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='edge'), k, 'valid'), 1, a)


def up(a):
    im = Image.fromarray(a.astype(np.float32), mode='F')
    return np.asarray(im.resize((a.shape[1] * UP, a.shape[0] * UP), Image.BICUBIC))


def fill_holes(mask):
    """Alles, was nicht von außen erreichbar ist, gehört zur Figur."""
    h, w = mask.shape
    im = Image.new('L', (w + 2, h + 2), 0)
    im.paste(Image.fromarray((mask * 255).astype(np.uint8)), (1, 1))
    ImageDraw.floodfill(im, (0, 0), 128)
    a = np.asarray(im)[1:-1, 1:-1]
    return a != 128


def trace(mask, ox, oy):
    plist = potrace.Bitmap(~mask).trace(turdsize=int(UP * UP * 0.8), turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                                        alphamax=1.25, opticurve=True, opttolerance=0.4)
    k = 45 / (SQ * UP)
    f = lambda p: f'{(p.x - ox) * k:.2f} {(p.y - oy) * k:.2f}'
    d = []
    for curve in plist:
        d.append('M' + f(curve.start_point))
        for s in curve.segments:
            d.append(('L' + f(s.c) + 'L' + f(s.end_point)) if s.is_corner else ('C' + f(s.c1) + ' ' + f(s.c2) + ' ' + f(s.end_point)))
        d.append('Z')
    return ''.join(d)


OUT.mkdir(parents=True, exist_ok=True)
for name, (r, c) in PICK.items():
    x, y = X0 + c * SQ, Y0 + r * SQ
    x0, y0 = int(np.floor(x)) - PAD, int(np.floor(y)) - PAD
    x1, y1 = int(np.ceil(x + SQ)) + PAD, int(np.ceil(y + SQ)) + PAD
    lum = gauss(LUM[y0:y1, x0:x1], BLUR)
    dark = up(lum) < BLACK_T
    # Nur was innerhalb des Feldes liegt (Nachbarfiguren am Rand ausblenden)
    ix0, iy0 = int(round((x - x0) * UP)) + UP, int(round((y - y0) * UP)) + UP
    ix1, iy1 = int(round((x + SQ - x0) * UP)) - UP, int(round((y + SQ - y0) * UP)) - UP
    keep = np.zeros_like(dark); keep[iy0:iy1, ix0:ix1] = True
    dark &= keep
    body = fill_holes(dark)
    light = body & ~dark
    ox, oy = (x - x0) * UP, (y - y0) * UP
    sil, det = trace(body, ox, oy), trace(light, ox, oy)
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 45 45">'
    white = head + f'<path d="{sil}" fill="#151515" fill-rule="evenodd"/><path d="{det}" fill="#fff" fill-rule="evenodd"/></svg>\n'
    # Schwarz = dieselbe Zeichnung mit vertauschten Farben: Linien weiß, Flächen schwarz.
    # Der schmale Rand um die schwarzen Flächen macht die weißen Linien etwas feiner (wie im Original).
    black = (head + f'<path d="{sil}" fill="#fff" fill-rule="evenodd"/>'
             f'<path d="{det}" fill="#151515" fill-rule="evenodd" stroke="#151515" stroke-width="{THIN}" stroke-linejoin="round"/></svg>\n')
    (OUT / f'w{name}.svg').write_text(white)
    (OUT / f'b{name}.svg').write_text(black)
    print(name, len(white), len(black))
