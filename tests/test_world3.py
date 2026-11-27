"""World 3 TIEFE HOEHLEN mechanics (level 3-1): crumbling platforms fall away and grow back,
falling stalactites hurt and grow back, darker palette, the HOPPEL wall cannot be climbed on foot."""
import sys
from gbtest import Game, SYM
sys.path.insert(0, '../tools')
from art_bg import TILE_NAMES
ok = True
LEVEL = 8
T_CRUMBLE, T_CRUMBLE2 = TILE_NAMES.index('CRUMBLE'), TILE_NAMES.index('CRUMBLE2')
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def tile(g, tx, ty): return g.pb.memory[0xA000 + ty * g.u16('mw') + tx]
def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], st=m[o + 6], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4)
def put(g, tx, row):
    ph = g.u8('ph')
    g.safe(lambda: (w16(g, 'px', (tx * 8 + 1) << 4), w16(g, 'py', (row * 8 - ph) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0),
                    w16(g, 'cam_x', max(0, tx * 8 - 72)), w16(g, 'cam_y', 0)))

g = Game(); g.boot_to_level(LEVEL); g.run(20)
check('darker palette in world 3', g.pb.memory[0xFF47] == 0xE5, hex(g.pb.memory[0xFF47]))

# --- crumble bridge (96-110, row 12) ---
check('bridge is crumble tiles', tile(g, 103, 12) == T_CRUMBLE, tile(g, 103, 12))
put(g, 103, 12); g.run_game(3)
cracked = tile(g, 103, 12) == T_CRUMBLE2
g.run_game(26)
gone = tile(g, 103, 12) not in (T_CRUMBLE, T_CRUMBLE2)
check('standing on a crumble: cracks, then falls away', cracked and gone, (cracked, tile(g, 103, 12)))
g.run_game(6)
check('player falls through', g.pos()[1] > 12 * 8, g.pos())
put(g, 114, 13)                                         # back to safe ground (no death / reload)
for _ in range(260):
    g.run(1)
    if tile(g, 103, 12) == T_CRUMBLE: break
check('crumble grows back (without a reload)', tile(g, 103, 12) == T_CRUMBLE and g.u8('result') == 0, (tile(g, 103, 12), g.u8('result')))
g.stop()

# --- falling stalactite in the drip alley (194, row 7), floor row 13 ---
g = Game(); g.boot_to_level(LEVEL); g.run(20)
g.w8('max_hearts', 5)
di = min((i for i in range(g.u8('nobj')) if obj(g, i)['type'] == 17), key=lambda i: abs(obj(g, i)['x'] - 194 * 8))
y0 = obj(g, di)['y']
g.w8('hearts', 3); put(g, 194, 13); g.w8('inv_t', 0)
sts = set(); h0 = 3
for _ in range(80):
    g.run(1); sts.add(obj(g, di)['st'])
check('stalactite trembles and falls on a player below', {1, 2} <= sts, sts)
check('falling stalactite hurts', g.u8('hearts') < h0, g.u8('hearts'))
for _ in range(200):
    g.run(1)
    if obj(g, di)['st'] == 0: break
check('stalactite grows back at its place', obj(g, di)['st'] == 0 and obj(g, di)['y'] == y0, obj(g, di))
g.stop()

# --- the high wall (146-149, top row 6) needs HOPPEL ---
g = Game(); g.boot_to_level(LEVEL); g.run(20)
put(g, 141, 13); g.run(20)
best = 99
for run in (0, 10, 20):
    put(g, 141, 13); g.run(5)
    g.hold('right'); g.hold('b'); g.run(run); g.hold('a')
    for _ in range(60):
        g.run(1); best = min(best, (g.pos()[1] + g.u8('ph')) // 8)
    g.release('a'); g.release('right'); g.release('b'); g.run(20)
check('high wall cannot be climbed on foot', best > 6, best)
g.stop()
# --- 3-3 ABGRUND (level 10): the void column kills, the exit is reachable, the camera follows down ---
def put_y(g, tx, row, cy):
    ph = g.u8('ph')
    g.safe(lambda: (w16(g, 'px', (tx * 8 + 1) << 4), w16(g, 'py', (row * 8 - ph) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0),
                    w16(g, 'cam_x', max(0, tx * 8 - 72)), w16(g, 'cam_y', cy)))
g = Game(); g.boot_to_level(10); g.run(20)
put_y(g, 31, 30, 26 * 8)                                # into the void column of shaft 1
res = 0; cys = []
for _ in range(240):
    g.run(1); cys.append(g.u16('cam_y')); res = res or g.u8('result')
    if res: break
check('3-3: falling into the void costs a life', res == 2, res)
check('3-3: camera follows the fall downwards', max(cys) > 26 * 8 + 40, (min(cys), max(cys)))
g.stop()
g = Game(); g.boot_to_level(10); g.run(20)
put_y(g, 128, 51, 44 * 8 - 40); g.w8('inv_t', 0)
g.hold('right'); res = 0
for _ in range(300):
    g.run(1); res = res or g.u8('result')
    if res: break
g.release('right')
check('3-3: exit at the bottom is reachable', res == 1, res)
g.stop()
# --- 3-3 secret: HOPPEL left of the start behind a boulder, not visible at the start ---
g = Game(); g.boot_to_level(10); g.run(60)
hx = [obj(g, i)['x'] for i in range(g.u8('nobj')) if obj(g, i)['type'] == 1]
check('3-3: secret HOPPEL is off-screen at the start', hx and hx[0] + 16 < g.u16('cam_x'), (hx, g.u16('cam_x')))
g.hold('left')
for f in range(200):
    x = g.pos()[0]
    if 13 * 8 + 4 < x < 15 * 8 + 8 and f % 2 == 0: g.hold('a')
    if x < 11 * 8: g.release('a')
    g.run(1)
    if g.u8('mount'): break
g.release('left'); g.release('a')
check('3-3: walk left, jump the boulder, ride the secret HOPPEL', g.u8('mount') == 1, g.pos())
g.stop()
# --- 3-2 dark water: braked, sinks slowly, life lost only when the head is under ---
g = Game(); g.boot_to_level(9); g.run(20)
put_y(g, 84, 9, 8); g.w8('inv_t', 0)
t_in = t_dead = None; vmax = 0
for f in range(200):
    g.run_game(1)
    y = g.s16('py') >> 4
    if t_in is None and y + g.u8('ph') > 16 * 8: t_in = f
    elif t_in is not None and f > t_in + 1 and not g.u8('result'): vmax = max(vmax, g.s16('pvy'))
    if g.u8('result'): t_dead = f; break
check('3-2: water brakes the fall (sinks slowly)', t_in is not None and vmax <= 5, (t_in, vmax))
check('3-2: sinking takes a while, then the life is lost', t_dead and t_dead - t_in >= 40 and g.u8('result') == 2, (t_in, t_dead))
g.stop()
# --- 3-2 crawl tunnel (139-150): the wolf cannot enter, on foot it is fine ---
g = Game(); g.boot_to_level(9); g.run(20)
put_y(g, 60, 12, 8); g.hold('right')
for _ in range(120):
    g.run_game(1)
    if g.u8('mount'): break
g.release('right'); g.run_game(5)
put_y(g, 128, 12, 8); g.w8('inv_t', 250); g.hold('right'); g.run_game(150); g.release('right')
x_mounted = g.u16('px') >> 7
check('3-2: the wolf stops at the crawl tunnel', g.u8('mount') == 4 and x_mounted < 139, (g.u8('mount'), x_mounted))
g.hold('select'); g.run_game(2); g.release('select'); g.run_game(5)
g.w8('inv_t', 250); g.hold('right'); g.run_game(200); g.release('right')
check('3-2: on foot through the crawl tunnel', g.u8('mount') == 0 and (g.u16('px') >> 7) > 150, (g.u8('mount'), g.u16('px') >> 7))
g.stop()
print('ALL OK' if ok else 'FAILURES')
