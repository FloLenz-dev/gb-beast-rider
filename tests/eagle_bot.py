"""Reactive bot for ADLER levels: runs right; jumps at walls/gaps; in the air it beats its wings
(A again) while there is no safe ground below-ahead. Fairness proxy for 4-2.
Usage: python eagle_bot.py [LEVEL]"""
import sys
from gbtest import Game, SYM, BANK
LEVEL = int(sys.argv[1]) if len(sys.argv) > 1 else 13
INV = 'inv' in sys.argv[2:]          # invincible: checks only that the route itself is possible
g = Game(); g.boot_to_level(LEVEL); g.run(20)
mw, mh = g.u16('mw'), g.u16('mh') if 'mh' in SYM else 24
def fl(x, y):
    if x < 0 or x >= mw or y >= mh: return 0
    if y < 0: return 0
    return g.pb.memory[SYM['tile_flags'] + g.pb.memory[0xA000 + y * mw + x]]
def ground_row(x, y0):       # first solid row at/below y0 in column x (None = none / lava)
    for y in range(max(0, y0), mh):
        f = fl(x, y)
        if f & 4: return None
        if f & 3: return y
    return None
hits = 0; last_h = g.u8('hearts'); deaths = 0; a_down = 0
TT = []
g.pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], lambda c: TT.append((g.pb.frame_count * 154 + g.pb.memory[0xFF44], g.u16('px') >> 7)), None)
g.hold('right')
for f in range(9000):
    px, py, pw, ph = g.u16('px') >> 4, g.s16('py') >> 4, g.u8('pw'), g.u8('ph')
    fx, feet = (px + pw) // 8, (py + ph) // 8
    on = g.u8('on_ground'); vy = g.s16('pvy'); m = g.u8('mount')
    press = False
    if on:
        wall = any(fl(fx + 1, y) & 1 for y in range(feet - 3, feet))   # obstacle ahead
        gap = ground_row(fx + 1, feet) != feet and ground_row(fx + 2, feet) != feet
        if wall or gap: press = True
    elif m == 6 and vy >= 8 and g.u8('flaps') < 3:
        # next landing spot ahead: first column with ground (top row); flap if it is above us or too far
        need = True
        rc = (px + pw - 1) // 8
        for d in range(1, 15):
            top = None
            for y in range(max(0, feet - 10), mh):
                f2 = fl(rc + d, y)
                if f2 & 4: break
                if f2 & 3: top = y; break
            if top is not None:
                drop = (top * 8 - (py + ph)) * 16           # 1/16 px to fall until the feet reach the top
                t, yy, v = 0, 0, vy
                while yy < drop and t < 200: v = min(72, v + 5); yy += v; t += 1
                reach = (rc + d) * 8 - (px + pw - 1)            # px to the near edge of the landing column
                need = drop < 0 or reach > t * abs(g.s16('pvx')) / 16 + 4
                break
        if need: press = True
    # over a landing spot that is below us: stop pushing right and drop onto it (like a player would)
    under = None
    if not on and vy > 0:
        for y in range(feet, min(mh, feet + 7)):
            f2 = fl((px + 4) // 8, y) & fl((px + pw - 5) // 8, y)
            if f2 & 4: break
            if f2 & 3: under = y; break
    rcol = (px + pw - 1) // 8
    climb = any(fl(rcol + d, y) & 1 for d in (1, 2, 3) for y in range(max(0, feet - 10), feet))
    if under is not None and not climb: g.release('right'); press = False
    else: g.hold('right')
    if press and not a_down: g.hold('a'); a_down = 1
    elif a_down and not press and (on or a_down > 6): g.release('a'); a_down = 0
    elif a_down: a_down += 1
    if press and a_down > 1 and not on: g.release('a'); a_down = 0          # re-press for the next beat
    if INV: g.w8('inv_t', 100)
    g.run_game(1)
    h = g.u8('hearts')
    if h < last_h: hits += 1
    last_h = h
    r = g.u8('result')
    if r == 1 or (g.u16('px') >> 7) >= mw - 3: break
    if f % 1000 == 0: print('  frame %d x %d row %d mount %d' % (f, px // 8, feet, m), flush=True)
    if r == 2:
        deaths += 1; print('  death at x %d row %d (mount %d)' % (px // 8, feet, m))
        for _ in range(300):
            if not g.u8('result'): break
            g.run(1)
        if deaths > 4: break
print('LEVEL %d: %s after %d frames, deaths %d, hits %d, end x %d' % (LEVEL, 'CLEAR' if g.u8('result') == 1 else 'NOT CLEARED',
      f, deaths, hits, g.u16('px') >> 7))
drops = [TT[i + 1][1] for i in range(len(TT) - 1) if TT[i + 1][0] - TT[i][0] > 250]
import collections
print('lost frames %d of %d (%.1f%%); by tile column: %s' % (len(drops), len(TT), 100 * len(drops) / max(1, len(TT)),
      sorted(collections.Counter(d // 10 * 10 for d in drops).items())))
