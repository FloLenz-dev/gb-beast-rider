"""World-2 mini boss KRISTALLGOLEM: walks, crouches, jumps; landing shakes the cave and drops
crystal shards; loses HP only when stomped; valid stomps cost no hearts; defeat clears the level.
Also: the arena ledges are reachable on foot."""
from gbtest import Game, SYM
ok = True
LEVEL = 7
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], hp=m[o + 2], flash=m[o + 5], st=m[o + 6], x=(m[o + 8] | m[o + 9] << 8) >> 4,
                y=s(o + 10) >> 4, vx=s(o + 12), vy=s(o + 14))
def w16(g, n, v):
    g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def shards(g):
    return sum(1 for i in range(g.u8('nobj')) if obj(g, i)['type'] == 11 and obj(g, i)['alive'] == 1 and obj(g, i)['vx'] == 0)

g = Game(); g.boot_to_level(LEVEL); g.run(30)
g.shot('golem_arena')
bi = g.u8('boss_idx'); b = obj(g, bi)
check('golem spawned', b['type'] == 10 and b['alive'] == 1 and b['hp'] == 6, b)
x0 = b['x']; ys = []; seen_shards = 0; crouched = False
for _ in range(260):
    g.w8('inv_t', 100); g.w8('hearts', 3)                   # keep the player alive while watching
    g.run(1); b = obj(g, bi); ys.append(b['y'])
    crouched |= b['st'] == 1
    seen_shards = max(seen_shards, shards(g))
    if seen_shards and len(ys) > 150: break
check('golem walks toward the player', obj(g, bi)['x'] < x0, (x0, obj(g, bi)['x']))
check('golem crouches, then jumps', crouched and min(ys) < max(ys) - 20, (crouched, min(ys), max(ys)))
check('landing makes crystals rain', seen_shards >= 2, seen_shards)
g.shot('golem_rain')
g.stop()

# --- ledges reachable on foot: step (row 12) -> beam (row 9) ---
g = Game(); g.boot_to_level(LEVEL); g.run(10)
g.w8('max_hearts', 5)
g.hold('left'); g.run_game(30); g.press('a', 16); g.run_game(30)   # onto the left step
g.release('left'); g.run_game(10)
g.press('a', 20); g.run_game(40)
feet = (g.pos()[1] + g.u8('ph')) // 8
check('left beam reachable on foot (step, then jump through the beam)', feet == 9 and g.u8('on_ground'), (g.pos(), feet))
g.stop()

# --- stomps: each valid stomp costs the golem 1 HP and the player nothing; 6 stomps win ---
g = Game(); g.boot_to_level(LEVEL); g.run(30)
bi = g.u8('boss_idx'); stomps = 0; lost = []
for attempt in range(30):
    for _w in range(300):                                   # wait until it walks (on the ground, not blinking)
        b = obj(g, bi)
        if b['alive'] != 1 or (b['st'] == 0 and not b['flash'] and b['vy'] == 0 and not g.u8('inv_t')): break
        g.w8('hearts', 3); g.run(1)
    b = obj(g, bi)
    if b['alive'] != 1: break
    for i in range(g.u8('nobj')):                           # remove falling shards, they are not the test here
        if obj(g, i)['type'] == 11: g.safe(lambda i=i: g.pb.memory.__setitem__(SYM['objs'] + i * 20 + 1, 0))
    g.w8('hearts', 3); hp0 = b['hp']
    g.safe(lambda: (w16(g, 'px', (b['x'] + 10) << 4), w16(g, 'py', (b['y'] - 20) << 4), w16(g, 'pvy', 30), w16(g, 'pvx', 0)))
    hmin = 3
    for _w in range(30):
        g.run(1); hmin = min(hmin, g.u8('hearts'))
    b2 = obj(g, bi)
    if b2['hp'] < hp0 or b2['alive'] != 1:
        stomps += 1; lost.append(3 - hmin)
        if stomps == 1: g.shot('golem_hit')
    g.safe(lambda: (w16(g, 'px', 16 << 4), w16(g, 'py', (9 * 8 - g.u8('ph')) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0)))
    g.run(20)                                               # step aside onto the left beam, like a player would
check('golem needs 6 stomps', stomps == 6, stomps)
check('valid stomps cost no hearts', not any(lost), lost)
for _ in range(200):
    g.run(1)
    if g.u8('result') == 1: break
check('defeat clears the level', g.u8('result') == 1, g.u8('result'))
check('screen shake reset after the fight', g.pb.memory[SYM['shake']] == 0, g.pb.memory[SYM['shake']])
g.stop()
print('ALL OK' if ok else 'FAILURES')
