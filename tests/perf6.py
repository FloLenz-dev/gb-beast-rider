from gbtest import Game, SYM, BANK
g = Game(); g.boot_to_level(0); g.run(30); g.hold('right'); g.run(40)
log = []
def mk(n): return lambda ctx: log.append((n, g.pb.memory[0xFF04], g.pb.memory[0xFF44]))
for n in ['objects_update','walker','camera_follow','kill_obj','hurt_obj','spawn_proj','player_hurt','fx_spawn']:
    if n in SYM: g.pb.hook_register(BANK[n], SYM[n], mk(n), None)
g.run(2)
t0 = None
for n, d, ly in log:
    if n == 'objects_update': t0 = d
    if t0 is not None: print('%-15s +%5d cycles  LY %d' % (n, ((d - t0) % 256) * 256, ly))
print('nobj', g.u8('nobj'), 'cam', g.u16('cam_x'), 'ocol', list(g.pb.memory[SYM['ocol']:SYM['ocol']+g.u8('nobj')]))
