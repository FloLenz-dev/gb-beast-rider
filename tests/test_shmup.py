"""4-1 GLUTSCHLOT shoot'em-up: starts on the LIBELLE, screen scrolls by itself, a hit costs a heart
(not the mount), shots open cracked plugs, squeezed by the screen edge = life lost."""
from gbtest import Game, SYM
ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def tile(g, tx, ty): return g.pb.memory[0xA000 + ty * g.u16('mw') + tx]
g = Game(); g.boot_to_level(12); g.run(20)
check('starts flying on the LIBELLE', g.u8('mount') == 5 and g.u8('shmup') == 1, (g.u8('mount'), g.u8('shmup')))
c0 = g.u16('cam_x'); x0 = g.u16('px') >> 4; g.run_game(60)
check('screen scrolls by itself, rider keeps pace', g.u16('cam_x') - c0 >= 45 and (g.u16('px') >> 4) - x0 >= 45, (c0, g.u16('cam_x'), x0, g.u16('px') >> 4))
g.hold('up'); g.run_game(30); g.release('up')
check('free flight up (no gravity)', (g.s16('py') >> 4) < 40, g.s16('py') >> 4)
g.run_game(30)
check('hovers in place without input', g.s16('pvy') == 0, g.s16('pvy'))
g.w8('inv_t', 0); h = g.u8('hearts')
g.hold('down'); g.run_game(90); g.release('down'); g.run_game(5)
check('lava costs a heart, the LIBELLE stays', g.u8('hearts') == h - 1 and g.u8('mount') == 5, (h, g.u8('hearts'), g.u8('mount')))
g.stop()
# cracked plug (x 118, rows 7-10): shoot it open
g = Game(); g.boot_to_level(12); g.run(20)
plug = [tile(g, 118, r) for r in range(7, 11)]
g.safe(lambda: (w16(g, 'px', (104 * 8) << 4), w16(g, 'py', (7 * 8 + 2) << 4)))
g.pb.memory[SYM['auto_x']] = ((100 * 8) << 4) & 255; g.pb.memory[SYM['auto_x'] + 1] = ((100 * 8) << 4) >> 8
g.w8('inv_t', 200); g.hold('b'); g.run_game(80); g.release('b')
now = [tile(g, 118, r) for r in range(7, 11)]
check('shots break the cracked plug (at mouth height)', now != plug, (plug, now))
g.stop()
# squeezed: park in front of the full wall at 138 (plug high up), fly low and wait
g = Game(); g.boot_to_level(12); g.run(20)
g.safe(lambda: (w16(g, 'px', (130 * 8) << 4), w16(g, 'py', (10 * 8) << 4)))
g.pb.memory[SYM['auto_x']] = ((122 * 8) << 4) & 255; g.pb.memory[SYM['auto_x'] + 1] = ((122 * 8) << 4) >> 8
g.w8('inv_t', 250); g.hold('right'); res = 0
for f in range(240):
    g.run_game(1); res = res or g.u8('result')
    if res: break
check('squeezed against a wall by the screen edge = life lost', res == 2 and (g.u16('px') >> 4) < 138 * 8, (res, f, g.u16('px') >> 4))
g.stop()
print('ALL OK' if ok else 'FAILURES')
