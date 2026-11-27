"""World-1 mini boss KOENIGSSCHLEIM: jumps, loses HP when stomped, splits off slimes, clears the level."""
from gbtest import Game, SYM
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], hp=m[o + 2], flash=m[o + 5], st=m[o + 6], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4, vy=s(o + 14))
def w16(g, n, v):
    g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
g = Game(); g.boot_to_level(3); g.run(30)
g.shot('boss_arena')
bi = g.u8('boss_idx'); b = obj(g, bi)
check('king spawned', b['type'] == 14 and b['alive'] == 1 and b['hp'] == 6, b)
ys = []
for _ in range(120): g.run(1); ys.append(obj(g, bi)['y'])
check('king jumps', min(ys) < max(ys) - 20, (min(ys), max(ys)))
g.shot('boss_jump')
hits = 0; slimes_seen = 0
for attempt in range(40):
    b = obj(g, bi)
    if b['alive'] != 1: break
    for _w in range(300):                                         # wait until he sits still
        b = obj(g, bi)
        if not b['st'] and not g.u8('inv_t') and not b['flash'] and b['vy'] == 0: break
        g.run(1)
    b = obj(g, bi); hp0 = b['hp']
    if g.u8('result'): break
    g.w8('hearts', 3)
    g.safe(lambda: (w16(g, 'px', (b['x'] + 10) << 4), w16(g, 'py', (b['y'] - 20) << 4), w16(g, 'pvy', 30), w16(g, 'pvx', 0)))
    g.run(12)
    n = sum(1 for i in range(g.u8('nobj')) if obj(g, i)['type'] == 5 and obj(g, i)['alive'] == 1)
    slimes_seen = max(slimes_seen, n)
    if hits == 0 and obj(g, bi)['hp'] < hp0: g.shot('boss_hit')
    for i in range(g.u8('nobj')):                                # clear small slimes so they don't interfere
        if obj(g, i)['type'] == 5: g.safe(lambda i=i: g.pb.memory.__setitem__(SYM['objs'] + i * 20 + 1, 0))
    g.run(40)
    b2 = obj(g, bi); hp1 = b2['hp'] if b2['alive'] == 1 else 0
    if hp1 < hp0: hits += 1; lost_once = max(globals().get('lost_once', 0), hp0 - hp1)
check('king needs several stomps (no one-shot)', hits >= 3, hits)
check('one stomp costs at most 1 HP', lost_once <= 1, lost_once)
check('stomps split off small slimes', slimes_seen >= 2, slimes_seen)
for _ in range(200):
    g.run(1)
    if g.u8('result') == 1: break
check('defeat clears the level', g.u8('result') == 1, g.u8('result'))
g.stop()

# --- king jumps UP into a player hovering at the jump apex: must count as a stomp, not a hit ---
g = Game(); g.boot_to_level(3); g.run(30)
bi = g.u8('boss_idx'); got = None
for _ in range(400):
    b = obj(g, bi)
    if b['st'] and b['vy'] < -20:                            # king just took off
        g.w8('hearts', 3); hp0 = b['hp']
        g.safe(lambda: (w16(g, 'px', (b['x'] + 10) << 4), w16(g, 'py', (b['y'] - 6) << 4), w16(g, 'pvy', 0), w16(g, 'pvx', 0)))
        for _w in range(6): g.run(1)
        got = (g.u8('hearts'), hp0, obj(g, bi)['hp']); break
    g.run(1)
check('king rising into hovering player = stomp, no heart lost', got and got[0] == 3 and got[2] < got[1], got)

# --- finale: small slimes burst when the king dies ---
g = Game(); g.boot_to_level(3); g.run(30)
bi = g.u8('boss_idx')
def stomp():
    for _w in range(400):
        b = obj(g, bi)
        if b['alive'] != 1: return
        if not b['st'] and not g.u8('inv_t') and not b['flash'] and b['vy'] == 0: break
        g.run(1)
    b = obj(g, bi); g.w8('hearts', 3)
    g.safe(lambda: (w16(g, 'px', (b['x'] + 10) << 4), w16(g, 'py', (b['y'] - 20) << 4), w16(g, 'pvy', 30), w16(g, 'pvx', 0)))
    for _w in range(10):
        g.run(1)
        if obj(g, bi)['alive'] != 1: return
for _k in range(5):                                            # wear him down to 1 HP
    if obj(g, bi)['hp'] <= 1: break
    stomp(); g.run(30)
alive_slimes = lambda: sum(1 for i in range(g.u8('nobj')) if obj(g, i)['type'] == 5 and obj(g, i)['alive'] == 1)
g.run(20)
n_before = alive_slimes()
stomp_t = 0
while obj(g, bi)['alive'] == 1 and stomp_t < 8: stomp(); stomp_t += 1
check('king defeated', obj(g, bi)['alive'] == 2, obj(g, bi))
g.run(2)
check('small slimes burst with the king', n_before >= 1 and alive_slimes() == 0, (n_before, alive_slimes()))
g.run(6); g.shot('boss_finale1')
g.run(70); g.shot('boss_finale2')
goo = sum(1 for i in range(g.u8('nobj')) if obj(g, i)['type'] == 15 and obj(g, i)['alive'])
check('king bursts into flying slime chunks', goo >= 4 and obj(g, bi)['alive'] == 2, goo)
g.run(10); g.shot('boss_finale3')
for _ in range(400):
    g.run(1)
    if g.u8('result') == 1: break
check('finale ends with level clear', g.u8('result') == 1, (g.u8('result'), obj(g, bi), g.u8('hearts')))
check('palette restored', g.pb.memory[0xFF47] == 0xE4, hex(g.pb.memory[0xFF47]))
g.stop()
print('ALL OK' if ok else 'FAILURES')

# --- regression (player report): a valid stomp must never cost a heart - no slime clean-up, no heart refill ---
g = Game(); g.boot_to_level(3); g.run(30)
bi = g.u8('boss_idx'); lost = []; stomps = 0
for _k in range(4):
    for _w in range(400):                                      # wait until he sits still and we're not blinking
        b = obj(g, bi)
        if b['alive'] != 1: break
        if not b['st'] and not g.u8('inv_t') and not b['flash'] and b['vy'] == 0: break
        g.run(1)
    b = obj(g, bi)
    if b['alive'] != 1: break
    hp0 = b['hp']; h0 = g.u8('hearts')
    g.safe(lambda: (w16(g, 'px', (b['x'] + 10) << 4), w16(g, 'py', (b['y'] - 20) << 4), w16(g, 'pvy', 30), w16(g, 'pvx', 0)))
    hmin = h0
    for _w in range(36):                                       # stomp + bounce + split slimes flying up
        g.run(1); hmin = min(hmin, g.u8('hearts'))
    if obj(g, bi)['hp'] < hp0 or obj(g, bi)['alive'] != 1: stomps += 1; lost.append(h0 - hmin)
    g.w8('hearts', 3)
    for i in range(g.u8('nobj')):                              # now clear slimes, the next stomp starts clean
        if obj(g, i)['type'] == 5: g.safe(lambda i=i: g.pb.memory.__setitem__(SYM['objs'] + i * 20 + 1, 0))
    g.run(60)
check('valid stomps cost no hearts (with split slimes around)', stomps >= 3 and not any(lost), (stomps, lost))
