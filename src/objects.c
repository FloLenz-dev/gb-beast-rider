#pragma bank 3
/* BEAST RIDER - enemies, mounts (idle), projectiles, boss (ROM bank 3) */
#include <gb/gb.h>
#include <string.h>
#include "assets.h"
#include "engine.h"
#include "sound.h"

#define KING_HP 6
#define IS_BOSS(t) ((t) == O_BOSS || (t) == O_KING || (t) == O_WORM || (t) == O_DRAGON)
/* copy one Obj (20 bytes), fully unrolled: ~3x faster than memcpy. sdcccall(1): DE = dst, BC = src */
static void copy_obj(void *dst, const void *src) __naked {
    (void)dst; (void)src;
    __asm
        ld h, b
        ld l, c
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ld a, (hl+)
        ld (de), a
        inc de
        ret
    __endasm;
}

static uint8_t king_hud;


/* local copies of hot helpers (avoid cross-bank calls) */
static uint8_t tile_at(int16_t x, int16_t y) {
    if (x < 0 || x >= (int16_t)map_wpx) return T_STONE;
    if (y < 0 || y >= (int16_t)map_hpx) return T_SKY;
    return map[rowoff[(uint8_t)(y >> 3)] + (uint16_t)(x >> 3)];
}
#define FLAGS_AT(x, y) tile_flags[tile_at((x), (y))]

static void put16p(int16_t sx, int16_t sy, uint8_t tile, uint8_t prop) {
    OAM_item_t *o;
    if (sx < -15 || sx > 167 || sy < -15 || sy > VIEW_H + 4 || oam_i > 38) return;
    o = &shadow_OAM[oam_i];
    o[0].y = sy + 16; o[0].x = sx + 8; o[1].y = sy + 16; o[1].x = sx + 16;
    if (prop & S_FLIPX) { o[0].tile = tile + 2; o[1].tile = tile; }
    else { o[0].tile = tile; o[1].tile = tile + 2; }
    o[0].prop = o[1].prop = prop;
    oam_i += 2;
}
#define put16(x, y, t, f) put16p((x), (y), (t), (f) ? S_FLIPX : 0)
/* 24x16 sprite (3 hardware sprites), base = first of 6 tiles; flipped = columns in reverse order */
static void put24(int16_t sx, int16_t sy, uint8_t base, uint8_t flip) {
    OAM_item_t *o;
    uint8_t p = flip ? S_FLIPX : 0;
    if (sx < -23 || sx > 167 || sy < -15 || sy > VIEW_H + 4 || oam_i > 37) return;
    o = &shadow_OAM[oam_i];
    o[0].y = o[1].y = o[2].y = sy + 16;
    o[0].x = sx + 8; o[1].x = sx + 16; o[2].x = sx + 24;
    if (flip) { o[0].tile = base + 4; o[1].tile = base + 2; o[2].tile = base; }
    else { o[0].tile = base; o[1].tile = base + 2; o[2].tile = base + 4; }
    o[0].prop = o[1].prop = o[2].prop = p;
    oam_i += 3;
}

static uint8_t lspr;          /* level enemy graphics already in the S_BOSS slot (bit per kind) */
void spawn_objects(void) BANKED {
    const uint8_t *o = lvl_objs;
    lspr = 0;
    nobj = 0; boss_idx = 255; act_dirty = 1;
    memset(objs, 0, sizeof(objs));
    for (uint8_t i = 0; i < L->nobj && nobj < MAX_OBJ; i++, o += 4) {
        Obj *b = &objs[nobj];
        b->type = o[0]; b->alive = 1; b->dir = 1;
        b->hx = (int16_t)(o[1] | (o[2] << 8)) * 8; b->hy = (int16_t)o[3] * 8 - 8;   /* 16px tall, stands on tile below */
        b->x = b->hx << 4; b->y = b->hy << 4;
        b->hp = (b->type == O_KNIGHT) ? 2 : 1;
        SETCOL(nobj);
        if (b->type == O_BOSS) { b->hp = GOLEM_HP; boss_idx = nobj; b->y -= 16 << 4; b->timer = 0;
            set_sprite_data(S_BOSS, 16, golem_tiles); }
        if (b->type == O_KING) { b->hp = KING_HP; boss_idx = nobj; b->y -= 16 << 4; b->timer = 0;
            set_sprite_data(S_BOSS, 16, king_tiles); }
        if (b->type == O_WORM) { b->hp = WORM_HP; boss_idx = nobj; b->hy += 16; b->y = (b->hy + 4) << 4;   /* hy = floor top */
            b->timer = 0; set_sprite_data(S_BOSS, 16, worm_tiles); }
        if (b->type == O_DRAGON) { b->hp = DRAGON_HP; boss_idx = nobj; b->hx = 84; b->hy = 20; b->y = 20 << 4; b->timer = 0;
            sprite_data_b7(S_BOSS, 16, dragon_tiles); sprite_data_b7(S_MOUNT, 32, dragon_tiles + 16 * 16); }
        if (b->type == O_CRAB) { b->timer = nobj * 37; if (!(lspr & 1)) { lspr |= 1; sprite_data_b7(S_BOSS, 12, level_spr_tiles + LSPR_CRAB * 16); } }
        if (b->type == O_LAVAFISH) { b->alive = 2; b->hy += 8; b->y = b->hy << 4; }   /* hidden, half in the lava */
        if (b->type == O_SPIDER || b->type == O_DRIP) { b->hy += 8; b->y = b->hy << 4; }   /* hangs right under the ceiling */
        if (b->type == O_BAT) {   /* hang if there is a ceiling above, else patrol */
            b->st = (tile_flags[tile_at(b->hx + 8, b->hy + 7)] & (TF_SOLID | TF_ONEWAY)) ? 0 : 2;
            if (!b->st) b->y = (b->hy + 8) << 4;
        }
        nobj++;
    }
}

/* active list: objects near the camera, rebuilt every 8 frames (or when dirty) */
uint8_t act[MAX_OBJ], nact, act_dirty;
static void rebuild_act(void) {
    uint8_t c0 = cam_x < 64 ? 0 : (uint8_t)((cam_x - 64) >> 6), span = (uint8_t)((cam_x + 224) >> 6) - c0;
    uint8_t i, n = nobj;
    nact = 0; act_dirty = 0;
    for (i = 0; i < n; i++)
        if ((uint8_t)(ocol[i] - c0) <= span || i == boss_idx) act[nact++] = i;
}

uint8_t spawn_proj(uint8_t type, int16_t x, int16_t y, int16_t vx, int16_t vy) BANKED {
    for (uint8_t i = 0; i < MAX_OBJ; i++) if (!objs[i].alive) {
        Obj *o = &objs[i];
        memset(o, 0, sizeof(Obj));
        o->type = type; o->alive = 1; o->x = x; o->y = y; o->vx = vx; o->vy = vy;
        SETCOL(i);
        if (i >= nobj) nobj = i + 1;
        { uint8_t k; for (k = 0; k < nact; k++) if (act[k] == i) return i; }
        if (nact < MAX_OBJ) act[nact++] = i;          /* active immediately */
        return i;
    }
    return 255;
}

uint8_t is_enemy(uint8_t t) { return t >= O_SLIME && t != O_BOSSBALL && t != O_SEED && !IS_BOSS(t) && !IS_MOUNT(t); }

/* hitbox tables indexed by object type (0..18) */
static const uint8_t OBJ_W[27]   = {12,12,12,12,12, 12,12,12,12,12, 28,12,12,12,28,12, 12, 8, 12, 12,12,12, 10, 28, 10, 12, 12};
static const uint8_t OBJ_H[27]   = {12,12,12,12,12,  9,12,12,12,12, 30,12,12,12,21,12,  9,10, 28, 12,12,12, 10, 22, 12,  8,  8};
static const uint8_t OBJ_TOP[27] = { 3, 3, 3, 3, 3,  6, 3, 3, 3, 3,  2, 3, 3, 3,10, 3,  4, 1,  3,  3, 3, 3,  3,  8,  2,  4,  8};
#define obj_w(t) OBJ_W[t]
#define obj_h(t) OBJ_H[t]
#define obj_top(t) OBJ_TOP[t]

/* box overlap without a function call (differences fit in int16) */
#define overlap(ax, ay, aw, ah, bx, by, bw, bh) \
    ((int16_t)((ax) - (bx)) < (int16_t)(bw) && (int16_t)((bx) - (ax)) < (int16_t)(aw) && \
     (int16_t)((ay) - (by)) < (int16_t)(bh) && (int16_t)((by) - (ay)) < (int16_t)(ah))

void kill_obj(Obj *b) {
    b->alive = 0;
    fx_spawn(b->x >> 4, b->y >> 4);
    sfx_stomp();
}

void hurt_obj(Obj *b, uint8_t dmg) {
    if (b->type == O_DRIP) return;                 /* stalactites cannot be destroyed */
    if (b->flash) return;
    if (b->hp > dmg) { b->hp -= dmg; b->flash = 30; sfx_hit(); if (IS_BOSS(b->type)) { b->flash = 70; king_hud = 1; }
        if (b->type == O_WORM) { b->st = 4; b->timer = 0; }   /* hit on the head: dives at once */
        if (b->type == O_DRAGON && b->st >= 2) { b->st = 4; b->timer = 0; shake = 0; }   /* hit: flies up at once */
        return; }
    b->hp = 0;
    if (IS_BOSS(b->type)) { b->alive = 2; b->timer = 0; sfx_boss(); king_hud = 1; return; }
    kill_obj(b);
}

/* ground walker; reads map rows directly (hot path) */
Obj C;                        /* working copy of the object being updated (bosses.c uses it too) */
#define b (&C)
int16_t ppx, ppy;
static uint8_t any_shot;

static void walker(uint8_t speed, uint8_t edge_turn) {
    int16_t x = b->x >> 4, y;
    uint16_t cx, nx;
    uint8_t ty, f;
    const uint8_t *row;
    if (x < 8 || x > (int16_t)map_wpx - 24) { b->dir = x < 8; b->x += b->dir ? speed : -(int16_t)speed; return; }
    b->vy += 4; if (b->vy > 64) b->vy = 64;
    b->y += b->vy;
    y = b->y >> 4;
    if (y < 0 || y + 17 >= (int16_t)map_hpx) return;          /* falling out / above map */
    cx = (uint16_t)(x + 7) >> 3;
    nx = (uint16_t)(x + (b->dir ? 15 : 0)) >> 3;              /* column just ahead */
    ty = (uint8_t)((y + 16) >> 3);
    row = &map[rowoff[ty]];
    if (tile_flags[row[cx]] & (TF_SOLID | TF_ONEWAY)) {      /* land */
        y = ((y + 16) & ~7) - 16; b->y = y << 4; b->vy = 0;
        ty = (uint8_t)((y + 16) >> 3); row = &map[rowoff[ty]];
    }
    f = tile_flags[row[nx]];                                  /* ground ahead */
    if ((tile_flags[map[rowoff[(uint8_t)((y + 8) >> 3)] + nx]] & TF_SOLID) ||   /* wall ahead */
        (edge_turn && b->vy == 0 && !(f & (TF_SOLID | TF_ONEWAY))))
        b->dir ^= 1;
    else
        b->x += b->dir ? speed : -(int16_t)speed;
}

/* ---- KOENIGSSCHLEIM: hops at the player (small hop, small hop, big jump),
   faster when hurt; every stomp splits off two small slimes ---- */
static void king_update(void) {
    int16_t bx = b->x >> 4, by;
    b->timer++;
    if (b->alive == 2) {                                   /* defeated: finale */
        uint8_t t = b->timer;
        if (b->vy || !(FLAGS_AT(bx + 16, (b->y >> 4) + 32) & TF_SOLID)) {   /* fall to the ground first */
            b->vy += 4; if (b->vy > 64) b->vy = 64;
            b->y += b->vy; by = b->y >> 4;
            if (b->vy > 0 && (FLAGS_AT(bx + 16, by + 32) & TF_SOLID)) { b->y = (((by + 32) & ~7) - 32) << 4; b->vy = 0; }
        }
        if (t == 1) {                                      /* all small slimes burst at once */
            uint8_t k;
            for (k = 0; k < nobj; k++) if (objs[k].alive == 1 && objs[k].type == O_SLIME) {
                objs[k].alive = 0; ocol[k] = 0xFF;
                fx_spawn(objs[k].x >> 4, (objs[k].y >> 4) + 4);
            }
            sfx_stomp();
        }
        if (t < 36) {                                      /* flash + shake */
            BGP_REG = (t & 4) ? 0x1B : 0xE4;
            shake = (t & 2) ? 2 : -2;
        } else if (t == 36) { BGP_REG = 0xE4; shake = 0; }
        if ((t & 3) == 0 && t < 96) {                      /* sparkle burst around the body */
            static const int8_t ox[8] = {2, 22, 10, 26, -2, 16, 6, 20};
            static const int8_t oy[8] = {6, 2, 14, 12, 16, 0, 22, 18};
            uint8_t j = (t >> 2) & 7;
            fx_spawn(bx + ox[j], (b->y >> 4) + oy[j]);
        }
        if (t == 40) sfx_hit();
        if (t == 72) {                                     /* BURST into flying slime chunks */
            static const int8_t gvx[6] = {-30, -18, -7, 7, 18, 30};
            static const int8_t gvy[6] = {-44, -66, -78, -78, -66, -44};
            uint8_t k, j;
            for (k = 0; k < 6; k++) {
                j = spawn_proj(O_GOO, b->x + (8 << 4), b->y + (10 << 4), gvx[k], gvy[k]);
                if (j != 255) objs[j].alive = 2;           /* alive 2 = no collision */
            }
            for (k = 0; k < 4; k++) fx_spawn(bx + 4 + k * 7, (b->y >> 4) + 8 + (k & 1) * 8);
            sfx_boss();
        }
        if (t >= 72 && t < 84) { BGP_REG = (t & 2) ? 0x1B : 0xE4; shake = (t & 2) ? 3 : -3; }
        else if (t == 84) { BGP_REG = 0xE4; shake = 0; }
        if (t > 150) { b->alive = 0; result = R_CLEAR; clear_t = 0; BGP_REG = 0xE4; shake = 0; }
        return;
    }
    b->vy += 4; if (b->vy > 64) b->vy = 64;
    b->y += b->vy;
    by = b->y >> 4;
    if (b->vy > 0 && (FLAGS_AT(bx + 16, by + 32) & TF_SOLID)) {          /* ignores ledges: they are the player's refuge */
        b->y = (((by + 32) & ~7) - 32) << 4;
        if (b->st) { b->st = 0; b->timer = 0; sfx_break(); }   /* landed: thump */
        b->vy = 0;
    }
    if (b->st) {                                           /* airborne: drift toward target */
        uint8_t spd = 14 + (KING_HP - b->hp) * 3;
        if (b->dir) { if (bx < (int16_t)map_wpx - 44) b->x += spd; else b->dir = 0; }
        else        { if (bx > 12) b->x -= spd; else b->dir = 1; }
    } else if (b->vy == 0 && b->timer > (b->hp > 3 ? 46 : 26)) {   /* on ground: wait, then jump */
        b->dir = ppx > bx + 14;
        b->aux++;
        b->vy = (b->aux % 3 == 2) ? -82 : -48;             /* every third jump is a big one */
        b->st = 1;
    }
}

static void king_split(void) {
    uint8_t k, n = 0;
    for (k = 0; k < nobj; k++) if (objs[k].alive == 1 && objs[k].type == O_SLIME) n++;
    for (k = 0; k < 2 && n < 4; k++, n++) {
        uint8_t j = spawn_proj(O_SLIME, b->x + (8 << 4), b->y + (8 << 4), 0, -44);
        if (j != 255) { objs[j].dir = k; objs[j].hp = 1; objs[j].aux = 60; }
    }
}

/* player within ~11x6 tiles (only slimes and thistles need it, checked after their timers) */
#define NEAR() ((uint16_t)(ppx - x + 87) < 175 && (uint16_t)(ppy - (b->y >> 4) + 47) < 95)
static void obj_step(uint8_t i) {
    int16_t x = b->x >> 4;
    if (b->flash) b->flash--;
    if (IS_MOUNT(b->type)) {                          /* idle mount */
        if (!mount && !mount_cd && overlap(ppx, ppy, pw, ph, x + 2, (b->y >> 4) + 2, 12, 14)) {
            mount = MOUNT_OF(b->type); mount_obj = i; b->alive = 0;
            pw = 20; ph = 22; py -= 8 << 4; pvy = 0; px -= 5 << 4; mount_fit = 1;   /* 24px mount: 20px box, centred */
            sfx_cry(mount);
        }
        return;
    }
    switch (b->type) {
    case O_SLIME:   /* hops toward the player when close; aux = harmless time after a King split */
        if (b->aux) b->aux--;
        b->timer++;
        if (b->vy == 0 && b->timer > 70 && NEAR()) { b->vy = -50; b->dir = ppx > x; b->timer = 0; }
        walker(b->vy ? 14 : 5, 1);
        break;
    case O_BEETLE:  /* st 0 walk, 1 shell resting, 2 shell sliding */
        if (b->aux) b->aux--;
        if (b->st == 0) walker(12, 1);                    /* turn at pit edges */
        else if (b->st == 1) { walker(0, 0); if (++b->timer > 240) { b->st = 0; b->dir = ppx > x; } }
        else {
            uint8_t d0 = b->dir;
            walker(46, 0);
            if (b->dir != d0) { kill_obj(b); break; }       /* shell shatters on walls (no unfair rebound) */
            for (uint8_t q = 0; q < nact; q++) {               /* only objects near the camera */
                uint8_t j = act[q];
                Obj *e = &objs[j];
                if (j == i || e->alive != 1 || !is_enemy(e->type)) continue;
                if (overlap(x, b->y >> 4, 16, 14, e->x >> 4, e->y >> 4, 16, 14)) kill_obj(e);
            }
        }
        break;
    case O_THISTLE:
        if (b->aux) b->aux--;
        b->dir = ppx > x;
        if (++b->timer > 110 && NEAR()) {
            b->timer = 0; b->aux = 12;
            spawn_proj(O_SEED, b->x + (4 << 4), b->y, b->dir ? 18 : -18, -60);
            sfx_fire();
        }
        break;
    case O_KNIGHT: walker(b->flash ? 20 : 10, 1); break;
    case O_CRAB:    /* st 0 scuttle sideways, 1 claws up (stands still, spiky from above) */
        if (++b->timer > (b->st ? 56 : 110)) { b->st ^= 1; b->timer = 0; if (b->st) b->dir = ppx > x; }
        walker(b->st ? 0 : 13, 1);
        break;
    case O_BAT:
        if (b->st == 0) {                     /* hanging: swoop when player passes below */
            if (ppx > x - 40 && ppx < x + 40 && ppy > (b->y >> 4)) { b->st = 1; b->vy = 52; b->dir = ppx > x; }
            break;
        }
        if (b->st == 1) {                     /* swoop arc */
            b->x += b->dir ? 16 : -16; b->y += b->vy; b->vy -= 2;
            if (b->vy < -36) { b->st = 2; b->hx = b->x >> 4; b->hy = (b->y >> 4) + 8; b->timer = 0; }
            break;
        }
        b->timer++;
        b->x += b->dir ? 10 : -10;
        if ((b->x >> 4) > b->hx + 32) b->dir = 0; else if ((b->x >> 4) < b->hx - 32) b->dir = 1;
        b->y = (b->hy + ((b->timer & 32) ? (b->timer & 31) : 31 - (b->timer & 31)) / 2 - 8) << 4;
        break;
    case O_SPIDER:  /* st 0 wait at the top, 1 drop, 2 wait at the bottom, 3 climb back */
        if (b->st == 0) {
            if (b->aux) b->aux--;
            else if ((uint16_t)(ppx - x + 18) < 36 && ppy > (b->y >> 4)) { b->st = 1; b->vy = 0; }
        } else if (b->st == 1) {
            if (b->vy < 44) b->vy += 3;
            b->y += b->vy;
            if ((FLAGS_AT(x + 8, (b->y >> 4) + 13) & TF_SOLID) || (b->y >> 4) > b->hy + 72) { b->st = 2; b->timer = 0; b->vy = 0; }
        } else if (b->st == 2) {
            if (++b->timer > 40) b->st = 3;
        } else {
            b->y -= 16;                                   /* climb 1 px per frame */
            if ((b->y >> 4) <= b->hy) { b->y = b->hy << 4; b->st = 0; b->aux = 50; }
        }
        break;
    case O_DRIP:    /* st 0 hang, 1 tremble, 2 fall, 3 gone (hidden in the rock), then grows back */
        if (b->st == 0) {
            if ((uint16_t)(ppx - x + 40) < 52 && ppy > (b->y >> 4)) { b->st = 1; b->timer = 0; }
        } else if (b->st == 1) {
            if (++b->timer > 14) { b->st = 2; b->vy = 0; }
        } else if (b->st == 2) {
            if (b->vy < 60) b->vy += 4;
            b->y += b->vy;
            if ((FLAGS_AT(x + 8, (b->y >> 4) + 12) & TF_SOLID) || (b->y >> 4) > (int16_t)map_hpx) {
                fx_spawn(x, (b->y >> 4) + 4); sfx_break();
                b->st = 3; b->timer = 0; b->y = (b->hy - 24) << 4;
            }
        } else if (++b->timer > 100) { b->st = 0; b->y = b->hy << 4; }
        break;
    case O_WISP:    /* fire spirit: drifts left, bobbing up and down around its home row */
        if (!b->timer) { b->timer = 1; b->vy = (b->x & 16) ? 40 : -40; }   /* start the wave */
        b->x -= 9;
        b->vy += ((int16_t)(b->hy << 4) - (int16_t)b->y) >> 5;
        b->y += b->vy;
        if (FLAGS_AT((b->x >> 4) + 8, (b->y >> 4) + 8) & TF_SOLID) { b->alive = 0; fx_spawn(b->x >> 4, b->y >> 4); }   /* fizzles on rock */
        break;
    case O_LAVAFISH:   /* st 0 hidden (alive 2), 2 lava bubbles (warning), 1 leaping; while the player is 2-14 tiles left */
        if (!b->st) {
            if (b->timer) b->timer--;
            else if ((uint16_t)(x - ppx - 16) < 96) { b->st = 2; b->timer = 20; fx_spawn(x, b->hy + 2); }
        } else if (b->st == 2) {
            if (b->timer == 10) fx_spawn(x, b->hy + 2);
            if (!--b->timer) {
                b->st = 1; b->alive = 1; b->aux ^= 1; b->vy = b->aux ? -80 : -64;
                fx_spawn(x, b->hy);
            }
        } else {
            b->vy += 3; b->y += b->vy; b->x -= 4;
            if (b->vy > 0 && (b->y >> 4) >= b->hy) {        /* back into the lava */
                fx_spawn(b->x >> 4, b->hy); b->st = 0; b->alive = 2; b->timer = 40;
                b->y = b->hy << 4; b->x = (uint16_t)b->hx << 4;
            }
        }
        break;
    case O_VULTURE: {  /* st 0 circle, 1 screech (hover), 2 dive, 3 climb back */
        int16_t y = b->y >> 4;
        if (b->aux) b->aux--;
        if (b->st == 0) {
            b->timer++;
            b->x += b->dir ? 12 : -12;
            if (x > b->hx + 40) b->dir = 0; else if (x < b->hx - 40) b->dir = 1;
            b->y = (b->hy + ((b->timer & 64) ? (b->timer & 63) : 63 - (b->timer & 63)) / 8 - 4) << 4;
            if (!b->aux && ppy > y + 16 && (uint16_t)(ppx - x + 56) < 112) { b->st = 1; b->timer = 0; b->dir = ppx > x; sfx_fire(); }
        } else if (b->st == 1) {
            if (++b->timer > 26) {                            /* aim at where the player is now */
                int16_t dx = ppx - x, dy = ppy - y;
                if (dy < 16) dy = 16;
                dx = (dx * 44) / dy;
                if (dx > 48) dx = 48; else if (dx < -48) dx = -48;
                b->vx = dx; b->dir = dx > 0; b->st = 2; b->timer = 0; b->vy = 44;   /* vy: stomp check uses it */
            }
        } else if (b->st == 2) {
            b->x += b->vx; b->y += 44;
            if (++b->timer > 60 || (FLAGS_AT(x + 8, y + 14) & TF_SOLID)) { b->st = 3; b->timer = 0; b->vy = -20; }
        } else {
            b->y -= 20;                                   /* straight up: stays near its patch */
            if (y <= b->hy) { b->st = 0; b->hx = x; b->aux = 90; b->timer = 0; b->vy = 0; }
        }
        break; }
    case O_FLAME:
        b->timer++;
        if (b->timer > 90) { b->vy = -76; b->timer = 0; }
        if (b->vy || (b->y >> 4) < b->hy) { b->vy += 3; b->y += b->vy; if ((b->y >> 4) >= b->hy && b->vy > 0) { b->y = b->hy << 4; b->vy = 0; } }
        break;
    case O_BOSS: boss_update(); break;
    case O_DRAGON: dragon_update(); break;
    case O_WORM: worm_update(); break;
    case O_KING: king_update(); break;
    case O_GOO:
        b->vy += 3; b->x += b->vx; b->y += b->vy;
        if (++b->timer > 90) b->alive = 0;
        break;
    case O_BOSSBALL: case O_SEED:
        if (!b->st) b->vy += 2;                        /* st 1 = dragon fireball: straight */
        b->x += b->vx; b->y += b->vy;
        if (++b->timer > 150 || (FLAGS_AT((b->x >> 4) + 8, (b->y >> 4) + 8) & TF_SOLID)) b->alive = 0;
        break;
    }
    ocol[i] = (uint8_t)((uint16_t)C.x >> 10);
    if (!b->alive || b->alive == 2) return;
    /* fall into pit */
    if ((b->y >> 4) > (int16_t)map_hpx) { b->alive = 0; return; }
    /* player collision */
    {
        uint8_t t = b->type, ow = obj_w(t), oh = obj_h(t), ot = obj_top(t);
        int16_t ox = (b->x >> 4) + 2, oy = (b->y >> 4) + ot;
        if (overlap(ppx, ppy, pw, ph, ox, oy, ow, oh)) {
            uint8_t stompable = (t != O_FLAME && t != O_BOSSBALL && t != O_SEED && t != O_THISTLE && t != O_DRIP && !(t == O_CRAB && b->st));
            uint8_t from_above = (pvy - b->vy > 8 && ppy + ph - 6 < oy + (oh >> 1) && mount != M_LIBELLE);   /* flying: no stomps */
            if (t == O_BEETLE && b->st && !(mount == M_TANKO && (dash_t || pound))) {
                if (from_above) {                       /* stomp shell: stop it / kick it */
                    if (b->st == 2) { b->st = 1; b->timer = 0; }
                    else { b->st = 2; b->dir = (ppx + (pw >> 1)) < (x + 8); b->aux = 16; }
                    pvy = (joy & J_A) ? -70 : -44; sfx_stomp();
                } else if (b->st == 1) {                /* kick resting shell */
                    b->st = 2; b->dir = (ppx + (pw >> 1)) < (x + 8); b->aux = 16; sfx_stomp();
                } else if (!b->aux && !inv_t) player_hurt();
            } else if (stompable && from_above) {
                if (t == O_BEETLE && !(mount == M_TANKO && pound)) { b->st = 1; b->timer = 0; sfx_stomp(); }
                else { hurt_obj(b, (mount == M_TANKO && pound) ? 3 : 1); if (t == O_KING && b->alive == 1) king_split(); }
                pvy = (joy & J_A) ? -70 : -44; pound = 0;
            } else if (mount == M_TANKO && dash_t && !IS_BOSS(t)) {
                hurt_obj(b, 2);
            } else if (!inv_t && !(b->flash && IS_BOSS(t)) && !(t == O_SLIME && b->aux)) {
                player_hurt();
            }
        }
        /* shots */
        if (any_shot) for (uint8_t s = 0; s < MAX_SHOT; s++) if (shots[s].alive && t != O_BOSSBALL && t != O_SEED &&
            overlap(shots[s].x >> 4, (shots[s].y >> 4) + 4, 8, 8, ox, oy, ow, oh)) {
            shots[s].alive = 0; hurt_obj(b, 1);
        }
    }
}
/* draw the working copy C (called right after its update, camera already final) */
static void draw_cur(void) {
    int16_t sx = (int16_t)(b->x >> 4) - (int16_t)cam_x, sy = (b->y >> 4) - (int16_t)cam_y;
    uint8_t tile, fl;
    if (sx < -32 || sx > 168) return;
    if (b->flash && (frame & 2)) return;
    fl = !b->dir;
    switch (b->type) {
    case M_HOPPEL: case M_PYRO: case M_TANKO: case M_FANG: case O_LIBELLE: case O_ADLER: case O_FROSCH:
        if (mount_cd && (frame & 4)) return;
        put24(sx - 4, sy, (frame & 32) ? MF(0) : MF(1), 1); return;   /* idles facing left */
    case O_SLIME:  tile = (frame & 16) ? S_SLIME1 : S_SLIME2; break;
    case O_BEETLE:
        if (b->st) {
            if (b->st == 1 && b->timer > 180 && (frame & 4)) sx++;
            put16p(sx, sy + 2, (b->st == 2 && (frame & 4)) ? S_BEETLE2 : S_BEETLE1, S_FLIPY | (b->dir ? S_FLIPX : 0));
            return;
        }
        tile = (frame & 8) ? S_BEETLE1 : S_BEETLE2; fl = b->dir; break;
    case O_BAT:
        if (b->st == 0) { put16p(sx, sy, S_BAT2, S_FLIPY); return; }
        tile = (frame & 8) ? S_BAT1 : S_BAT2; break;
    case O_THISTLE: tile = S_DISTEL; fl = b->dir; if (b->aux) sy -= 2; break;
    case O_DRIP: if (b->st == 3) return; if (b->st == 1) sx += (b->timer & 2) ? 1 : -1; tile = S_DRIP; break;
    case O_SPIDER: tile = (b->st == 1 || b->st == 3 || (frame & 32)) ? S_SPIDER1 : S_SPIDER2; fl = 0; break;
    case O_SEED: tile = S_SEED; break;
    case O_FLAME:  tile = (frame & 8) ? S_FLAME1 : S_FLAME2; break;
    case O_CRAB:
        if (b->st) { put16p(sx + ((b->timer & 4) ? 1 : 0), sy, S_BOSS + 8, 0); return; }   /* claws up, trembling */
        put16p(sx, sy, (frame & 8) ? S_BOSS : S_BOSS + 4, 0); return;
    case O_LAVAFISH:
        if (b->alive == 2) return;
        put16p(sx, sy, (frame & 8) ? S_FISH1 : S_FISH2, b->vy > 0 ? S_FLIPY : 0); return;
    case O_VULTURE:
        fl = !b->dir;
        tile = b->st == 2 ? S_GEIER3 : b->st == 1 ? ((frame & 4) ? S_GEIER1 : S_GEIER2) : ((frame & 16) ? S_GEIER1 : S_GEIER2);
        break;
    case O_WISP:   tile = (frame & 4) ? S_FLAME1 : S_FLAME2; fl = frame & 8; break;
    case O_KNIGHT: tile = (frame & 16) ? S_KNIGHT1 : S_KNIGHT2; fl = b->dir; break;
    case O_BOSSBALL: tile = b->st ? S_FIREBALL : (b->vx && b->alive == 1) ? S_BOSSBALL : S_SHARD; fl = b->st && b->vx < 0; break;   /* falling = crystal shard */
    case O_GOO: put16p(sx, sy, (b->timer & 4) ? S_SLIME1 : S_SLIME2, (b->timer & 8) ? S_FLIPY : 0); return;
    case O_KING: {
        int8_t sq = 0;                                /* squash on the ground before a jump */
        uint8_t pr = 0;
        if (b->alive == 2) {                          /* defeated: wobble, then melt into the ground */
            uint8_t t = b->timer;
            if (t >= 72) return;                      /* burst: gone */
            sx += (t & 2) ? 1 : -1; sq = (t & 8) ? 2 : 0;
            if (t > 50) { sq = (t & 2) ? -2 : 2; sx += (t & 1) ? 2 : -2; }   /* swelling, about to pop */
        }
        else if (!b->st && b->timer > (b->hp > 3 ? 34 : 16)) sq = 2;
        put16p(sx, sy + sq, S_BOSS, pr); put16p(sx + 16, sy + sq, S_BOSS + 4, pr);
        put16p(sx, sy + 16, S_BOSS + 8, pr); put16p(sx + 16, sy + 16, S_BOSS + 12, pr);
        return; }
    case O_WORM: {                                    /* behind the floor: rises out of the ground */
        if (b->st < 2 && b->alive == 1) return;           /* underground */
        if (b->alive == 2) sx += (b->timer & 2) ? 1 : -1;
        tile = (b->st == 3 && (b->timer & 16)) || b->alive == 2 ? S_BOSS + 4 : S_BOSS;
        {   /* parts that are completely below the floor are not drawn (else they would show over the HUD) */
            int16_t fsy = b->hy - (int16_t)cam_y;
            if (sy < fsy) put16p(sx, sy, tile, S_PRIORITY);
            if (sy + 16 < fsy) put16p(sx, sy + 16, (frame & 8) ? S_BOSS + 8 : S_BOSS + 12, S_PRIORITY);
        }
        return; }
    case O_DRAGON: {
        uint8_t base = (frame & 8) ? S_BOSS : S_MOUNT;     /* wings up / down */
        if (b->alive == 2) { if (b->timer >= 70) return; sx += (b->timer & 2) ? 1 : -1; base = S_MOUNT + 16; }
        else if (b->st == 1) base = S_MOUNT + 16;          /* jaws open */
        else if (b->st == 3) base = S_MOUNT;
        if (b->dir) {                                      /* art faces left: mirror the 2x2 blocks */
            put16p(sx, sy, base + 4, S_FLIPX); put16p(sx + 16, sy, base, S_FLIPX);
            put16p(sx, sy + 16, base + 12, S_FLIPX); put16p(sx + 16, sy + 16, base + 8, S_FLIPX);
        } else {
            put16p(sx, sy, base, 0); put16p(sx + 16, sy, base + 4, 0);
            put16p(sx, sy + 16, base + 8, 0); put16p(sx + 16, sy + 16, base + 12, 0);
        }
        return; }
    case O_BOSS: {
        int8_t dy = 0;
        if (b->alive == 2) { if (b->timer >= 60) return; sx += (b->timer & 2) ? 1 : -1; }
        else if (b->flash && (frame & 4)) return;         /* blinking: just hit */
        else if (b->st == 1) { sx += (b->timer & 2) ? 1 : -1; dy = 2; }   /* crouch before the jump */
        put16p(sx, sy + dy, S_BOSS, 0); put16p(sx + 16, sy + dy, S_BOSS + 4, 0);
        put16p(sx, sy + 16, S_BOSS + 8, 0); put16p(sx + 16, sy + 16, S_BOSS + 12, 0);
        return; }
    default: return;
    }
    put16(sx, sy, tile, fl);
}
#undef b

uint8_t obj_freeze;           /* 1 = draw only (death / clear sequences) */
void objects_update(void) BANKED {
    uint8_t c0 = cam_x < 64 ? 0 : (uint8_t)((cam_x - 64) >> 6), c1 = (uint8_t)((cam_x + 224) >> 6);
    int16_t sl = (int16_t)cam_x - 40, sr = (int16_t)cam_x + 184;
    Obj *o = objs;
    ppx = px >> 4; ppy = py >> 4;
    any_shot = shots[0].alive | shots[1].alive | shots[2].alive;
    uint8_t k;
    (void)c0; (void)c1;
    if (act_dirty || !(frame & 7)) rebuild_act();
    for (k = 0; k < nact; k++) {
        uint8_t i = act[k];
        o = &objs[i];
        if (!o->alive) continue;
        if (i != boss_idx && !IS_MOUNT(o->type)) {               /* sleep just off-screen */
            int16_t x = o->x >> 4;
            if (x < sl || x > sr) {
                if (o->type == O_BOSSBALL || o->type == O_SEED || o->type == O_GOO) { o->alive = 0; ocol[i] = 0xFF; }   /* projectiles leave */
                continue;
            }
        }
        copy_obj(&C, o);
        if (!obj_freeze) obj_step(i);
        copy_obj(o, &C);
        if (C.alive) draw_cur();
        if (king_hud) { king_hud = 0; hud_draw(); }       /* after write-back: HUD reads objs[] */
        if (!C.alive) ocol[i] = 0xFF;
    }
}


