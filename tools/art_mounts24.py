"""Mount sprites v3: 24x16, facing right, built from shapes with an automatic outline.
The rider sits on the back (left/middle), the animal's head sticks out in front (right), so the
animal stays recognisable while being ridden. Only the mount type of the current level is loaded
into VRAM (4 frames x 6 tiles at S_MOUNT).

Frames per mount (index = MF(n) in the C code):
  HOPPEL: 0 stand, 1 hop (rising), 2 crouch (walk / landing), 3 fall (legs reaching down)
  PYRO:   0 wings up, 1 walk, 2 glide (wings spread, legs tucked), 3 = 0
  TANKO:  0 stand, 1 step A, 2 = 0, 3 step B  (walk cycle 1,0,3,0)
  FANG:   0 stand, 1 run (legs together), 2 flight (stretched), 3 gathered
  LIBELLE: wing beat 0 up, 1 flat, 2 down, 3 = 1 (always flying)
  ADLER:  0 stand (wings folded), 1 wings up, 2 wings down, 3 glide
  FROSCH: 0 sit, 1 crouch (charging), 2 jump (legs kicked back), 3 fall (legs reaching down)
RIDER_DY: vertical offset of the rider per mount (pixels, + = lower)."""
W, H = 24, 16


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

    def ell(self, cx, cy, rx, ry, ch, ymax=99):
        for y in range(H):
            for x in range(W):
                if y <= ymax and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.g[y][x] = ch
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

    def shade(self, test, ch):
        """recolour inner (non-outline) pixels where test(x, y) is true"""
        for y in range(H):
            for x in range(W):
                if self.g[y][x] in '-+' and test(x, y):
                    self.g[y][x] = ch
        return self

    def art(self):
        return '\n' + '\n'.join(''.join(r) for r in self.g)


# ---------------------------------------------------------------- HOPPEL (giant hare)
def hoppel(pose):
    c = Canvas()
    dy = 1 if pose == 'crouch' else 0
    c.ell(9, 10 + dy, 7.5, 4.2, '-')                      # round body
    c.ell(2, 8 + dy, 2.2, 2.2, '-')                       # fluffy tail
    c.ell(18.5, 7.5 + dy, 4.3, 3.6, '-')                  # big round head
    if pose == 'crouch':                                  # ears laid back along the back
        c.rect(9, 4, 16, 6, '-')
    else:                                                 # long upright ears, 3 wide
        c.rect(14, 0, 16, 5, '-').rect(18, 0, 20, 5, '-')
    if pose == 'stand':
        c.ell(5, 12.5, 3.5, 2.5, '+').rect(1, 14, 8, 15, '+')         # big hind leg + long foot
        c.rect(13, 12, 15, 15, '+')                                    # front leg
    elif pose == 'crouch':
        c.ell(5, 13, 4, 2.3, '+').rect(0, 14, 8, 15, '+')
        c.rect(13, 13, 16, 15, '+')
    elif pose == 'hop':                                                # pushing off: legs stretched back
        c.ell(4.5, 12.5, 3, 2, '+').rect(0, 13, 4, 14, '+')
        c.rect(14, 12, 17, 13, '+').rect(16, 13, 18, 14, '+')
    else:                                                              # fall: legs reaching down
        c.ell(6, 13, 3, 2.3, '+').rect(5, 14, 9, 15, '+')
        c.rect(13, 12, 15, 15, '+')
    c.outline()
    c.shade(lambda x, y: y >= 12 + dy and 3 < x < 13, '+')            # belly shadow
    if pose == 'crouch':
        c.line([(x, 5) for x in range(10, 16)], '+')
    else:
        c.line([(15, 1), (15, 2), (15, 3), (15, 4), (19, 1), (19, 2), (19, 3), (19, 4)], '+')   # inner ears
    c.rect(19, 6 + dy, 20, 8 + dy, '#').px(19, 6 + dy, '-')            # big eye with shine
    c.px(22, 9 + dy, '#')                                              # nose
    c.line([(21, 10 + dy), (20, 11 + dy)], '#') if False else None
    return c.art()


# ---------------------------------------------------------------- PYRO (small dragon)
def pyro(pose):
    c = Canvas()
    if pose == 'glide':                                   # wing spread flat backwards
        c.rect(0, 4, 12, 6, '-').rect(2, 3, 9, 3, '-')
    else:                                                 # bat wing swept back, behind the rider
        for y in range(0, 7):
            c.rect(max(0, 3 - y // 2), y, min(5 + y, 11), y, '-')
        for (x, y) in ((0, 3), (1, 5), (2, 6), (0, 4)):   # scalloped trailing edge
            c.px(x, y, '.')
    c.ell(10, 10, 6.5, 3.3, '+')                          # body
    c.rect(15, 4, 17, 10, '+')                            # long neck
    c.ell(19.5, 3.5, 3.6, 2.6, '+')                       # head
    c.rect(21, 3, 23, 5, '+')                             # snout
    c.line([(16, 0), (17, 0), (17, 1)], '+')              # horn
    c.line([(4, 11), (3, 12), (2, 12), (1, 13), (0, 12), (0, 14), (1, 14)], '+')   # tail with spade
    if pose == 'walk':
        c.rect(5, 12, 7, 15, '+').rect(13, 12, 15, 13, '+').rect(14, 14, 16, 15, '+')
    elif pose != 'glide':
        c.rect(6, 12, 8, 15, '+').rect(13, 12, 15, 15, '+')
    c.outline()
    c.shade(lambda x, y: y >= 11 and 6 <= x <= 15, '-')   # light belly
    if pose == 'glide':
        c.line([(3, 5), (6, 5), (9, 5)], '+')            # wing ribs
    else:
        c.line([(3, 1), (4, 2), (5, 3), (6, 4), (7, 5)], '+')
    c.px(19, 2, '-').px(20, 2, '#')                       # eye
    c.px(23, 4, '-')                                      # nostril glow
    return c.art()


# ---------------------------------------------------------------- TANKO (armoured turtle)
def tanko(pose):
    c = Canvas()
    c.ell(10, 9.5, 8.5, 6, '+', ymax=10)                  # domed shell
    c.rect(2, 11, 18, 11, '-')                            # shell rim
    c.ell(20, 9, 3.2, 2.4, '-')                           # head
    c.rect(17, 9, 19, 11, '-')                            # neck
    c.line([(0, 10), (1, 10), (1, 11)], '-')              # tail
    if pose == 'stepA':                                   # back leg pushes back, front leg lifted forward
        c.rect(1, 12, 4, 15, '-').rect(14, 12, 17, 14, '-')
    elif pose == 'stepB':                                 # back leg lifted forward, front leg pushes back
        c.rect(5, 12, 8, 14, '-').rect(11, 12, 14, 15, '-')
    else:
        c.rect(3, 12, 6, 15, '-').rect(13, 12, 16, 15, '-')
    c.outline()
    for (x, y) in ((6, 5), (10, 4), (14, 5), (4, 8), (8, 7), (12, 7), (16, 8), (6, 9), (10, 9), (14, 9)):
        c.px(x, y, '#')                                   # shell plates
    for (x, y) in ((7, 5), (11, 4), (5, 8), (9, 7), (13, 7)):
        c.px(x, y, '-')                                   # plate highlights
    c.px(21, 8, '#').px(22, 10, '#')                      # eye, mouth
    return c.art()


# ---------------------------------------------------------------- FANG (wolf)
def fang(pose):
    c = Canvas()
    c.ell(10, 8, 7.5, 3, '+')                             # lean body
    c.ell(2.6, 5, 2.6, 2.1, '+')                          # bushy tail (up)
    c.rect(4, 6, 5, 7, '+')
    c.ell(18.5, 5, 3, 2.6, '+')                           # head
    c.rect(20, 5, 23, 7, '+')                             # long snout
    c.line([(16, 1), (16, 2), (17, 0), (17, 1), (17, 2), (18, 2)], '+')   # pointed ears
    c.line([(19, 1), (19, 2), (20, 0), (20, 1), (20, 2)], '+')
    c.outline()
    c.shade(lambda x, y: y >= 9 and 7 <= x <= 16, '-')    # light belly
    c.line([(20, 7), (21, 7), (22, 7), (21, 6), (22, 6)], '-')   # light muzzle
    c.px(1, 4, '-').px(2, 3, '-')                         # tail tip
    c.px(18, 4, '-').px(19, 4, '#')                       # eye
    c.px(23, 5, '#')                                      # nose
    def leg(pts):                                         # slim legs: light front edge, dark back edge
        for (x, y) in pts:
            c.px(x, y, '#').px(x + 1, y, '+')
    if pose == 'stand':
        for lx in (4, 7, 13, 16):
            leg([(lx, y) for y in range(11, 15)]); c.px(lx, 15, '#').px(lx + 1, 15, '#')
    elif pose == 'run':
        for lx in (6, 8, 12, 14):
            leg([(lx, y) for y in range(11, 15)]); c.px(lx, 15, '#').px(lx + 1, 15, '#')
    elif pose == 'flight':                                # legs stretched fore and aft
        leg([(4, 11), (3, 12), (2, 13), (1, 14)]); leg([(6, 11), (5, 12), (4, 13)])
        leg([(15, 11), (16, 12), (17, 13), (18, 14)]); leg([(13, 11), (14, 12), (15, 13)])
    else:                                                 # gathered: legs under the body
        leg([(7, 11), (8, 12), (9, 13), (10, 14)]); leg([(13, 11), (12, 12), (11, 13), (10, 14)])
    return c.art()


# ---------------------------------------------------------------- LIBELLE (giant dragonfly, world 4 shoot'em up)
def libelle(pose):
    c = Canvas()
    if pose == 'up':                                      # two big wings raised behind the rider
        c.ell(7, 3, 7.2, 3, '-')
    elif pose == 'down':                                  # wings beating down
        c.ell(8, 13, 6.5, 2.6, '-')
    else:                                                 # 'flat': spread straight back
        c.ell(6, 5, 6.5, 2.4, '-')
    c.rect(0, 8, 9, 10, '+')                              # long tail (abdomen)
    c.ell(13, 9, 4.5, 2.6, '+')                           # thorax (the saddle)
    c.ell(19.5, 8, 3.6, 3.4, '+')                         # big head
    if pose != 'shoot':
        c.line([(12, 12), (11, 13), (11, 14), (15, 12), (15, 13), (16, 14)], '+')   # thin legs
    c.outline()
    for x in range(1, 9, 2):
        c.px(x, 8, '-')                                   # tail segments
    c.rect(20, 6, 22, 9, '-').rect(21, 7, 22, 8, '#')     # huge compound eye
    c.px(20, 6, '#')
    c.px(23, 10, '#').px(22, 11, '#')                     # jaws
    if pose == 'up':
        c.line([(x, 3) for x in range(1, 14)] + [(4, 2), (8, 2), (11, 4), (5, 4)], '+')   # wing veins
    elif pose == 'down':
        c.line([(x, 13) for x in range(3, 14)] + [(6, 12), (10, 14)], '+')
    else:
        c.line([(x, 5) for x in range(1, 12)] + [(4, 4), (8, 6)], '+')
    return c.art()


# ---------------------------------------------------------------- ADLER (eagle)
def adler(pose):
    c = Canvas()
    c.ell(11, 9, 6.5, 3.6, '+')                           # body
    for x in range(0, 6):                                 # fanned tail, wide at the end
        c.rect(x, 9 - (5 - x) // 2, x, 9 + (6 - x) // 2, '+')
    c.ell(19, 6, 3.2, 3, '-')                             # white head
    c.rect(16, 7, 18, 10, '-')                            # white neck
    c.rect(21, 5, 23, 7, '+').px(23, 8, '+').px(22, 8, '+')   # hooked beak
    if pose == 'up':                                      # wings raised
        for y in range(0, 7):                             # swept back and up
            c.rect(3 + y // 2, y, 6 + y + y // 2, y, '+')
    elif pose == 'down':                                  # wings beating down
        for y in range(10, 16):                           # beating down and back
            c.rect(7 - (y - 10), y, 13 - (y - 10) // 2, y, '+')
    elif pose == 'glide':                                 # spread straight back
        c.rect(2, 6, 14, 8, '+')
    if pose == 'stand':
        c.ell(11, 9, 6, 3, '+')                           # folded wing (body only)
        c.rect(10, 12, 11, 14, '-').rect(14, 12, 15, 14, '-')   # yellow legs
        c.rect(9, 15, 12, 15, '-').rect(13, 15, 16, 15, '-')    # talons
    elif pose == 'walk':                                  # stride: back leg pushes off, front leg reaches
        c.ell(11, 9, 6, 3, '+')
        for y in range(3, 7):                             # wing half raised for balance
            c.rect(6 + (6 - y), y, 10 + (6 - y) // 2, y, '+')
        c.px(9, 12, '-').px(9, 13, '-').px(8, 14, '-').px(8, 15, '-').rect(5, 15, 8, 15, '-')   # back leg
        c.px(15, 12, '-').px(16, 13, '-').px(17, 13, '-').rect(17, 14, 19, 14, '-')            # front leg
    else:
        c.rect(12, 12, 14, 13, '-')                       # talons tucked
    c.outline()
    if pose == 'up':
        c.line([(6, 3), (7, 2), (8, 1), (10, 4), (12, 5)], '-')   # feather tips light
    elif pose == 'down':
        c.line([(6, 13), (7, 14), (9, 12), (11, 13)], '-')
    elif pose == 'glide':
        c.line([(3, 7), (5, 7), (7, 7), (9, 7), (11, 7)], '-')
    elif pose == 'walk':
        c.line([(9, 3), (10, 4), (12, 5)], '-')
    else:
        c.line([(7, 8), (9, 9), (11, 8), (13, 9)], '-')
    c.px(20, 5, '#')                                      # eye
    c.px(23, 8, '#').px(22, 8, '#')                       # hooked beak tip
    c.line([(1, 7), (1, 9), (1, 11)], '-')                # tail feather tips
    c.px(21, 4, '#')                                      # brow
    return c.art()


# ---------------------------------------------------------------- FROSCH (giant frog)
def frosch(pose):
    c = Canvas()
    dy = {'sit': 0, 'crouch': 2, 'jump': -1, 'fall': 0}[pose]
    c.ell(11, 10 + dy, 8, 4.2, '+')                       # fat body
    c.ell(18, 8 + dy, 5, 3.5, '+')                        # wide head
    c.ell(17, 4 + dy, 2.4, 2.4, '+')                      # eye bump
    if pose in ('sit', 'crouch'):
        c.ell(5, 12 + dy // 2, 4.2, 3, '+')               # folded hind leg (big thigh)
        c.rect(1, 14, 10, 15, '+')                        # long foot
        c.rect(15, 12, 17, 15, '+').rect(17, 15, 19, 15, '+')   # front leg + hand
    elif pose == 'jump':                                  # hind legs kicked out back
        c.ell(5, 11, 3.5, 2.2, '+').rect(0, 12, 6, 13, '+').rect(0, 14, 2, 14, '+')
        c.rect(17, 11, 19, 12, '+').rect(19, 12, 21, 13, '+')
    else:                                                 # fall: legs reaching down for the landing
        c.ell(6, 12, 3.5, 2.5, '+').rect(5, 13, 8, 15, '+').rect(3, 15, 9, 15, '+')
        c.rect(15, 12, 17, 15, '+')
    c.outline()
    c.shade(lambda x, y: y >= 12 + dy and 8 <= x <= 20, '-')          # pale belly / throat
    c.line([(x, 10 + dy) for x in range(17, 23)], '#')                # wide mouth
    c.rect(16, 3 + dy, 18, 5 + dy, '#').px(16, 3 + dy, '-')            # big eye
    for (x, y) in ((8, 7), (12, 8), (5, 9), (10, 10)):
        c.px(x, y + dy, '-')                              # warts / spots
    return c.art()


MOUNT24 = {
    'HOPPEL': [hoppel('stand'), hoppel('hop'), hoppel('crouch'), hoppel('fall')],
    'PYRO':   [pyro('up'), pyro('walk'), pyro('glide'), pyro('up')],
    'TANKO':  [tanko('stand'), tanko('stepA'), tanko('stand'), tanko('stepB')],
    'FANG':   [fang('stand'), fang('run'), fang('flight'), fang('gather')],
    'LIBELLE': [libelle('up'), libelle('flat'), libelle('down'), libelle('flat')],
    'ADLER':  [adler('stand'), adler('up'), adler('down'), adler('glide'), adler('walk')],   # 5th frame optional
    'FROSCH': [frosch('sit'), frosch('crouch'), frosch('jump'), frosch('fall')],
}
RIDER_DY = {'HOPPEL': 0, 'PYRO': 1, 'TANKO': -1, 'FANG': 1, 'LIBELLE': 2, 'ADLER': 1, 'FROSCH': 0}
RIDER_DX = 3          # rider x relative to the mount sprite (facing right); mirrored when facing left


if __name__ == '__main__':
    # preview sheet: each mount's 4 frames, and frame 0 with the rider on top -> build/preview/mounts24.png
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    from PIL import Image
    from art_hero import HERO
    PAL = {'.': None, '-': (136, 192, 112), '+': (52, 104, 86), '#': (8, 24, 32)}
    rider = [r for r in HERO['HERO_RIDE'].strip('\n').split('\n')]
    S = 6
    im = Image.new('RGB', ((W + 4) * 5 * S + 4 * S, (H + 14) * len(MOUNT24) * S), (224, 248, 208))
    def blit(art_rows, ox, oy):
        for y, r in enumerate(art_rows):
            for x, ch in enumerate(r):
                if PAL[ch]:
                    im.paste(PAL[ch], ((ox + x) * S, (oy + y) * S, (ox + x + 1) * S, (oy + y + 1) * S))
    for row, (name, frames) in enumerate(MOUNT24.items()):
        oy = row * (H + 14) + 11
        for i, f in enumerate(frames[:4]):
            rows = f.strip('\n').split('\n')
            assert len(rows) == H and all(len(r) == W for r in rows), (name, i)
            blit(rows, 2 + i * (W + 4), oy)
        blit(frames[0].strip('\n').split('\n'), 2 + 4 * (W + 4) + 4, oy)          # ridden: mount, then rider
        blit(rider, 2 + 4 * (W + 4) + 4 + RIDER_DX, oy - 9 + RIDER_DY[name])
    out = sys.argv[1] if len(sys.argv) > 1 else 'build/preview/mounts24.png'
    im.save(out)
    print('wrote', out)
