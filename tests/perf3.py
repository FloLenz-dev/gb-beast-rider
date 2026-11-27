from gbtest import Game, SYM, BANK
import sys
g = Game(); g.boot_to_level(int(sys.argv[1]) if len(sys.argv) > 1 else 0); g.run(30); g.hold('right'); g.run(40)
names = ['music_update','player_update','touch_tiles','check_column','shots_update','objects_update','camera_follow','player_draw','misc_draw','objects_draw','wait_vbl_done','scroll_update']
log = []
def mk(n):
    return lambda ctx: log.append((n, g.pb.frame_count, g.pb.memory[0xFF44]))
for n in names:
    if n in SYM: g.pb.hook_register(BANK[n], SYM[n], mk(n), None)
g.run(4)
prev = None
for n, f, ly in log[:30]:
    t = f * 154 + ly
    print('%-15s frame %d LY %3d  (+%s lines)' % (n, f, ly, '-' if prev is None else t - prev)); prev = t
