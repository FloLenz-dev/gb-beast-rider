"""Counts lag frames in different situations (game loop slower than 60 fps)."""
from gbtest import Game
def lag(g, n):
    last = g.u8('frame'); lagc = 0
    for _ in range(n):
        g.run(1); f = g.u8('frame')
        if f == last: lagc += 1
        last = f
    return lagc
g = Game(); g.boot_to_level(0); g.run(30)
print('standing still   :', lag(g, 300), '/ 300')
g.hold('right'); print('walking right    :', lag(g, 200), '/ 200'); g.release('right')
g.stop()
