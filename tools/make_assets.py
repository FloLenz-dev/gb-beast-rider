"""Generates src/assets.c / src/assets.h (+ previews in build/preview)."""
import os, sys


def write_if_changed(path, text):
    """Only touch the file if its content differs (keeps make-style timestamps)."""
    try:
        if open(path).read() == text: return
    except OSError: pass
    open(path, 'w').write(text)
sys.path.insert(0, os.path.dirname(__file__))
from gbgfx import tile8, sprite16, sprite_grid, c_array, decode_tiles, write_png
from art_bg import BG, TILE_NAMES, ALIAS


def tidx(name):
    return TILE_NAMES.index(ALIAS.get(name, name))
from art_spr import SPR, BOSS, KING, GOLEM, WORM
from font import F, glyph_art
from levels import LEVELS

ROOT = os.path.join(os.path.dirname(__file__), '..')
SRC = os.path.join(ROOT, 'src')
PREV = os.path.join(ROOT, 'build', 'preview')
os.makedirs(PREV, exist_ok=True)

# ---------------- tile flags ----------------
SOLID, ONEWAY, HAZARD, BREAK, GEM, HEART, CHECK, EXIT = 1, 2, 4, 8, 16, 32, 64, 128
FLAGS = {
    'GRASS': SOLID, 'GRASS_B': SOLID, 'DIRT': SOLID, 'STONE': SOLID, 'CRYSTAL': SOLID,
    'CAVE': SOLID, 'CAVE_TOP': SOLID, 'CAVE_BOT': SOLID,
    'WOODBEAM': ONEWAY,
    'DROCK': SOLID, 'GLOWROCK': SOLID, 'DROCK_TOP': SOLID, 'DROCK_BOT': SOLID, 'CRUMBLE': SOLID, 'CRUMBLE2': SOLID, 'BURROW_L': SOLID, 'BURROW_R': SOLID, 'LIFE': GEM | HEART,
    'BRICK': SOLID, 'ROCK': SOLID, 'PATH': SOLID, 'HAY': SOLID, 'CROWN': SOLID,
    'PLATFORM': ONEWAY, 'BRIDGE': ONEWAY, 'SPIKES': HAZARD,
    'LAVATOP': HAZARD, 'LAVA': HAZARD, 'CRATE': SOLID | BREAK, 'CRACKED': SOLID | BREAK,
    'GEM': GEM, 'HEART': HEART, 'FLAGDOWN': CHECK, 'FLAGUP': 0,
    'DOORTOP': EXIT, 'DOORBOT': EXIT,
}

# ---------------- level legend ----------------
TCH = {
    ' ': 'SKY', 'G': 'GRASS', 'g': 'GRASS_B', 'D': 'DIRT', 'S': 'STONE', '=': 'PLATFORM',
    '^': 'SPIKES', 'C': 'CRATE', 'o': 'GEM', 'L': 'LAVATOP', 'l': 'LAVA', 'K': 'CRYSTAL',
    'B': 'BRICK', '~': 'CLOUD', 'b': 'BUSH', 't': 'TRUNK', 'h': 'HEART', 'F': 'FLAGDOWN',
    'E': 'DOORBOT', 'e2': 'DOORTOP', '|': 'CRYBG', 'T': 'TORCH', 'R': 'ROCK', 'X': 'CRACKED',
    'W': 'WINDOW', '#': 'DARK', 'c': 'CHAIN', 'M': 'MOUNTAIN',
    '/': 'HILL_L', '\\': 'HILL_R', 'H': 'HILL', 'n': 'HILL_TOP',
    'z': 'FENCE', 'w': 'FLOWER', 'q': 'SUN_TL', 'u': 'SUN_TR', 'x': 'SUN_BL', 'y': 'SUN_BR',
    'm': 'LEAF', 'j': 'LEAF_BOT', 'i': 'VINE', 'a': 'VINE_END', ':': 'TRUNK_BG',
    'p': 'TALLGRASS', 'r': 'MUSHROOM', '!': 'DRIP', ',': 'PUDDLE',
    # world 1 identity pass
    'A': 'PATH', 'O': 'HAY', 'Y': 'SUNFL_TOP', 'I': 'SUNFL_STEM', 'J': 'SIGN',
    '5': 'MILL_0', '6': 'MILL_1', '7': 'MILL_2', '8': 'MILL_3', '9': 'MILL_4', '0': 'MILL_5',
    'V': 'CROWN', 'N': 'BRIDGE', 'U': 'NEST', '[': 'HOUSE_TL', ']': 'HOUSE_TR', '{': 'HOUSE_BL', '}': 'HOUSE_BR',
    '<': 'MOON_TL', '>': 'MOON_TR', '(': 'MOON_BL', ')': 'MOON_BR', '*': 'STAR', '%': 'BONE',
    # world 2 (single ASCII chars are used up: Latin-1 / Greek letters)
    'ä': 'CAVE', 'ö': 'CAVE_TOP', 'ü': 'CAVE_BOT', 'λ': 'STALACTITE', 'μ': 'STALAGMITE', 'κ': 'CRYS_SMALL',
    'θ': 'FARWALL', 'ω': 'WATERFALL',
    'σ': 'DROCK', 'τ': 'DROCK_TOP', 'υ': 'DROCK_BOT', 'φ': 'MUSHROOM', 'χ': 'CRUMBLE',
    'ε': 'WATER_TOP', 'ζ': 'WATER', 'η': 'BURROW_L', 'ς': 'BURROW_R', 'Λ': 'LIFE',
    'ι': 'POST', 'π': 'WOODBEAM', 'ξ': 'LANTERN', 'ρ': 'RAIL',
    'α': 'BIGCRYS_TL', 'β': 'BIGCRYS_TR', 'γ': 'BIGCRYS_BL', 'δ': 'BIGCRYS_BR',
    '&': 'WOLFROCK_0', '$': 'WOLFROCK_1', '?': 'WOLFROCK_2', ';': 'WOLFROCK_3', '"': 'WOLFROCK_4',
    # world 4: Glutschlot (inside) / Adlerhorst (outside)
    'Σ': 'GLOWROCK', 'Π': 'BASALT', 'Δ': 'BASALT_TOP', '·': 'EMBER',
    'é': 'ASH', 'ê': 'RANGE_A', 'ë': 'RANGE_B', 'ì': 'SMOKE_A', 'í': 'SMOKE_B', 'î': 'DTREE_TOP', 'ï': 'DTREE',
    'ñ': 'HEAT',
    'à': 'VOLC_0', 'á': 'VOLC_1', 'â': 'VOLC_2', 'ã': 'VOLC_3', 'å': 'VOLC_4', 'æ': 'VOLC_5', 'ç': 'VOLC_6', 'è': 'VOLC_7',
    "'": 'WOLFROCK_5', '@': 'WOLFROCK_6', '+': 'WOLFROCK_7', '-': 'WOLFROCK_8',
}
OBJ = {'1': 1, '2': 2, '3': 3, '4': 4, 's': 5, 'e': 6, 'v': 7, 'f': 8, 'k': 9, 'Z': 10, 'd': 12, 'Q': 14,
       'ψ': 16, 'ν': 17, 'Ψ': 18, 'Ξ': 19, 'Γ': 20, 'Φ': 21, 'Θ': 22, 'Ω': 23, 'ο': 24, 'Υ': 25, 'Χ': 26}   # Χ Lavakrabbe (4-3)   # ο Lavafisch (4-1), Υ Geier (4-2)   # Ξ LIBELLE Γ ADLER Φ FROSCH, Θ Feuergeist   # Ψ Hoehlenwurm (Miniboss Welt 3)
                                  # ψ Hoehlenspinne, ν fallender Tropfstein


def rle(data):
    out, i = [], 0
    while i < len(data):
        j = i
        while j < len(data) and data[j] == data[i] and j - i < 34:
            j += 1
        n = j - i
        if n >= 3:
            out += [0xE0 + n - 3, data[i]]
        else:
            out += data[i:j]
        i = j
    return out


def build_level(idx, L):
    m = L['map'] if isinstance(L['map'], str) else L['map'].map()
    rows = m.strip('\n').split('\n')
    h = len(rows); w = max(len(r) for r in rows)
    rows = [r.ljust(w) for r in rows]
    fill = tidx(TCH[L.get('fill', ' ')])
    tiles, objs, start = [], [], None
    hill_tile = tidx('HILL')
    def under(r, x):
        """tile behind an object/start cell: hill body if the cell sits inside a backdrop hill"""
        l = x - 1
        while l >= 0 and (r[l] in OBJ or r[l] == 'P'): l -= 1
        rr = x + 1
        while rr < len(r) and (r[rr] in OBJ or r[rr] == 'P'): rr += 1
        if l >= 0 and rr < len(r) and r[l] in '/Hn' and r[rr] in '\Hn':
            return hill_tile
        if l >= 0 and rr < len(r) and r[l] == r[rr] and r[l] in 'zm:é':   # continuous decoration
            return tidx(TCH[r[l]])
        return fill
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == 'P':
                start = (x, y); tiles.append(under(r, x))
            elif ch in OBJ:
                objs.append((OBJ[ch], x, y)); tiles.append(under(r, x))
            elif ch == 'E':
                tiles.append(tidx('DOORBOT'))
            else:
                if ch not in TCH:
                    raise SystemExit('level %d: unknown char %r at %d,%d' % (idx, ch, x, y))
                tiles.append(tidx(TCH[ch]) if ch != ' ' else fill)
    for y in range(1, h):  # door tops
        for x in range(w):
            if rows[y][x] == 'E':
                tiles[(y - 1) * w + x] = tidx('DOORTOP')
    assert start, 'level %d has no P' % idx
    solid = lambda x, y: 0 <= x < w and 0 <= y < h and FLAGS.get(TILE_NAMES[tiles[y * w + x]], 0) & (SOLID | ONEWAY)
    # lint: mandatory gaps must be <= 5 tiles (running jump on foot = 8 tiles, 70% rule)
    run = 0
    for x in range(w + 1):
        empty = x < w and not any(solid(x, y) for y in range(h))
        if empty: run += 1
        else:
            if run > L.get('max_gap', 5):
                print('  WARN level %d: gap of %d tiles at x=%d (max %d)' % (idx, run, x - run, L.get('max_gap', 5)))
            run = 0
    # lint: walking enemies just before a pit edge are unfair (jump over enemy -> fall in pit)
    for (t, ox, oy) in objs:
        if t in (5, 6, 9, 26) and solid(ox, oy + 1) and oy + 1 >= h - 5:
            for d in range(1, 7):
                if not any(solid(ox + d, oy + 1 + k) for k in range(4)):
                    print('  WARN level %d: enemy at %d,%d is %d tiles before a pit' % (idx, ox, oy, d)); break
    # lint: no flying/falling danger over gaps that only a mount can cross (> 5 tiles): a hit there costs
    # the mount mid-air and leaves the player stranded (user report 3-2). Ground = lower half of the map.
    air_check = h <= 30 and not any(o[0] == 19 for o in objs) and not L.get('air_ok')   # not: vertical / shoot'em-up
    run = 0
    for x in range(w + 1 if air_check else 0):
        open_col = x < w and not any(solid(x, y) for y in range(h // 2, h))
        if open_col: run += 1
        else:
            if run > 5:
                for (t, ox, oy) in objs:
                    if t in (7, 16, 17, 22, 25) and x - run - 4 <= ox <= x + 3:
                        print('  WARN level %d: enemy type %d at %d,%d over a mount-only gap %d-%d' % (idx, t, ox, oy, x - run, x - 1))
            run = 0
    assert w * h <= 8192 and w <= 511 and h <= 64, 'level %d too big %dx%d' % (idx, w, h)
    assert w >= 20 and h >= 17, 'level %d too small' % idx
    assert len({o[0] for o in objs if 1 <= o[0] <= 4 or 19 <= o[0] <= 21}) <= 1, 'level %d: only ONE mount type per level (24px mount slot)' % idx
    assert any(r.find('E') >= 0 for r in rows) or any(o[0] in (10, 14, 18, 23) for o in objs), 'level %d has no exit' % idx
    return w, h, tiles, objs, start


def main():
    out_c = ['#include <gb/gb.h>\n#include "assets.h"\n\n']
    out_h = ['#ifndef ASSETS_H\n#define ASSETS_H\n#include <stdint.h>\n\n']

    # BG tiles
    bg = []
    for i, n in enumerate(TILE_NAMES):
        bg += tile8(BG[n])
        out_h.append('#define T_%s %d\n' % (n, i))
    for n, a in ALIAS.items():                   # identical pictures share one tile
        out_h.append('#define T_%s %d\n' % (n, tidx(a)))
    assert len(TILE_NAMES) <= 128, 'too many BG tiles: %d' % len(TILE_NAMES)
    out_h.append('#define BG_TILE_COUNT %d\n' % len(TILE_NAMES))
    out_c.append(c_array('bg_tiles', bg))
    fl = [FLAGS.get(n, 0) for n in TILE_NAMES]
    out_c.append(c_array('tile_flags', fl))
    out_h.append('extern const uint8_t bg_tiles[];\nextern const uint8_t tile_flags[];\n')
    for k, v in dict(SOLID=SOLID, ONEWAY=ONEWAY, HAZARD=HAZARD, BREAK=BREAK, GEM=GEM,
                     HEART=HEART, CHECK=CHECK, EXIT=EXIT).items():
        out_h.append('#define TF_%s %d\n' % (k, v))

    # font: ASCII 32..95 -> tile 128+(c-32); 'x' glyph stored at '#'
    font = []
    for c in range(32, 96):
        ch = chr(c)
        if ch == '#':
            ch = 'x'
        font += tile8(glyph_art(ch)) if ch in F else [0] * 16
    out_c.append(c_array('font_tiles', font))
    out_h.append('#define FONT_BASE 128\nextern const uint8_t font_tiles[];\n')

    # sprites
    spr = []
    for n, art in SPR.items():
        out_h.append('#define S_%s %d\n' % (n, len(spr) // 16))
        spr += sprite16(art)
    out_h.append('#define S_BOSS %d\n' % (len(spr) // 16))
    spr += sprite_grid(BOSS, 32, 32)
    assert len(spr) // 16 <= 128, 'too many sprite tiles: %d' % (len(spr) // 16)
    out_h.append('#define SPR_TILE_COUNT %d\n' % (len(spr) // 16))
    out_c.append(c_array('king_tiles', sprite_grid(KING, 32, 32)))   # world-1 boss, loaded into the S_BOSS slot
    out_h.append('extern const uint8_t king_tiles[];\n')
    out_c.append(c_array('golem_tiles', sprite_grid(GOLEM, 32, 32)))   # world-2 boss, loaded into the S_BOSS slot
    out_h.append('extern const uint8_t golem_tiles[];\n')
    out_c.append(c_array('worm_tiles', sprite_grid(WORM, 32, 32)))   # world-3 boss: head, head open, 2 body rings
    out_h.append('extern const uint8_t worm_tiles[];\n')
    # 24px mounts (art_mounts24): per mount 4 frames x 6 tiles; the level's mount type is copied to S_MOUNT
    from art_mounts24 import MOUNT24
    m24 = []
    for name in ('HOPPEL', 'PYRO', 'TANKO', 'FANG', 'LIBELLE', 'ADLER', 'FROSCH'):   # = mount codes 1..7
        fr = MOUNT24[name] + [MOUNT24[name][0]] * (5 - len(MOUNT24[name]))     # 5 frames (MF(4) optional)
        for f in fr:
            m24 += sprite_grid(f, 24, 16)
    assert len(m24) == 7 * 5 * 6 * 16
    write_if_changed(os.path.join(SRC, 'mount_data.c'), '#pragma bank 7\n#include <stdint.h>\n' + c_array('mount24_tiles', m24))
    out_h.append('extern const uint8_t mount24_tiles[];   /* bank 7! [mount-1][5 frames][6 tiles] */\n'
                 '#define MOUNT_TILES 30\n'
                 '#define S_MOUNT S_HOPPEL1                /* 32-tile slot (old 16px mount tiles) */\n'
                 '#define MF(n) (S_MOUNT + (n) * 6)        /* frame n of the loaded mount */\n')
    out_c.append(c_array('spr_tiles', spr))
    out_h.append('extern const uint8_t spr_tiles[];\n')
    # extra animation frames -> sprite tiles 192-255 (VRAM 0x8C00, free behind the font)
    from art_anim import ANIM
    spr2 = []
    for n, art in ANIM.items():
        out_h.append('#define S_%s %d\n' % (n, 192 + len(spr2) // 16))
        spr2 += sprite16(art)
    assert len(spr2) // 16 <= 64, 'too many extra sprite tiles: %d' % (len(spr2) // 16)
    out_h.append('#define SPR2_BASE 192\n#define SPR2_TILE_COUNT %d\n' % (len(spr2) // 16))
    out_c.append(c_array('spr2_tiles', spr2))
    out_h.append('extern const uint8_t spr2_tiles[];\n')

    # levels
    out_h.append('\ntypedef struct { const char *name; uint16_t w, sx;\n'
                 '  uint8_t h, sy, nobj, world, fill, music, sub; } LevelDef;\n')
    # level data is spread over several ROM banks (one lvl_load_bN per bank, LVL_LOAD dispatches)
    DATA_BANKS, BANK_BUDGET = [2, 4, 5], 15800   # bank 6: boss code (bosses.c), bank 7: music
    banks = []                                   # [(bank, [level idx], [source chunks], bytes)]
    ptrs = []
    out_h.append('#define NUM_LEVELS %d\nextern const LevelDef levels[];\n' % len(LEVELS))
    defs = []
    for i, L in enumerate(LEVELS):
        w, h, tiles, objs, (sx, sy) = build_level(i, L)
        flat = [b for (t, ox, oy) in objs for b in (t, ox & 255, ox >> 8, oy)] or [0]
        assert len(objs) <= 48, 'level %d: too many objects' % i
        size = len(rle(tiles)) + 1 + len(flat) + 8
        if not banks or banks[-1][3] + size > BANK_BUDGET:
            assert len(banks) < len(DATA_BANKS), 'out of level data banks'
            banks.append((DATA_BANKS[len(banks)], [], [], 0))
        bk, idxs, chunks, used = banks[-1]
        idxs.append(i)
        chunks.append(c_array('lvl%d_rle' % i, rle(tiles) + [0xDF]).replace('const uint8_t', 'static const uint8_t'))
        chunks.append(c_array('lvl%d_obj' % i, flat).replace('const uint8_t', 'static const uint8_t'))
        banks[-1] = (bk, idxs, chunks, used + size)
        ptrs.append((i, len(flat)))
        fill = tidx(TCH[L.get('fill', ' ')])
        sub = sum(1 for M in LEVELS[:i] if M['world'] == L['world'])
        defs.append('  {"%s", %d, %d, %d, %d, %d, %d, %d, %d, %d},\n' % (
            L['name'], w, sx, h, sy, len(objs), L['world'], fill, L.get('music', L['world']), sub))
        # preview
        tl = decode_tiles(bg)
        pix = [[0] * (w * 8) for _ in range(h * 8)]
        for ty in range(h):
            for tx in range(w):
                t = tl[tiles[ty * w + tx]]
                for y in range(8):
                    pix[ty * 8 + y][tx * 8:tx * 8 + 8] = t[y]
        for (_, ox, oy) in objs:
            for y in range(8):
                for x in range(2, 6):
                    pix[oy * 8 + y][ox * 8 + x] = 3
        write_png(os.path.join(PREV, 'level%02d.png' % i), pix, 1)
        print('level %d %-16s %3dx%2d rle %4d bytes, %d objs' % (i, L['name'], w, h, len(rle(tiles)), len(objs)))
    out_c.append('const LevelDef levels[] = {\n' + ''.join(defs) + '};\n')
    objn = dict(ptrs)
    for f in os.listdir(SRC):                    # drop stale bank files / the old single file
        if (f.startswith('levels_b') and f.endswith('.c')) or f == 'levels_data.c':
            if f not in ['levels_b%d.c' % b[0] for b in banks]: os.remove(os.path.join(SRC, f))
    for bk, idxs, chunks, used in banks:
        src = ['#pragma bank %d\n#include <gb/gb.h>\n#include <stdint.h>\n#include "levels_data.h"\n\n' % bk] + chunks
        src.append('static const uint8_t * const rles[] = {%s};\n' % ','.join('lvl%d_rle' % i for i in idxs))
        src.append('static const uint8_t * const objd[] = {%s};\n' % ','.join('lvl%d_obj' % i for i in idxs))
        src.append('static const uint8_t objn[] = {%s};\n\n' % ','.join(str(objn[i]) for i in idxs))
        src.append('''/* unpack RLE map + copy object list into RAM (runs in bank %d; idx is local to this bank) */
void lvl_load_b%d(uint8_t idx, uint8_t *dst, uint8_t *odst) BANKED {
    const uint8_t *s = rles[idx], *o = objd[idx];
    uint8_t n = objn[idx];
    uint8_t *end = dst + MAX_MAP_BYTES;
    while (dst < end) {
        uint8_t b = *s++;
        if (b == 0xDF) break;                       /* end marker */
        if (b >= 0xE0) { uint8_t c = b - 0xE0 + 3, t = *s++; while (c--) *dst++ = t; }
        else *dst++ = b;
    }
    while (n--) *odst++ = *o++;
}
''' % (bk, bk))
        write_if_changed(os.path.join(SRC, 'levels_b%d.c' % bk), ''.join(src))
        print('  level bank %d: levels %s, ~%d bytes' % (bk, idxs, used))
    disp = '#define LVL_LOAD(i, d, o) do { '
    for k, (bk, idxs, _, _) in enumerate(banks):
        last = k == len(banks) - 1
        cond = '' if last else 'if ((i) <= %d) ' % idxs[-1]
        disp += '%slvl_load_b%d((i) - %d, d, o); %s' % (cond, bk, idxs[0], '' if last else 'else ')
    disp += '} while (0)\n'
    write_if_changed(os.path.join(SRC, 'levels_data.h'),
        '#ifndef LEVELS_DATA_H\n#define LEVELS_DATA_H\n#include <gb/gb.h>\n#include <stdint.h>\n'
        '#define MAX_MAP_BYTES 8192\n'
        + ''.join('void lvl_load_b%d(uint8_t idx, uint8_t *dst, uint8_t *odst) BANKED;\n' % b[0] for b in banks)
        + disp + '#endif\n')

    # sprite sheet preview
    st = decode_tiles(spr)
    cols = 16
    rows_ = (len(st) // 2 + cols - 1) // cols
    pix = [[0] * (cols * 8) for _ in range(rows_ * 16)]
    for i in range(0, len(st), 2):
        p = i // 2; cx, cy = (p % cols) * 8, (p // cols) * 16
        for k in range(2):
            for y in range(8):
                pix[cy + k * 8 + y][cx:cx + 8] = st[i + k][y]
    write_png(os.path.join(PREV, 'sprites.png'), pix, 3)

    out_h.append('\n#endif\n')
    # world-4 end boss FEUERDRACHE: 3 frames 32x32 in bank 7 (frame 0 -> S_BOSS, 1-2 -> S_MOUNT slot)
    from art_dragon import DRAGON
    dr = []
    for f in DRAGON: dr += sprite_grid(f, 32, 32)
    from art_level import LEVEL_SPR             # level enemies for the S_BOSS slot (bank 7 too)
    lv = []
    for n, frames in LEVEL_SPR.items():
        out_h.append('#define LSPR_%s %d   /* tile offset in level_spr_tiles */\n' % (n, len(lv) // 16))
        for f in frames: lv += sprite16(f)
    out_h.append('extern const uint8_t level_spr_tiles[];   /* bank 7 */\n')
    dr_c = c_array('level_spr_tiles', lv)
    write_if_changed(os.path.join(SRC, 'dragon_data.c'), '#pragma bank 7\n#include <stdint.h>\n' + c_array('dragon_tiles', dr) + dr_c)
    out_h.append('extern const uint8_t dragon_tiles[];   /* bank 7: 3 frames x 16 tiles */\n')
    write_if_changed(os.path.join(SRC, 'assets.c'), ''.join(out_c))
    write_if_changed(os.path.join(SRC, 'assets.h'), ''.join(out_h))
    print('bg tiles %d, sprite tiles %d' % (len(TILE_NAMES), len(spr) // 16))


if __name__ == '__main__':
    main()
