/* Pruefstand fuer GeoSynthy: Tonhoehe, Zeitablauf, Klaenge, Bedienung, Bilder */
#include <math.h>
#include <stdlib.h>
#include "harness_gen.c"

FILE *LOG;
dword mockTime = 1000;
unsigned char capBuf[11025 * 120];
long capN, capMax = sizeof capBuf;
static int fails;

#define CHECK(c, ...) do { if (!(c)) { fails++; printf("FEHLER: "); printf(__VA_ARGS__); printf("\n"); } } while (0)

static void snap(const char *name)
{
    char p[256];
    sprintf(p, "out/%s.log", name);
    LOG = fopen(p, "w");
    SSynthClass_MSG_VIS_DRAW(1);
    fclose(LOG);
    LOG = fopen("/dev/null", "w");
}

/* Zeit laufen lassen: je Tick den Pumpen-Zeitgeber ausloesen */
static void run(dword ticks)
{
    dword i;
    for (i = 0; i < ticks; i++) {
        mockTime++;
        if (timerPending) SProcessClass_MSG_SP_PUMP();
    }
}

static void wav(const char *name, long from, long to)
{
    char p[256];
    FILE *f;
    long n = to - from;
    unsigned int v;
    sprintf(p, "out/%s.wav", name);
    f = fopen(p, "wb");
    fwrite("RIFF", 1, 4, f); v = 36 + n; fwrite(&v, 4, 1, f);
    fwrite("WAVEfmt ", 1, 8, f); v = 16; fwrite(&v, 4, 1, f);
    { unsigned short a[2] = { 1, 1 }; fwrite(a, 2, 2, f); }
    v = 11025; fwrite(&v, 4, 1, f); fwrite(&v, 4, 1, f);
    { unsigned short a[2] = { 1, 8 }; fwrite(a, 2, 2, f); }
    fwrite("data", 1, 4, f); v = n; fwrite(&v, 4, 1, f);
    fwrite(capBuf + from, 1, n, f);
    fclose(f);
}

/* Grundfrequenz ueber Autokorrelation (50..2000 Hz) */
static double pitch(long from, long to)
{
    long n = to - from, lag, i, best = 0;
    double bestv = -1e30, mean = 0;
    for (i = from; i < to; i++) mean += capBuf[i];
    mean /= n;
    for (lag = 5; lag < 221; lag++) {
        double s = 0;
        for (i = from; i + lag < to; i++) s += (capBuf[i] - mean) * (capBuf[i + lag] - mean);
        s /= (n - lag);
        if (s > bestv * 1.02) { bestv = s; best = lag; }
    }
    /* Feinabgleich: Parabel um das Maximum */
    {
        double y0 = 0, y1 = 0, y2 = 0;
        for (i = from; i + best + 1 < to; i++) {
            y0 += (capBuf[i] - mean) * (capBuf[i + best - 1] - mean);
            y1 += (capBuf[i] - mean) * (capBuf[i + best] - mean);
            y2 += (capBuf[i] - mean) * (capBuf[i + best + 1] - mean);
        }
        double d = (y0 - y2) / (2 * (y0 - 2 * y1 + y2));
        return 11025.0 / (best + d);
    }
}

/* Frequenz ueber steigende Durchgaenge durch die Mitte (mit Hysterese) */
static double xpitch(long from, long to)
{
    long k, c = 0, first = -1, last = 0;
    double mean = 0;
    int armed = 0;
    for (k = from; k < to; k++) mean += capBuf[k];
    mean /= (to - from);
    for (k = from; k < to; k++) {
        if (capBuf[k] < mean - 4) armed = 1;
        else if (armed && capBuf[k] >= mean) { armed = 0; c++; if (first < 0) first = k; last = k; }
    }
    return c > 1 ? 11025.0 * (c - 1) / (last - first) : 0;
}

static double rms(long from, long to)
{
    double s = 0;
    long i;
    for (i = from; i < to; i++) s += (capBuf[i] - 128.0) * (capBuf[i] - 128.0);
    return sqrt(s / (to - from));
}

static long clipped(long from, long to)
{
    long i, c = 0;
    for (i = from; i < to; i++) if (capBuf[i] == 0 || capBuf[i] == 255) c++;
    return c;
}

static void note(byte n, int on)
{
    SProcessClass_MSG_SP_NOTE(n, on);
}

static void load(int p)
{
    SSynthClass_MSG_SYN_SET_PRESET(p);
}

static void key(word ch, word flags)
{
    SSynthClass_MSG_SYN_KEY(ch, flags, 0);
}

static void mouse(int what, int x, int y)
{
    MouseReturnParams r;
    if (what == 0) SSynthClass_MSG_META_START_SELECT(x, y, 0, &r);
    else if (what == 1) SSynthClass_MSG_META_PTR(x, y, 0, &r);
    else SSynthClass_MSG_META_END_SELECT(x, y, 0, &r);
}

static const char *pname[NPRESET] = {
    "00-grundklang", "01-fetter-bass", "02-funk-bass", "03-solo", "04-vibrato-solo",
    "05-blaeser", "06-floete", "07-glocke", "08-wind", "09-sirene", "10-raumschiff",
    "11-flaeche", "12-zwitscher-bass"
};

int main(void)
{
    long a, b;
    double f;
    int p, i;

    LOG = fopen("/dev/null", "w");
    ReadSettings();
    SoundInit();

    /* ---- Tonhoehe: A4 (Note 69), Grundklang, 8' ---- */
    load(0);
    par[P_CUT] = 100;                           /* Filter offen, sonst sind nur Obertoene leise */
    capN = 0;
    note(69, 1);
    run(120);
    a = 11025 / 2; b = a + 11025;
    f = pitch(a, b);
    printf("A4 Saege 8': %.2f Hz (Soll 440)\n", f);
    CHECK(fabs(f - 440) < 2, "A4 %.2f", f);
    /* Zeit: nach 2 s liegen 2 s + Vorlauf vor */
    printf("nach 120 Ticks: %ld Abtastwerte (Soll %d .. %d)\n", capN, 22050 + 735 / 4, 22050 + LOOKAHEAD + SYN_CHUNK + 184);
    CHECK(capN >= 22050 + LOOKAHEAD - 184 && capN <= 22050 + LOOKAHEAD + SYN_CHUNK + 184, "Vorlauf %ld", capN);
    note(69, 0);
    run(60);
    b = capN;
    run(120);
    CHECK(capN == b, "nach dem Ausklang darf nichts mehr kommen (%ld/%ld)", capN, b);
    CHECK(abs(capBuf[b - 1] - 128) <= 1 && rms(b - 40, b) < 1.0, "Stille am Ende (%d, %.2f)", capBuf[b - 1], rms(b - 40, b));
    run(200);
    CHECK(!dacOn, "Stream nach 3 s Pause aus");

    /* ---- weitere Tonhoehen und Lagen ---- */
    {
        static const struct { byte n, r, w; double hz; } t[] = {
            { 45, 3, 0, 110.0 }, { 57, 2, 2, 110.0 }, { 60, 4, 3, 523.25 },
            { 48, 1, 4, 32.70 }, { 72, 3, 0, 523.25 }, { 81, 3, 0, 880.0 },
        };
        for (i = 0; i < 6; i++) {
            load(0);
            par[P_CUT] = 100;
            par[P_R1] = t[i].r;
            par[P_W1] = t[i].w;
            capN = 0;
            note(t[i].n, 1);
            run(90);
            note(t[i].n, 0);
            run(30);
            if (t[i].hz > 50 && t[i].hz < 600) {
                f = pitch(5000, 5000 + 6000);
            } else {    /* sehr tiefe/hohe Toene: Periode ueber Nulldurchgaenge */
                long k, c = 0, first = -1, last = 0;
                for (k = 4001; k < 15000; k++) if (capBuf[k - 1] < 126 && capBuf[k] >= 126) { c++; if (first < 0) first = k; last = k; }
                f = 11025.0 * (c - 1) / (last - first);
            }
            printf("Note %d Lage %d Welle %d: %.2f Hz (Soll %.2f)\n", t[i].n, t[i].r, t[i].w, f, t[i].hz);
            CHECK(fabs(f / t[i].hz - 1) < 0.01, "Tonhoehe Note %d", t[i].n);
        }
        run(300);
    }

    /* ---- Gleiten (Solo): 60 -> 72 gebunden ---- */
    load(3);
    par[P_CUT] = 100;
    par[P_GLIDE] = 70;                          /* ca. 0,4 s */
    par[P_EMPH] = 0;
    par[P_V2] = 0; par[P_V3] = 0;
    capN = 0;
    note(60, 1);
    run(60);
    a = capN;
    note(72, 1);                                /* gebunden: Taste 60 noch gedrueckt */
    run(60);
    f = pitch(a - 3000, a - 500);
    printf("Gleiten: vorher %.1f Hz", f);
    CHECK(fabs(f - 261.6) < 3, "vor dem Gleiten");
    f = pitch(a + 300, a + 1300);
    printf(", nach 30 ms %.1f Hz", f);
    CHECK(f > 270 && f < 515, "mitten im Gleiten %.1f", f);
    f = xpitch(capN - 3000, capN - 500);
    printf(", am Ende %.1f Hz\n", f);
    CHECK(fabs(f - 523.3) < 4, "nach dem Gleiten");
    note(72, 0);
    run(400);

    /* ---- alle Klaenge: kleine Melodie, Pegel, Uebersteuerung ---- */
    for (p = 0; p < NPRESET; p++) {
        static const byte mel[] = { 48, 52, 55, 60, 55, 52, 48 };
        double r;
        load(p);
        capN = 0;
        for (i = 0; i < 7; i++) {
            note(mel[i], 1);
            run(i == 6 ? 60 : 20);
            note(mel[i], 0);
            run(i == 6 ? 120 : 4);
        }
        r = rms(0, capN);
        printf("%-18s %6ld Werte  Pegel %5.1f  uebersteuert %4.1f %%\n", pname[p], capN, r,
               100.0 * clipped(0, capN) / capN);
        wav(pname[p], 0, capN);
        CHECK(r > 6, "%s zu leise", pname[p]);
        CHECK(clipped(0, capN) < capN / 20, "%s uebersteuert", pname[p]);
        run(400);
    }

    /* ---- Resonanz bis zum Anschlag: bleibt stabil ---- */
    load(0);
    par[P_EMPH] = 100; par[P_CUT] = 50; par[P_AMT] = 100; par[P_V1] = 100;
    capN = 0;
    note(36, 1);
    run(120);
    note(36, 0);
    run(60);
    printf("Resonanz 10: Pegel %.1f, uebersteuert %.1f %%\n", rms(0, capN), 100.0 * clipped(0, capN) / capN);
    CHECK(clipped(0, capN) < capN / 4, "Resonanz instabil");
    wav("resonanz", 0, capN);
    run(400);

    /* ---- Echo ---- */
    load(1);
    SProcessClass_MSG_SP_SET_ECHO(2);
    capN = 0;
    note(48, 1); run(10); note(48, 0);
    run(200);
    printf("Echo lang: %ld Werte, Pegel nach 0,6 s %.1f\n", capN, rms(6600, 7700));
    CHECK(rms(6600, 7700) > 2, "Echo hoerbar");
    wav("echo", 0, capN);
    SProcessClass_MSG_SP_SET_ECHO(0);
    run(400);

    /* ---- Computertastatur ---- */
    load(0);
    capN = 0;
    key('y', CF_FIRST_PRESS);
    CHECK(sentGate && sentNote == 36, "Y = C (36), %d", sentNote);
    key('e', CF_FIRST_PRESS);
    CHECK(sentNote == 52, "E = e' (52), %d", sentNote);
    key('e', CF_REPEAT_PRESS);
    CHECK(nHeld == 2, "Wiederholung zaehlt nicht");
    key('E', CF_RELEASE);
    CHECK(sentNote == 36 && sentGate, "zurueck zu C");
    key(0x9a, CF_FIRST_PRESS);
    CHECK(sentNote == 51, "oe = dis' (51), %d", sentNote);
    key(0x9a, CF_RELEASE);
    key('Y', CF_RELEASE);
    CHECK(!sentGate && nHeld == 0, "alle los");
    SSynthClass_MSG_SYN_SET_HOLD(1);
    key('x', CF_FIRST_PRESS);
    key('x', CF_RELEASE);
    CHECK(sentGate && sentNote == 38, "Ton halten");
    snap("gehalten");
    SSynthClass_MSG_SYN_SET_HOLD(0);
    CHECK(!sentGate, "Halten aus");
    key(VC_RIGHT | (CS_CONTROL << 8), CF_FIRST_PRESS);
    CHECK(sOctave == 3, "Oktave hoch");
    key('y', CF_FIRST_PRESS);
    CHECK(sentNote == 48, "Y nach Oktave hoch = 48");
    key('y', CF_RELEASE);
    key(VC_LEFT | (CS_CONTROL << 8), CF_FIRST_PRESS);

    /* ---- Maus: Regler, Schalter, Tasten, Raeder ---- */
    load(0);
    mouse(0, 448, 44);                          /* Filterfrequenz greifen */
    mouse(1, 448, 24);
    mouse(2, 448, 24);
    CHECK(par[P_CUT] == 80, "Regler gezogen: %d", par[P_CUT]);
    mouse(0, 200, 102);                         /* Osz. 2 Frequenz: 0..140 */
    mouse(1, 200, 82);
    mouse(2, 200, 82);
    CHECK(par[P_F2] == 98, "Frequenzregler: %d", par[P_F2]);
    mouse(0, 142, 44); mouse(2, 142, 44);       /* Lage: Klick = naechste Stufe */
    CHECK(par[P_R1] == 4, "Lage weiter: %d", par[P_R1]);
    mouse(0, 260, 44); mouse(1, 260, 20); mouse(2, 260, 20);
    CHECK(par[P_W1] == 4, "Wellenform gezogen: %d", par[P_W1]);
    mouse(0, 354, 102); mouse(2, 354, 102);     /* Schalter Osz. 2 */
    CHECK(par[P_S2] == 1, "Schalter");
    mouse(0, WHEEL_PX, WHEEL_Y + 10);
    CHECK(sBend > 50, "Tonhoehenrad %d", sBend);
    mouse(2, WHEEL_PX, WHEEL_Y + 10);
    CHECK(sBend == 0, "Rad federt zurueck");
    mouse(0, WHEEL_MX, WHEEL_Y + 40);
    mouse(2, WHEEL_MX, WHEEL_Y + 40);
    CHECK(par[P_MODW] > 30 && par[P_MODW] < 60, "Modulationsrad %d", par[P_MODW]);
    mouse(0, KX + 3, 340);
    CHECK(sentGate && sentNote == 36, "Mausklick tiefe C-Taste");
    mouse(1, KX + KW + 4, 340);
    CHECK(sentNote == 38, "gleiten auf D");
    mouse(1, KX + KW, KTOP + 20);
    CHECK(sentNote == 37, "schwarze Taste Cis, %d", sentNote);
    snap("taste");
    mouse(2, KX + KW, KTOP + 20);
    CHECK(!sentGate, "Maus los");

    /* ---- Bilder ---- */
    load(0);
    par[P_MODW] = 0;
    sRgb = 1;
    snap("grundklang");
    load(3);
    snap("solo");
    sRgb = 0;
    snap("solo-16farben");
    sRgb = 1;

    /* ---- grosse Ansicht ---- */
    SSynthClass_MSG_SYN_SET_SIZE(SZ_BIG);
    CHECK(sBig && SSynthClass_MSG_VIS_RECALC_SIZE() == MAKE_SIZE_DWORD(BIG_W, BIG_H), "gross");
    load(0);
    mouse(0, 448 * 8 / 5, 44 * 8 / 5);          /* Filterfrequenz in der grossen Ansicht */
    mouse(1, 448 * 8 / 5, 44 * 8 / 5 - 32);     /* 32 Bildschirmpunkte = 20 Feldpunkte */
    mouse(2, 448 * 8 / 5, 44 * 8 / 5 - 32);
    CHECK(par[P_CUT] == 80, "gross: Regler %d", par[P_CUT]);
    mouse(0, (KX + KW + 4) * 8 / 5, 340 * 8 / 5);
    CHECK(sentGate && sentNote == 38, "gross: Taste D, %d", sentNote);
    mouse(2, (KX + KW + 4) * 8 / 5, 340 * 8 / 5);
    mouse(0, (KX + KW + 1) * 8 / 5, (KTOP + 20) * 8 / 5);
    CHECK(sentNote == 37, "gross: schwarze Taste, %d", sentNote);
    mouse(2, (KX + KW + 1) * 8 / 5, (KTOP + 20) * 8 / 5);
    load(3);
    snap("gross");
    SSynthClass_MSG_SYN_SET_SIZE(SZ_NORMAL);
    CHECK(!sBig, "wieder normal");

    printf(fails ? "\n%d FEHLER\n" : "\nalles in Ordnung\n", fails);
    return fails != 0;
}
