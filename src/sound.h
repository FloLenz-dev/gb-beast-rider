#ifndef SOUND_H
#define SOUND_H
#include <stdint.h>

void sound_init(void);
void music_play(uint8_t song);
void music_stop(void);
void music_update(void);   /* call once per frame (VBL interrupt) */

void sfx_jump(void);
void sfx_gem(void);
void sfx_hurt(void);
void sfx_die(void);
void sfx_mount(void);
void sfx_stomp(void);
void sfx_hit(void);
void sfx_fire(void);
void sfx_break(void);
void sfx_dash(void);
void sfx_land(void);
void sfx_check(void);
void sfx_clear(void);
void sfx_1up(void);
void sfx_boss(void);
void sfx_menu(void);
void sfx_cry(uint8_t mount);   /* animal cry when mounting (M_HOPPEL..M_FANG) */

#define SONG_W1 0
#define SONG_W2 1
#define SONG_W3 2
#define SONG_W4 3
#define SONG_BOSS 4
#define SONG_TITLE 5
#define SONG_VICTORY 6
#define SONG_GAMEOVER 7
#define SONG_W1_TREES 8    /* 1-2 BAUMKRONEN */
#define SONG_W1_NIGHT 9    /* 1-3 WOLFSWIESE */
#define SONG_W2_GORGE 10   /* 2-2 TIEFSCHLUCHT */
#define SONG_W2_MINE 11    /* 2-3 ALTE MINE */
#define SONG_W3_DEEP 12    /* 3-1 TROPFSTEINKLUFT */
#define SONG_W3_LAKE 13    /* 3-2 SCHWARZER SEE */
#define SONG_W3_ABYSS 14   /* 3-3 ABGRUND */
#define SONG_W4_VENT 15    /* 4-1 GLUTSCHLOT */
#define SONG_W4_EYRIE 16   /* 4-2 ADLERHORST */
#define SONG_W4_LAKE 17    /* 4-3 LAVASEE */
#endif
