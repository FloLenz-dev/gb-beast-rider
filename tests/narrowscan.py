"""Find spots a 20px-wide mount cannot pass: vertical openings (holes in a floor or ceiling, shafts)
of 1-2 tiles width, in levels that have a mount. A ridden 24px mount has a 20px box (3 tiles needed).
Usage: python narrowscan.py [LEVEL ...]   -> lists 'level x0-x1,row kind' (pits with no floor below = deadly
pits, those are fine: the mount simply cannot fall in)."""
import sys, os, io, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
with contextlib.redirect_stdout(io.StringIO()):
    import levels
from make_assets import TCH
import make_assets
from art_bg import TILE_NAMES

SOLIDISH = set()
for ch, name in TCH.items():
    f = make_assets.FLAGS.get(name, 0)
    if f & (make_assets.SOLID | make_assets.ONEWAY):
        SOLIDISH.add(ch)

def scan(idx, L):
    g = L['map'].g
    h, w = len(g), len(g[0])
    if not any(c in '1234ΞΓΦ' for r in g for c in r):
        return []
    out = []
    sol = lambda x, y: 0 <= x < w and 0 <= y < h and g[y][x] in SOLIDISH
    for y in range(1, h - 1):
        x = 0
        while x < w:
            if not sol(x, y) and sol(x - 1, y) and x > 0:
                x1 = x
                while x1 < w and not sol(x1, y): x1 += 1
                n = x1 - x
                if n <= 2 and x1 < w:
                    # opening in a horizontal layer: solid left+right in this row, open above and below
                    above = all(not sol(i, y - 1) for i in range(x, x1))
                    below_open = all(not sol(i, y + 1) for i in range(x, x1))
                    if above and below_open:
                        floor = any(sol(i, yy) for i in range(x, x1) for yy in range(y + 1, h))
                        out.append((x, x1 - 1, y, 'hole->floor' if floor else 'pit'))
                x = x1
            else:
                x += 1
    return out

want = [int(a) for a in sys.argv[1:]] or range(len(levels.LEVELS))
for i in want:
    L = levels.LEVELS[i]
    res = [r for r in scan(i, L) if r[3] != 'pit']
    if res:
        print('level %d %s:' % (i, L['name']))
        for r in res: print('   %d-%d,%d %s' % r)
