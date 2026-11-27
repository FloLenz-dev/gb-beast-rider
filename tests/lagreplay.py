"""Exact lag while replaying a chain of jumps (solutions as printed by jumpcheck: k,a,r).
Usage: python lagreplay.py LEVEL START_X,ROW WALK_TO_X "k,a,r k,a,r ..." [right|left]
Prints game frames, real drops (> 250 scanlines between two game frames) and where they happen."""
import sys, collections
from gbtest import Game, SYM, BANK
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
L = int(sys.argv[1]); sx, sr = map(int, sys.argv[2].split(',')); walk_to = int(sys.argv[3])
seq = [tuple(map(int, p.split(','))) for p in sys.argv[4].split()]
D = sys.argv[5] if len(sys.argv) > 5 else 'right'
g = Game(); g.boot_to_level(L); g.run(20)
ph = g.u8('ph')
g.safe(lambda: (w16(g, 'px', (sx * 8 + 1) << 4), w16(g, 'py', (sr * 8 - ph) << 4),
                w16(g, 'cam_x', max(0, sx * 8 - 72)), w16(g, 'cam_y', max(0, min(sr * 8 - 96, g.u16('map_hpx') - 136)))))
g.w8('inv_t', 0); g.run(60)
TT = []
g.pb.hook_register(BANK['camera_follow'], SYM['camera_follow'],
                   lambda c: TT.append((g.pb.frame_count * 154 + g.pb.memory[0xFF44], g.u16('cam_x'), g.u16('cam_y'), g.pos())), None)
g.hold(D)
for _ in range(400):
    g.run(1)
    if (D == 'right' and g.pos()[0] >= walk_to * 8) or (D == 'left' and g.pos()[0] <= walk_to * 8): break
g.release(D)
for (k, a, r) in seq:
    g.hold(D)
    for f in range(150):
        if f == k: g.hold('a')
        if f == k + a: g.release('a')
        if f == k + r: g.release(D)
        g.run(1)
        if f > k + 4 and g.u8('on_ground'): break
    g.release('a'); g.release(D); g.run(2)
g.run(30)
gaps = [(TT[i + 1][0] - TT[i][0], TT[i + 1]) for i in range(len(TT) - 1)]
print('game frames %d, real drops (>250 lines) %d, end pos %s result %d' % (
    len(gaps), sum(1 for d, _ in gaps if d > 250), g.pos(), g.u8('result')))
print('interval histogram:', sorted(collections.Counter(min(d // 25 * 25, 400) for d, _ in gaps).items()))
for d, (t, cx, cy, pos) in gaps:
    if d > 250: print('  drop %d lines  cam %d,%d  player %s' % (d, cx, cy, pos))
