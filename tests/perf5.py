from gbtest import Game, SYM
g = Game(); g.boot_to_level(0); g.run(31)
log = []
def mk(n):
    return lambda ctx: log.append((n, g.pb.memory[0xFF04], g.pb.register_file.SP))
for n in ['objects_update','walker','overlap','obj_w','tile_at','camera_follow','is_enemy','spawn_proj','hurt_obj']:
    if n in SYM: g.pb.hook_register(0 if SYM[n] < 0x4000 else 1, SYM[n], mk(n), None)
g.run(3)
t0 = None
for n, t, sp in log[:30]:
    if n == 'objects_update': t0 = t
    print('%-15s +%s cycles' % (n, ((t - t0) % 256) * 256 if t0 is not None else '?'))
