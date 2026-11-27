from gbtest import Game
g = Game(); g.boot_to_level(0)
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
check('on ground at start', g.at_frame(lambda: g.u8('on_ground')), g.pos())
hf = g.jump_height(); check('foot jump 32-48px', 32 <= hf <= 48, hf)
from gbtest import SYM
def w16(n, v):
    g.pb.memory[SYM[n]] = v & 0xFF; g.pb.memory[SYM[n] + 1] = (v >> 8) & 0xFF
g.safe(lambda: (w16('px', (44 * 8) << 4), w16('cam_x', 44 * 8 - 72))); g.run(30)
g.hold('right')
for i in range(240):
    g.run(1)
    if g.u8('mount'): break
g.release('right'); g.run(20)
check('mounted hoppel', g.u8('mount') == 1, g.pos())
hh = g.jump_height(); check('hoppel jumps higher', hh > hf + 24, hh)
g.shot('t_hoppel')
g.press('select'); g.run(10)
check('dismount', g.u8('mount') == 0)
g.hold('left'); g.run_game(20); v = g.at_frame(lambda: g.s16('pvx')); g.release('left'); g.run(20)
check('walk speed', -26 <= v <= -18, v)
g.hold('left'); g.hold('b'); g.run_game(14); v = g.at_frame(lambda: g.s16('pvx')); g.release('left'); g.release('b')
check('run speed', v <= -28, v)
g.stop(); 
# --- regression: being above the top of the map must not touch hazards further down the column ---
g2 = Game(); g2.boot_to_level(1); g2.run(20)
g2.hold('right')
for i in range(200):
    g2.run(1)
    if g2.u8('mount'): break
g2.release('right'); g2.run(10)
def put_high():
    w = lambda n, v: (g2.pb.memory.__setitem__(SYM[n], v & 255), g2.pb.memory.__setitem__(SYM[n] + 1, (v >> 8) & 255))
    w('px', (32 * 8) << 4); w('py', (-40) << 4); w('pvy', 0); w('cam_x', 32 * 8 - 72)
while g2.u8('inv_t'): g2.run(1)
g2.safe(put_high)
hurt = False
for i in range(8):
    g2.run(1)
    if g2.u8('inv_t'): hurt = True
check('no hazard hit above screen (mount kept)', g2.u8('mount') == 1 and not hurt, (g2.u8('mount'), g2.pos()))
print('ALL OK' if ok else 'FAILURES')
