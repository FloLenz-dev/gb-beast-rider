"""World 4 level enemies: LAVAFISCH (4-1) leaps out of the lava and falls back, can be shot;
GEIER (4-2) circles, screeches, dives at the player and climbs back up."""
import os
from gbtest import Game, SYM
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

def objs(g, typ):
    base = SYM['objs']; out = []
    for i in range(40):
        a = base + i * 20; m = g.pb.memory
        if m[a] != typ: continue
        s16 = lambda o: (m[a + o] | (m[a + o + 1] << 8)) - (65536 if m[a + o + 1] & 128 else 0)
        out.append(dict(i=i, alive=m[a + 1], st=m[a + 6], timer=m[a + 3], x=(m[a + 8] | (m[a + 9] << 8)) >> 4, y=s16(10) >> 4,
                        hy=s16(18)))
    return out

os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'build', 'shots'), exist_ok=True)
# ---------- 4-1 LAVAFISCH ----------
g = Game(); g.boot_to_level(12); g.run(20)
fish = objs(g, 24)
check('7 lava fish placed, all hidden at start', len(fish) == 7 and all(f['alive'] == 2 for f in fish), [f['alive'] for f in fish])
def put16(n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
# jump the auto-scroll to just before the first fish (x 100), player flying in the middle (row 8)
F = [f for f in fish if f['x'] == 166 * 8][0]          # after the last cracked wall: open tunnel ahead
sx = F['x'] - 150
put16('auto_x', sx << 4); put16('cam_x', sx); put16('px', (sx + 120) << 4); put16('py', (8 * 8) << 4)
seen_leap = top = None; fell_back = False; shot_taken = False
for f in range(2500):
    g.run_game(1)
    for o in objs(g, 24):
        if o['i'] != F['i']: continue
        if o['alive'] == 1 and o['st'] == 1:
            seen_leap = seen_leap or f; top = min(top or 999, o['y'])
            if not shot_taken and o['y'] < o['hy'] - 30: g.shot('fish_leap'); shot_taken = True
        if seen_leap and o['alive'] == 2: fell_back = True
    if fell_back: break
check('first fish leaps when the screen reaches it', seen_leap is not None, seen_leap)
check('leap reaches the middle of the screen (> 40 px high)', top is not None and F['hy'] - top > 40, (F['hy'], top))
check('and dives back into the lava', fell_back)
# shoot: hold B while flying at fish height for a while -> at least one fish killed
g.hold('b')
for f in range(900):
    g.run_game(1)
    if any(o['alive'] == 0 for o in objs(g, 24)): break
g.release('b')
check('a lava fish can be shot', any(o['alive'] == 0 for o in objs(g, 24)), f)
g.stop()

# ---------- 4-2 GEIER ----------
g = Game(); g.boot_to_level(13); g.run(20)
v = objs(g, 25)
check('4 vultures placed', len(v) == 4, len(v))
# teleport the player on foot next to the first vulture (rock x 57-84, top row 13); camera too
x0 = v[0]['x'] - 24
g.w8('px', (x0 << 4) & 255); g.pb.memory[SYM['px'] + 1] = (x0 << 4) >> 8
py = 13 * 8 - 16
g.pb.memory[SYM['py']] = (py << 4) & 255; g.pb.memory[SYM['py'] + 1] = (py << 4) >> 8
cx = max(0, x0 - 72)
g.pb.memory[SYM['cam_x']] = cx & 255; g.pb.memory[SYM['cam_x'] + 1] = cx >> 8
cy = max(0, py - 72)
g.pb.memory[SYM['cam_y']] = cy & 255; g.pb.memory[SYM['cam_y'] + 1] = cy >> 8
back = False; sts = set(); ymax = 0; hp0 = g.u8('hearts') if 'hearts' in SYM else None; hurt = False
for f in range(900):
    g.run_game(1)
    o = [o for o in objs(g, 25) if o['i'] == v[0]['i']][0]
    sts.add(o['st']); ymax = max(ymax, o['y'])
    if o['st'] == 2 and 'dive' not in sts: sts.add('dive'); g.shot('vulture_dive')
    if hp0 is not None and g.u8('hearts') < hp0: hurt = True
    if 3 in sts and (o['st'] == 0 or not o['alive']): back = True; break   # circles again (or got stomped)
check('vulture screeches, dives, climbs back and circles again', {1, 2, 3} <= sts and back, sorted(s for s in sts if isinstance(s, int)))
check('the dive comes down to the player (below row 9)', ymax > 9 * 8, ymax)
print('player standing still got hit:', hurt)
g.stop()

# ---------- 4-3 LAVAKRABBE + KRIECHGANG ----------
def fresh():
    g = Game(); g.boot_to_level(14); g.run(20); return g
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def drop_on(g, o):                       # player 3 rows above the crab, falling
    w16(g, 'px', (o['x'] + 3) << 4); w16(g, 'py', (o['y'] - 30) << 4); w16(g, 'pvy', 40)
    w16(g, 'cam_x', max(0, o['x'] - 72)); w16(g, 'cam_y', max(0, o['y'] - 80))
for want_st, name in ((1, 'claws up: stomping hurts the player, crab survives'), (0, 'claws down: a stomp kills the crab')):
    g = fresh(); h0 = g.u8('hearts'); res = None
    c0 = [o for o in objs(g, 26) if o['x'] > 600][0]     # wake it up: camera there, player 6 tiles left
    w16(g, 'px', (c0['x'] - 48) << 4); w16(g, 'py', (c0['y'] + 2) << 4)
    w16(g, 'cam_x', max(0, c0['x'] - 100)); w16(g, 'cam_y', max(0, c0['y'] - 80))
    for f in range(400):
        g.run_game(1)
        c = [o for o in objs(g, 26) if o['x'] > 600][0]        # crab on the strand (x 74)
        if c['st'] == want_st and c['timer'] < 8:
            drop_on(g, c); break
    for f in range(40):
        g.run_game(1)
    c2 = [o for o in objs(g, 26) if o['i'] == c['i']][0]
    if want_st: check(name, g.u8('hearts') < h0 and c2['alive'] == 1, (g.u8('hearts'), h0, c2['alive']))
    else: check(name, c2['alive'] == 0 and g.u8('hearts') == h0, (g.u8('hearts'), h0, c2['alive']))
    if want_st: g.shot('crab_claws')
    g.stop()
# crawlway (x 211-221, 2 rows high above floor row 6): hero on foot passes, the frog does not
g = fresh()
w16(g, 'px', (205 * 8) << 4); w16(g, 'py', (6 * 8 - 14) << 4); w16(g, 'cam_x', 205 * 8 - 72); w16(g, 'cam_y', 0)
g.hold('right'); g.run_game(150); g.release('right')
check('hero walks through the crawlway', (g.u16('px') >> 4) > 222 * 8, g.u16('px') >> 4)
g.stop()
print('ALL PASS' if ok else 'SOME FAILED')
