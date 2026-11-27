"""2-3 ALTE MINE treasure chamber: closed by a cracked wall on its right side; on foot it cannot be
opened, the TANKO (further right) ridden BACK dashes it open; inside lies an extra life."""
import sys
from gbtest import Game, SYM
sys.path.insert(0, '../tools')
from art_bg import TILE_NAMES
ok = True
T_LIFE, T_X = TILE_NAMES.index('LIFE'), TILE_NAMES.index('CRACKED') if 'CRACKED' in TILE_NAMES else None
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def tile(g, tx, ty): return g.pb.memory[0xA000 + ty * g.u16('mw') + tx]
def put(g, tx, row):
    ph = g.u8('ph')
    g.safe(lambda: (w16(g, 'px', (tx * 8 + 1) << 4), w16(g, 'py', (row * 8 - ph) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0),
                    w16(g, 'cam_x', max(0, tx * 8 - 72)), w16(g, 'cam_y', 0)))
g = Game(); g.boot_to_level(6); g.run(20)
wall = tile(g, 248, 12)
check('extra life lies in the chamber', tile(g, 246, 13) == T_LIFE, tile(g, 246, 13))
# on foot: walk left into the wall, it stays
put(g, 251, 14); g.w8('inv_t', 0); g.run(20)
g.hold('left'); g.run_game(40); g.press('b') if hasattr(g, 'press') else None; g.run_game(20); g.release('left')
check('on foot the wall stays closed', tile(g, 248, 12) == wall and g.pos()[0] >= 249 * 8 - 2, g.pos())
# fetch the TANKO
put(g, 263, 14); g.hold('right'); g.run_game(40); g.release('right'); g.run_game(10)
check('rides the TANKO', g.u8('mount') == 3, g.u8('mount'))
lives = g.u8('lives')
g.hold('left')
for _ in range(200):
    g.run_game(1)
    if g.pos()[0] <= 249 * 8 + 30: break
g.hold('b'); g.run_game(3); g.release('b'); g.run_game(40); g.release('left')
check('TANKO dash from the right opens the wall', tile(g, 248, 12) != wall, (tile(g, 248, 12), g.pos()))
g.hold('left'); g.run_game(60); g.release('left'); g.run_game(10)
check('extra life collected', g.u8('lives') == lives + 1 and tile(g, 246, 13) != T_LIFE, (lives, g.u8('lives'), g.pos()))
g.stop()
print('ALL OK' if ok else 'FAILURES')
