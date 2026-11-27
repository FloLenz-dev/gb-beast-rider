"""Frog leap feasibility (like jumpcheck): for each step try start tiles sx-0..sx-8 (standing on the
row srow) and charges 0..48; PASS if a leap lands on the target ledge (x0-x1, top row).
Usage: python frogcheck.py LEVEL "sx,srow>x0-x1,row" ...   (right is held after the leap = wall steer)"""
import sys
from gbtest import Game, SYM
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
level = int(sys.argv[1])
import os
FULL = os.environ.get('FULL') == '1'          # count every charge that works from the edge
steps = []
for a in sys.argv[2:]:
    s, t = a.split('>'); sx, sr = map(int, s.split(',')); xr, tr = t.split(','); x0, x1 = map(int, xr.split('-'))
    steps.append((sx, sr, x0, x1, int(tr)))
g = Game(); g.boot_to_level(level); g.run(20)
for i in range(40):                           # frog not at the start: put the player right next to the first one
    a = SYM['objs'] + i * 20
    if g.pb.memory[a] == 21 and g.pb.memory[a + 1]:
        fx = (g.pb.memory[a + 8] | (g.pb.memory[a + 9] << 8)) >> 4
        fy = g.pb.memory[a + 10] | (g.pb.memory[a + 11] << 8)
        fy = (fy - 65536 if fy & 0x8000 else fy) >> 4
        g.safe(lambda: (w16(g, 'px', (fx - 20) << 4), w16(g, 'py', (fy - 6) << 4),
                        w16(g, 'cam_x', max(0, fx - 80)), w16(g, 'cam_y', max(0, fy - 72))))
        break
g.hold('right')
for _ in range(400):
    g.run_game(1)
    if g.u8('mount'): break
g.release('right'); g.run_game(5)
assert g.u8('mount') == 7, 'not on the frog'
import io
SNAP = io.BytesIO(); g.pb.save_state(SNAP)
ok = True
for (sx, sr, x0, x1, tr) in steps:
    found = None; wins = []
    for back in (range(0, 1) if FULL else range(0, 9)):
        for ch in (range(0, 49) if FULL else range(0, 49, 4)):
            st = sx - back
            SNAP.seek(0); g.pb.load_state(SNAP)
            g.safe(lambda: (w16(g, 'px', (st * 8 - 6) << 4), w16(g, 'py', (sr * 8 - 22) << 4), w16(g, 'pvx', 0), w16(g, 'pvy', 0),
                            w16(g, 'cam_x', max(0, st * 8 - 60)), w16(g, 'cam_y', max(0, sr * 8 - 90))))
            g.w8('inv_t', 250); g.w8('frog_ch', 0); g.run_game(6)
            if not g.u8('on_ground'): continue
            g.hold('b'); g.run_game(max(1, ch)); g.release('b'); g.hold('right')
            for f in range(150):
                g.run_game(1)
                if f > 3 and g.u8('on_ground'): break
            g.release('right')
            L = g.u16('px') >> 4; feet = ((g.s16('py') >> 4) + 22) >> 3
            if g.u8('on_ground') and feet == tr and min(L + 20, (x1 + 1) * 8) - max(L, x0 * 8) >= 1 and g.u8('mount') == 7:
                found = (back, ch)
                if FULL: wins.append(ch); continue
                break
        if found: break
    ok &= bool(found)
    if FULL: print('   charges that land (frames held):', wins)
    print('%s %3d,%d -> %d-%d,%d : %s' % ('PASS' if found else 'FAIL', sx, sr, x0, x1, tr, 'back %d charge %d' % found if found else None), flush=True)
print('ALL OK' if ok else 'FAILURES')
