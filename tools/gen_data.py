#!/usr/bin/env python3
"""Erzeugt GeoSynth/sdata.goh fuer GeoSynthy (FreeGEOS):

  incTab     Phasenschritt (32 Bit) fuer die Noten 108..119 bei 11025 Hz
  fineTab    2^(k/768) * 32768, k = 0..63 (1/64 Halbton)
  gTab       Filterbeiwert je Viertel-Halbton ab Note 12 (Q15)
  attTab     Anstieg je Block (Q16, 32 Abtastwerte je Block)
  decTab     Beiwert fuer Abfall/Ausklang je Block (Q15)
  glideTab   Beiwert fuer das Gleiten je Block (Q15)
  sinDeg     sin(Grad) * 1024, 0..90
  presetTab  Klaenge (Reihenfolge der Regler wie P_... in geosynth.goc)

Aufruf:  python3 gen_data.py"""
import math, os

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, '..', 'GeoSynth', 'sdata.goh')
RATE = 11025
BLOCK = 32
G_NOTE0 = 12          # erste Note der Filtertabelle
G_N = (112 - G_NOTE0) * 4 + 1

def freq(n):
    return 440.0 * 2 ** ((n - 69) / 12)

inc = [round(freq(108 + i) * 2 ** 32 / RATE) for i in range(12)]
fine = [round(32768 * 2 ** (k / 768)) for k in range(64)]

g = []
for q in range(G_N):
    f = freq(G_NOTE0 + q / 4)
    v = 1 - math.exp(-2 * math.pi * f / RATE)
    g.append(min(round(v * 32768), 29500))

def t_att(v):   # 1 ms .. 10 s
    return 0.001 * 10 ** (v / 25)

def t_dec(v):   # 4 ms .. 28 s
    return 0.004 * 10 ** (v * 0.0385)

def coef(t):
    return max(1, min(32767, round(32768 * (1 - math.exp(-BLOCK * 3 / (t * RATE))))))

att = [min(round(32767 * 65536 * BLOCK / (t_att(v) * RATE)), 32767 * 65536) for v in range(101)]
dec = [coef(t_dec(v)) for v in range(101)]
glide = [32767] + [coef(0.003 * 10 ** (v / 33)) for v in range(1, 101)]
sin_deg = [round(1024 * math.sin(math.radians(d))) for d in range(91)]

# ---------------------------------------------------------------- Klaenge
NAMES = ['tune', 'vol', 'glide', 'modmix', 'oscmod', 'osc3kb',
         'r1', 'w1', 'r2', 'f2', 'w2', 'r3', 'f3', 'w3',
         'v1', 's1', 'v2', 's2', 'v3', 's3', 'noise', 'sn', 'pink',
         'cut', 'emph', 'amt', 'fa', 'fd', 'fs', 'la', 'ld', 'ls',
         'fmod', 'kb1', 'kb2', 'glideon', 'decayon', 'modw']
BASE = dict(tune=50, vol=70, glide=0, modmix=0, oscmod=0, osc3kb=1,
            r1=3, w1=2, r2=3, f2=70, w2=2, r3=3, f3=70, w3=2,
            v1=80, s1=1, v2=0, s2=0, v3=0, s3=0, noise=0, sn=0, pink=0,
            cut=60, emph=10, amt=40, fa=0, fd=40, fs=60, la=0, ld=40, ls=80,
            fmod=0, kb1=0, kb2=0, glideon=0, decayon=0, modw=0)
# Wellenform Osz. 1/2: 0 Dreieck, 1 Haifisch, 2 Saege, 3 Rechteck, 4 breit, 5 schmal
# Wellenform Osz. 3:   0 Dreieck, 1 Saege fallend, 2 Saege, 3 Rechteck, 4 breit, 5 schmal
# Lage: 0 LO, 1 32', 2 16', 3 8', 4 4', 5 2'     Frequenz: 70 = 0, 1 = 1/10 Halbton
PRESETS = [
    ('Grundklang', {}),
    ('Fetter Bass', dict(r1=2, r2=2, f2=71, r3=1, w3=3, v1=90, v2=80, s2=1, v3=60, s3=1,
                         cut=35, emph=30, amt=55, fd=35, fs=20, ld=50, ls=90, kb1=1)),
    ('Funk-Bass', dict(r1=2, w1=3, v1=90, r2=2, w2=5, v2=50, s2=1, cut=25, emph=60, amt=70,
                       fd=28, fs=5, ld=40, ls=70, kb1=1)),
    ('Solo', dict(f2=73, r3=2, w3=3, v1=80, v2=80, s2=1, v3=50, s3=1, cut=50, emph=40, amt=45,
                  fa=5, fd=45, fs=50, la=3, ld=50, ls=90, glide=30, glideon=1, kb1=1, kb2=1)),
    ('Vibrato-Solo', dict(w1=1, f2=72, w2=1, v2=70, s2=1, r3=0, f3=85, w3=0, osc3kb=0, oscmod=1,
                          cut=55, emph=25, amt=35, fa=3, fd=50, fs=60, la=5, ld=50, ls=90,
                          kb1=1, modw=22)),
    ('Bl\\x8aser', dict(f2=71, r3=2, f3=70, v1=85, v2=80, s2=1, v3=40, s3=1, cut=30, emph=15,
                       amt=60, fa=30, fd=50, fs=55, la=25, ld=50, ls=85, kb1=1)),
    ('Fl\\x9ate', dict(w1=0, v1=90, noise=15, sn=1, cut=55, emph=5, amt=20, fa=30, fd=40, fs=80,
                      la=35, ld=40, ls=90, decayon=1, r3=0, f3=88, w3=0, osc3kb=0,
                      oscmod=1, modw=8)),
    ('Glocke', dict(w1=0, r2=5, f2=100, w2=0, v2=60, s2=1, r3=4, f3=77, w3=0, v3=40, s3=1,
                    cut=70, emph=20, amt=20, fd=70, fs=0, ld=75, ls=0, decayon=1, kb1=1, kb2=1)),
    ('Wind', dict(s1=0, noise=90, sn=1, pink=1, cut=40, emph=80, amt=30, fa=70, fd=80, fs=60,
                  la=70, ld=80, ls=90, decayon=1, fmod=1, r3=0, f3=40, w3=0, osc3kb=0, modw=60)),
    ('Sirene', dict(w1=3, r3=0, f3=50, w3=0, osc3kb=0, oscmod=1, modw=100, cut=70, emph=10,
                    amt=0, ls=90)),
    ('Raumschiff', dict(r1=2, r3=0, f3=60, w3=3, osc3kb=0, oscmod=1, fmod=1, modw=40,
                        emph=70, cut=45, amt=20, la=30, ld=70, ls=90, decayon=1)),
    ('Fl\\x8ache', dict(f2=72, r3=4, f3=69, v2=80, s2=1, v3=50, s3=1, cut=45, emph=10, amt=30,
                       fa=55, fd=60, fs=70, la=50, ld=60, ls=90, decayon=1)),
    ('Zwitscher-Bass', dict(r1=2, w1=3, emph=85, cut=20, amt=75, fd=25, fs=0, ld=30, ls=80,
                            glide=15, glideon=1, kb1=1)),
]
for name, d in PRESETS:
    for k in d:
        assert k in BASE, (name, k)


def table(f, ctype, name, vals, per=12, w=6):
    f.write('static const %s %s[%d] = {\n' % (ctype, name, len(vals)))
    for i in range(0, len(vals), per):
        f.write('    ' + ', '.join(('%' + str(w) + 's') % v for v in vals[i:i + per]) + ',\n')
    f.write('};\n\n')


with open(OUT, 'w') as f:
    f.write('/* Erzeugt von tools/gen_data.py - nicht von Hand aendern. */\n\n')
    f.write('#define G_NOTE0 %d\n#define G_N %d\n#define NPRESET %d\n\n' % (G_NOTE0, G_N, len(PRESETS)))
    table(f, 'dword', 'incTab', ['%dUL' % v for v in inc], 4, 12)
    table(f, 'word', 'fineTab', fine, 12, 5)
    table(f, 'word', 'gTab', g, 12, 5)
    table(f, 'dword', 'attTab', ['%dUL' % v for v in att], 6, 12)
    table(f, 'word', 'decTab', dec, 12, 5)
    table(f, 'word', 'glideTab', glide, 12, 5)
    table(f, 'word', 'sinDeg', sin_deg, 12, 5)
    f.write('/* Klaenge: %s */\n' % ' '.join(NAMES))
    f.write('static const byte presetTab[NPRESET][NPAR] = {\n')
    for name, d in PRESETS:
        v = dict(BASE, **d)
        f.write('    { %s },   /* %s */\n' % (', '.join(str(v[n]) for n in NAMES), name.replace('\\x8a', 'ae').replace('\\x9a', 'oe')))
    f.write('};\n')
print('sdata.goh geschrieben (%d Klaenge)' % len(PRESETS))
