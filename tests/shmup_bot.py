"""Autopilot for the shoot'em-up level: flies through, always firing, steering to the free 3-row
window ahead (cracked plugs count as free - they get shot open). Fairness proxy.
Usage: python shmup_bot.py [LEVEL] [--shots]  -> prints hearts lost, where, and the result."""
import sys
from gbtest import Game, SYM, BANK
LEVEL = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 12
g = Game(); g.boot_to_level(LEVEL); g.run(20)
mw, mh = g.u16('mw'), 17
SOLID, HAZ, BREAK = 1, 4, 8
def fl(x, y):
    if y < 0 or y >= mh or x < 0 or x >= mw: return SOLID
    return g.pb.memory[SYM['tile_flags'] + g.pb.memory[0xA000 + y * mw + x]]
def free(x, y): f = fl(x, y); return not (f & HAZ) and (not (f & SOLID) or (f & BREAK))
def window_ok(x0, x1, r): return all(free(x, y) for x in range(x0, x1 + 1) for y in range(r, r + 3))
hits = []; last_h = g.u8('hearts'); target = 6
TT = []
g.pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], lambda c: TT.append((g.pb.frame_count * 154 + g.pb.memory[0xFF44], g.u16('cam_x') // 8)), None)
g.hold('b')
for f in range(6000):
    px, py = g.u16('px') >> 4, g.s16('py') >> 4
    tx, ty = (px + 10) // 8, (py + 3) // 8
    # best reachable row: windows free from here to 5 columns ahead, nearest to the current row
    cands = [r for r in range(1, 14) if window_ok(tx, tx + 5, r)]
    if not cands: cands = [r for r in range(1, 14) if window_ok(tx + 1, tx + 5, r)]
    if cands: target = min(cands, key=lambda r: abs(r - ty))
    if tx >= mw - 16: target = 11                 # land at the exit door
    want = target * 8 + 1
    for x in range(tx, tx + 4):                   # a cracked block ahead at body height: aim the mouth at it
        rows = [r for r in range(target, target + 3) if fl(x, r) & BREAK]
        if rows:
            r = rows[0]
            want = max(want - 6, min(want + 6, r * 8 + 4 - 13)); break   # shot centre = py + 13
    for k in ('up', 'down', 'left', 'right'): g.release(k)
    if py > want + 1: g.hold('up')
    elif py < want - 1: g.hold('down')
    sx = px - g.u16('cam_x')
    if sx < 40: g.hold('right')
    elif sx > 70: g.hold('left')
    g.run_game(1)
    h = g.u8('hearts')
    if h < last_h:
        m = g.pb.memory; near = []
        for i in range(g.u8('nobj')):
            o = SYM['objs'] + i * 20
            ox = (m[o + 8] | m[o + 9] << 8) >> 4; oy = ((m[o + 10] | m[o + 11] << 8) ^ 0x8000) - 0x8000 >> 4
            if m[o + 1] and abs(ox - px) < 40 and abs(oy - py) < 40: near.append(m[o])
        hits.append((px // 8, ty, 'tile' if fl(tx, ty) & HAZ or fl(tx, ty + 2) & HAZ else near))
    last_h = h
    if g.u8('result'): break
print('LEVEL %d: result %d after %d frames, hearts lost %d at %s, gems %d, end x %d' % (
    LEVEL, g.u8('result'), f, len(hits), hits, g.u16('gems'), g.u16('px') >> 7))
drops = [TT[i + 1][1] for i in range(len(TT) - 1) if TT[i + 1][0] - TT[i][0] > 250]
import collections
print('lost frames %d of %d (%.1f%%); by screen column: %s' % (len(drops), len(TT), 100 * len(drops) / max(1, len(TT)),
      sorted(collections.Counter(d // 10 * 10 for d in drops).items())))
