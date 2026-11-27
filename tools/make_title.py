"""Title screen illustration -> src/title_data.c (bank 7) + build/preview/title.png
A real picture instead of in-game graphics (user wish): night sky, big moon, mountain ranges with a
smoking volcano, the hero on a howling wolf as a silhouette on a cliff, the BEAST RIDER logo and
light text on the dark ground. 4 grey levels (0 white .. 3 black), cut into 8x8 tiles; identical
tiles are shared, and if more than BUDGET remain the most similar ones are merged.
Tiles 0-127 -> BG tiles 0-127 (0x9000), the rest -> 192.. (0x8C00, sprite extra frames - the game
reloads all graphics after the title). The font (128-191) stays untouched."""
import os, random
from PIL import Image, ImageDraw, ImageFont
import sys
sys.path.insert(0, os.path.dirname(__file__))
from font import F as FONT

ROOT = os.path.join(os.path.dirname(__file__), '..')
W, H = 160, 144
BUDGET = 192
im = Image.new('L', (W, H), 3)
d = ImageDraw.Draw(im)
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(x0, y0, x1, y1, a, b, t):
    """fill with level a, mixing in level b with density t (0..1) by ordered dithering"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            im.putpixel((x, y), b if BAYER[y & 3][x & 3] < t * 16 else a)


# ---- sky: black at the top, lighter towards the horizon (bands on tile rows -> tiles repeat)
dither(0, 0, W, 40, 3, 3, 0)                          # logo + subtitle on plain black
dither(0, 40, W, 48, 3, 2, 0.5)                       # dusk: black -> dark -> light at the horizon
dither(0, 48, W, 56, 2, 2, 0)
dither(0, 56, W, 64, 2, 1, 0.5)
dither(0, 64, W, 112, 1, 1, 0)
rnd = random.Random(7)
for _ in range(0):
    pass
for (x, y) in ((14, 44), (60, 42), (152, 46)):       # a few bright twinkling stars
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        im.putpixel((x + dx, y + dy), 0 if (dx, dy) == (0, 0) else 1)

# ---- the moon
MX, MY, MR = 110, 69, 29
d.ellipse((MX - MR, MY - MR, MX + MR, MY + MR), fill=0)
for (cx, cy, r) in ((124, 84, 5), (100, 90, 3), (130, 60, 3), (84, 74, 2), (112, 92, 2)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=1)                            # craters

# ---- far mountains with a smoking volcano (light grey), near range (dark grey, low)
far = [(0, 100), (14, 88), (26, 92), (40, 76), (46, 74), (52, 76), (66, 92), (80, 86), (96, 98),
       (112, 94), (130, 100), (146, 88), (160, 94), (160, 120), (0, 120)]
d.polygon(far, fill=2)
d.polygon([(40, 76), (44, 72), (48, 72), (52, 76)], fill=3)                      # crater rim
for (x, y, r) in ((46, 67, 4), (50, 60, 5), (44, 52, 4)):                         # smoke puffs
    d.ellipse((x - r, y - r, x + r, y + r), fill=2)
    d.ellipse((x - r + 1, y - r + 1, x + r - 2, y + r - 2), fill=1)
d.line([(42, 78), (40, 84), (43, 90)], fill=0)                                  # glowing lava trickle
d.line([(49, 78), (51, 86)], fill=0)
near = [(0, 112), (10, 104), (24, 108), (36, 102), (48, 110), (60, 116), (160, 116), (160, 124), (0, 124)]
d.polygon(near, fill=3)

# ---- the cliff (black) and the hero on the howling wolf (silhouette against moon and mountains)
d.polygon([(0, 144), (0, 120), (30, 119), (52, 116), (62, 113), (154, 112), (160, 114), (160, 144)], fill=3)
B = 3
# wolf, side view facing right, head thrown back, howling at the moon
d.ellipse((64, 78, 118, 97), fill=B)                        # torso
d.ellipse((100, 74, 124, 96), fill=B)                       # deep chest
d.ellipse((62, 78, 86, 100), fill=B)                        # haunch
d.polygon([(108, 80), (116, 66), (122, 56), (132, 58), (126, 74), (122, 90)], fill=B)   # neck, stretched up
d.ellipse((120, 48, 133, 61), fill=B)                       # skull
d.polygon([(129, 50), (141, 38), (144, 40), (134, 53)], fill=B)   # upper jaw
d.polygon([(131, 57), (142, 47), (143, 50), (134, 60)], fill=B)   # lower jaw (mouth open)
d.polygon([(122, 52), (116, 42), (126, 49)], fill=B)        # ear
d.polygon([(124, 62), (119, 68), (127, 70)], fill=B)        # ruff
d.polygon([(66, 84), (54, 92), (48, 102), (50, 106), (56, 102), (64, 96), (70, 90)], fill=B)   # bushy tail
d.polygon([(108, 92), (112, 92), (112, 112), (106, 112)], fill=B)   # front legs
d.polygon([(115, 90), (119, 92), (118, 112), (114, 112)], fill=B)
d.polygon([(66, 94), (74, 96), (70, 104), (68, 112), (63, 112), (65, 104)], fill=B)   # hind legs (bent)
d.polygon([(76, 94), (82, 96), (80, 104), (79, 112), (74, 112), (75, 104)], fill=B)
# rider
d.ellipse((86, 45, 96, 55), fill=B)                         # head
d.polygon([(84, 48), (98, 46), (100, 49), (85, 51)], fill=B)    # cap with brim
d.polygon([(87, 54), (96, 54), (99, 78), (85, 78)], fill=B) # torso
d.polygon([(88, 56), (74, 50), (64, 54), (70, 56), (62, 60), (86, 62)], fill=B)   # long scarf in the wind
d.polygon([(94, 58), (102, 48), (104, 50), (97, 61)], fill=B)   # raised arm
d.line([(103, 49), (108, 34)], fill=B, width=2)             # sword
d.line([(100, 48), (106, 50)], fill=B, width=2)             # cross guard
d.line([(107, 37), (105, 44)], fill=1)                      # gleam on the blade
d.polygon([(88, 76), (84, 88), (88, 90), (95, 80)], fill=B) # leg over the flank

# ---- logo: BEAST RIDER, white with black outline and a grey drop shadow
fnt = ImageFont.truetype(os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', 'impact.ttf'), 27)
txt = 'BEAST RIDER'
tw = d.textbbox((0, 0), txt, font=fnt)
x0 = (W - (tw[2] - tw[0])) // 2 - tw[0]
y0 = 1 - tw[1]
logo = Image.new('L', (W, H), 255)
ld = ImageDraw.Draw(logo)
ld.text((x0, y0), txt, font=fnt, fill=0)
mask = [[logo.getpixel((x, y)) < 128 for x in range(W)] for y in range(H)]
def near_mask(x, y, r):
    return any(0 <= x + dx < W and 0 <= y + dy < H and mask[y + dy][x + dx]
               for dx in range(-r, r + 1) for dy in range(-r, r + 1))
for y in range(H):
    for x in range(W):
        if not mask[y][x]:
            if y >= 2 and x >= 2 and mask[y - 2][x - 2] and not near_mask(x, y, 1): im.putpixel((x, y), 2)   # shadow
            elif near_mask(x, y, 1): im.putpixel((x, y), 3)       # outline
for y in range(H):
    for x in range(W):
        if mask[y][x]:
            im.putpixel((x, y), 1 if (y - y0 - tw[1]) > 17 else 0)   # white letters, grey lower band

# ---- subtitle + text on the dark ground (game font, light on black)
def text(s, cx, y, level=0):
    x = cx - len(s) * 4
    for i, ch in enumerate(s):
        rows = FONT.get(ch, FONT[' ']).split()
        for r, bits in enumerate(rows):
            for c, b in enumerate(bits):
                if b == '1': im.putpixel((x + i * 8 + 1 + c, y + r), level)
text('REITE DIE BESTIEN', 80, 29, 1)
PRESS_ROW = 15                                       # tile row of PRESS START (the game blinks it)
text('PRESS START', 80, PRESS_ROW * 8, 0)
text('(C) 2026 FLO LENZ', 80, 17 * 8, 1)

# ---- cut into tiles, share identical ones, merge similar ones down to the budget
px = [[im.getpixel((x, y)) for x in range(W)] for y in range(H)]
def tile_at(tx, ty): return tuple(px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))
cells = [[tile_at(tx, ty) for tx in range(20)] for ty in range(18)]
blank = tuple([3] * 64)
uniq = {}
for row in cells:
    for t in row: uniq[t] = uniq.get(t, 0) + 1
uniq.setdefault(blank, 0)
protect = {tile_at(tx, ty) for tx in range(20) for ty in (0, 1, 2, 3, 4, 5, PRESS_ROW, 17)} | {blank}   # keep all text crisp
def dist(a, b): return sum(abs(p - q) for p, q in zip(a, b))
remap = {t: t for t in uniq}
tiles = list(uniq)
merged = 0
while len(tiles) > BUDGET:
    best = None
    cand = [t for t in tiles if t not in protect]
    cand.sort(key=lambda t: uniq[t])                 # merge rarely used tiles first
    for a in cand[:40]:
        for b in tiles:
            if b is a: continue
            dd = dist(a, b)
            if best is None or dd < best[0]: best = (dd, a, b)
    _, a, b = best
    for k, v in remap.items():
        if v == a: remap[k] = b
    uniq[b] += uniq[a]; tiles.remove(a); merged += 1
index = {t: (i if i < 128 else 192 + i - 128) for i, t in enumerate(tiles)}
tmap = [index[remap[t]] for row in cells for t in row]

def tb(t):
    out = []
    for y in range(8):
        lo = hi = 0
        for x in range(8):
            v = t[y * 8 + x]
            lo |= (v & 1) << (7 - x); hi |= (v >> 1) << (7 - x)
        out += [lo, hi]
    return out
data = [b for t in tiles for b in tb(t)]
c = ['#pragma bank 7\n#include <stdint.h>\n/* generated by tools/make_title.py */\n',
     'const uint8_t title_tiles[] = {%s};\n' % ','.join(str(v) for v in data),
     'const uint8_t title_map[] = {%s};\n' % ','.join(str(v) for v in tmap)]
h = ['#ifndef TITLE_DATA_H\n#define TITLE_DATA_H\n#include <stdint.h>\n',
     '#define TITLE_BANK 7\n#define TITLE_TILES %d       /* first 128 -> BG 0.., rest -> BG 192.. */\n' % len(tiles),
     '#define TITLE_PRESS_ROW %d\n#define TITLE_BLANK %d       /* black tile (blinking PRESS START) */\n' % (PRESS_ROW, index[remap[blank]]),
     'extern const uint8_t title_tiles[];\nextern const uint8_t title_map[];\n#endif\n']
def write_if_changed(path, text):
    try:
        if open(path).read() == text: return
    except OSError: pass
    open(path, 'w').write(text)
write_if_changed(os.path.join(ROOT, 'src', 'title_data.c'), ''.join(c))
write_if_changed(os.path.join(ROOT, 'src', 'title_data.h'), ''.join(h))
# preview of what the Game Boy will show (after merging)
PAL = [(224, 248, 208), (136, 192, 112), (52, 104, 86), (8, 24, 32)]
out = Image.new('RGB', (W, H))
for ty in range(18):
    for tx in range(20):
        t = remap[cells[ty][tx]]
        for y in range(8):
            for x in range(8):
                out.putpixel((tx * 8 + x, ty * 8 + y), PAL[t[y * 8 + x]])
os.makedirs(os.path.join(ROOT, 'build', 'preview'), exist_ok=True)
out.resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(ROOT, 'build', 'preview', 'title.png'))
print('title: %d unique tiles (%d merged)' % (len(tiles), merged))
