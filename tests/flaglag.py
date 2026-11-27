"""Frame times while running past checkpoint flag 1-1 tile 73 (and 165)."""
import gbtest
from gbtest import Game, SYM, BANK
T = []
g = Game(); g.boot_to_level(0); g.run(30)
pb = g.pb
pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], lambda c: T.append((pb.frame_count * 154 + pb.memory[0xFF44], g.u16('px') >> 7)), None)
P = lambda n, v: (pb.memory.__setitem__(SYM[n], v & 255), pb.memory.__setitem__(SYM[n] + 1, (v >> 8) & 255))
for start in (60, 152):
    T.clear()
    g.safe(lambda: (P('px', (start * 8) << 4), P('py', (13 * 8 - 14) << 4), P('cam_x', start * 8 - 72))); g.run(20)
    T.clear(); g.hold('right'); g.run(150); g.release('right')
    gaps = [(T[i + 1][0] - T[i][0], T[i][1]) for i in range(len(T) - 1)]
    print('from tile', start, ':', ' '.join('%d@%d' % (d, x) for d, x in gaps if d > 160))
