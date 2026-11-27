#pragma bank 6
/* BEAST RIDER - the big bosses (ROM bank 6): KRISTALLGOLEM, FEUERDRACHE, HOEHLENWURM.
   They work on the working copy C of objects.c (objects_update calls them BANKED). */
#include <gb/gb.h>
#include <string.h>
#include "assets.h"
#include "engine.h"
#include "sound.h"

#define b (&C)
static uint8_t tile_at(int16_t x, int16_t y) {
    if (x < 0 || x >= (int16_t)map_wpx) return T_STONE;
    if (y < 0 || y >= (int16_t)map_hpx) return T_SKY;
    return map[rowoff[(uint8_t)(y >> 3)] + (uint16_t)(x >> 3)];
}
#define FLAGS_AT(x, y) tile_flags[tile_at((x), (y))]

/* ---- KRISTALLGOLEM (world 2): stomps toward the player (faster when hurt), crouches, jumps;
   every landing shakes the cave and makes crystals rain from the ceiling (one right above the
   player); at 3 HP or less it also throws a rock. Stomp its head (ledges help). ---- */
void boss_update(void) BANKED {
    int16_t bx = b->x >> 4;
    b->timer++;
    if (b->alive == 2) {                                   /* defeated: tremble, then crumble */
        uint8_t t = b->timer;
        if (t < 60) {
            shake = (t & 2) ? 2 : -2;
            if ((t & 3) == 0) fx_spawn(bx + ((t * 7) & 31) - 2, (b->y >> 4) + ((t * 5) & 31) - 4);
        } else if (t == 60) {                              /* burst into rock shards */
            static const int8_t gvx[6] = {-30, -18, -7, 7, 18, 30};
            uint8_t k, j;
            shake = 0; sfx_boss();
            for (k = 0; k < 6; k++) {
                j = spawn_proj(O_BOSSBALL, b->x + (8 << 4), b->y + (8 << 4), gvx[k], -60 - (k & 1) * 16);
                if (j != 255) objs[j].alive = 2;           /* no collision */
            }
        }
        if (t > 110) { b->alive = 0; result = R_CLEAR; clear_t = 0; shake = 0; }
        return;
    }
    b->vy += 4; if (b->vy > 64) b->vy = 64;
    b->y += b->vy;
    if (b->vy > 0 && (FLAGS_AT(bx + 16, (b->y >> 4) + 32) & TF_SOLID)) {   /* ignores ledges */
        b->y = ((((b->y >> 4) + 32) & ~7) - 32) << 4; b->vy = 0;
        if (b->st == 2) {                                  /* landed: STOMP */
            uint8_t k;
            int16_t cx;
            b->st = 0; b->timer = 0; b->aux = 16; sfx_break();
            for (k = 0; k < 3; k++) {                      /* crystal rain: left, above, right of the player */
                cx = ppx - 36 + k * 36 + (frame & 7);
                if (cx < 10) cx = 10 + k * 6;
                if (cx > (int16_t)map_wpx - 26) cx = map_wpx - 26 - k * 6;
                spawn_proj(O_BOSSBALL, cx << 4, 16 << 4, 0, 0);
            }
            if (b->hp <= 3) spawn_proj(O_BOSSBALL, b->x + (8 << 4), b->y + (6 << 4), (ppx < bx) ? -24 : 24, -48);
        }
    }
    if (b->aux) { b->aux--; shake = (b->aux & 2) ? 2 : -2; if (!b->aux) shake = 0; }
    if (b->st == 0) {                                      /* stomp toward the player */
        uint8_t spd = 6 + (GOLEM_HP - b->hp) * 2;
        b->dir = ppx > bx + 8;
        if (b->dir) { if (bx < (int16_t)map_wpx - 56) b->x += spd; }   /* stays off the wall steps */
        else if (bx > 24) b->x -= spd;
        if (b->timer > (b->hp > 3 ? 100 : 64)) { b->st = 1; b->timer = 0; }
    } else if (b->st == 1) {                               /* crouch + tremble, then jump */
        if (b->timer > 26) { b->st = 2; b->vy = -72; }
    }
}


/* ---- FEUERDRACHE (world 4, end boss): hovers high in the volcano and flies from side to side,
   stops to spit fireballs at the player (3 at once at 4 HP or less), every second time it dives
   at the player, lands with a quake and rests on the floor for a moment, then flies up again.
   Stomp it on the floor, or jump at it from the side ledges while it hovers. ---- */
static const int8_t dbob[8] = {0, 2, 3, 3, 2, 0, -2, -2};
static void dragon_spit(void) {
    int16_t mx = (b->x >> 4) + (b->dir ? 24 : -8), my = (b->y >> 4) + 2;
    int16_t dx = ppx + (pw >> 1) - 8 - mx, dy = ppy + (ph >> 1) - 8 - my, adx = dx < 0 ? -dx : dx, vy;
    uint8_t k, j;
    if (adx < 24) adx = 24;
    vy = (dy * 20) / adx;
    if (vy > 32) vy = 32;
    if (vy < -32) vy = -32;
    for (k = 0; k < (b->hp <= 2 ? 3 : 1); k++) {
        j = spawn_proj(O_BOSSBALL, (uint16_t)mx << 4, my << 4, dx > 0 ? 20 : -20, vy + (k == 1 ? 14 : k == 2 ? -14 : 0));
        if (j != 255) objs[j].st = 1;                     /* fireball: flies straight */
    }
    sfx_fire();
}
void dragon_update(void) BANKED {
    int16_t bx = b->x >> 4, by = b->y >> 4;
    uint8_t floor_hit = FLAGS_AT(bx + 16, by + 32) & TF_SOLID;
    b->timer++;
    if (b->alive == 2) {                                   /* defeated: tumbles down, burns, bursts */
        uint8_t t = b->timer;
        if (!floor_hit) b->y += 24;
        if (t < 70) {
            shake = (t & 2) ? 2 : -2;
            if ((t & 3) == 0) fx_spawn(bx + ((t * 7) & 31) - 2, by + ((t * 5) & 31) - 4);
        } else if (t == 70) {
            static const int8_t gvx[6] = {-30, -18, -7, 7, 18, 30};
            uint8_t k, j;
            shake = 0; sfx_boss();
            for (k = 0; k < 6; k++) {
                j = spawn_proj(O_BOSSBALL, b->x + (8 << 4), b->y + (8 << 4), gvx[k], -60 - (k & 1) * 16);
                if (j != 255) objs[j].alive = 2;           /* no collision */
            }
        }
        if (t > 120) { b->alive = 0; result = R_CLEAR; clear_t = 0; shake = 0; }
        return;
    }
    if (b->st != 2) b->dir = ppx + (pw >> 1) > bx + 16;    /* faces the player (not while diving) */
    switch (b->st) {
    case 0:                                                /* hover toward the target x, bobbing */
        if (bx + 2 < b->hx) b->x += 12; else if (bx > b->hx + 2) b->x -= 12;
        b->y = (b->hy + dbob[(frame >> 3) & 7]) << 4;
        if (b->timer > (b->hp > 3 ? 80 : 60)) { b->st = 1; b->timer = 0; }
        break;
    case 1:                                                /* mouth open: spit */
        if (b->timer == 14) dragon_spit();
        if (b->timer > 34) {
            b->timer = 0;
            b->hx = (b->hx == 48) ? 84 : 48;               /* next hover spot (never above the ledges) */
            b->st = 2; b->vy = -16; sfx_boss();            /* dives after every spit (user: was too strong) */
        }
        break;
    case 2:                                                /* dive at the player */
        b->vy += 3; if (b->vy > 56) b->vy = 56;
        b->y += b->vy;
        if (ppx + (pw >> 1) > bx + 18 && bx < (int16_t)map_wpx - 48) b->x += 14;
        else if (ppx + (pw >> 1) < bx + 14 && bx > 16) b->x -= 14;
        if (b->vy > 0 && (FLAGS_AT(bx + 16, (b->y >> 4) + 32) & TF_SOLID)) {   /* landed: quake */
            b->y = ((((b->y >> 4) + 32) & ~7) - 32) << 4; b->vy = 0;
            b->st = 3; b->timer = 0; shake = 2; sfx_break();
            if (b->hp <= 2) {                              /* glowing rocks bounce off to both sides */
                spawn_proj(O_BOSSBALL, b->x, b->y + (8 << 4), -20, -56);
                spawn_proj(O_BOSSBALL, b->x + (16 << 4), b->y + (8 << 4), 20, -56);
            }
        }
        break;
    case 3:                                                /* rests on the floor: stomp it! */
        if (b->timer < 16) shake = (b->timer & 2) ? 2 : -2; else shake = 0;
        if (b->timer > (b->hp > 3 ? 110 : 85)) { b->st = 4; b->timer = 0; }
        break;
    default:                                               /* 4: flies back up */
        shake = 0;
        b->vy = -20; b->y += b->vy;
        if ((b->y >> 4) <= b->hy) { b->vy = 0; b->st = 0; b->timer = 0; }
        break;
    }
}

/* ---- HOEHLENWURM (world 3): lives under the arena floor. The ground rumbles at one of three
   burrows (usually the one nearest to the player), then it shoots up, looks around and dives again.
   Stomp its head while it is up. Below 4 HP pebbles fall when it rises; at 3 HP or less it spits
   rocks; at 2 HP or less it is quicker. Drawn behind the floor (sprite priority). ---- */
void worm_update(void) BANKED {
    int16_t bx = b->x >> 4, fy = b->hy;
    uint8_t fast = b->hp <= 2;
    b->timer++;
    if (b->alive == 2) {                                   /* defeated: thrash, sink, burst into rock */
        uint8_t t = b->timer;
        if (t < 90) {
            shake = (t & 2) ? 2 : -2;
            if (t > 20) b->y += 6;                         /* slowly sinks back into its burrow */
            if ((t & 3) == 0) fx_spawn(bx + ((t * 5) & 15) - 2, fy - 8 - ((t * 3) & 15));
        }
        if (t == 60) {
            static const int8_t gvx[6] = {-30, -18, -7, 7, 18, 30};
            uint8_t k, j;
            sfx_boss();
            for (k = 0; k < 6; k++) {
                j = spawn_proj(O_BOSSBALL, b->x, (fy - 12) << 4, gvx[k], -60 - (k & 1) * 16);
                if (j != 255) objs[j].alive = 2;           /* no collision */
            }
        }
        if (t >= 90) shake = 0;
        if (t > 120) { b->alive = 0; result = R_CLEAR; clear_t = 0; shake = 0; }
        return;
    }
    b->vy = 0;
    switch (b->st) {
    case 0:                                                /* underground: pick a burrow */
        if (b->timer > (fast ? 20 : 40)) {
            int16_t c = ppx + (pw >> 1) - 8 - b->hx;       /* player relative to the middle burrow */
            int8_t k = (c < -20) ? -1 : (c > 20) ? 1 : 0;
            if ((frame & 3) == 0) k = (k == 1) ? -1 : k + 1;   /* sometimes another hole */
            b->x = (uint16_t)(b->hx + k * 40) << 4;
            b->st = 1; b->timer = 0;
        }
        break;
    case 1:                                                /* rumble + dust: the warning */
        shake = (b->timer & 2) ? 1 : -1;
        if ((b->timer & 7) == 0) { fx_spawn(bx + ((b->timer & 8) ? 9 : -1), fy - 7); sfx_land(); }
        if (b->timer > (fast ? 26 : 40)) {
            b->st = 2; b->timer = 0; shake = 0; sfx_break();
            if (b->hp < WORM_HP) {                         /* pebbles from the ceiling above the player */
                int16_t cx = ppx - 4 + (frame & 7);
                if (cx < 10) cx = 10;
                if (cx > (int16_t)map_wpx - 26) cx = map_wpx - 26;
                spawn_proj(O_BOSSBALL, cx << 4, 16 << 4, 0, 0);
            }
        }
        break;
    case 2:                                                /* shoot up */
        b->y -= fast ? 64 : 48;                            /* vy stays 0: rising under a standing player is
                                                              a bite, not a stomp (stomp needs pvy - vy > 8) */
        if ((b->y >> 4) <= fy - 32) { b->y = (fy - 32) << 4; b->st = 3; b->timer = 0; }
        break;
    case 3:                                                /* up: look around, spit */
        b->dir = ppx > bx;
        if (b->hp <= 3 && (b->timer == 22 || (fast && b->timer == 44))) {
            spawn_proj(O_BOSSBALL, b->x, (fy - 30) << 4, b->dir ? 26 : -26, -44);
            sfx_hit();
        }
        if (b->timer > (b->hp > 3 ? 70 : 58)) { b->st = 4; b->timer = 0; }
        break;
    case 4:                                                /* dive */
        b->y += 40;
        if ((b->y >> 4) >= fy + 4) { b->y = (fy + 4) << 4; b->st = 0; b->timer = 0; }
        break;
    }
}

