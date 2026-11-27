"""Line profiler across game.c (bank 1) and objects.c (bank 3). Time between hooked C-line starts
is attributed to the earlier line (library calls / ISR included in the calling line)."""
import re, sys, collections
from gbtest import Game, SYM, BANK
def lines_of(mod, anchor):
    lst = open('../build/%s.lst' % mod).read().split('\n'); addr = {}; cur = None
    for ln in lst:
        m = re.match(r'\s+\d+ ;src/%s\.c:(\d+):' % mod, ln)
        if m: cur = int(m.group(1)); continue
        m = re.match(r'\s+([0-9A-F]{8}) ([0-9A-F]{2})', ln)
        if m and cur is not None: addr.setdefault(cur, int(m.group(1), 16)); cur = None
    lab = [ln for ln in lst if re.search(r'\s_%s::' % anchor, ln)]
    off = int(re.match(r'\s+([0-9A-F]{8})', lab[0]).group(1), 16)
    return {n: SYM[anchor] - off + a for n, a in addr.items()}, BANK[anchor], open('../src/%s.c' % mod).read().split('\n')
g = Game(); g.boot_to_level(int(sys.argv[1]) if len(sys.argv) > 1 else 0); g.run(30)
P = lambda n, v: (g.pb.memory.__setitem__(SYM[n], v & 255), g.pb.memory.__setitem__(SYM[n] + 1, (v >> 8) & 255))
if len(sys.argv) > 4 and sys.argv[4] == 'hoppel':                       # mount Hoppel first (1-1, tile 48)
    g.safe(lambda: (P('px', (45 * 8) << 4), P('cam_x', 45 * 8 - 72))); g.run(20)
    g.hold('right')
    for _ in range(200):
        g.run(1)
        if g.u8('mount'): break
    g.release('right')
if len(sys.argv) > 3:
    tx = int(sys.argv[3])
    g.safe(lambda: (P('px', (tx * 8) << 4), P('cam_x', tx * 8 - 72))); g.run(20)
STILL = len(sys.argv) > 4 and sys.argv[4] == 'still'
if not STILL: g.hold('right'); g.hold('b')
g.run(5)
JUMPY = len(sys.argv) > 4 and not STILL
acc = collections.Counter(); hits = collections.Counter(); st = {'k': None, 't': 0}
src = {}
def mk(k):
    def cb(ctx):
        t = g.pb.memory[0xFF04]
        if st['k'] is not None: acc[st['k']] += ((t - st['t']) % 256) * 256
        st['k'] = k; st['t'] = t; hits[k] += 1
    return cb
for mod, anchor in (('game', 'level_frame'), ('objects', 'objects_update')):
    addrs, bank, src[mod] = lines_of(mod, anchor)
    for n, a in addrs.items():
        try: g.pb.hook_register(bank, a, mk((mod, n)), None)
        except Exception: pass
N = 120
for f in range(N):
    if JUMPY and f % 40 == 0: g.hold('a')
    if JUMPY and f % 40 == 20: g.release('a')
    g.run(1)
tot = sum(acc.values())
for k, c in acc.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 20):
    print('%5.1f%% %6d cyc/fr %5.1f lines  %s:%-4d (%4d hits) %s' % (100*c/tot, c/N, c/N/456, k[0], k[1], hits[k], src[k[0]][k[1]-1].strip()[:60]))
print('frame budget used: %.1f lines/frame of 154' % (tot / N / 456))
