#ifndef GAME_H
#define GAME_H
#include <gb/gb.h>
#include <stdint.h>

#define MAX_MAP 8192   /* map lives in cartridge SRAM (MBC1+RAM, 0xA000) */
#define MAX_OBJ_DATA 192   /* 48 objects x 4 bytes */
#define VIEW_W 160
#define VIEW_H 136

/* mounts */
#define M_NONE 0
#define M_HOPPEL 1
#define M_PYRO 2
#define M_TANKO 3
#define M_FANG 4
#define M_LIBELLE 5    /* world 4: dragonfly, free flight in the shoot'em-up level */
#define M_ADLER 6      /* world 4: eagle, flaps up to 3 times in the air */
#define M_FROSCH 7     /* world 4: frog, hold B to charge a super leap */

/* object types (match tools/make_assets.py OBJ) */
#define O_SLIME 5
#define O_BEETLE 6
#define O_BAT 7
#define O_FLAME 8
#define O_KNIGHT 9
#define O_BOSS 10
#define O_BOSSBALL 11
#define O_THISTLE 12
#define O_SEED 13
#define O_KING 14      /* world-1 mini boss */
#define O_GOO 15       /* harmless slime chunk (king finale) */
#define O_SPIDER 16    /* cave spider: drops from the ceiling (world 2) */
#define O_WORM 18      /* world-3 mini boss: cave worm, rises out of burrows */
#define O_DRIP 17      /* falling stalactite: trembles, crashes down, grows back (world 3) */
#define O_LIBELLE 19   /* mount objects of world 4 (mount code = type - 14) */
#define O_ADLER 20
#define O_FROSCH 21
#define O_WISP 22      /* fire spirit: flies left in waves (shoot'em-up) */
#define O_DRAGON 23    /* world-4 end boss: FEUERDRACHE */
#define O_LAVAFISH 24  /* 4-1: leaps out of the lava sea (alive 2 = hidden) */
#define O_VULTURE 25   /* 4-2: circles high, screeches, dives at the player */
#define O_CRAB 26      /* 4-3: lava crab, claws up = cannot be stomped (graphics in the S_BOSS slot) */
#define IS_MOUNT(t) ((t) <= M_FANG || ((t) >= O_LIBELLE && (t) <= O_FROSCH))
#define MOUNT_OF(t) ((t) <= M_FANG ? (t) : (t) - 14)

/* game results */
#define R_NONE 0
#define R_CLEAR 1
#define R_DEAD 2
#define R_QUIT 3

extern uint8_t cur_level;
extern uint8_t hearts, max_hearts, lives;
extern uint16_t gems;
extern uint8_t joy, joy_prev;

void load_level_gfx(void) BANKED;
void level_start(uint8_t fresh) BANKED;
uint8_t level_frame(void) BANKED;
void hud_draw(void) BANKED;
void print_at(uint8_t x, uint8_t y, const char *s) BANKED;
void print_win(uint8_t x, uint8_t y, const char *s) BANKED;
void clear_bkg(void) BANKED;
void hide_all_sprites(void) BANKED;

#endif
