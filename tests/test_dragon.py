"""World-4 end boss FEUERDRACHE (level 15): hovers, spits fireballs (straight, no gravity), dives
and rests on the floor; never hovers above the side ledges; each valid stomp costs it 1 HP and the
player nothing; 6 stomps win and clear the level. Also: a hovering dragon can be stomped from a ledge."""
from gbtest import Game, SYM
ok = True
LEVEL = 15
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], hp=m[o + 2], timer=m[o + 3], dir=m[o + 4], flash=m[o + 5], st=m[o + 6],
                x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4, vx=s(o + 12), vy=s(o + 14))
def w16(g, n, v):
    g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255

# --- behaviour cycle ---
g = Game(); g.boot_to_level(LEVEL); g.run(20)
g.shot('dragon_arena')
bi = g.u8('boss_idx'); b = obj(g, bi)
check('dragon spawned', b['type'] == 23 and b['alive'] == 1 and b['hp'] == 6, b)
states = set(); fire = 0; fire_vy_const = True; xs = []; ys = []; shots = {}
for t in range(900):
    g.w8('inv_t', 100); g.w8('hearts', 3)
    g.run(1); b = obj(g, bi); states.add(b['st'])
    if b['st'] == 0: xs.append(b['x']); ys.append(b['y'])
    for i in range(g.u8('nobj')):
        o = obj(g, i)
        if not (o['type'] == 11 and o['alive'] == 1): shots.pop(i, None)   # slot free: may be reused
        if o['type'] == 11 and o['alive'] == 1 and o['st'] == 1 and o['vx'] in (20, -20):
            fire += 1
            if i in shots and shots[i] != o['vy']: fire_vy_const = False
            shots[i] = o['vy']
    if t == 120: g.shot('dragon_fly')
    if b['st'] == 3 and 'dragon_floor' not in shots: shots['dragon_floor'] = 1; g.shot('dragon_floor')
check('goes through hover, spit, dive, floor, rise', {0, 1, 2, 3, 4} <= states, states)
check('spits fireballs', fire > 0, fire)
check('fireballs fly straight (no gravity)', fire_vy_const)
check('never hovers above the ledges (x 8..39 / 112..151)', min(xs) + 30 > 40 and max(xs) + 2 < 112, (min(xs), max(xs)))
check('hovers out of reach from the floor', max(ys) + 30 < 96 - 36, max(ys))
g.stop()

# --- stomps on the floor: 6 stomps, no hearts lost, defeat clears ---
g = Game(); g.boot_to_level(LEVEL); g.run(20)
bi = g.u8('boss_idx'); stomps = 0; lost = []
for attempt in range(40):
    for _w in range(900):                                   # wait until it rests on the floor
        b = obj(g, bi)
        if b['alive'] != 1 or (b['st'] == 3 and b['timer'] > 16 and not b['flash'] and not g.u8('inv_t')): break
        g.w8('hearts', 3); g.w8('inv_t', 0) if False else None
        g.safe(lambda: (w16(g, 'px', 140 << 4), w16(g, 'py', (9 * 8 - g.u8('ph')) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0)))
        g.run(1)
    b = obj(g, bi)
    if b['alive'] != 1: break
    for i in range(g.u8('nobj')):                           # remove fireballs, they are not the test here
        if obj(g, i)['type'] == 11: g.safe(lambda i=i: g.pb.memory.__setitem__(SYM['objs'] + i * 20 + 1, 0))
    g.w8('hearts', 3); hp0 = b['hp']
    g.safe(lambda: (w16(g, 'px', (b['x'] + 10) << 4), w16(g, 'py', (b['y'] - 10) << 4), w16(g, 'pvy', 30), w16(g, 'pvx', 0)))
    hmin = 3
    for _w in range(20):
        g.run(1); hmin = min(hmin, g.u8('hearts'))
    b2 = obj(g, bi)
    if b2['hp'] < hp0 or b2['alive'] != 1:
        stomps += 1; lost.append(3 - hmin)
        if stomps == 1: g.shot('dragon_hit')
check('dragon needs 6 stomps', stomps == 6, stomps)
check('valid stomps cost no hearts', not any(lost), lost)
for _ in range(300):
    g.run(1)
    if g.u8('result') == 1: break
check('defeat clears the level', g.u8('result') == 1, g.u8('result'))
check('screen shake reset after the fight', g.pb.memory[SYM['shake']] == 0, g.pb.memory[SYM['shake']])
g.stop()

# --- hovering dragon can be stomped from the right ledge ---
g = Game(); g.boot_to_level(LEVEL); g.run(20)
bi = g.u8('boss_idx')
for _w in range(400):                                       # wait until it hovers at the right spot (x 84)
    b = obj(g, bi)
    if b['st'] == 0 and abs(b['x'] - 84) <= 2: break
    g.w8('hearts', 3); g.run(1)
g.safe(lambda: (w16(g, 'px', 120 << 4), w16(g, 'py', (9 * 8 - g.u8('ph')) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0)))
g.run(2)
hp0 = obj(g, bi)['hp']; hit = False
g.hold('left'); g.press('a', 20)
for _ in range(50):
    g.run(1)
    if obj(g, bi)['hp'] < hp0: hit = True; break
g.release('left')
check('jump from the right ledge onto the hovering dragon', hit, (obj(g, bi), g.pos()))
g.stop()
print('ALL OK' if ok else 'FAILURES')
