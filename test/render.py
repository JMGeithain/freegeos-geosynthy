#!/usr/bin/env python3
"""Malt die Zeichenprotokolle des Pruefstands von GeoSynthy (out/*.log) als PNG."""
import glob, os
from PIL import Image, ImageDraw, ImageFont
GEOS = [(0,0,0),(0,0,170),(0,170,0),(0,170,170),(170,0,0),(170,0,170),(170,85,0),
        (170,170,170),(85,85,85),(85,85,255),(85,255,85),(85,255,255),(255,85,85),
        (255,85,255),(255,255,85),(255,255,255)]
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FN = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
GEOSCH = {0x80: 'Ä', 0x85: 'Ö', 0x86: 'Ü', 0x8a: 'ä', 0x9a: 'ö', 0x9f: 'ü', 0xa7: 'ß'}
def col(a):
    f, r, g, b = map(int, a)
    return GEOS[r] if f == 0 else (r, g, b)
for path in sorted(glob.glob(os.path.join(os.path.dirname(__file__) or '.', 'out', '*.log'))):
    lines = open(path, encoding='latin-1').read().split('\n')
    k = 1.0
    for l in lines:
        if l.startswith('SCALE '): k = int(l.split()[1]) / 65536.0
    W, H = round(616 * k), round(352 * k)
    im = Image.new('RGB', (W, H), GEOS[0]); d = ImageDraw.Draw(im)
    def S(v): return [round(int(x) * k) for x in v]
    area = line = text = (0, 0, 0); lw = 1; size = 12; bold = False
    for l in lines:
        if not l: continue
        p = l.split(); c = p[0]; a = p[1:]
        if c == 'AREA': area = col(a)
        elif c == 'LCOL': line = col(a)
        elif c == 'TCOL': text = col(a)
        elif c == 'LW': lw = max(1, round(int(a[0]) * k))
        elif c == 'FONT': size = int(a[0])
        elif c == 'STYLE': bold = (int(a[0]) & 0x20) != 0
        elif c == 'FRECT': x0,y0,x1,y1 = S(a); d.rectangle([x0,y0,x1-1,y1-1], fill=area)
        elif c == 'FRR': x0,y0,x1,y1,r = map(int,a); d.rounded_rectangle([x0,y0,x1-1,y1-1], r, fill=area)
        elif c == 'DRR': x0,y0,x1,y1,r = map(int,a); d.rounded_rectangle([x0,y0,x1,y1], r, outline=line)
        elif c == 'FELL': x0,y0,x1,y1 = S(a); d.ellipse([x0,y0,x1-1,y1-1], fill=area)
        elif c == 'DRECT': x0,y0,x1,y1 = S(a); d.rectangle([x0,y0,x1,y1], outline=line)
        elif c == 'DELL': x0,y0,x1,y1 = S(a); d.ellipse([x0,y0,x1,y1], outline=line)
        elif c == 'LINE': x0,y0,x1,y1 = S(a); d.line([x0,y0,x1,y1], fill=line, width=lw)
        elif c in ('FPOLY', 'DPOLY'):
            n = int(a[0]); pts = [(int(a[1+2*i]), int(a[2+2*i])) for i in range(n)]
            if c == 'FPOLY': d.polygon(pts, fill=area)
            else: d.polygon(pts, outline=line)
        elif c == 'TEXT':
            x, y = S(a[:2]); s = l.split(' ', 3)[3]
            f = ImageFont.truetype(FB if bold else FN, max(6, int(size * k * 0.92)))
            d.text((x, y), s.translate(GEOSCH), font=f, fill=text)
    out = path[:-4] + '.png'
    (im if k > 1 else im.resize((1232, 704), Image.NEAREST)).save(out)
    print(out)
