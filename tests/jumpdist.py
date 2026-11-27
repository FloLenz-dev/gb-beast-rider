"""Measures horizontal jump distance (takeoff -> back at takeoff height) at full speed."""
from gbtest import Game, SYM
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 0xFF; g.pb.memory[SYM[n] + 1] = (v >> 8) & 0xFF
def measure(g, run_b, label):
    g.hold('right')
    if run_b: g.hold('b')
    g.run(60)                       # reach top speed
    x0, y0 = g.pos(); g.hold('a')
    for i in range(120):
        g.run(1)
        if i == 30: g.release('a')
        x, y = g.pos()
        if i > 3 and y >= y0: break
    g.release('a'); g.release('right'); g.release('b')
    d = x - x0
    print('%-22s %3d px = %.1f tiles (safe gap <= %d tiles)' % (label, d, d / 8, int(d / 8 * 0.7)))
    g.run(60)
# flat long ground: level 1-1 start area is short, use a teleport onto 1-3's first island? use level 0 at x=120 (ground to 40)
g = Game(); g.boot_to_level(0); g.run(20)
g.safe(lambda: w16(g, 'px', (120 * 8) << 4)); g.run(30)
measure(g, False, 'walk')
g.safe(lambda: w16(g, 'px', (120 * 8) << 4)); g.run(30)
measure(g, True, 'run (B)')
g.stop()
g = Game(); g.boot_to_level(2); g.run(20)
g.hold('right'); g.run(40); g.release('right'); g.run(10)      # mount Fang at x=9
print('mount =', g.u8('mount'))
g.safe(lambda: w16(g, 'px', (2 * 8) << 4)); g.run(10)
measure(g, True, 'Fang sprint (B)')
g.safe(lambda: w16(g, 'px', (2 * 8) << 4)); g.run(10)
measure(g, False, 'Fang walk')
g.stop()
