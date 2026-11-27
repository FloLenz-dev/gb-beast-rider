"""Auto-play bot: tries to finish each level by running right and jumping over
gaps, walls, hazards and enemies. Reports clears, deaths, stuck points.
Usage: python bot.py [level ...]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
from gbtest import Game, SYM
import make_assets as MA
from levels import LEVELS
from art_bg import TILE_NAMES

SOLID, ONEWAY, HAZARD = 1, 2, 4
FL = [MA.FLAGS.get(n, 0) for n in TILE_NAMES]


def play(level, max_frames=7200, verbose=True):
    w, h, tiles, objs, start = MA.build_level(level, LEVELS[level])
    def f(tx, ty):
        if tx < 0 or tx >= w: return SOLID
        if ty < 0 or ty >= h: return 0
        return FL[tiles[ty * w + tx]]
    doors = [i for i, t in enumerate(tiles) if TILE_NAMES[t] == 'DOORBOT']
    door_x = doors[0] % w if doors else None
    g = Game(); g.boot_to_level(level)
    if os.environ.get('BOTSTART'):                     # BOTSTART=x,row: start there (tests the rest of a level)
        sx, sr = map(int, os.environ['BOTSTART'].split(','))
        def w16(n, v): g.pb.memory[SYM[n]] = v & 255; g.pb.memory[SYM[n] + 1] = (v >> 8) & 255
        g.safe(lambda: (w16('px', (sx * 8) << 4), w16('py', (sr * 8 - g.u8('ph')) << 4), w16('cam_x', max(0, sx * 8 - 72)), w16('cam_y', 0)))
        g.run(30)
    lag = {}; last_frame = None
    jump_t = 0; deaths = 0; best = 0; last_best_frame = 0; prev_res = 0
    events = []
    g.hold('right')
    for fr in range(max_frames):
        px, py = g.pos(); pw, ph = g.u8('pw'), g.u8('ph')
        res = g.u8('result')
        if res == 1:
            events.append('CLEAR at frame %d' % fr); break
        if res == 2 and prev_res != 2:
            deaths += 1; best = 0; last_best_frame = fr; events.append('death %d at x=%d y=%d (tile %d,%d)' % (deaths, px, py, px // 8, py // 8))
            g.shot('bot_l%d_death%d' % (level, deaths))
            if g.u8('lives') <= 1: events.append('GAME OVER'); break
        respawned = (res == 0 and prev_res == 2)
        prev_res = res
        if respawned: best = px; last_best_frame = fr
        if res == 0 and px > best + 8: best = px; last_best_frame = fr
        if fr - last_best_frame > 600:
            events.append('STUCK at x=%d y=%d (tile %d,%d)' % (px, py, px // 8, py // 8))
            g.shot('bot_l%d_stuck' % level); break
        mount = g.u8('mount')
        if os.environ.get('BOTDBG') and (fr % 60 == 0 or (int(os.environ.get('BOTX0', 640)) < px < int(os.environ.get('BOTX1', 780)) and fr % 2 == 0)): print(fr, px, py, 'joy', hex(g.u8('joy')), 'pvx', g.s16('pvx'), 'res', res, 'jt', jump_t)
        if mount in (0, 4): g.hold('b')
        elif mount == 3:                                   # TANKO: tap B (dash) at cracked walls
            fx = (px + pw + 10) // 8
            crack = any(TILE_NAMES[tiles[(feet - k) * w + fx]] == 'CRACKED' for k in (1, 2) if 0 <= fx < w and 0 <= feet - k < h)
            if crack and fr % 6 == 0: g.hold('b')
            else: g.release('b')
        else: g.release('b')
        feet = (py + ph) // 8
        on_ground = g.u8('on_ground')
        want = False
        for look in (6, 14):
            fx = (px + pw + look) // 8
            gap = not any(f(fx, feet + k) & (SOLID | ONEWAY) for k in range(0, 4))
            wall = any(f(fx, feet - k) & SOLID for k in (1, 2))
            haz = (f(fx, feet - 1) | f(fx, feet)) & HAZARD
            if gap or wall or haz: want = True
        # enemies
        base = SYM['objs']; mem = g.pb.memory
        for i in range(g.u8('nobj')):
            o = base + i * 20
            t, alive = mem[o], mem[o + 1]
            if not alive or t < 5: continue
            ox = (mem[o + 8] | mem[o + 9] << 8); oy = (mem[o + 10] | mem[o + 11] << 8)
            ox = (ox - 65536 if ox & 0x8000 else ox) >> 4; oy = (oy - 65536 if oy & 0x8000 else oy) >> 4
            if -4 < ox - (px + pw) < 30 and abs(oy - py) < 28: want = True
        # air control: falling toward a pit -> steer back
        steer = 'right'
        if not on_ground and g.s16('pvy') > 0:
            fx = (px + pw + 4) // 8
            if not any(f(fx, (py + ph) // 8 + k) & (SOLID | ONEWAY) for k in range(0, 5)):
                bx = (px - 2) // 8
                if any(f(bx, (py + ph) // 8 + k) & (SOLID | ONEWAY) for k in range(0, 5)):
                    steer = 'left'
        if door_x is not None and px > door_x * 8 + 4: steer = 'left'
        if steer == 'left': g.release('right'); g.hold('left')
        else: g.release('left'); g.hold('right')
        if want and on_ground and jump_t == 0:
            jump_t = 24; g.hold('a')
        if jump_t and on_ground and jump_t < 8:
            jump_t = 0; g.release('a')      # landed: allow a fresh jump next frame
        elif jump_t:
            jump_t -= 1
            if jump_t == 0: g.release('a')
        fcount = g.u8('frame')
        if last_frame is not None and fcount == last_frame and res == 0:
            k = (px // 64) * 8; lag[k] = lag.get(k, 0) + 1
        last_frame = fcount
        g.run(1)
    else:
        events.append('TIMEOUT at x=%d (best %d)' % (g.pos()[0], best))
    g.shot('bot_l%d_end' % level)
    g.stop()
    if verbose:
        print('LEVEL %d %s: frames=%d deaths=%d' % (level, LEVELS[level]['name'], fr, deaths))
        for e in events: print('   ', e)
        if lag: print('    lag frames by tile column:', ' '.join('%d:%d' % kv for kv in sorted(lag.items())))
    return events, deaths


if __name__ == '__main__':
    lv = [int(a) for a in sys.argv[1:]] or range(len(LEVELS))
    for l in lv: play(l)
