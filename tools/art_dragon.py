"""FEUERDRACHE (world-4 boss): 32x32, facing LEFT (towards the player), built from shapes with an
automatic outline (like art_mounts24). Frames: 0 wings up, 1 wings down, 2 mouth open (spitting /
roaring). Stored in bank 7: frame 0 -> S_BOSS slot, frames 1-2 -> S_MOUNT slot (no mount in the
arena). Run as __main__ for a preview PNG."""
W, H = 32, 32


class Canvas:
    def __init__(self):
        self.g = [['.'] * W for _ in range(H)]

    def px(self, x, y, ch):
        if 0 <= x < W and 0 <= y < H:
            self.g[y][x] = ch
        return self

    def rect(self, x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, ch)
        return self

    def ell(self, cx, cy, rx, ry, ch):
        for y in range(H):
            for x in range(W):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.g[y][x] = ch
        return self

    def poly(self, pts, ch):
        """filled polygon (even-odd scanline)"""
        for y in range(H):
            xs = []
            for i in range(len(pts)):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b)) + 1):
                    self.px(x, y, ch)
        return self

    def line(self, pts, ch):
        for (x, y) in pts:
            self.px(x, y, ch)
        return self

    def outline(self):
        src = [r[:] for r in self.g]
        for y in range(H):
            for x in range(W):
                if src[y][x] != '.' and any(not (0 <= x + dx < W and 0 <= y + dy < H) or src[y + dy][x + dx] == '.'
                                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.g[y][x] = '#'
        return self

    def art(self):
        return '\n' + '\n'.join(''.join(r) for r in self.g)


def seg(c, x0, y0, x1, y1, ch):
    """straight line (Bresenham)"""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
    err = dx + dy
    while True:
        c.px(x0, y0, ch)
        if x0 == x1 and y0 == y1: return c
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy


def dragon(pose):
    """menacing flying dragon facing left: dark armoured body with a pale belly, big bat wings
    (light membrane, dark bones), big wedge head with swept-back horns and a glowing eye,
    claws tucked, long tail with a spade"""
    c = Canvas()
    SH = (17, 13)                                                  # wing shoulder
    if pose == 'up':
        tips = [(14, 0), (23, 0), (31, 4)]; low = [(20, 7), (26, 6), (31, 8)]
    elif pose == 'down':
        tips = [(16, 30), (23, 31), (30, 28)]; low = [(20, 24), (26, 24), (31, 21)]
    else:
        tips = [(20, 2), (27, 3), (31, 7)]; low = [(23, 10), (28, 10), (31, 12)]
    # membrane: triangles shoulder-finger-finger, then scallops carved between the finger tips
    back = (SH[0] + 6, SH[1] + 3)
    for a, b2 in ((tips[0], tips[1]), (tips[1], tips[2]), (tips[2], back)):
        c.poly([SH, a, b2], '-')
    for a, b2 in ((tips[0], tips[1]), (tips[1], tips[2])):
        m = ((a[0] + b2[0]) / 2 * 0.86 + SH[0] * 0.14, (a[1] + b2[1]) / 2 * 0.86 + SH[1] * 0.14)
        c.poly([a, b2, (round(m[0]), round(m[1]))], '.')
    # tail: root under the body, sweeps right and down, spade at the end
    c.poly([(22, 17), (27, 18), (30, 21), (30, 26), (28, 26), (27, 22), (23, 20)], '+')
    c.poly([(26, 26), (31, 24), (31, 30), (27, 29)], '+')
    # body, thick neck, big head
    c.ell(18, 17, 7.5, 5, '+')
    c.poly([(13, 13), (9, 10), (6, 10), (8, 15), (12, 20)], '+')
    c.ell(6, 11, 5, 3.6, '+')
    c.poly([(0, 11), (3, 9), (4, 14), (0, 13)], '+')               # long snout
    if pose == 'open':
        c.poly([(0, 16), (4, 14), (8, 14), (6, 17), (2, 18)], '+')  # lower jaw dropped
    c.poly([(7, 8), (10, 4), (13, 2), (12, 5), (10, 9)], '+')      # long horn, swept back
    c.poly([(4, 8), (5, 5), (8, 3), (7, 8)], '+')                  # short horn
    for x in (12, 15, 18, 21, 24):                                 # back spikes (part of the outline)
        top = 17 - int(5 * (1 - ((x - 18) / 7.5) ** 2) ** 0.5)
        c.poly([(x - 1, top + 1), (x + 1, top - 2), (x + 2, top + 1)], '+')
    c.poly([(12, 21), (15, 21), (14, 24), (11, 24)], '+')         # front claw (tucked)
    c.poly([(19, 21), (22, 21), (22, 25), (18, 25)], '+')         # hind claw
    c.outline()
    # pale belly + throat (volume)
    for y in range(18, 23):
        for x in range(9, 25):
            if c.g[y][x] == '+' and c.g[y + 1][x] in '#+' and ((x - 18) / 7.5) ** 2 + ((y - 17) / 5) ** 2 <= 0.95 and y >= 19:
                c.g[y][x] = '-'
    for (x, y) in ((8, 13), (9, 14), (10, 15), (11, 16)):
        if c.g[y][x] == '+': c.g[y][x] = '-'
    for x in range(11, 24, 3):                                     # belly plate lines
        if c.g[20][x] == '-': c.g[20][x] = '+'
    c.px(12, 24, '-').px(14, 24, '-').px(19, 25, '-').px(21, 25, '-')   # talons
    # wing bones: shoulder to each tip (dark lines on the light membrane), arm along the top
    bones = Canvas()
    for t in tips: seg(bones, SH[0], SH[1], t[0], t[1], '#')
    for y in range(H):                                              # only on the membrane (wing is behind the body)
        for x in range(W):
            if bones.g[y][x] == '#' and c.g[y][x] == '-' and not (9 <= x <= 25 and 12 <= y <= 25): c.g[y][x] = '#'
    # face
    c.px(5, 10, '-').px(6, 10, '-').px(7, 10, '#').px(5, 9, '#').px(6, 9, '#')   # glowing slit eye under a brow
    c.px(1, 11, '#')                                                # nostril
    if pose == 'open':
        c.rect(1, 14, 6, 15, '#')                                   # throat
        c.px(1, 13, '-').px(3, 13, '-').px(2, 16, '-').px(4, 16, '-')   # fangs
        c.px(3, 14, '-').px(4, 15, '-')                             # fire glow inside
    else:
        c.px(1, 13, '-').px(3, 13, '-')                             # fangs
    return c.art()


DRAGON = [dragon('up'), dragon('down'), dragon('open')]

if __name__ == '__main__':
    import sys
    from PIL import Image
    PAL = {'.': (224, 248, 208), '-': (136, 192, 112), '+': (52, 104, 86), '#': (8, 24, 32)}
    S = 8
    im = Image.new('RGB', ((W + 4) * 3 * S, (H + 4) * S), (224, 248, 208))
    for i, f in enumerate(DRAGON):
        rows = f.strip('\n').split('\n')
        for y, r in enumerate(rows):
            for x, ch in enumerate(r):
                im.paste(PAL[ch], ((2 + i * (W + 4) + x) * S, (2 + y) * S, (3 + i * (W + 4) + x) * S, (3 + y) * S))
    out = sys.argv[1] if len(sys.argv) > 1 else 'build/preview/dragon.png'
    im.save(out); print('wrote', out)
