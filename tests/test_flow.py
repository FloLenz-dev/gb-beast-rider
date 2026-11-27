"""Gameplay rule tests: stomp, damage, pickups, checkpoint respawn, game over, victory."""
import sys
from gbtest import Game, SYM

ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

def w16(g, name, v, off=0):
    v &= 0xFFFF; g.pb.memory[SYM[name] + off] = v & 0xFF; g.pb.memory[SYM[name] + off + 1] = v >> 8

def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], hp=m[o + 2], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4)

def find(g, t):
    return sorted([i for i in range(g.u8('nobj')) if obj(g, i)['type'] == t and obj(g, i)['alive']], key=lambda i: obj(g, i)['x'])

def teleport(g, x, y):
    g.safe(lambda: (w16(g, 'px', x << 4), w16(g, 'py', y << 4), w16(g, 'pvx', 0), w16(g, 'pvy', 0),
                    w16(g, 'auto_x', max(0, x - 60) << 4)))   # shoot'em-up: screen edge follows

def bg_char(g, x, y):
    t = g.pb.memory[0x9800 + y * 32 + x]
    return chr(t - 128 + 32) if t >= 128 else '?'

# --- stomp ---
g = Game(); g.boot_to_level(0)
sl = find(g, 5)[0]; o = obj(g, sl)
teleport(g, o['x'] + 2, o['y'] - 30); g.run(40)
check('stomp kills slime', obj(g, sl)['alive'] == 0, obj(g, sl))
check('stomp costs no heart', g.u8('hearts') == 3, g.u8('hearts'))
# --- damage from the side ---
g.run(60)
be = find(g, 6)[0]; o = obj(g, be)
teleport(g, o['x'] - 40, o['y'] + 2); g.run(200)
o = obj(g, be); teleport(g, o['x'], o['y'] + 2)
for _ in range(10):
    g.run(1)
    if g.u8('hearts') < 3: break
print('   beetle', obj(g, be), 'player', g.pos(), 'cam', g.u16('cam_x'))
check('side contact hurts', g.u8('hearts') == 2, g.u8('hearts'))
check('invulnerable after hit', g.u8('inv_t') > 0, g.u8('inv_t'))
h = g.u8('hearts'); g.run(20)
check('no double hit during inv', g.u8('hearts') == h)
# --- gem pickup (row 11, x 7..10 in 1-1) ---
gm = g.u16('gems'); teleport(g, 7 * 8, 11 * 8 - 4); g.run(3)
check('gem pickup', g.u16('gems') >= gm + 1, (gm, g.u16('gems')))
# --- checkpoint (F at 73,13) then death -> respawn there ---
g.run(100); teleport(g, 73 * 8, 13 * 8 - 14); g.run(10)
lives = g.u8('lives')
teleport(g, 42 * 8, 15 * 8); g.run(5)      # drop into first pit
g.run(200)
x, y = g.pos()
check('death costs a life', g.u8('lives') == lives - 1, (lives, g.u8('lives')))
check('respawn at checkpoint', 70 * 8 <= x <= 76 * 8, (x, y))
g.stop()

# --- game over ---
g = Game(); g.boot_to_level(0)
g.w8('lives', 1); teleport(g, 42 * 8, 15 * 8); g.run(160)
word = ''.join(bg_char(g, 5 + i, 7) for i in range(9))
check('game over screen', word == 'GAME OVER', word)
g.press('start'); g.run(60)
import re as _re
_tm = [int(v) for v in _re.search(r'title_map\[\] = \{([^}]*)\}', open('../src/title_data.c').read()).group(1).split(',')]
row17 = [g.pb.memory[0x9800 + 17 * 32 + i] for i in range(20)]
check('back to title (title picture shown)', row17 == _tm[17 * 20:18 * 20], row17[:6])
g.stop()

# --- level exit + victory (start at last level, teleport to exit) ---
import make_assets_path  # noqa: adds tools to path
import make_assets as MA
from levels import LEVELS
from art_bg import TILE_NAMES
# last level that has a door (the final level may be a boss arena)
for last in range(len(LEVELS) - 1, -1, -1):
    w, h, tiles, objs, st = MA.build_level(last, LEVELS[last])
    doors = [i for i, t in enumerate(tiles) if TILE_NAMES[t] == 'DOORBOT']
    if doors: break
dx, dy = doors[0] % w, doors[0] // w
g = Game(); g.boot_to_level(last)
teleport(g, dx * 8, dy * 8 - 6)
for _ in range(400):
    g.run(1)
    if g.u8('cur_level') == last + 1: break
check('exit door leads to next level', g.u8('cur_level') == last + 1, g.u8('cur_level'))
g.stop()
# --- beating the final level shows the victory screen ---
g = Game(); g.boot_to_level(len(LEVELS) - 1); g.run(20)
g.safe(lambda: g.pb.memory.__setitem__(SYM['result'], 1)); g.run(260)
word = ''.join(bg_char(g, 4 + i, 3) for i in range(10))
check('victory screen', word == 'GESCHAFFT!', word)
g.stop()
print('ALL OK' if ok else 'FAILURES')
