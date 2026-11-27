#pragma bank 1
/* BEAST RIDER - core platformer engine */
#include <gb/gb.h>
#include <string.h>
#include "assets.h"
#include "game.h"
#include "sound.h"
#include "levels_data.h"
#include "engine.h"

/* ---------------- globals ---------------- */
uint8_t cur_level;
uint8_t hearts, max_hearts = 3, lives = 3;
uint16_t gems;
uint8_t joy, joy_prev;

/* map[] = cartridge SRAM, see engine.h */
uint16_t rowoff[64];
uint16_t mw;
uint8_t mh, fill_tile;
uint8_t lvl_objs[MAX_OBJ_DATA];
uint16_t map_wpx, map_hpx;
const LevelDef *L;

uint16_t cam_x, cam_y;
static uint16_t drawn_col;
static uint8_t drawn_row;   /* first visible tile col/row currently in VRAM */

/* player, positions in 1/16 pixel */
uint16_t px;                /* 1/16 px, unsigned: maps up to 511 tiles wide */
int16_t py, pvx, pvy;       /* non-static: visible to tests */
uint8_t pw, ph;                 /* hitbox size in pixels */
uint8_t on_ground, facing_left, coyote, jbuf, inv_t, anim_t;
uint8_t mount, mount_obj, gliding, dash_t, pound, fire_cd, mount_cd;
uint8_t result, dead_t, clear_t;
static int16_t chk_x, chk_y;           /* checkpoint, in tiles */
static uint8_t has_chk;
uint8_t frame;

/* objects */
Obj objs[MAX_OBJ];
uint8_t ocol[MAX_OBJ];          /* coarse column (64px) per object for fast culling */
uint8_t nobj;
uint8_t boss_idx;

/* player projectiles */
Shot shots[MAX_SHOT];

/* fx */
#define MAX_FX 8
int8_t shake;                   /* vertical screen shake offset (boss effects) */
typedef struct { uint8_t t, k; int16_t x, y; } Fx;   /* k: 0 sparkle, 1 dust */
static Fx fxs[MAX_FX];

/* mount stats: max speed, accel, jump vel, sprite */
/*                                none HOP PYRO TAN FANG LIB ADL FRO */
static const uint8_t m_speed[8] = {22, 22, 21, 14, 38,  24, 24, 20};
static const uint8_t m_accel[8] = {2,  3,  2,  1,  3,   3,  2,  2};
static const uint8_t m_jump[8]  = {60, 86, 62, 54, 66,  60, 60, 66};
static const int8_t rider_dy[8] = {0,  0,  1, -1,  1,   2,  1,  0};   /* rider height on each 24px mount */
/* shoot'em-up (a level with the LIBELLE): auto-scrolling screen, free flight */
#define SCROLL_SPD 14              /* 1/16 px per frame */
uint8_t shmup;
uint16_t auto_x;                   /* screen left edge, 1/16 px (non-static: tests) */
uint8_t flaps, frog_ch, frog_leap;   /* non-static: tests */
static const uint8_t hero_run[4] = {S_HERO_RUN1, S_HERO_RUN2, S_HERO_RUN3, S_HERO_RUN2};
static const uint8_t fang_run[4] = {MF(0), MF(2), MF(3), MF(1)};
static const uint8_t tanko_walk[4] = {MF(1), MF(0), MF(3), MF(0)};

/* ---------------- text ---------------- */
void print_at(uint8_t x, uint8_t y, const char *s) BANKED {
    while (*s) { uint8_t c = *s++; if (c >= 'a' && c <= 'z') c -= 32;
        set_bkg_tile_xy(x++, y, FONT_BASE + c - 32); }
}
void print_win(uint8_t x, uint8_t y, const char *s) BANKED {
    while (*s) { uint8_t c = *s++; if (c >= 'a' && c <= 'z') c -= 32;
        set_win_tile_xy(x++, y, FONT_BASE + c - 32); }
}
void num_win(uint8_t x, uint8_t y, uint16_t n, uint8_t digits) {
    x += digits;
    while (digits--) { set_win_tile_xy(--x, y, FONT_BASE + 16 + (n % 10)); n /= 10; }
}

void clear_bkg(void) BANKED {
    uint8_t row[32];
    memset(row, T_SKY, 32);
    for (uint8_t y = 0; y < 32; y++) set_bkg_tiles(0, y, 32, 1, row);
}

void hide_all_sprites(void) BANKED {
    for (uint8_t i = 0; i < 40; i++) shadow_OAM[i].y = 0;
}

/* BG tiles live in 0x8800 mode: idx<128 at 0x9000, idx>=128 at 0x8800 */
void bg_data(uint8_t first, uint8_t n, const uint8_t *d) {
    while (n--) {
        uint8_t *dst = (first < 128) ? (uint8_t *)(0x9000 + (uint16_t)first * 16)
                                     : (uint8_t *)(0x8800 + (uint16_t)(first - 128) * 16);
        set_data(dst, d, 16);
        d += 16; first++;
    }
}

void load_level_gfx(void) BANKED {
    LCDC_REG &= ~LCDCF_BG8000;
    bg_data(0, BG_TILE_COUNT, bg_tiles);
    bg_data(FONT_BASE, 64, font_tiles);
    set_sprite_data(0, SPR_TILE_COUNT, spr_tiles);
    set_sprite_data(SPR2_BASE, SPR2_TILE_COUNT, spr2_tiles);   /* extra frames behind the font */
}

/* ---------------- HUD ---------------- */
void hud_draw(void) BANKED {
    uint8_t i;
    for (i = 0; i < 5; i++)
        set_win_tile_xy(i, 0, i < hearts ? T_HUDHEART : (i < max_hearts ? T_HUDEMPTY : FONT_BASE));
    set_win_tile_xy(6, 0, T_HUDGEM);
    num_win(7, 0, gems, 3);
    print_win(11, 0, "R#");
    num_win(13, 0, lives, 1);
    {
        char w[6];
        w[0] = 'W'; w[1] = '1' + L->world; w[2] = '-'; w[3] = '1' + L->sub; w[4] = 0;
        if (boss_idx != 255) { uint8_t hp = objs[boss_idx].alive == 1 ? objs[boss_idx].hp : 0;
            w[0] = 'B'; w[1] = 'O'; w[2] = 'S'; w[3] = 'S'; w[4] = '0' + hp; w[5] = 0; }
        print_win(15, 0, w);
    }
}

/* ---------------- map ---------------- */

uint8_t tile_at(int16_t x, int16_t y) {   /* pixel coords */
    if (x < 0 || x >= (int16_t)map_wpx) return T_STONE;
    if (y < 0 || y >= (int16_t)map_hpx) return T_SKY;
    return map[rowoff[(uint8_t)(y >> 3)] + (uint16_t)(x >> 3)];
}
#define FLAGS_AT(x, y) tile_flags[tile_at((x), (y))]

void set_tile(uint16_t tx, uint8_t ty, uint8_t t) {
    map[rowoff[ty] + tx] = t;
    set_bkg_tile_xy((uint8_t)tx & 31, ty & 31, t);
}

/* BG streaming with a one-tile margin: the BG map always holds rows drawn_row-1 .. drawn_row+18 and
   columns drawn_col-1 .. drawn_col+21. The visible area needs only drawn_row..+17 / drawn_col..+20, so a
   new row may wait one frame when a column was due in the same frame - never two VRAM copies per frame
   (diagonal jumps used to overrun VBlank and drop frames). */
void draw_col(uint16_t c) {
    /* copy one map column straight into the BG map (wraps at 32 rows); waits for VRAM access per byte */
    uint8_t r = drawn_row ? drawn_row - 1 : 0, h = 20;
    const uint8_t *src;
    uint8_t *d;
    uint16_t step = mw;
    if (c >= mw || r >= mh) return;
    if (r + h > mh) h = mh - r;
    src = &map[rowoff[r] + c];
    d = (uint8_t *)0x9800 + ((uint16_t)(r & 31) << 5) + ((uint8_t)c & 31);
    do {
        uint8_t t = *src;
        while (STAT_REG & STATF_BUSY) ;
        *d = t;
        src += step; d += 32;
        if ((uint16_t)d >= 0x9C00) d -= 0x400;
    } while (--h);
}
void draw_row(uint8_t r) {
    /* copy 23 map tiles of row r straight into the BG map (wraps at 32 columns) */
    uint16_t c = drawn_col ? drawn_col - 1 : 0;
    uint8_t w = 23, vx;
    const uint8_t *src;
    uint8_t *base, *d;
    if (r >= mh || c >= mw) return;
    if (c + w > mw) w = mw - c;
    src = &map[rowoff[r] + c];
    base = (uint8_t *)0x9800 + ((uint16_t)(r & 31) << 5);
    vx = (uint8_t)c & 31; d = base + vx;
    do {
        uint8_t t = *src++;
        while (STAT_REG & STATF_BUSY) ;
        *d++ = t;
        if (++vx == 32) { vx = 0; d = base; }
    } while (--w);
}
void draw_screen(void) {
    uint8_t r, r1;
    drawn_col = cam_x >> 3; drawn_row = cam_y >> 3;
    r = drawn_row ? drawn_row - 1 : 0;
    r1 = drawn_row + 18;
    for (; r <= r1 && r < mh; r++) draw_row(r);
}

void scroll_update(void) {
    uint16_t nc = cam_x >> 3; uint8_t nr = cam_y >> 3;
    /* one copy per frame: a column first, a pending row next frame (margin makes that safe) */
    if (drawn_col < nc) { drawn_col++; draw_col(drawn_col + 21); }
    else if (drawn_col > nc) { drawn_col--; draw_col(drawn_col - 1); }
    else if (drawn_row < nr) { drawn_row++; draw_row(drawn_row + 18); }
    else if (drawn_row > nr) { drawn_row--; draw_row(drawn_row - 1); }
    /* safety net: if the camera ever got more than one tile ahead, catch up completely */
    while (drawn_col + 1 < nc) { drawn_col++; draw_col(drawn_col + 21); }
    while (drawn_col > nc + 1) { drawn_col--; draw_col(drawn_col - 1); }
    while ((uint8_t)(drawn_row + 1) < nr) { drawn_row++; draw_row(drawn_row + 18); }
    while (drawn_row > (uint8_t)(nr + 1)) { drawn_row--; draw_row(drawn_row - 1); }
    SCX_REG = (uint8_t)cam_x; SCY_REG = (uint8_t)cam_y + shake;
}

void camera_follow(uint8_t snap) {
    if (shmup) { cam_x = auto_x >> 4; cam_y = map_hpx - VIEW_H; return; }
    {
    int16_t ppx = (px >> 4) + (pw >> 1), ppy = (py >> 4) + (ph >> 1);
    int16_t tx = ppx - 80 + (facing_left ? -12 : 12);
    int16_t ty = (int16_t)cam_y;
    int16_t sy = ppy - (int16_t)cam_y;
    if (snap) ty = ppy - 72;
    else if (sy < 48) ty = ppy - 48; else if (sy > 84) ty = ppy - 84;
    if (tx < 0) tx = 0; if (tx > (int16_t)map_wpx - VIEW_W) tx = map_wpx - VIEW_W;
    if (ty < 0) ty = 0; if (ty > (int16_t)map_hpx - VIEW_H) ty = map_hpx - VIEW_H;
    if (snap) { cam_x = tx; cam_y = ty; return; }
    /* smooth horizontal, max 4px/frame (fast mounts) */
    {
        int16_t d = tx - (int16_t)cam_x;
        if (d > 4) d = (d > 24) ? 4 : (d >> 2) + 1; else if (d < -4) d = (d < -24) ? -4 : -((-d) >> 2) - 1;
        cam_x += d;
        d = ty - (int16_t)cam_y;
        if (d > 4) d = 4; else if (d < -4) d = -4;
        cam_y += d;
    }
    }
}

/* ---------------- crumbling platforms (world 3) ----------------
   standing on a CRUMBLE tile starts it: cracks (CRUMBLE2), falls away after 24 frames,
   grows back after ~3 s once the player is not in its place */
#define MAX_CRUMB 6
static uint8_t cr_t[MAX_CRUMB], cr_y[MAX_CRUMB];
static uint16_t cr_x[MAX_CRUMB];
static uint8_t has_crumble;
static uint8_t has_water, in_water;   /* world 3 lakes: sink slowly instead of dropping through */
static void crumble_touch(int16_t x, int16_t y) {
    uint8_t i, ty;
    uint16_t tx;
    if (tile_at(x, y) != T_CRUMBLE) return;
    tx = (uint16_t)x >> 3; ty = (uint8_t)(y >> 3);
    for (i = 0; i < MAX_CRUMB; i++) if (!cr_t[i]) {
        cr_t[i] = 1; cr_x[i] = tx; cr_y[i] = ty;
        set_tile(tx, ty, T_CRUMBLE2); sfx_land();
        return;
    }
}
static void crumble_update(void) {
    uint8_t i;
    for (i = 0; i < MAX_CRUMB; i++) if (cr_t[i]) {
        uint8_t t = ++cr_t[i];
        if (t == 24) { set_tile(cr_x[i], cr_y[i], fill_tile); fx_spawn(cr_x[i] << 3, cr_y[i] << 3); sfx_break(); }
        else if (t == 200) {
            int16_t x = px >> 4, y = py >> 4, tx = cr_x[i] << 3, ty = cr_y[i] << 3;
            if (x + pw > tx && x < tx + 8 && y + ph > ty && y < ty + 8) cr_t[i] = 199;   /* wait until free */
            else { set_tile(cr_x[i], cr_y[i], T_CRUMBLE); cr_t[i] = 0; }
        }
    }
}

/* ---------------- sprites ---------------- */
uint8_t oam_i;
void put16p(int16_t sx, int16_t sy, uint8_t tile, uint8_t prop) {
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
static uint8_t pprio;          /* S_PRIORITY while the player sinks in water: hidden behind the water tiles */
static void put24(int16_t sx, int16_t sy, uint8_t base, uint8_t flip) {
    OAM_item_t *o;
    if (sx < -23 || sx > 167 || sy < -15 || sy > VIEW_H + 4 || oam_i > 37) return;
    o = &shadow_OAM[oam_i];
    o[0].y = o[1].y = o[2].y = sy + 16;
    o[0].x = sx + 8; o[1].x = sx + 16; o[2].x = sx + 24;
    if (flip) { o[0].tile = base + 4; o[1].tile = base + 2; o[2].tile = base; }
    else { o[0].tile = base; o[1].tile = base + 2; o[2].tile = base + 4; }
    o[0].prop = o[1].prop = o[2].prop = (flip ? S_FLIPX : 0) | pprio;
    oam_i += 3;
}

/* copy the 4 frames of one mount type (1..4) into the S_MOUNT slot */
uint8_t mount_fit;
void mount_gfx_load(uint8_t type) {
    sprite_data_b7(S_MOUNT, MOUNT_TILES, mount24_tiles + (uint16_t)(type - 1) * (MOUNT_TILES * 16));
}

/* ---------------- fx ---------------- */
static uint8_t fx_live;          /* number of running effects (lets misc_draw skip the loop) */
void fx_spawn(int16_t x, int16_t y) BANKED {
    for (uint8_t i = 0; i < MAX_FX; i++) if (!fxs[i].t) { fxs[i].t = 16; fxs[i].k = 0; fxs[i].x = x; fxs[i].y = y; fx_live++; return; }
}
static void dust_spawn(int16_t x, int16_t y) {
    for (uint8_t i = 0; i < MAX_FX; i++) if (!fxs[i].t) { fxs[i].t = 12; fxs[i].k = 1; fxs[i].x = x; fxs[i].y = y; fx_live++; return; }
}

/* ---------------- objects ---------------- */
/* ---------------- player ---------------- */
void dismount(uint8_t lost) {
    Obj *b = &objs[mount_obj];
    b->alive = 1;
    if (lost) { b->x = b->hx << 4; b->y = b->hy << 4; }
    else { b->x = px + (2 << 4); b->y = py + (6 << 4); }   /* centre of the 20px box */
    SETCOL(mount_obj); act_dirty = 1;
    mount = M_NONE; gliding = dash_t = pound = 0;
    pw = 10; ph = 14; py += 8 << 4; px += 5 << 4;
    mount_cd = 40;
    sfx_mount();
}

void player_hurt(void) BANKED {
    if (inv_t || result) return;
    if (mount && !shmup) {
        if (mount == M_TANKO && objs[mount_obj].hp == 1) { objs[mount_obj].hp = 2; }
        else { objs[mount_obj].hp = 1; dismount(1); pvy = -48; }
        inv_t = 90; sfx_hurt();
        return;
    }
    inv_t = 90; pvy = -40; sfx_hurt();
    if (hearts) hearts--;
    if (!hearts) { result = R_DEAD; dead_t = 0; sfx_die(); }
    hud_draw();
}

void player_spawn(void) {
    int16_t tx = has_chk ? chk_x : L->sx, ty = has_chk ? chk_y : L->sy;
    pw = 10; ph = 14;
    px = (tx * 8 + 3) << 4; py = (ty * 8 - 6) << 4;
    pvx = pvy = 0; mount = M_NONE; inv_t = 60; mount_cd = 0; in_water = 0;
    gliding = dash_t = pound = fire_cd = 0; facing_left = 0; flaps = frog_ch = frog_leap = 0;
}

uint8_t solid_h(int16_t x, int16_t y0, uint8_t h) {
    /* checks a vertical line at x from y0..y0+h-1 */
    uint8_t f;
    int16_t y = y0;
    for (;;) {
        f = FLAGS_AT(x, y);
        if (f & TF_SOLID) {
            if ((f & TF_BREAK) && mount == M_TANKO && dash_t) {
                set_tile(x >> 3, y >> 3, fill_tile); fx_spawn(x & ~7, y & ~7); sfx_break();
            } else return 1;
        }
        if (y == y0 + h - 1) return 0;
        y += 7; if (y > y0 + h - 1) y = y0 + h - 1;
    }
}

void touch_tiles(void) {
    int16_t x0 = (px >> 4) + 1, y0 = (py >> 4) + 1;
    uint16_t tx0 = x0 >> 3, tx1 = (x0 + pw - 3) >> 3, tx;
    uint8_t ty0, ty1, ty;
    int16_t y1 = (py >> 4) + ph - 2;
    if (y1 < 0) return;                       /* completely above the map */
    if (y0 < 0) y0 = 0;
    if (y0 >= (int16_t)map_hpx) return;
    ty0 = y0 >> 3;
    ty1 = (uint8_t)(y1 >> 3);
    if (ty1 >= mh) ty1 = mh - 1;
    for (ty = ty0; ty <= ty1; ty++) {
        uint8_t *row = &map[rowoff[ty]];
        for (tx = tx0; tx <= tx1; tx++) {
            uint8_t t = row[tx], f = tile_flags[t];
            if (!f || (f & (TF_SOLID | TF_ONEWAY))) continue;
            if ((f & (TF_GEM | TF_HEART)) == (TF_GEM | TF_HEART)) {   /* extra life (Rik head) */
                set_tile(tx, ty, fill_tile); if (lives < 9) lives++; sfx_1up(); hud_draw(); }
            else if (f & TF_GEM) { set_tile(tx, ty, fill_tile); gems++; sfx_gem();
                if (gems >= 100) { gems -= 100; if (lives < 9) lives++; sfx_1up(); } hud_draw(); }
            else if (f & TF_HEART) { set_tile(tx, ty, fill_tile); if (max_hearts < 5 && hearts == max_hearts) max_hearts++;
                hearts = max_hearts; sfx_1up(); hud_draw(); }
            else if (f & TF_CHECK) { set_tile(tx, ty, T_FLAGUP); has_chk = 1; chk_x = tx; chk_y = ty; sfx_check(); }
            else if ((f & TF_EXIT) && !result) { result = R_CLEAR; clear_t = 0; sfx_clear(); }
            else if ((f & TF_HAZARD) && !inv_t) {
                if (mount == M_TANKO && t == T_SPIKES) { /* armour ignores spikes */ }
                else { player_hurt(); pvy = -56; }
            }
        }
    }
}

/* checkpoints trigger when the player passes their column (any height) */
static uint16_t last_col = 0xFFFF;
void check_column(void) {
    uint16_t tx = ((px >> 4) + (pw >> 1)) >> 3;
    int8_t ty;
    if (tx == last_col) return;
    last_col = tx;
    ty = (int8_t)((py >> 4) >> 3) - 3;
    for (uint8_t k = 0; k < 8; k++, ty++) {
        if (ty < 0 || ty >= (int8_t)mh) continue;
        if (map[rowoff[ty] + tx] == T_FLAGDOWN) {
            set_tile(tx, ty, T_FLAGUP); has_chk = 1; chk_x = tx; chk_y = ty; sfx_check(); return;
        }
    }
}

void fire_shot(void) {
    for (uint8_t i = 0; i < MAX_SHOT; i++) if (!shots[i].alive) {
        Shot *s = &shots[i];
        s->alive = 1; s->t = 0;
        s->x = px + ((facing_left ? -8 : pw) << 4); s->y = py;
        s->vx = facing_left ? -52 : 52;
        if (mount == M_LIBELLE) { s->x -= 6 << 4; s->y += 5 << 4; }   /* out of the dragonfly's mouth, not its back */
        fire_cd = 14; sfx_fire();
        return;
    }
}

void player_update(void) {
    uint8_t pressed = joy & ~joy_prev;
    uint8_t ms = m_speed[mount], acc = m_accel[mount];
    int16_t maxs = ms;
    int16_t x, y, nx;

    if (inv_t) inv_t--;
    if (mount_cd) mount_cd--;
    if (fire_cd) fire_cd--;

    /* abilities */
    if ((pressed & J_SELECT) && mount && !shmup) dismount(0);
    if (mount == M_PYRO && (pressed & J_B) && !fire_cd) fire_shot();
    if (mount == M_LIBELLE) {                          /* free flight: d-pad in 8 directions, B/A = rapid fire */
        int16_t tx = SCROLL_SPD, ty = 0;
        if (joy & J_LEFT) tx -= 26; else if (joy & J_RIGHT) tx += 22;
        if (joy & J_UP) ty = -22; else if (joy & J_DOWN) ty = 22;
        pvx += (tx - pvx) >> 2; pvy += (ty - pvy) >> 2;
        if (pvx > tx - 4 && pvx < tx + 4) pvx = tx;   /* >>2 rounds away small rests */
        if (pvy > ty - 4 && pvy < ty + 4) pvy = ty;
        if ((joy & (J_A | J_B)) && !fire_cd) { fire_shot(); fire_cd = 18; }   /* ~2 shots in the air */
        facing_left = 0; anim_t++;
        goto moved;
    }
    if (mount == M_FROSCH) {                           /* hold B on the ground: charge, release: super leap */
        if (on_ground && (joy & J_B)) { if (frog_ch < 48) frog_ch++; pvx = 0; maxs = 0; }   /* full after 0.8 s */
        else if (frog_ch) {
            if (on_ground) {
                uint8_t c = frog_ch >> 1;
                pvy = -(int16_t)(52 + c + (c >> 1));
                pvx = facing_left ? -(int16_t)(18 + c) : (18 + c);
                frog_leap = 1; on_ground = 0; coyote = jbuf = 0; sfx_cry(M_FROSCH);
            }
            frog_ch = 0;
        }
    }
    if (mount == M_TANKO && (pressed & J_B) && !dash_t && on_ground) { dash_t = 24; sfx_dash(); }
    if (mount == M_FANG && (joy & J_B)) maxs = 52;     /* sprint */
    if (!mount && (joy & J_B)) maxs = 30;              /* run */
    if (dash_t) { dash_t--; pvx = facing_left ? -48 : 48; }

    /* horizontal */
    if (!dash_t && !(frog_leap && pvx)) {         /* frog leap: no steering, unless stopped by a wall */
        if (joy & J_LEFT) { facing_left = 1; pvx -= (pvx > 0) ? acc * 2 : acc; if (pvx < -maxs) pvx += 2; if (pvx < -maxs - 4) pvx = -maxs; }
        else if (joy & J_RIGHT) { facing_left = 0; pvx += (pvx < 0) ? acc * 2 : acc; if (pvx > maxs) pvx -= 2; if (pvx > maxs + 4) pvx = maxs; }
        else { uint8_t fr = on_ground ? 2 : 1; if (pvx > fr) pvx -= fr; else if (pvx < -(int16_t)fr) pvx += fr; else pvx = 0; }
    }

    if (mount == M_ADLER) {   /* before the jump: the take-off press is not a beat */                            /* flap: up to 3 extra wing beats in the air */
        if (on_ground) flaps = 0;
        else if ((pressed & J_A) && flaps < 3 && !coyote) { pvy = -52; flaps++; jbuf = 0; anim_t = 0; sfx_jump(); pressed &= ~J_A; }
    }
    /* jump: buffer + coyote */
    if (pressed & J_A) jbuf = 6; else if (jbuf) jbuf--;
    if (on_ground) coyote = 6; else if (coyote) coyote--;
    if (jbuf && coyote) {
        pvy = -(int16_t)m_jump[mount];
        if (mount == M_FANG && (pvx > 30 || pvx < -30)) pvy -= 6;
        jbuf = coyote = 0; on_ground = 0; sfx_jump();
    }
    /* ground pound (tanko) */
    if (mount == M_TANKO && !on_ground && (pressed & J_DOWN)) { pound = 1; pvy = 72; pvx = 0; }

    /* gravity, variable jump height */
    if (pvy < 0 && ((joy & J_A) || frog_leap || mount == M_ADLER)) pvy += 3;   /* eagle: floaty, taps count fully */
    else pvy += 5;
    gliding = 0;
    if (mount == M_PYRO && (joy & J_A) && pvy > 10) { pvy = 10; gliding = 1; }
    if (pvy > 72) pvy = 72;

    /* dark water: braked, you sink slowly (no jumping, barely any steering); head under = lost life */
    if (has_water) {
        int16_t cx = (px >> 4) + (pw >> 1), fy = (py >> 4) + ph - 3;
        uint8_t t = (in_water && fy >= (int16_t)map_hpx) ? T_WATER : tile_at(cx, fy);   /* feet below the map: still water */
        if (t == T_WATER_TOP || t == T_WATER) {
            if (!in_water) { in_water = 1; fx_spawn(cx - 8, (fy & ~7) - 10); sfx_land(); }
            if (pvy > 5) pvy = 5;
            if (pvy < 0) pvy = 5;
            if (pvx > 4) pvx = 4; else if (pvx < -4) pvx = -4;
            gliding = dash_t = 0; coyote = 0;
            if ((frame & 15) == 0) fx_spawn(cx - 8 + (frame & 16 ? 3 : -3), (py >> 4) - 6);   /* bubbles */
            t = tile_at(cx, (py >> 4) + 3);
            if (t == T_WATER && !result)                   /* head in the deep row: gone (~1 s) */ { hearts = 0; result = R_DEAD; dead_t = 0; sfx_die(); hud_draw(); }
        }
    }

moved:
    /* just mounted: the 20px box may overlap a wall -> push it out sideways */
    if (mount_fit) {
        uint8_t k;
        mount_fit = 0;
        for (k = 0; k < 10; k++) {
            int16_t lx = px >> 4, ty = py >> 4;
            if (solid_h(lx, ty, ph)) px += 1 << 4;
            else if (solid_h(lx + pw - 1, ty, ph)) px -= 1 << 4;
            else break;
        }
    }

    /* move X */
    { uint16_t ox = px; px += pvx; if (pvx < 0 && px > ox) px = 0; }   /* no wrap at left edge */
    x = px >> 4; y = py >> 4;
    if (pvx > 0) {
        nx = x + pw - 1;
        if (solid_h(nx, y, ph)) { px = ((nx & ~7) - pw) << 4; pvx = 0; if (dash_t) dash_t = 0; }
    } else if (pvx < 0) {
        if (solid_h(x, y, ph)) { px = (((x + 8) & ~7)) << 4; pvx = 0; if (dash_t) dash_t = 0; }
    }

    /* move Y */
    {
        int16_t oldbot = (py >> 4) + ph;
        py += pvy;
        x = px >> 4; y = py >> 4;
        on_ground = 0;
        if (pvy >= 0) {
            int16_t by = y + ph;
            uint8_t fl = FLAGS_AT(x + 1, by), fr = FLAGS_AT(x + pw - 2, by);
            uint8_t f = fl | fr;
            if ((f & TF_SOLID) || ((f & TF_ONEWAY) && oldbot <= (by & ~7))) {
                if (pound && (f & TF_BREAK)) {
                    if (fl & TF_BREAK) { set_tile((x + 1) >> 3, by >> 3, fill_tile); fx_spawn((x + 1) & ~7, by & ~7); }
                    if (fr & TF_BREAK) { set_tile((x + pw - 2) >> 3, by >> 3, fill_tile); fx_spawn((x + pw - 2) & ~7, by & ~7); }
                    sfx_break();
                } else {
                    if (pound) { pound = 0; sfx_land(); }
                    if (pvy > 56) dust_spawn(x + (pw >> 1) - 8, (by & ~7) - 16);
                    py = ((by & ~7) - ph) << 4; pvy = 0; on_ground = 1; frog_leap = 0;
                    if (has_crumble) { crumble_touch(x + 1, by); crumble_touch(x + pw - 2, by); }
                }
            }
        } else {
            uint8_t f = FLAGS_AT(x + 1, y) | FLAGS_AT(x + pw - 2, y);
            if (f & TF_SOLID) { py = (((y + 8) & ~7)) << 4; pvy = 0; }
        }
    }

    if (shmup) {                                       /* stay on screen; squeezed against a wall = lost life */
        int16_t l = (int16_t)(auto_x >> 4), sx = (px >> 4) - l;
        if (sx < 0) {
            px = (uint16_t)l << 4;
            if ((solid_h(l, py >> 4, ph) || solid_h(l + pw - 1, py >> 4, ph)) && !result) { hearts = 0; result = R_DEAD; dead_t = 0; sfx_die(); hud_draw(); }
        } else if (sx > VIEW_W - 22) px = (uint16_t)(l + VIEW_W - 22) << 4;
        if (py < 8 << 4) py = 8 << 4;
    }
    /* pit */
    if ((py >> 4) > (int16_t)map_hpx + 8 && !result) { hearts = 0; result = R_DEAD; dead_t = 0; sfx_die(); hud_draw(); }

    touch_tiles();
    check_column();
    if (pvx || !on_ground) anim_t += (pvx > 24 || pvx < -24) ? 2 : 1; else anim_t = 0;
}

void shots_update(void) {
    for (uint8_t i = 0; i < MAX_SHOT; i++) {
        Shot *s = &shots[i];
        if (!s->alive) continue;
        s->x += s->vx;
        if (++s->t > 40) { s->alive = 0; continue; }
        {
            int16_t x = (s->x >> 4) + 4, y = (s->y >> 4) + 8;
            uint8_t f = FLAGS_AT(x, y);
            if (f & TF_SOLID) {
                s->alive = 0;
                if (f & TF_BREAK) {
                    set_tile(x >> 3, y >> 3, fill_tile); sfx_break();
                    if (shmup) {                                /* flying: the cracked blocks above and below go too */
                        if (FLAGS_AT(x, y - 8) & TF_BREAK) set_tile(x >> 3, (y - 8) >> 3, fill_tile);
                        if (FLAGS_AT(x, y + 8) & TF_BREAK) set_tile(x >> 3, (y + 8) >> 3, fill_tile);
                    }
                }
                fx_spawn(x - 8, y - 8);
            }
        }
    }
}

void player_draw(void) {
    int16_t sx = (px >> 4) - (int16_t)cam_x, sy = (py >> 4) - (int16_t)cam_y;
    uint8_t t;
    if (inv_t && (frame & 4) && !result) return;
    pprio = in_water ? S_PRIORITY : 0;
    if (mount) {
        uint8_t mt, bob = 0, walk = (pvx && on_ground);
        if (mount == M_LIBELLE) {                               /* wings always beating */
            mt = MF((frame >> 2) & 3); bob = (frame & 8) ? 1 : 0;
        } else if (mount == M_ADLER) {
            if (on_ground) { mt = (walk && (anim_t & 8)) ? MF(4) : MF(0); bob = mt == MF(4); }   /* stride */
            else if (pvy < 8 || anim_t < 12) mt = (frame & 4) ? MF(1) : MF(2);   /* rising / just flapped */
            else mt = MF(3);                                    /* gliding down */
        } else if (mount == M_FROSCH) {
            if (frog_ch) { mt = MF(1); bob = 2; }               /* crouched, charging */
            else if (!on_ground) mt = (pvy < 0) ? MF(2) : MF(3);
            else { mt = (walk && (anim_t & 8)) ? MF(1) : MF(0); bob = (mt == MF(1)) ? 2 : 0; }
        } else if (mount == M_FANG) {                                  /* 4-phase gallop */
            mt = !on_ground ? MF(2) : walk ? fang_run[(anim_t >> 2) & 3] : MF(0);
            bob = walk && ((anim_t >> 2) & 3) == 2;             /* rider dips with the gathered phase */
        } else if (mount == M_HOPPEL) {                         /* hop, fall, crouch */
            if (!on_ground) mt = (pvy < 0) ? MF(1) : MF(3);
            else mt = (walk && (anim_t & 8)) ? MF(2) : MF(0);
            bob = (mt == MF(2)) ? 2 : 0;
        } else if (mount == M_TANKO) {                          /* plodding: step, stand, other step, stand */
            mt = walk ? tanko_walk[(anim_t >> 3) & 3] : MF(0);
            bob = (mt != MF(0));
        } else if (gliding) {
            mt = (frame & 16) ? MF(2) : ((frame & 8) ? MF(0) : MF(2));   /* glide, flap now and then */
        } else {
            mt = (walk && (anim_t & 8)) ? MF(1) : MF(0);
            bob = walk && (anim_t & 8);
        }
        /* 24px mount over the 20px box; the rider sits on its back, the head sticks out in front */
        put24(sx - 2, sy + 6, mt, facing_left);
        put16p(facing_left ? sx + 3 : sx + 1, sy - 3 + bob + rider_dy[mount], on_ground ? S_HERO_RIDE : S_HERO_RIDE2, (facing_left ? S_FLIPX : 0) | pprio);
    } else {
        if (inv_t > 70) t = S_HERO_HURT;                        /* first moments after a hit */
        else if (!on_ground) t = (pvy < 16) ? S_HERO_JUMP : S_HERO_FALL;
        else if (pvx) t = hero_run[(anim_t >> 3) & 3];
        else t = ((frame & 127) < 6 && !(frame & 128)) ? S_HERO_BLINK : S_HERO_IDLE;
        put16p(sx - 3, sy - 2, t, (facing_left ? S_FLIPX : 0) | pprio);
    }
}

void misc_draw(void) {
    uint8_t i;
    if (shots[0].alive | shots[1].alive | shots[2].alive)
        for (i = 0; i < MAX_SHOT; i++) if (shots[i].alive)
            put16((shots[i].x >> 4) - (int16_t)cam_x, (shots[i].y >> 4) - (int16_t)cam_y, S_FIREBALL, shots[i].vx < 0);
    if (fx_live) {
        Fx *f = fxs;
        for (i = 0; i < MAX_FX; i++, f++) if (f->t) {
            if (!--f->t) fx_live--;
            if (f->k) put16(f->x - (int16_t)cam_x, f->y - (int16_t)cam_y, S_DUST, f->t & 4);
            else put16(f->x - (int16_t)cam_x, f->y - (int16_t)cam_y - (16 - f->t), S_SPARKLE, f->t & 4);
        }
    }
}

/* ---------------- level flow ---------------- */
void level_start(uint8_t fresh) BANKED {
    uint8_t i;
    DISPLAY_OFF;
    L = &levels[cur_level];
    mw = L->w; mh = L->h; fill_tile = L->fill;
    map_wpx = (uint16_t)mw * 8; map_hpx = (uint16_t)mh * 8;
    for (i = 0; i < 64; i++) rowoff[i] = (uint16_t)i * mw;
    if (fresh) has_chk = 0;
    disable_interrupts();
    LVL_LOAD(cur_level, map, lvl_objs);
    enable_interrupts();
    last_col = 0xFFFF;
    if (has_chk) set_tile(chk_x, chk_y, T_FLAGUP);
    memset(cr_t, 0, sizeof(cr_t));
    { uint16_t k, n = (uint16_t)mw * mh; has_crumble = has_water = 0;
      for (k = 0; k < n; k++) if (map[k] == T_CRUMBLE) { has_crumble = 1; break; }
      for (k = n - mw; k < n; k++) if (map[k] == T_WATER) { has_water = 1; break; } }   /* water lies in the bottom row */
    spawn_objects();
    { uint8_t k; shmup = 0;
      for (k = 0; k < nobj; k++) if (IS_MOUNT(objs[k].type)) {
          mount_gfx_load(MOUNT_OF(objs[k].type));
          if (objs[k].type == O_LIBELLE) { shmup = 1; mount_obj = k; }
          break; } }
    memset(shots, 0, sizeof(shots)); memset(fxs, 0, sizeof(fxs)); fx_live = 0;
    hearts = max_hearts;
    player_spawn();
    if (shmup) {                     /* start (or respawn) already flying */
        int16_t l = (px >> 4) - 32;
        objs[mount_obj].alive = 0; SETCOL(mount_obj);
        mount = M_LIBELLE; pw = 20; ph = 22; py -= 8 << 4;
        if (l < 0) l = 0;
        auto_x = (uint16_t)l << 4;
    }
    result = R_NONE;
    camera_follow(1);
    clear_bkg();
    draw_screen();
    SCX_REG = cam_x; SCY_REG = cam_y; shake = 0;
    BGP_REG = (L->world == 2) ? 0xE5 : 0xE4;   /* TIEFE HOEHLEN: darker (white -> light grey) */
    /* HUD window: one row at the bottom */
    for (i = 0; i < 20; i++) set_win_tile_xy(i, 0, FONT_BASE);
    hud_draw();
    move_win(7, VIEW_H);
    hide_all_sprites();
    SHOW_BKG; SHOW_WIN; SHOW_SPRITES; SPRITES_8x16;
    music_play(L->music);
    DISPLAY_ON;
}

uint8_t level_frame(void) BANKED {
    frame++;
    if (result == R_DEAD) {
        if (++dead_t == 1) music_stop();
        if (dead_t > 90) return R_DEAD;
        py -= dead_t < 20 ? 24 : -32;
    } else if (result == R_CLEAR) {
        if (++clear_t == 1) music_stop();
        if (clear_t > 100) return R_CLEAR;
    } else {
        if (shmup && (auto_x >> 4) < map_wpx - VIEW_W) auto_x += SCROLL_SPD;
        player_update();
        shots_update();
        if (has_crumble) crumble_update();
        if (L->world == 4 && boss_idx != 255 && objs[boss_idx].alive == 0 && !result) { result = R_CLEAR; clear_t = 0; }
    }
    camera_follow(0);
    DISABLE_OAM_DMA;                 /* no half-drawn sprite frames if we overrun into VBlank */
    oam_i = 5;                       /* slots 0..4 reserved for the player (rider 2 + 24px mount 3; drawn last, on top) */
    obj_freeze = result != 0;
    objects_update();                /* update + draw in one pass */
    misc_draw();
    { uint8_t keep = oam_i; oam_i = 0; player_draw();
      while (oam_i < 5) shadow_OAM[oam_i++].y = 0;
      oam_i = keep; }
    { static uint8_t prev_oam = 40;                 /* hide only sprites used last frame */
      uint8_t k = oam_i; OAM_item_t *q = &shadow_OAM[k];
      for (; k < prev_oam; k++, q++) q->y = 0;
      prev_oam = oam_i; }
    ENABLE_OAM_DMA;
    wait_vbl_done();
    scroll_update();
    return R_NONE;
}
