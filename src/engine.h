#ifndef ENGINE_H
#define ENGINE_H
/* State shared between game.c (bank 1: player, map, flow) and objects.c (bank 3: enemies) */
#include <gb/gb.h>
#include <stdint.h>
#include "game.h"
#include "assets.h"
extern const LevelDef *L;

#define MAX_OBJ 40
typedef struct {
    uint8_t type, alive, hp, timer, dir, flash, st, aux;
    uint16_t x;                        /* 1/16 px, unsigned (maps up to 511 tiles) */
    int16_t y, vx, vy;
    int16_t hx, hy;                    /* home (pixels) */
} Obj;
#define MAX_SHOT 3
typedef struct { uint8_t alive, t, boss; uint16_t x; int16_t y, vx; } Shot;

#define map ((uint8_t *)0xA000)          /* cartridge SRAM, enabled in main() */
extern uint16_t rowoff[64];
extern uint16_t mw, map_wpx, map_hpx;
extern uint8_t mh, fill_tile;
extern uint8_t lvl_objs[MAX_OBJ_DATA];
extern uint16_t cam_x, cam_y;
extern uint16_t px;
extern int16_t py, pvx, pvy;
extern uint8_t pw, ph, on_ground, inv_t, mount, mount_obj, mount_cd, dash_t, pound, result, clear_t, frame;
extern Obj objs[MAX_OBJ];
extern uint8_t ocol[MAX_OBJ];
extern uint8_t nobj, boss_idx, act_dirty;
extern Shot shots[MAX_SHOT];
extern uint8_t oam_i;
extern uint8_t mount_fit;          /* 1 = just mounted: push the wider box out of walls */
void mount_gfx_load(uint8_t type);
extern int8_t shake;
#define SETCOL(i) (ocol[i] = (uint8_t)((uint16_t)objs[i].x >> 10))

/* game.c (bank 1) */
void player_hurt(void) BANKED;
void fx_spawn(int16_t x, int16_t y) BANKED;
/* objects.c (bank 3) */
void spawn_objects(void) BANKED;
/* boss code (bosses.c, bank 6) shares these with objects.c */
#define GOLEM_HP 6
#define WORM_HP 5
#define DRAGON_HP 6
extern Obj C;
extern int16_t ppx, ppy;
uint8_t spawn_proj(uint8_t type, int16_t x, int16_t y, int16_t vx, int16_t vy) BANKED;
void boss_update(void) BANKED;
void worm_update(void) BANKED;
void dragon_update(void) BANKED;
void sprite_data_b7(uint8_t first, uint8_t n, const uint8_t *src);   /* main.c, bank 0: copies sprite tiles from bank 7 */
void objects_update(void) BANKED;
extern uint8_t obj_freeze;
#endif
