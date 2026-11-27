/* BEAST RIDER - main loop, menus and screens */
#include <gb/gb.h>
#include <string.h>
#include "assets.h"
#include "game.h"
#include "sound.h"
#include "title_data.h"

static void vbl_isr(void) { music_update(); }

static void read_joy(void) { joy_prev = joy; joy = joypad(); }

static void screen_begin(void) {
    DISPLAY_OFF;
    HIDE_WIN; hide_all_sprites();
    SCX_REG = SCY_REG = 0;
    clear_bkg();
}

static void screen_end(void) { SHOW_BKG; DISPLAY_ON; }

static uint8_t wait_start(uint8_t blink_y, const char *msg) {
    uint8_t t = 0;
    for (;;) {
        read_joy();
        if ((joy & ~joy_prev) & (J_START | J_A)) { sfx_menu(); return joy; }
        t++;
        if (msg) {
            if (t == 1) print_at((20 - strlen(msg)) >> 1, blink_y, msg);
            if (t == 40) { for (uint8_t i = 0; i < 20; i++) set_bkg_tile_xy(i, blink_y, T_SKY); }
            if (t == 64) t = 0;
        }
        wait_vbl_done();
    }
}

void sprite_data_b7(uint8_t first, uint8_t n, const uint8_t *src);
/* parades: frame 0 of all four 24px mounts side by side in the mount slot */
static void parade_load(void) {
    uint8_t m;
    for (m = 0; m < 4; m++) sprite_data_b7(S_MOUNT + m * 6, 6, mount24_tiles + (uint16_t)m * (MOUNT_TILES * 16));
}
static void parade_put(uint8_t s, uint8_t x, uint8_t y, uint8_t t, uint8_t w) {
    uint8_t c;
    for (c = 0; c < (w >> 3); c++) { set_sprite_tile(s + c, t + c * 2); set_sprite_prop(s + c, 0); move_sprite(s + c, x + c * 8, y); }
}

void sprite_data_b7(uint8_t first, uint8_t n, const uint8_t *src) {
    uint8_t ob = _current_bank;
    SWITCH_ROM(7); set_sprite_data(first, n, src); SWITCH_ROM(ob);
}

/* title: a real illustration (tools/make_title.py, data in bank 7) instead of in-game graphics */
static void title_screen(void) {
    uint8_t row[20], t = 0, ob = _current_bank;
    screen_begin();
    SWITCH_ROM(TITLE_BANK);
    set_bkg_data(0, TITLE_TILES < 128 ? TITLE_TILES : 128, title_tiles);
    if (TITLE_TILES > 128) set_bkg_data(192, TITLE_TILES - 128, title_tiles + 128 * 16);   /* behind the font */
    set_bkg_tiles(0, 0, 20, 18, title_map);
    memcpy(row, title_map + TITLE_PRESS_ROW * 20, 20);
    SWITCH_ROM(ob);
    screen_end();
    music_play(SONG_TITLE);
    for (;;) {                                         /* blink PRESS START */
        read_joy();
        if ((joy & ~joy_prev) & (J_START | J_A)) { sfx_menu(); break; }
        if (++t == 40) fill_bkg_rect(0, TITLE_PRESS_ROW, 20, 1, TITLE_BLANK);
        else if (t == 64) { set_bkg_tiles(0, TITLE_PRESS_ROW, 20, 1, row); t = 0; }
        wait_vbl_done();
    }
    DISPLAY_OFF;
    load_level_gfx();                                  /* the title overwrote BG and extra sprite tiles */
}

static const char *world_names[5] = {"GRUENWALD", "KRISTALLHOEHLEN", "TIEFE HOEHLEN", "FEUERBERGE", "SCHATTENBURG"};

static void intro_card(void) {
    char buf[12];
    const LevelDef *l = &levels[cur_level];
    screen_begin();
    music_stop();
    buf[0] = 'W'; buf[1] = 'E'; buf[2] = 'L'; buf[3] = 'T'; buf[4] = ' '; buf[5] = '1' + l->world;
    buf[6] = '-'; buf[7] = '1' + l->sub; buf[8] = 0;
    if (l->music == SONG_BOSS) { buf[7] = 'B'; buf[8] = 'O'; buf[9] = 'S'; buf[10] = 'S'; buf[11] = 0; }
    print_at(l->music == SONG_BOSS ? 4 : 6, 5, buf);
    print_at((20 - strlen(world_names[l->world])) >> 1, 7, world_names[l->world]);
    print_at((20 - strlen(l->name)) >> 1, 9, l->name);
    print_at(6, 12, "R#");
    set_bkg_tile_xy(8, 12, FONT_BASE + 16 + lives);
    set_bkg_tile_xy(11, 12, T_HUDGEM);
    {
        uint16_t g = gems;
        set_bkg_tile_xy(14, 12, FONT_BASE + 16 + g % 10); g /= 10;
        set_bkg_tile_xy(13, 12, FONT_BASE + 16 + g % 10); g /= 10;
        set_bkg_tile_xy(12, 12, FONT_BASE + 16 + g % 10);
    }
    screen_end();
    for (uint8_t i = 0; i < 120; i++) { read_joy(); if ((joy & ~joy_prev) & J_START) break; wait_vbl_done(); }
}

/* debug level select: hold SELECT while pressing START on the title screen.
   UP/DOWN (or LEFT/RIGHT) choose, A/START play, B back to normal start. */
static uint8_t level_select(void) {
    uint8_t sel = 0, i;
    char buf[21];
    screen_begin();
    print_at(4, 3, "LEVEL SELECT");
    print_at(2, 13, "A START  B NORMAL");
    screen_end();
    sfx_menu();
    for (;;) {
        const LevelDef *l = &levels[sel];
        uint8_t n = 0, p;
        buf[n++] = 'W'; buf[n++] = '1' + l->world; buf[n++] = '-';
        if (l->music == SONG_BOSS) { buf[n++] = 'B'; } else buf[n++] = '1' + l->sub;
        buf[n++] = ' '; buf[n++] = ' ';
        buf[n++] = '0' + sel / 10; buf[n++] = '0' + sel % 10;
        while (n < 18) buf[n++] = ' ';
        buf[n] = 0;
        print_at(2, 7, buf);
        for (p = 0; p < 18; p++) buf[p] = ' ';
        for (p = 0; l->name[p] && p < 18; p++) buf[p] = l->name[p];
        buf[18] = 0;
        print_at(2, 9, buf);
        for (;;) {
            uint8_t pr;
            wait_vbl_done(); read_joy();
            pr = joy & ~joy_prev;
            if (pr & (J_UP | J_RIGHT)) { sel = (sel + 1 < NUM_LEVELS) ? sel + 1 : 0; sfx_menu(); break; }
            if (pr & (J_DOWN | J_LEFT)) { sel = sel ? sel - 1 : NUM_LEVELS - 1; sfx_menu(); break; }
            if (pr & (J_A | J_START)) { for (i = 0; i < 8; i++) wait_vbl_done(); return sel; }
            if (pr & J_B) return 0;
        }
    }
}

static uint8_t pause_menu(void) {
    music_stop();
    sfx_menu();
    print_win(0, 0, "  -- PAUSE --       ");
    for (;;) {
        read_joy();
        if ((joy & ~joy_prev) & J_START) break;
        if ((joy & J_SELECT) && (joy & J_B)) return 1;   /* quit to title */
        wait_vbl_done();
    }
    print_win(0, 0, "                    ");
    hud_draw();
    music_play(levels[cur_level].music);
    return 0;
}

static void game_over(void) {
    screen_begin();
    print_at(5, 7, "GAME OVER");
    print_at(3, 10, "DIE BESTIEN");
    print_at(3, 11, "WARTEN AUF DICH");
    screen_end();
    music_play(SONG_GAMEOVER);
    wait_start(14, "PRESS START");
}

static void victory(void) {
    uint8_t i;
    screen_begin();
    for (i = 0; i < 20; i++) { set_bkg_tile_xy(i, 0, T_GEM); set_bkg_tile_xy(i, 17, T_GEM); }
    print_at(4, 3, "GESCHAFFT!");
    print_at(1, 6, "DER SCHATTENKOENIG");
    print_at(1, 7, "IST BESIEGT UND");
    print_at(1, 8, "DIE BESTIEN SIND");
    print_at(1, 9, "WIEDER FREI.");
    print_at(1, 12, "EDELSTEINE:");
    {
        uint16_t g = gems;
        set_bkg_tile_xy(15, 12, FONT_BASE + 16 + g % 10); g /= 10;
        set_bkg_tile_xy(14, 12, FONT_BASE + 16 + g % 10); g /= 10;
        set_bkg_tile_xy(13, 12, FONT_BASE + 16 + g % 10);
    }
    print_at(4, 15, "DANKE FUERS");
    print_at(6, 16, "SPIELEN!");
    SHOW_SPRITES;
    {
        parade_load();
        parade_put(0, 124 + 3, 16 + 20 - 8, S_HERO_RIDE, 16);     /* hero flies off on PYRO */
        parade_put(2, 124, 16 + 20, S_MOUNT + 6, 24);
        parade_put(5, 24, 16 + 104, S_MOUNT, 24);
        parade_put(8, 72, 16 + 104, S_MOUNT + 12, 24);
        parade_put(11, 120, 16 + 104, S_MOUNT + 18, 24);
    }
    screen_end();
    music_play(SONG_VICTORY);
    for (i = 0; i < 90; i++) wait_vbl_done();
    wait_start(14, 0);
    hide_all_sprites();
}

void main(void) {
    DISPLAY_OFF;
    ENABLE_RAM;                  /* level map lives in cartridge SRAM (0xA000) */
    BGP_REG = OBP0_REG = 0xE4;   /* 11 10 01 00 */
    OBP1_REG = 0xD0;
    sound_init();
    load_level_gfx();
    CRITICAL { add_VBL(vbl_isr); }
    set_interrupts(VBL_IFLAG);
    enable_interrupts();

    for (;;) {
        title_screen();
        cur_level = 0; lives = 3; gems = 0; max_hearts = 3;
        if (joy & J_SELECT) { cur_level = level_select(); if (cur_level) lives = 9; }   /* debug */
        for (;;) {
            uint8_t r, fresh = 1;
            intro_card();
            level_start(1);
            for (;;) {
                read_joy();
                if ((joy & ~joy_prev) & J_START) { if (pause_menu()) { r = R_QUIT; break; } }
                r = level_frame();
                if (r == R_DEAD) {
                    if (lives) lives--;
                    if (!lives) break;
                    fresh = 0;
                    level_start(0);
                } else if (r) break;
            }
            (void)fresh;
            if (r == R_QUIT) break;
            if (r == R_DEAD) { game_over(); break; }
            /* cleared */
            cur_level++;
            if (cur_level >= NUM_LEVELS) { victory(); break; }
        }
    }
}
