"""Enemy ability tests (level 1-1): shell stomp/kick/combo, bat swoop, thistle seeds, slime hop."""
from gbtest import Game, SYM

ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

def w16(g, name, v):
    v &= 0xFFFF; g.pb.memory[SYM[name]] = v & 0xFF; g.pb.memory[SYM[name] + 1] = v >> 8

def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], st=m[o + 6], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4, vy=s(o + 14))

def objs(g, t):
    return sorted([i for i in range(g.u8('nobj')) if obj(g, i)['type'] == t and obj(g, i)['alive']], key=lambda i: obj(g, i)['x'])

def teleport(g, x, y, settle=0):
    def f():
        w16(g, 'px', x << 4); w16(g, 'py', y << 4); w16(g, 'pvx', 0); w16(g, 'pvy', 0)
        w16(g, 'cam_x', max(0, x - 72))
    g.safe(f)
    if settle: g.run(settle)

def near_x(g, t, tx):
    return min(objs(g, t), key=lambda i: abs(obj(g, i)['x'] - tx * 8))

g = Game(); g.boot_to_level(0)
g.w8('max_hearts', 5); g.w8('hearts', 5)

# --- shell combo in the row at x=124..137 ---
teleport(g, 115 * 8, 13 * 8 - 14, 200)
be = near_x(g, 6, 124); o = obj(g, be)
teleport(g, o['x'] + 2, o['y'] - 24)
for _ in range(50):                      # state right after the first stomp (a later bounce may kick it)
    g.run(1)
    if obj(g, be)['st']: break
check('stomp beetle -> shell', obj(g, be)['st'] == 1, obj(g, be))
g.run(40)
check('shell still alive', obj(g, be)['alive'] == 1)
slimes_before = len(objs(g, 5)) + len(objs(g, 6))
o = obj(g, be); teleport(g, o['x'] - 16, o['y'] + 2); g.run(4); g.hold('right')
for _ in range(40):
    g.run(1)
    if obj(g, be)['st'] == 2: break
g.release('right')
check('touch shell -> kicked', obj(g, be)['st'] == 2, obj(g, be))
g.run(90)
after = len(objs(g, 5)) + len(objs(g, 6))
check('sliding shell kills enemies', after < slimes_before, (slimes_before, after))
check('shell shatters at the rock (no rebound)', obj(g, be)['alive'] != 1, obj(g, be))

# --- bat hanging under platform at 26,11 swoops ---
g2 = Game(); g2.boot_to_level(0)
bat = near_x(g2, 7, 26)
check('bat starts hanging', obj(g2, bat)['st'] == 0, obj(g2, bat))
teleport(g2, 20 * 8, 13 * 8 - 14, 60)
g2.hold('right'); swooped = False
for _ in range(60):
    g2.run(1)
    if obj(g2, bat)['st'] >= 1: swooped = True; break
g2.release('right')
check('bat swoops when player below', swooped, obj(g2, bat))

# --- thistle at 94 spits seeds ---
g2.w8('max_hearts', 5); g2.w8('hearts', 5)
teleport(g2, 86 * 8, 13 * 8 - 14, 1)
seed = False
for _ in range(240):
    g2.run(1)
    if objs(g2, 13): seed = True; break
check('thistle spits seed', seed)

# --- slime hops toward player ---
g3 = Game(); g3.boot_to_level(0)
sl = objs(g3, 5)[0]
teleport(g3, 14 * 8, 13 * 8 - 14)
hop = False
for _ in range(200):
    g3.run(1)
    if obj(g3, sl)['vy'] < 0: hop = True; break
check('slime hops when player near', hop)
print('ALL OK' if ok else 'FAILURES')
