"""Exact lag measurement while the bot plays: one hook on camera_follow (called once per game frame),
timestamps in scanlines (frame_count*154 + LY). Interval > 1.3 video frames = dropped frame.
Usage: python lagcount.py LEVEL [LEVEL ...]"""
import sys, collections
import gbtest
from gbtest import SYM, BANK

T = []


def install(g):
    pb = g.pb
    def cb(ctx):
        T.append((pb.frame_count * 154 + pb.memory[0xFF44], g.u16('px') >> 4, g.u8('result')))
    pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], cb, None)


_orig = gbtest.Game.boot_to_level
def boot(self, level=0):
    _orig(self, level); install(self)
gbtest.Game.boot_to_level = boot

import bot
for lv in [int(a) for a in sys.argv[1:]] or [0]:
    T.clear()
    bot.play(lv, verbose=False)
    gaps = [(T[i + 1][0] - T[i][0], T[i][1]) for i in range(len(T) - 1) if T[i][2] == 0 and T[i + 1][2] == 0]
    drops = [(d, x) for d, x in gaps if d > 200]
    zone = collections.Counter((x // 64) * 8 for d, x in drops)
    print('LEVEL %d: game frames %d, dropped %d (%.1f%%), worst gap %d lines' % (
        lv, len(gaps), len(drops), 100 * len(drops) / max(1, len(gaps)), max(d for d, x in gaps) if gaps else 0))
    print('   drops by tile column:', ' '.join('%d:%d' % kv for kv in sorted(zone.items())))
