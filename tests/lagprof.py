"""Lag profiler: plays a level with the bot and hooks every C line of game.c, objects.c and sound.c.
Time base = PyBoy frame_count * 154 + LY (scanline resolution, 456 cycles).
For every game frame (level_frame entry to entry) the cost per source line is collected;
frames longer than one video frame (154 lines) are "lag frames".
Usage: python lagprof.py LEVEL [top]"""
import re, sys, collections
import gbtest
from gbtest import SYM, BANK

MODS = (('game', 'level_frame'), ('objects', 'objects_update'), ('sound', 'music_update'))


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


SRC = {}
st = dict(k=None, t=0, fstart=None, cur=collections.Counter())
all_acc = collections.Counter(); lag_acc = collections.Counter()
frames = []


def install(g):
    """function-level: hook every function symbol in banks 1 and 3 (and music_update)."""
    pb = g.pb
    now = lambda: pb.frame_count * 154 + pb.memory[0xFF44]
    names = []
    for f in ('game', 'objects'):   # only real (non-static) functions: hooks on data would corrupt ROM reads
        names += re.findall(r'^(?:uint8_t|void|uint16_t|int16_t)\s+(\w+)\s*\(', open('../src/%s.c' % f).read(), re.M)
    names += ['music_update', 'set_sprite_data', 'wait_vbl_done']
    def mk(key):
        def cb(ctx):
            t = now()
            if st['k'] is not None: st['cur'][st['k']] += t - st['t']
            if key == 'camera_follow':
                if st['fstart'] is not None:
                    flen = t - st['fstart']; frames.append(flen)
                    all_acc.update(st['cur'])
                    if flen > 160: lag_acc.update(st['cur'])
                st['fstart'] = t; st['cur'] = collections.Counter()
            st['k'] = key; st['t'] = t
        return cb
    for n in names:
        if n not in SYM: continue
        try: pb.hook_register(BANK[n], SYM[n], mk(n), None)
        except Exception: pass


_orig = gbtest.Game.boot_to_level
def boot(self, level=0):
    _orig(self, level); install(self)
gbtest.Game.boot_to_level = boot

import bot
level = int(sys.argv[1]) if len(sys.argv) > 1 else 0
top = int(sys.argv[2]) if len(sys.argv) > 2 else 20
bot.play(level, verbose=True)
lag = [f for f in frames if f > 160]
print('game frames %d, lag frames %d (%.0f%%), avg length %.1f lines' % (len(frames), len(lag), 100 * len(lag) / max(1, len(frames)), sum(frames) / max(1, len(frames))))
hist = collections.Counter(min(f // 20 * 20, 400) for f in frames)
print('length histogram (lines):', ' '.join('%d:%d' % kv for kv in sorted(hist.items())))
print('--- cost per LAG frame (lines) ---')
for k, c in lag_acc.most_common(top):
    print('%6.1f  %s' % (c / max(1, len(lag)), k))
print('--- cost per normal frame (lines) ---')
n_ok = max(1, len(frames) - len(lag))
for k, c in (all_acc - lag_acc).most_common(top):
    print('%6.1f  %s' % (c / n_ok, k))
