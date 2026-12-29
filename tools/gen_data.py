#!/usr/bin/env python3
"""Erzeugt GeoSynth/sdata.goh fuer GeoSynthy (FreeGEOS):

  phaseStepTable     Phasenschritt (32 Bit) fuer die Noten 108..119 bei 11025 Hz
  finePitchTable    2^(k/768) * 32768, k = 0..63 (1/64 Halbton)
  filterCoefficientTable       Filterbeiwert je Viertel-Halbton ab Note 12 (Q15)
  attackTable     Anstieg je Block (Q16, 32 Abtastwerte je Block)
  decayTable     Beiwert fuer Abfall/Ausklang je Block (Q15)
  glideTable   Beiwert fuer das Gleiten je Block (Q15)
  sineDegreesTable     sin(Grad) * 1024, 0..90
  presetSounds  Klaenge (Reihenfolge der Regler wie PARAM_... in geosynth.goc)

Aufruf:  python3 gen_data.py"""
import math, os

here = os.path.dirname(os.path.abspath(__file__))
OUTPUT_PATH = os.path.join(here, '..', 'GeoSynth', 'sdata.goh')
SAMPLE_RATE = 11025
CONTROL_BLOCK = 32
FILTER_TABLE_FIRST_NOTE = 12          # erste Note der Filtertabelle
FILTER_TABLE_COUNT = (112 - FILTER_TABLE_FIRST_NOTE) * 4 + 1

def note_frequency(n):
    return 440.0 * 2 ** ((n - 69) / 12)

phase_steps = [round(note_frequency(108 + i) * 2 ** 32 / SAMPLE_RATE) for i in range(12)]
fine_factors = [round(32768 * 2 ** (k / 768)) for k in range(64)]

filter_coefficients = []
for q in range(FILTER_TABLE_COUNT):
    f = note_frequency(FILTER_TABLE_FIRST_NOTE + q / 4)
    v = 1 - math.exp(-2 * math.pi * f / SAMPLE_RATE)
    filter_coefficients.append(min(round(v * 32768), 29500))

def attack_time(v):   # 1 ms .. 10 s
    return 0.001 * 10 ** (v / 25)

def decay_time(v):   # 4 ms .. 28 s
    return 0.004 * 10 ** (v * 0.0385)

def decay_coefficient(t):
    return max(1, min(32767, round(32768 * (1 - math.exp(-CONTROL_BLOCK * 3 / (t * SAMPLE_RATE))))))

attack_values = [min(round(32767 * 65536 * CONTROL_BLOCK / (attack_time(v) * SAMPLE_RATE)), 32767 * 65536) for v in range(101)]
decay_values = [decay_coefficient(decay_time(v)) for v in range(101)]
glide_values = [32767] + [decay_coefficient(0.003 * 10 ** (v / 33)) for v in range(1, 101)]
sine_values = [round(1024 * math.sin(math.radians(d))) for d in range(91)]

# ---------------------------------------------------------------- Klaenge
NAMES = ['tuning', 'volume', 'glide_time', 'mod_mix', 'osc_modulation', 'osc3_keyboard',
         'osc1_range', 'osc1_waveform', 'osc2_range', 'osc2_detune', 'osc2_waveform', 'osc3_range', 'osc3_detune', 'osc3_waveform',
         'osc1_level', 'osc1_on', 'osc2_level', 'osc2_on', 'osc3_level', 'osc3_on', 'noise_level', 'noise_on', 'pink_noise',
         'filter_cutoff', 'filter_resonance', 'filter_contour', 'filter_attack', 'filter_decay', 'filter_sustain', 'volume_attack', 'volume_decay', 'volume_sustain',
         'filter_modulation', 'keyboard_tracking_1', 'keyboard_tracking_2', 'glide_on', 'decay_on', 'mod_wheel']
BASE = dict(tuning=50, volume=70, glide_time=0, mod_mix=0, osc_modulation=0, osc3_keyboard=1,
            osc1_range=3, osc1_waveform=2, osc2_range=3, osc2_detune=70, osc2_waveform=2, osc3_range=3, osc3_detune=70, osc3_waveform=2,
            osc1_level=80, osc1_on=1, osc2_level=0, osc2_on=0, osc3_level=0, osc3_on=0, noise_level=0, noise_on=0, pink_noise=0,
            filter_cutoff=60, filter_resonance=10, filter_contour=40, filter_attack=0, filter_decay=40, filter_sustain=60, volume_attack=0, volume_decay=40, volume_sustain=80,
            filter_modulation=0, keyboard_tracking_1=0, keyboard_tracking_2=0, glide_on=0, decay_on=0, mod_wheel=0)
# Wellenform Osz. 1/2: 0 Dreieck, 1 Haifisch, 2 Saege, 3 Rechteck, 4 breit, 5 schmal
# Wellenform Osz. 3:   0 Dreieck, 1 Saege fallend, 2 Saege, 3 Rechteck, 4 breit, 5 schmal
# Lage: 0 LO, 1 32', 2 16', 3 8', 4 4', 5 2'     Frequenz: 70 = 0, 1 = 1/10 Halbton
PRESETS = [
    ('Grundklang', {}),
    ('Fetter Bass', dict(osc1_range=2, osc2_range=2, osc2_detune=71, osc3_range=1, osc3_waveform=3, osc1_level=90, osc2_level=80, osc2_on=1, osc3_level=60, osc3_on=1,
                         filter_cutoff=35, filter_resonance=30, filter_contour=55, filter_decay=35, filter_sustain=20, volume_decay=50, volume_sustain=90, keyboard_tracking_1=1)),
    ('Funk-Bass', dict(osc1_range=2, osc1_waveform=3, osc1_level=90, osc2_range=2, osc2_waveform=5, osc2_level=50, osc2_on=1, filter_cutoff=25, filter_resonance=60, filter_contour=70,
                       filter_decay=28, filter_sustain=5, volume_decay=40, volume_sustain=70, keyboard_tracking_1=1)),
    ('Solo', dict(osc2_detune=73, osc3_range=2, osc3_waveform=3, osc1_level=80, osc2_level=80, osc2_on=1, osc3_level=50, osc3_on=1, filter_cutoff=50, filter_resonance=40, filter_contour=45,
                  filter_attack=5, filter_decay=45, filter_sustain=50, volume_attack=3, volume_decay=50, volume_sustain=90, glide_time=30, glide_on=1, keyboard_tracking_1=1, keyboard_tracking_2=1)),
    ('Vibrato-Solo', dict(osc1_waveform=1, osc2_detune=72, osc2_waveform=1, osc2_level=70, osc2_on=1, osc3_range=0, osc3_detune=85, osc3_waveform=0, osc3_keyboard=0, osc_modulation=1,
                          filter_cutoff=55, filter_resonance=25, filter_contour=35, filter_attack=3, filter_decay=50, filter_sustain=60, volume_attack=5, volume_decay=50, volume_sustain=90,
                          keyboard_tracking_1=1, mod_wheel=22)),
    ('Bl\\x8aser', dict(osc2_detune=71, osc3_range=2, osc3_detune=70, osc1_level=85, osc2_level=80, osc2_on=1, osc3_level=40, osc3_on=1, filter_cutoff=30, filter_resonance=15,
                       filter_contour=60, filter_attack=30, filter_decay=50, filter_sustain=55, volume_attack=25, volume_decay=50, volume_sustain=85, keyboard_tracking_1=1)),
    ('Fl\\x9ate', dict(osc1_waveform=0, osc1_level=90, noise_level=15, noise_on=1, filter_cutoff=55, filter_resonance=5, filter_contour=20, filter_attack=30, filter_decay=40, filter_sustain=80,
                      volume_attack=35, volume_decay=40, volume_sustain=90, decay_on=1, osc3_range=0, osc3_detune=88, osc3_waveform=0, osc3_keyboard=0,
                      osc_modulation=1, mod_wheel=8)),
    ('Glocke', dict(osc1_waveform=0, osc2_range=5, osc2_detune=100, osc2_waveform=0, osc2_level=60, osc2_on=1, osc3_range=4, osc3_detune=77, osc3_waveform=0, osc3_level=40, osc3_on=1,
                    filter_cutoff=70, filter_resonance=20, filter_contour=20, filter_decay=70, filter_sustain=0, volume_decay=75, volume_sustain=0, decay_on=1, keyboard_tracking_1=1, keyboard_tracking_2=1)),
    ('Wind', dict(osc1_on=0, noise_level=90, noise_on=1, pink_noise=1, filter_cutoff=40, filter_resonance=80, filter_contour=30, filter_attack=70, filter_decay=80, filter_sustain=60,
                  volume_attack=70, volume_decay=80, volume_sustain=90, decay_on=1, filter_modulation=1, osc3_range=0, osc3_detune=40, osc3_waveform=0, osc3_keyboard=0, mod_wheel=60)),
    ('Sirene', dict(osc1_waveform=3, osc3_range=0, osc3_detune=50, osc3_waveform=0, osc3_keyboard=0, osc_modulation=1, mod_wheel=100, filter_cutoff=70, filter_resonance=10,
                    filter_contour=0, volume_sustain=90)),
    ('Raumschiff', dict(osc1_range=2, osc3_range=0, osc3_detune=60, osc3_waveform=3, osc3_keyboard=0, osc_modulation=1, filter_modulation=1, mod_wheel=40,
                        filter_resonance=70, filter_cutoff=45, filter_contour=20, volume_attack=30, volume_decay=70, volume_sustain=90, decay_on=1)),
    ('Fl\\x8ache', dict(osc2_detune=72, osc3_range=4, osc3_detune=69, osc2_level=80, osc2_on=1, osc3_level=50, osc3_on=1, filter_cutoff=45, filter_resonance=10, filter_contour=30,
                       filter_attack=55, filter_decay=60, filter_sustain=70, volume_attack=50, volume_decay=60, volume_sustain=90, decay_on=1)),
    ('Zwitscher-Bass', dict(osc1_range=2, osc1_waveform=3, filter_resonance=85, filter_cutoff=20, filter_contour=75, filter_decay=25, filter_sustain=0, volume_decay=30, volume_sustain=80,
                            glide_time=15, glide_on=1, keyboard_tracking_1=1)),
]
for name, d in PRESETS:
    for k in d:
        assert k in BASE, (name, k)


def table(f, ctype, name, vals, per=12, w=6):
    f.write('static const %s %s[%d] = {\n' % (ctype, name, len(vals)))
    for i in range(0, len(vals), per):
        f.write('    ' + ', '.join(('%' + str(w) + 's') % v for v in vals[i:i + per]) + ',\n')
    f.write('};\n\n')


with open(OUTPUT_PATH, 'w') as f:
    f.write('/* Erzeugt von tools/gen_data.py - nicht von Hand aendern. */\n\n')
    f.write('#define FILTER_TABLE_FIRST_NOTE %d\n#define FILTER_TABLE_COUNT %d\n#define PRESET_COUNT %d\n\n' % (FILTER_TABLE_FIRST_NOTE, FILTER_TABLE_COUNT, len(PRESETS)))
    table(f, 'dword', 'phaseStepTable', ['%dUL' % v for v in phase_steps], 4, 12)
    table(f, 'word', 'finePitchTable', fine_factors, 12, 5)
    table(f, 'word', 'filterCoefficientTable', filter_coefficients, 12, 5)
    table(f, 'dword', 'attackTable', ['%dUL' % v for v in attack_values], 6, 12)
    table(f, 'word', 'decayTable', decay_values, 12, 5)
    table(f, 'word', 'glideTable', glide_values, 12, 5)
    table(f, 'word', 'sineDegreesTable', sine_values, 12, 5)
    f.write('/* Klaenge: %s */\n' % ' '.join(NAMES))
    f.write('static const byte presetSounds[PRESET_COUNT][PARAM_COUNT] = {\n')
    for name, d in PRESETS:
        v = dict(BASE, **d)
        f.write('    { %s },   /* %s */\n' % (', '.join(str(v[n]) for n in NAMES), name.replace('\\x8a', 'ae').replace('\\x9a', 'oe')))
    f.write('};\n')
print('sdata.goh geschrieben (%d Klaenge)' % len(PRESETS))
