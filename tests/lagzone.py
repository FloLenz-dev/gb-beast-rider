"""Line-level lag profile of one ZONE of a level while the bot plays it.
Line hooks (game.c, objects.c, sound.c) are installed when the player passes X0 and removed at X1.
Time base: frame_count*154 + LY. Frame boundary = camera_follow entry.
Usage: python lagzone.py LEVEL X0_TILE X1_TILE [top]"""
import re, sys, collections
import gbtest
from gbtest import SYM, BANK

level, X0, X1 = int(sys.argv[1]), int(sys.argv[2]) * 8, int(sys.argv[3]) * 8
TOP = int(sys.argv[4]) if len(sys.argv) > 4 else 25
MODS = (('game', 'level_frame'), ('objects', 'objects_update'), ('sound', 'music_update'))
SRC, HOOKS = {}, []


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


st = dict(k=None, t=0, fstart=None, cur=collections.Counter())
all_acc, lag_acc, frames = collections.Counter(), collections.Counter(), []
cam_line = None


def install(g):
    global cam_line
    pb = g.pb
    now = lambda: pb.frame_count * 154 + pb.memory[0xFF44]
    def mk(key):
        def cb(ctx):
            t = now()
            if st['k'] is not None: st['cur'][st['k']] += t - st['t']
            if key == cam_line:
                if st['fstart'] is not None:
                    flen = t - st['fstart']; frames.append(flen)
                    all_acc.update(st['cur'])
                    if flen > 200: lag_acc.update(st['cur'])
                st['fstart'] = t; st['cur'] = collections.Counter()
            st['k'] = key; st['t'] = t
        return cb
    for mod, anchor in MODS:
        addrs, bank, SRC[mod] = lines_of(mod, anchor)
        if mod == 'game':
            src = SRC[mod]
            cl = [i + 1 for i, l in enumerate(src) if l.startswith('void camera_follow')][0]
            cam_line = ('game', min(n for n in addrs if n > cl))       # first line inside camera_follow
        for n, a in addrs.items():
            try:
                pb.hook_register(bank, a, mk((mod, n)), None); HOOKS.append((bank, a))
            except Exception:
                pass


def uninstall(g):
    for b, a in HOOKS:
        try: g.pb.hook_deregister(b, a)
        except Exception: pass
    HOOKS.clear()


state = {'on': False, 'done': False}
_run = gbtest.Game.run
def run(self, n=1):
    _run(self, n)
    if state['done']: return
    x = self.u16('px') >> 4
    if not state['on'] and X0 <= x < X1 and self.u8('result') == 0:
        install(self); state['on'] = True
    elif state['on'] and (x >= X1 or len(frames) > 400):
        uninstall(self); state['on'] = False; state['done'] = True
gbtest.Game.run = run

import bot
bot.play(level, verbose=True)
lag = [f for f in frames if f > 200]
print('zone frames %d, lag frames %d (%.0f%%)' % (len(frames), len(lag), 100 * len(lag) / max(1, len(frames))))
print('histogram:', ' '.join('%d:%d' % kv for kv in sorted(collections.Counter(min(f // 20 * 20, 400) for f in frames).items())))
for title, acc, n in (('LAG frames', lag_acc, len(lag)), ('ALL frames', all_acc, len(frames))):
    print('--- avg lines per %s ---' % title)
    for k, c in acc.most_common(TOP):
        print('%6.1f  %s:%-4d %s' % (c / max(1, n), k[0], k[1], SRC[k[0]][k[1] - 1].strip()[:72]))
