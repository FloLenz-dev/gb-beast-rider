/* BEAST RIDER - sound driver
 * Music: CH2 lead (vibrato, gate), CH3 wave bass, CH1 harmony, CH4 drums.
 * SFX use CH1 and CH4 and temporarily take priority over music on those. */
#include <gb/gb.h>
#include "sound.h"
#include "music_data.h"

#define NCH 4   /* 0 lead, 1 bass, 2 harmony, 3 drums */
#define MUSIC_BANK 7   /* song data lives in ROM bank 7 (bank 0 is full); switched in while reading */
const uint8_t *seq[NCH], *seq_start[NCH];   /* not static: tests watch the music run */
static uint8_t wait[NCH], gate[NCH], playing, tempo, tick;
static uint8_t cur_note[NCH], held;           /* lead: frames since note-on (vibrato) */
static uint16_t lead_freq;
const Song *song;
static uint8_t sfx1_t, sfx4_t;                /* frames left of SFX on CH1 / CH4 */
/* pitch programs on CH1 (animal cries): pairs {frames, delta per frame}, 0-terminated */
static const int8_t *sfx_prog;
static uint8_t sfx_seg_t;
static int8_t sfx_df;
static uint16_t sfx_f;

/* soft square-ish bass wave */
static const uint8_t wave[16] = {0x8A,0xCE,0xFF,0xFF,0xEC,0xA8,0x64,0x31,0x00,0x01,0x24,0x68,0x9B,0xDF,0xFF,0xEC};
static const int8_t vib[8] = {0, 1, 2, 1, 0, -1, -2, -1};

void sound_init(void) {
    NR52_REG = 0x80; NR50_REG = 0x77; NR51_REG = 0xFF;
    NR30_REG = 0;
    for (uint8_t i = 0; i < 16; i++) ((volatile uint8_t *)0xFF30)[i] = wave[i];
    NR30_REG = 0x80;
    playing = 0;
}

static void ch_off(uint8_t c) {
    switch (c) {
    case 0: NR22_REG = 0; NR24_REG = 0x80; break;
    case 1: NR32_REG = 0; break;
    case 2: if (!sfx1_t) { NR12_REG = 0; NR14_REG = 0x80; } break;
    case 3: if (!sfx4_t) { NR42_REG = 0; NR44_REG = 0x80; } break;
    }
}

void music_stop(void) {
    playing = 0;
    for (uint8_t c = 0; c < NCH; c++) ch_off(c);
}

void music_play(uint8_t n) {
    uint8_t c, ob = _current_bank;
    playing = 0;
    SWITCH_ROM(MUSIC_BANK);
    song = &songs[n];
    for (c = 0; c < NCH; c++) { seq_start[c] = seq[c] = song->ch[c]; wait[c] = 0; gate[c] = 0; }
    tempo = song->tempo; tick = tempo - 1;
    NR21_REG = song->lead_duty; NR11_REG = song->harm_duty;
    SWITCH_ROM(ob);
    playing = 1;
}

static void drum(uint8_t d) {
    if (sfx4_t) return;
    switch (d) {
    case 1: NR42_REG = 0xC1; NR43_REG = 0x71; break;   /* kick  */
    case 2: NR42_REG = 0xA2; NR43_REG = 0x32; break;   /* snare */
    case 3: NR42_REG = 0x51; NR43_REG = 0x01; break;   /* hat   */
    case 4: NR42_REG = 0x73; NR43_REG = 0x12; break;   /* open hat */
    default: return;
    }
    NR41_REG = 0; NR44_REG = 0x80;
}

static void note_on(uint8_t c, uint8_t n) {
    uint16_t f;
    cur_note[c] = n;
    if (c == 3) { drum(n); return; }
    if (!n) { ch_off(c); return; }
    f = note_freq[n];
    switch (c) {
    case 0:
        lead_freq = f; held = 0;
        NR22_REG = song->lead_env; NR23_REG = (uint8_t)f; NR24_REG = 0x80 | (f >> 8);
        break;
    case 1:
        NR30_REG = 0x80; NR32_REG = song->bass_vol;
        NR33_REG = (uint8_t)f; NR34_REG = 0x80 | (f >> 8);
        break;
    case 2:
        if (sfx1_t) return;
        NR10_REG = 0; NR11_REG = song->harm_duty; NR12_REG = song->harm_env;
        NR13_REG = (uint8_t)f; NR14_REG = 0x80 | (f >> 8);
        break;
    }
}

static void music_tick(void);
void music_update(void) {
    if (sfx_prog) {                                   /* animal cry: glide the CH1 pitch */
        if (!sfx_seg_t) {
            if (!*sfx_prog) { sfx_prog = 0; sfx1_t = 1; }
            else { sfx_seg_t = (uint8_t)*sfx_prog++; sfx_df = *sfx_prog++; }
        }
        if (sfx_prog) {
            sfx_seg_t--; sfx_f += sfx_df;
            NR13_REG = (uint8_t)sfx_f; NR14_REG = (uint8_t)(sfx_f >> 8);   /* no retrigger */
        }
    }
    if (sfx1_t) { if (!--sfx1_t) NR12_REG = 0; }
    if (sfx4_t) { if (!--sfx4_t) NR42_REG = 0; }
    if (!playing) return;
    { uint8_t ob = _current_bank; SWITCH_ROM(MUSIC_BANK); music_tick(); SWITCH_ROM(ob); }
}

/* the part that reads song data (runs with MUSIC_BANK switched in) */
static void music_tick(void) {
    uint8_t c;
    /* per-frame: lead vibrato after a short hold, gate (staccato) */
    if (cur_note[0] && ++held > 14) {
        uint16_t f = lead_freq + vib[(held >> 1) & 7];
        NR23_REG = (uint8_t)f; NR24_REG = (f >> 8);          /* no retrigger */
    }
    for (c = 0; c < 3; c++) if (gate[c] && !--gate[c]) ch_off(c);

    /* spread the note work over two frames (halves the peak cost -> less lag):
       tick 0 = lead + bass, tick 1 = harmony + drums (1/60 s later, inaudible) */
    {
    uint8_t c1;
    if (++tick >= tempo) { tick = 0; c = 0; c1 = 2; }
    else if (tick == 1) { c = 2; c1 = NCH; }
    else return;
    for (; c < c1; c++) {
        uint8_t n, d;
        if (wait[c]) { wait[c]--; continue; }
        n = *seq[c]++;
        if (n == 0xFF) {
            if (*seq[c] == 0) { music_stop(); return; }
            seq[c] = seq_start[c]; n = *seq[c]++;
        }
        d = *seq[c]++;
        wait[c] = d - 1;
        note_on(c, n);
        /* gate: release a little before the next note (articulation) */
        if (c < 3 && n) {
            uint8_t len = d * tempo, cut = (c == 1) ? song->bass_cut : song->lead_cut;
            gate[c] = (len > cut + 1) ? len - cut : 0;
        }
    }
    }
}

/* ---- SFX helpers ---- */
static void sq(uint8_t sweep, uint8_t duty, uint8_t env, uint16_t f, uint8_t t) {
    sfx_prog = 0;
    NR10_REG = sweep; NR11_REG = duty; NR12_REG = env;
    NR13_REG = (uint8_t)f; NR14_REG = 0x80 | (f >> 8);
    sfx1_t = t;
}
static void noise(uint8_t env, uint8_t poly, uint8_t t) {
    NR41_REG = 0x00; NR42_REG = env; NR43_REG = poly; NR44_REG = 0x80; sfx4_t = t;
}

void sfx_jump(void)  { sq(0x15, 0x80, 0x92, 1550, 12); }
void sfx_gem(void)   { sq(0x00, 0x80, 0xA1, 1899, 4); sq(0x00, 0x80, 0xA2, 1960, 10); }
void sfx_hurt(void)  { sq(0x1F, 0x40, 0xF3, 1400, 20); noise(0xA2, 0x55, 12); }
void sfx_die(void)   { sq(0x2F, 0x80, 0xF7, 1750, 50); }
static void prog(const int8_t *p, uint16_t f, uint8_t duty, uint8_t env) {
    sq(0x00, duty, env, f, 255);
    sfx_f = f; sfx_seg_t = 0; sfx_prog = p;
}
/* FANG: wolf howl - rise, wavering hold, long fall */
static const int8_t howl[] = {14, 11, 4, 3, 4, -3, 4, 3, 4, -3, 4, 3, 4, -3, 4, 3, 4, -3, 26, -7, 0};
/* HOPPEL: hare - thump of the hind foot, then three quick squeaky sniffs (rising chirps) */
static const int8_t squeak[] = {3, 0, 2, 22, 1, -44, 3, 0, 2, 22, 1, -44, 3, 0, 2, 26, 6, -9, 0};
/* PYRO: dragon roar - growling fall */
static const int8_t roar[] = {3, 6, 3, -10, 3, 6, 3, -10, 3, 6, 3, -10, 16, -12, 0};
/* TANKO: deep grunt - two low bumps */
static const int8_t grunt[] = {6, 4, 6, -6, 4, 0, 6, 6, 10, -8, 0};
/* LIBELLE: fast wing buzz */
static const int8_t buzz[] = {1, 30, 1, -30, 1, 30, 1, -30, 1, 30, 1, -30, 1, 30, 1, -30, 1, 30, 1, -30,
                              1, 30, 1, -30, 1, 30, 1, -30, 1, 30, 1, -30, 0};
/* ADLER: piercing screech - shoots up, then a long falling cry */
static const int8_t screech[] = {4, 20, 6, 0, 24, -5, 0};
/* FROSCH: deep double croak */
static const int8_t croak[] = {3, -24, 3, 24, 3, -24, 6, 0, 3, -24, 3, 24, 3, -24, 8, -4, 0};
void sfx_cry(uint8_t m) {
    switch (m) {
    case 1: prog(squeak, 1890, 0x00, 0xB2); noise(0xC1, 0x76, 5); break;   /* HOPPEL */
    case 2: prog(roar, 1200, 0x80, 0xC0); noise(0xC4, 0x51, 40); break;    /* PYRO */
    case 3: prog(grunt, 1000, 0x80, 0xD0); noise(0x71, 0x66, 8); break;    /* TANKO */
    case 5: prog(buzz, 1500, 0x40, 0xA0); noise(0x52, 0x11, 30); break;    /* LIBELLE */
    case 6: prog(screech, 1860, 0x00, 0xD0); break;                       /* ADLER */
    case 7: prog(croak, 820, 0xC0, 0xD0); noise(0x61, 0x67, 6); break;    /* FROSCH */
    default: prog(howl, 1640, 0x80, 0xC0); break;                         /* FANG */
    }
}
void sfx_mount(void) { sq(0x74, 0x80, 0xC3, 1500, 20); noise(0x61, 0x10, 6); }
void sfx_stomp(void) { sq(0x1E, 0x80, 0xB2, 1300, 10); noise(0x81, 0x34, 6); }
void sfx_hit(void)   { noise(0xC2, 0x44, 10); }
void sfx_fire(void)  { noise(0xA2, 0x26, 10); }
void sfx_break(void) { noise(0xF3, 0x57, 20); }
void sfx_dash(void)  { noise(0x93, 0x35, 16); }
void sfx_land(void)  { noise(0xF2, 0x66, 12); }
void sfx_check(void) { sq(0x74, 0x80, 0xC4, 1700, 30); }
void sfx_clear(void) { sq(0x76, 0x80, 0xF6, 1550, 40); }
void sfx_1up(void)   { sq(0x75, 0xC0, 0xF5, 1800, 40); }
void sfx_boss(void)  { noise(0xF7, 0x71, 60); sq(0x2F, 0x00, 0xF7, 1000, 60); }
void sfx_menu(void)  { sq(0x00, 0x80, 0x71, 1750, 8); }
