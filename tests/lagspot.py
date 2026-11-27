"""Lag at one spot: teleports the player along a list of standing points (tile x,row) and measures
dropped game frames (camera_follow timestamps). Usage: python lagspot.py LEVEL "x,row x,row ..." [HOLD]
HOLD = frames per point (default 20). Prints dropped frames per point."""
import sys
from gbtest import Game, SYM, BANK
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
L = int(sys.argv[1]); pts = [tuple(map(int, p.split(','))) for p in sys.argv[2].split()]
HOLD = int(sys.argv[3]) if len(sys.argv) > 3 else 20
g = Game(); g.boot_to_level(L); g.run(20)
T = []
g.pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], lambda c: T.append(g.pb.frame_count * 154 + g.pb.memory[0xFF44]), None)
g.w8('max_hearts', 5)
tot = 0
for (x, r) in pts:
    ph = g.u8('ph')
    g.safe(lambda: (w16(g, 'px', (x * 8 + 1) << 4), w16(g, 'py', (r * 8 - ph) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0)))
    g.w8('inv_t', 200); g.w8('hearts', 5)
    T.clear(); g.run(HOLD)
    d = sum(1 for i in range(len(T) - 1) if T[i + 1] - T[i] > 200)
    tot += d
    print('%3d,%2d  frames %2d  dropped %d' % (x, r, len(T) - 1, d))
print('total dropped', tot)
