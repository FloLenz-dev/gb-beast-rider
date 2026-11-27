"""Sprites per scanline while the bot plays: counts frames where a line has > 10 sprites (DMG limit:
the rest of that line is not drawn -> enemies cut in half). Usage: python linecount.py LEVEL [LEVEL ...]"""
import sys, collections
import gbtest
from gbtest import SYM, BANK
STATS = []
def install(g):
    pb = g.pb
    def cb(ctx):
        oam = [pb.memory[0xFE00 + i] for i in range(160)]
        per = [0] * 160
        for s in range(40):
            y = oam[s * 4] - 16
            if oam[s * 4] == 0 or oam[s * 4] >= 160: continue
            for l in range(max(0, y), min(144, y + 16)): per[l] += 1
        STATS.append((max(per), g.u16('px') >> 4, g.u8('mount')))
    pb.hook_register(BANK['camera_follow'], SYM['camera_follow'], cb, None)
_orig = gbtest.Game.boot_to_level
def boot(self, level=0):
    _orig(self, level); install(self)
gbtest.Game.boot_to_level = boot
import bot
for lv in [int(a) for a in sys.argv[1:]] or [0]:
    STATS.clear()
    bot.play(lv, verbose=False)
    over = [s for s in STATS if s[0] > 10]
    print('LEVEL %d: frames %d, frames with >10 sprites on a line: %d (%.1f%%), riding in those: %d' % (
        lv, len(STATS), len(over), 100 * len(over) / max(1, len(STATS)), sum(1 for s in over if s[2])))
    print('   by tile column:', ' '.join('%d:%d' % kv for kv in sorted(collections.Counter((x // 64) * 8 for _, x, _ in over).items())))
