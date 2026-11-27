"""Log where the bot loses hearts in a level. Usage: python hitlog.py LEVEL"""
import sys, gbtest
_run = gbtest.Game.run
st = {'h': None}
def run(self, n=1):
    for _ in range(n):
        _run(self, 1)
        h = self.u8('hearts')
        if st['h'] is not None and h < st['h']:
            px = self.u16('px') >> 4; m = self.pb.memory; b = gbtest.SYM['objs']; near = []
            for i in range(self.u8('nobj')):
                o = b + i * 20
                if m[o + 1]:
                    ox = (m[o + 8] | m[o + 9] << 8) >> 4
                    if abs(ox - px) < 24: near.append((m[o], m[o + 1], m[o + 6], ox - px))
            print('   hit at tile %d,%d hearts %d mount %d near(type,alive,st,dx) %s' % (px // 8, (self.u16('py') >> 4) // 8, h, self.u8('mount'), near))
        st['h'] = h
gbtest.Game.run = run
import bot
bot.play(int(sys.argv[1]) if len(sys.argv) > 1 else 0, verbose=True)
