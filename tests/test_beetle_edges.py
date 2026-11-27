"""Beetles turn around at pit edges instead of walking into a deadly pit (all levels with beetles).
For every beetle: put the player a few tiles away (invincible), watch 360 frames, the beetle must
not drop more than a tile below its start height."""
import sys
from gbtest import Game, SYM

ok = True
def check(name, cond, info=''):
    global ok; ok &= bool(cond); print(('PASS ' if cond else 'FAIL ') + name, info)

def w16(g, name, v):
    v &= 0xFFFF; g.pb.memory[SYM[name]] = v & 0xFF; g.pb.memory[SYM[name] + 1] = v >> 8

def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    s = lambda a: (m[a] | m[a + 1] << 8) - (65536 if m[a + 1] & 0x80 else 0)
    return dict(type=m[o], alive=m[o + 1], st=m[o + 6], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=s(o + 10) >> 4)

for level in [int(a) for a in sys.argv[1:]] or [0, 1, 2, 4]:
    g = Game(); g.boot_to_level(level)
    beetles = [i for i in range(g.u8('nobj')) if obj(g, i)['type'] == 6]
    fell = []
    for i in beetles:
        o = obj(g, i); y0 = o['y']
        px = max(8, o['x'] - 40)                       # behind the beetle: it walks away from us
        def put():
            w16(g, 'px', px << 4); w16(g, 'py', (y0 - 6) << 4); w16(g, 'pvx', 0); w16(g, 'pvy', 0)
            w16(g, 'cam_x', max(0, px - 72)); w16(g, 'cam_y', max(0, y0 - 80))
        g.safe(put)
        for k in range(12):
            g.w8('inv_t', 100); g.w8('hearts', 5)
            g.run(30)
        o = obj(g, i)
        if o['st'] == 0 and (o['y'] > y0 + 8 or not o['alive']): fell.append((o['x'] // 8, y0 // 8))
    check('level %d: %d beetles stay out of pits' % (level, len(beetles)), not fell, fell)
    g.stop()
print("ALL OK" if ok else "FAILURES")
sys.exit(0 if ok else 1)
