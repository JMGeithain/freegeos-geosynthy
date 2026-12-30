#!/usr/bin/env python3
"""Macht aus GeoSynth/geosynth.goc reines C fuer den Pruefstand."""
import re, os
here = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(here, '..', 'GeoSynth', 'geosynth.goc'), encoding='latin-1').read()

chunks = re.findall(r'@chunk char (\w+)\[\]\s*=\s*((?:"[^"]*"\s*)+);', s)
# Kommentare vor der GEOS-Umwandlung entfernen: spaetere Regex-Ersetzungen
# koennen Kommentargrenzen beseitigen und Kommentartext als Code stehen lassen.
s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
s = re.sub(r'^@include <[^>]*>\n', '', s, flags=re.M)
s = re.sub(r'^@include "datei.goh".*\n', '', s, flags=re.M)     # Attrappe in mock.h
s = re.sub(r'^#include <[^>]*>\n', '', s, flags=re.M)
s = s.replace('@include "sdata.goh"', '#include "../GeoSynth/sdata.goh"')
s = re.sub(r'^@class .*?^@endc;\n', '', s, flags=re.M | re.S)
s = re.sub(r'^@classdecl .*\n', '', s, flags=re.M)
s = re.sub(r'^@start (\w+).*?^@end \1;\n', '', s, flags=re.M | re.S)

MOUSE = 'void %s(sword xPosition, sword yPosition, word inputState, MouseReturnParams *retVal)'
sig = {
    'MSG_VIS_RECALC_SIZE': 'dword %s(void)',
    'MSG_VIS_DRAW': 'void %s(GStateHandle gstate)',
    'MSG_SP_NOTE': 'void %s(word note, word pressed)',
    'MSG_SYN_SET_OCTAVE': 'void %s(WWFixedAsDWord value)',
    'MSG_SYN_SET_HOLD': 'void %s(word selectedBooleans)',
    'MSG_SYN_KEY': 'void %s(word character, word flags, word state)',
    'MSG_META_KBD_CHAR': 'void %s(word character, word flags, word state)',
    'MSG_META_START_SELECT': MOUSE, 'MSG_META_END_SELECT': MOUSE, 'MSG_META_PTR': MOUSE,
    'MSG_GEN_PROCESS_CLOSE_APPLICATION': 'word %s(void)',
}
def meth(m):
    cls, msg = m.group(1), m.group(2)
    name = cls + '_' + msg
    if msg in sig:
        return sig[msg] % name
    if msg.startswith('MSG_SYN_SET') or msg.startswith('MSG_SP_SET'):
        return 'void %s(word selection)' % name
    return 'void %s(void)' % name
s = re.sub(r'^@method (\w+), (\w+)', meth, s, flags=re.M)
s = s.replace('@call SSynth::MSG_VIS_VUP_CREATE_GSTATE()', 'mock_create_gstate()')
s = s.replace('@call self::MSG_VIS_VUP_CREATE_GSTATE()', 'mock_create_gstate()')
s = s.replace('@send process::MSG_SP_NOTE(', 'SProcessClass_MSG_SP_NOTE(')
s = re.sub(r'@(?:call|send)(?:,\s*\w+)?\s+\w+::MSG_\w+\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)', 'mock_noop()', s)
s = s.replace('return @callsuper();', 'return 0;').replace('@callsuper();', '')
s = re.sub(r'@(Str\w+)', r'S_\1', s)
assert '@' not in re.sub(r'/\*.*?\*/', '', s, flags=re.S), [l for l in s.split('\n') if '@' in l and '/*' not in l][:5]

head = ['#include "mock.h"',
        'static struct { struct { sword R_left, R_top; } VI_bounds; } mockSelf, *pself = &mockSelf;']
for n, v in chunks:
    head.append('static const char S_%s[] = %s;' % (n, v))
open(os.path.join(here, 'harness_gen.c'), 'w', encoding='latin-1').write('\n'.join(head) + '\n' + s)
print('harness_gen.c geschrieben')
