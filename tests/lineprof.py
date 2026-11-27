"""Line-level profiler for objects.c (bank 3): hooks the first instruction of each C line,
attributes elapsed cycles (DIV register, 256-cycle resolution) to the previous line."""
import re, sys, collections
from gbtest import Game, SYM, BANK
LST = '../build/objects.lst'; SRC = '../src/objects.c'
lines = open(LST).read().split('\n')
base = SYM['objects_update'] - None if False else None
# find offset of _objects_update in the listing to compute the bank base address
addr_of = {}; cur = None
for ln in lines:
    m = re.match(r'\s+\d+ ;src/objects\.c:(\d+):', ln)
    if m: cur = int(m.group(1)); continue
    m = re.match(r'\s+([0-9A-F]{8}) ([0-9A-F]{2})', ln)
    if m and cur is not None:
        addr_of.setdefault(cur, int(m.group(1), 16)); cur = None
lab = [ln for ln in lines if re.search(r'\s_objects_update::', ln)]
off = int(re.match(r'\s+([0-9A-F]{8})', lab[0]).group(1), 16)
base = SYM['objects_update'] - off
src = open(SRC).read().split('\n')
g = Game(); g.boot_to_level(int(sys.argv[1]) if len(sys.argv) > 1 else 0); g.run(30); g.hold('right'); g.run(40)
acc = collections.Counter(); hits = collections.Counter(); state = {'line': None, 't': 0}
def mk(n):
    def cb(ctx):
        t = g.pb.memory[0xFF04]
        if state['line'] is not None: acc[state['line']] += ((t - state['t']) % 256) * 256
        state['line'] = n; state['t'] = t; hits[n] += 1
    return cb
lo = SYM['objects_update']
for n, a in addr_of.items():
    if True:
        try: g.pb.hook_register(BANK['objects_update'], base + a, mk(n), None)
        except Exception: pass
g.run(60)
tot = sum(acc.values())
for n, c in acc.most_common(15):
    print('%6.1f%%  %6d cyc/frame  line %4d (%4d hits): %s' % (100 * c / tot, c / 60, n, hits[n], src[n - 1].strip()[:70]))
print('total cycles/frame in objects_update ~', tot // 60)
