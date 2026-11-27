"""Brute-force check: every jump of the WOLFSSPRUNG (1-3, tiles 384-401) is possible on foot and on FANG.
Prints the (A frames, right frames) input that works per jump, None = impossible."""
import sys, io; sys.path.insert(0,'.')
from gbtest import Game, SYM
PIL = [(386, 12), (390, 10), (394, 12), (397, 9), (401, 12)]   # (x tile, top row)
def w16(g, n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
def setup(fang):
    g = Game(); g.boot_to_level(2)
    if fang:
        g.hold('right')
        for _ in range(200):
            g.run(1)
            if g.u8('mount'): break
        g.release('right'); g.run(10)
    ph = g.u8('ph'); pw = g.u8('pw')
    g.safe(lambda: (w16(g, 'px', (386 * 8 + 4 - pw // 2) << 4), w16(g, 'py', (12 * 8 - ph) << 4), w16(g, 'pvx', 0), w16(g, 'pvy', 0), w16(g, 'cam_x', 386*8-72)))
    g.run(20)
    return g
def try_jump(g, base, tx, ttop, b):
    for a in range(2, 24, 3):
        for r in range(0, 40, 2):
            g.pb.load_state(io.BytesIO(base))
            g.hold('a');
            if b: g.hold('b')
            g.hold('right') if r else None
            for f in range(120):
                if f == a: g.release('a')
                if f == r: g.release('right')
                g.run_game(1)
                px, py = g.pos()
                if f > 4 and g.u8('on_ground'):
                    break
                if py > 160: break
            g.release('a'); g.release('right'); g.release('b')
            g.run_game(10)
            px, py = g.pos(); pw, ph = g.u8('pw'), g.u8('ph')
            feet = (py + ph) // 8
            cx = (px + pw // 2) // 8
            if g.u8('on_ground') and feet == ttop and (cx == tx or (tx == 401 and cx >= 401) or (tx == 394 and cx == 393)) and g.u8('result') == 0:
                st = io.BytesIO(); g.pb.save_state(st)
                return (a, r), st.getvalue()
    return None, None
for fang in (0, 1):
    for b in (0, 1):
        g = setup(fang)
        st = io.BytesIO(); g.pb.save_state(st); base = st.getvalue()
        path = []
        for (tx, ttop) in PIL[1:]:
            sol, base2 = try_jump(g, base, tx, ttop, b)
            path.append(sol)
            if not sol: break
            base = base2
        print('FANG' if fang else 'foot', 'B' if b else '-', path)
        g.stop()
