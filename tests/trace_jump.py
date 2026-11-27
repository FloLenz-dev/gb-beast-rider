"""Trace one mounted jump frame by frame. Usage: python trace_jump.py LEVEL MOUNT SX,ROW DIR A_FRAMES [RUN_FRAMES] [SETTLE]"""
import sys
from gbtest import Game, SYM
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
L, MT = int(sys.argv[1]), int(sys.argv[2]); SX, SR = map(int, sys.argv[3].split(',')); D = sys.argv[4]
A = int(sys.argv[5]); RUN = int(sys.argv[6]) if len(sys.argv) > 6 else 99; SET = int(sys.argv[7]) if len(sys.argv) > 7 else 3
g = Game(); g.boot_to_level(L); g.run(20)
m = g.pb.memory
if MT:
    for i in range(g.u8('nobj')):
        o = SYM['objs'] + i * 20
        if m[o] == MT: x = (m[o + 8] | m[o + 9] << 8) >> 4; y = (m[o + 10] | m[o + 11] << 8) >> 4; break
    g.safe(lambda: (w16(g, 'px', (x - 12) << 4), w16(g, 'py', (y - 8) << 4), w16(g, 'pvy', 0),
                    w16(g, 'cam_x', max(0, x - 80)), w16(g, 'cam_y', max(0, y - 80))))
    g.hold('right')
    for _ in range(120):
        g.run(1)
        if g.u8('mount'): break
    g.release('right'); g.run(10)
    assert g.u8('mount') == MT, 'could not mount'
pw, ph = g.u8('pw'), g.u8('ph')
g.safe(lambda: (w16(g, 'px', (SX * 8 + 4 - pw // 2) << 4), w16(g, 'py', (SR * 8 - ph) << 4), w16(g, 'pvx', 0), w16(g, 'pvy', 0),
                w16(g, 'cam_x', max(0, SX * 8 - 80)), w16(g, 'cam_y', max(0, SR * 8 - 80))))
g.w8('inv_t', 200); g.run(SET)
g.hold(D); g.hold('a')
for f in range(70):
    if f == A: g.release('a')
    if f == RUN: g.release(D)
    g.run_game(1)
    px, py = g.pos()
    print(f, 'box %d-%d (tiles %d-%d) feet %.2f vx %d vy %d g %d' % (px, px + pw - 1, px // 8, (px + pw - 1) // 8, (py + ph) / 8, g.s16('pvx'), g.s16('pvy'), g.u8('on_ground')))
    if f > 4 and g.u8('on_ground'): break
