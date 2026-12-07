#!/usr/bin/env python3
"""Programmsymbol von GeoSynthy: kleiner Synthesizer mit Holzwangen,
schwarzer Frontplatte (silberne Regler, ein oranger Schalter) und
Tastatur, auf durchsichtigem Grund. Punkt fuer Punkt in den 16 GEOS-Farben.

Erzeugt GeoSynth/sicon.goh (gross 64x40, normal 48x30, klein 32x20,
Werkzeug 15x15 - alle 4 Bit mit Maske), icon/geosynthy-64x40.pcx zum
Nachbearbeiten im Icon-Editor und icon/vorschau.png.
Aufruf:  python3 make_icon.py"""
import os
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
GEOS = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),
        (170,170,170),(85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),
        (255,85,85),(255,255,85),(255,255,255)]
GEOS[13] = (255, 85, 255)
T = -1
BLACK, BROWN, LGRAY, DGRAY, LRED, WHITE = 0, 6, 7, 8, 12, 15


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            img[y][x] = c


def icon(W, H, w, h):
    """w x h = Groesse des Synthesizers, mittig"""
    img = [[T] * W for _ in range(H)]
    x0 = (W - w) // 2
    y0 = (H - h) // 2
    x1, y1 = x0 + w, y0 + h
    cheek = max(1, w // 20)
    panel_h = round(h * 0.45)
    rail = max(1, h // 14)
    # Holzwangen, Frontplatte, Holzbalken
    rect(img, x0, y0, x1, y1, BROWN)
    rect(img, x0 + cheek, y0, x1 - cheek, y0 + panel_h, BLACK)
    ky = y0 + panel_h + rail
    # Tastatur
    rect(img, x0 + cheek, ky, x1 - cheek, y1, WHITE)
    kw = 3 if w >= 40 else 2
    kx0 = x0 + cheek
    n = 0
    x = kx0
    while x + kw <= x1 - cheek:
        x += kw
        n += 1
        if x < x1 - cheek and kw >= 3:
            for y in range(ky, y1):
                img[y][x - 1] = LGRAY if h >= 24 else img[y][x - 1]
    # schwarze Tasten: Muster 2 + 3 je Oktave
    pat = [1, 1, 0, 1, 1, 1, 0]
    bh = max(1, round((y1 - ky) * 0.58))
    for i in range(n - 1):
        if pat[i % 7]:
            bx = kx0 + (i + 1) * kw - 1
            bwid = 2 if kw >= 3 else 1
            rect(img, bx - (bwid // 2), ky, bx - (bwid // 2) + bwid, ky + bh, BLACK)
    # Regler auf der Frontplatte
    if h >= 18:
        cols = max(4, (w - 2 * cheek) // (6 if w >= 40 else 5))
        rows = 2 if h >= 28 else 1
        sp = (w - 2 * cheek) / cols
        for r in range(rows):
            cy = y0 + round(panel_h * (r + 1) / (rows + 1))
            for k in range(cols):
                cx = x0 + cheek + round(sp * (k + 0.5))
                if w >= 40:
                    rect(img, cx - 1, cy - 1, cx + 1, cy + 1, LGRAY)
                    img[cy - 1][cx - 1] = WHITE
                else:
                    img[cy][cx] = LGRAY
        # oranger Schalter rechts oben
        sx = x1 - cheek - round(sp * 0.5)
        sy = y0 + round(panel_h / (rows + 1))
        rect(img, sx - 1, sy - 1, sx + 1 + (1 if w >= 40 else 0), sy + 1, LRED)
    else:
        for k in range(x0 + cheek + 1, x1 - cheek, 2):
            img[y0 + panel_h // 2][k] = LGRAY
    return img


SIZES = [
    ('SLargeIconMoniker', 'large', 'icon', 64, 40, 52, 34),
    ('SSmallIconMoniker', 'standard', 'icon', 48, 30, 40, 26),
    ('STinyIconMoniker', 'tiny', 'icon', 32, 20, 28, 18),
    ('SMiniIconMoniker', 'tiny', 'tool', 15, 15, 15, 12),
]


def bitmap(img):
    W = len(img[0])
    out = []
    for row in img:
        for x in range(0, W, 8):
            b = 0
            for k in range(8):
                if x + k < W and row[x + k] != T:
                    b |= 0x80 >> k
            out.append(b)
        for x in range(0, W, 2):
            a = max(row[x], 0)
            b = max(row[x + 1], 0) if x + 1 < W else 0
            out.append((a << 4) | b)
    return out


def fmt(d):
    return ',\n'.join('\t\t' + ', '.join('0x%02x' % v for v in d[i:i + 16])
                      for i in range(0, len(d), 16))


def to_image(img, bg):
    W, H = len(img[0]), len(img)
    im = Image.new('RGB', (W, H), bg)
    for y in range(H):
        for x in range(W):
            if img[y][x] != T:
                im.putpixel((x, y), GEOS[img[y][x]])
    return im


parts = ['/* Erzeugt von tools/make_icon.py - GeoSynthy-Symbol (Synthesizer, durchsichtig) */\n\n']
imgs = []
for name, size, style, W, H, w, h in SIZES:
    img = icon(W, H, w, h)
    imgs.append(img)
    d = bitmap(img)
    parts.append('@visMoniker %s = {\n    size = %s;\n    style = %s;\n    aspectRatio = normal;\n'
                 '    color = color4;\n    cachedSize = %d, %d;\n    gstring {\n'
                 '\tGSDrawBitmapAtCP(%d),\n\tBitmap(%d, %d, BMC_UNCOMPACTED, (BMF_4BIT | BMT_MASK)),\n'
                 '%s,\n\tGSEndString()\n    }\n}\n\n' % (name, size, style, W, H, len(d) + 6, W, H, fmt(d)))
with open(os.path.join(here, '..', 'GeoSynth', 'sicon.goh'), 'w') as f:
    f.write(''.join(parts))

pal = Image.new('P', (64, 40))
flat = []
for c in GEOS:
    flat += list(c)
pal.putpalette(flat + [0] * (768 - len(flat)))
pal.putdata([15 if v == T else v for row in imgs[0] for v in row])
pal.save(os.path.join(here, '..', 'icon', 'geosynthy-64x40.pcx'))

row = []
for bg in ((255, 255, 255), (170, 170, 170)):
    ims = [to_image(i, bg).resize((len(i[0]) * 4, len(i) * 4), Image.NEAREST) for i in imgs]
    w = sum(i.width for i in ims) + 20 * len(ims)
    canvas = Image.new('RGB', (w, 170), bg)
    x = 10
    for i in ims:
        canvas.paste(i, (x, 5))
        x += i.width + 20
    row.append(canvas)
prev = Image.new('RGB', (row[0].width, 340))
prev.paste(row[0], (0, 0))
prev.paste(row[1], (0, 170))
prev.save(os.path.join(here, '..', 'icon', 'vorschau.png'))
print('sicon.goh, geosynthy-64x40.pcx und vorschau.png geschrieben')
