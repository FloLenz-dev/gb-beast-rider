"""World-3 mini boss HOEHLENWURM (arena level 11): rises from the burrows, can be stomped,
dives when hit, hurts a player standing over its burrow, dies after 5 stomps -> level clear."""
import sys
from gbtest import Game, SYM
ok = True
LEVEL = 11
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def worm(g):
    m = g.pb.memory; o = SYM['objs'] + g.u8('boss_idx') * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], hp=m[o + 2], st=m[o + 6], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4)

g = Game(); g.boot_to_level(LEVEL); g.run(20)
check('worm is the boss', g.u8('boss_idx') != 255 and worm(g)['type'] == 18 and worm(g)['hp'] == 5, worm(g))
g.w8('max_hearts', 5)
sts, xs, ymin = set(), set(), 999
for _ in range(400):
    g.run(1); wm = worm(g); sts.add(wm['st']); ymin = min(ymin, wm['y'])
    if wm['st'] == 1: xs.add(wm['x'])
check('worm rumbles, rises, stays up and dives', {0, 1, 2, 3, 4} <= sts, sts)
check('fully up: head 32 px above the floor (row 14)', ymin == 14 * 8 - 32, ymin)

# standing still on a burrow: it comes up under the player and hurts
g.w8('hearts', 5)
hit = False
for _ in range(600):
    wm = worm(g)
    if wm['st'] == 1 and g.u8('inv_t') == 0:          # keep the player right above the chosen burrow
        x = wm['x']
        g.safe(lambda: (w16(g, 'px', (x + 1) << 4), w16(g, 'pvx', 0)))
    g.run(1)
    if g.u8('hearts') < 5: hit = True; break
check('worm rising under the player hurts', hit, g.u8('hearts'))

# stomp it 5 times: drop the player onto its head whenever it is up (player kept safe in between)
res = 0; hp_seen = []
for _ in range(6000):
    wm = worm(g)
    g.w8('hearts', 5)
    if wm['alive'] == 1 and wm['st'] == 3:
        x, y = wm['x'], wm['y']
        ph = g.u8('ph')
        g.safe(lambda: (w16(g, 'px', (x + 2) << 4), w16(g, 'py', (y - ph - 12) << 4), w16(g, 'pvy', 20), w16(g, 'pvx', 0)))
        g.w8('inv_t', 0)
        for _ in range(30):
            g.run(1)
            if worm(g)['hp'] < wm['hp'] or worm(g)['alive'] != 1: break
        hp_seen.append(worm(g)['hp'] if worm(g)['alive'] == 1 else 0)
        g.safe(lambda: (w16(g, 'px', (2 * 8) << 4), w16(g, 'py', (9 * 8 - ph) << 4), w16(g, 'pvy', 0)))   # back onto the ledge
        g.w8('inv_t', 120)
    g.run(1)
    res = g.u8('result')
    if res: break
check('5 stomps defeat the worm', hp_seen[:5] == [4, 3, 2, 1, 0], hp_seen)
check('defeat clears the level', res == 1, res)
g.stop()
print('ALL OK' if ok else 'FAILURES')
