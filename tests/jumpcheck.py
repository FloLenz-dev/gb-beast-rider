"""Brute-force jump feasibility: for each step (start tile, target ledge) search an input
(run k frames, then hold A for a frames; the direction is held for k + r frames) that lands on the target.
Usage: python jumpcheck.py LEVEL MOUNT "sx,srow>x0-x1,row" ...
  MOUNT: 0 = on foot, otherwise ride the first mount of that type found in the level
  srow / row = the row of the ground tile the player stands on (its top)."""
import sys, io
from gbtest import Game, SYM

def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def obj(g, i):
    m = g.pb.memory; o = SYM['objs'] + i * 20
    return dict(type=m[o], x=(m[o + 8] | m[o + 9] << 8) >> 4, y=(m[o + 10] | m[o + 11] << 8) >> 4)

level, mount = int(sys.argv[1]), int(sys.argv[2])
import os
HOLDB = os.environ.get('HOLDB') == '1'
KS = [int(v) for v in os.environ.get('KS', '0,4,8').split(',')]
steps = []
for a in sys.argv[3:]:
    s, t = a.split('>'); sx, sr = map(int, s.split(',')); xr, tr = t.split(','); x0, x1 = map(int, xr.split('-'))
    steps.append((sx, sr, x0, x1, int(tr)))

g = Game(); g.boot_to_level(level)
g.w8('max_hearts', 5); g.w8('hearts', 5)
if mount:
    ms = [obj(g, i) for i in range(g.u8('nobj')) if obj(g, i)['type'] == mount]
    m = ms[int(__import__('os').environ.get('MOUNTNO', 0))]          # MOUNTNO=n: use the n-th one
    g.safe(lambda: (w16(g, 'px', (m['x'] - 12) << 4), w16(g, 'py', (m['y'] - 8) << 4), w16(g, 'pvy', 0),
                    w16(g, 'cam_x', max(0, m['x'] - 80)), w16(g, 'cam_y', max(0, m['y'] - 80))))
    g.hold('right')
    for _ in range(120):
        g.run(1)
        if g.u8('mount'): break
    g.release('right'); g.run(10)
    assert g.u8('mount') == mount, 'could not mount'
ok = True
TT = []
if os.environ.get('LAG') == '1':
    from gbtest import BANK
    g.pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], lambda c: TT.append(g.pb.frame_count * 154 + g.pb.memory[0xFF44]), None)
for sx, sr, x0, x1, tr in steps:
    pw, ph = g.u8('pw'), g.u8('ph')
    def put():
        w16(g, 'px', (sx * 8 + 4 - pw // 2) << 4); w16(g, 'py', (sr * 8 - ph) << 4); w16(g, 'pvx', 0); w16(g, 'pvy', 0)
        w16(g, 'cam_x', max(0, sx * 8 - 80)); w16(g, 'cam_y', max(0, sr * 8 - 80)); g.w8('inv_t', 200)
    g.safe(put); g.run(int(__import__('os').environ.get('SETTLE', 20)))   # SETTLE=3 on crumbling platforms
    st = io.BytesIO(); g.pb.save_state(st); base = st.getvalue()
    d = 'right' if x0 > sx else 'left'
    sol = None
    for k in KS:                                       # run k frames before pressing A (KS=0,4,8,16,24 for slow mounts)
      for a in range(2, 26, 3):
        for r in range(0, 44, 3):
            if sol: break
            g.pb.load_state(io.BytesIO(base))
            g.hold(d)
            if HOLDB: g.hold('b')                       # HOLDB=1: sprint (FANG) / run
            for f in range(150):
                if f == k: g.hold('a')
                if f == k + a: g.release('a')
                if f == k + r: g.release(d)
                g.run_game(1)
                if f > k + 4 and g.u8('on_ground'): break
            g.release('a'); g.release(d); g.release('b'); g.run_game(4)
            px, py = g.pos(); cx = (px + pw // 2) // 8; feet = (py + ph) // 8
            ov = min(px + pw, (x1 + 1) * 8) - max(px, x0 * 8)      # px of the box standing on the target
            if g.u8('on_ground') and feet == tr and ov >= 6 and not g.u8('result'):
                sol = (k, a, r)
    ok &= sol is not None
    lag = ''
    if sol and os.environ.get('LAG') == '1':          # LAG=1: replay the solution and count dropped frames
        k, a, r = sol
        g.pb.load_state(io.BytesIO(base)); TT.clear()
        g.hold(d)
        if HOLDB: g.hold('b')
        for f in range(150):
            if f == k: g.hold('a')
            if f == k + a: g.release('a')
            if f == k + r: g.release(d)
            g.run_game(1)
            if f > k + 4 and g.u8('on_ground'): break
        g.release('a'); g.release(d); g.release('b'); g.run_game(30)
        gaps = [TT[i + 1] - TT[i] for i in range(len(TT) - 1)]
        lag = '  dropped %d of %d (worst %d lines)' % (sum(1 for v in gaps if v > 200), len(gaps), max(gaps or [0]))
    print('%s %3d,%2d -> %d-%d,%d : %s%s' % ('PASS' if sol else 'FAIL', sx, sr, x0, x1, tr, sol, lag))
print('ALL OK' if ok else 'FAILURES')
