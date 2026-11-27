"""World 4 mounts: ADLER (4-2) - up to 3 wing beats in the air, climbs the first cliff (7 rows).
FROSCH (4-3) - B charges (standing still), release = long leap without steering."""
from gbtest import Game, SYM
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
g = Game(); g.boot_to_level(13); g.run(20)
g.hold('right')
for _ in range(200):
    g.run_game(1)
    if g.u8('mount'): break
g.release('right'); g.run_game(10)
check('rides the ADLER', g.u8('mount') == 6, g.u8('mount'))
# jump and tap A 4 times: only 3 beats count
y0 = g.s16('py') >> 4; top = y0
g.hold('a'); g.run_game(2); g.release('a')
for k in range(4):
    for _ in range(14):
        g.run_game(1); top = min(top, g.s16('py') >> 4)
    g.hold('a'); g.run_game(2); g.release('a')
check('at most 3 wing beats per jump', g.u8('flaps') == 3, g.u8('flaps'))
check('beats lift far higher than a jump (> 8 rows)', y0 - top > 64, y0 - top)
for _ in range(120):
    g.run_game(1)
    if g.u8('on_ground'): break
g.run_game(2)
check('beats reset on landing', g.u8('on_ground') and g.u8('flaps') == 0, (g.u8('on_ground'), g.u8('flaps')))
# climb the 7-row cliff at x 26 (top row 11): run right, jump, beat 3 times
g.hold('right'); g.hold('a'); g.run_game(2); g.release('a')
for k in range(3):
    for _ in range(14): g.run_game(1)
    g.hold('a'); g.run_game(2); g.release('a')
for _ in range(150):
    g.run_game(1)
    if g.u8('on_ground') and (g.u16('px') >> 7) >= 26: break
g.release('right')
check('ADLER climbs the 7-row cliff', g.u8('on_ground') and (g.s16('py') + (g.u8('ph') << 4)) >> 7 == 11, (g.u16('px') >> 7, (g.s16('py') >> 4) + g.u8('ph')))
g.stop()
# --- FROSCH ---
g = Game(); g.boot_to_level(14); g.run(20)
def w16(n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
w16('px', (130 * 8) << 4); w16('py', (13 * 8 - 14) << 4); w16('cam_x', 130 * 8 - 72); w16('cam_y', 13 * 8 - 80)   # 4-3: frog after the checkpoint
g.hold('right')
for _ in range(300):
    g.run_game(1)
    if g.u8('mount'): break
g.release('right'); g.run_game(10)
check('rides the FROSCH', g.u8('mount') == 7, g.u8('mount'))
x0 = g.u16('px') >> 4
g.hold('right'); g.hold('b'); g.run_game(30)
check('charging: the frog stands still', abs((g.u16('px') >> 4) - x0) <= 3 and g.u8('frog_ch') == 30, ((g.u16('px') >> 4) - x0, g.u8('frog_ch')))
g.run_game(18); g.release('b'); g.release('right')                    # full charge, then release
xs = g.u16('px') >> 4; top = 999
g.run_game(3); g.hold('left')                                          # steering against the leap does nothing
for f in range(120):
    g.run_game(1); top = min(top, g.s16('py') >> 4)
    if f > 3 and g.u8('on_ground'): break
g.release('left')
d = (g.u16('px') >> 4) - xs
check('full charge leaps far (> 12 tiles) even with left held', d > 96, d)
check('and high (> 7 rows)', (g.s16('py') >> 4) - top > 56, (g.s16('py') >> 4) - top)
g.stop()
print('ALL OK' if ok else 'FAILURES')
