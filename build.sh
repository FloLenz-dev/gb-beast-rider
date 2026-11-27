#!/bin/sh
# BEAST RIDER build script (Git Bash). Usage: ./build.sh
set -e
cd "$(dirname "$0")"
python tools/make_assets.py
python tools/make_music.py
[ -x .venv/Scripts/python ] && .venv/Scripts/python tools/make_title.py   # needs Pillow (venv); output is committed
LCC=${LCC:-/c/gbdk/bin/lcc.exe}
mkdir -p build
# incremental + parallel: only rebuild objects whose .c (or any header) is newer than the .o
pids=""
LVL=$(cd src && ls levels_b*.c | sed 's/\.c$//')     # level data banks (generated)
for f in main game objects bosses sound assets music_data title_data dragon_data mount_data $LVL; do
  OPT=-Wf--opt-code-size
  case $f in game|objects|bosses) OPT=-Wf--opt-code-speed;; esac
  ALLOC=-Wf--max-allocs-per-node10000
  [ $f = objects ] && ALLOC=-Wf--max-allocs-per-node5000   # 10000 takes >8 min on objects.c, 5000 ~2 min
  if [ ! -f build/$f.o ] || [ src/$f.c -nt build/$f.o ] || [ -n "$(find src -name '*.h' -newer build/$f.o)" ]; then
    echo "  compile $f"
    $LCC -Wa-l $ALLOC $OPT -c -o build/$f.o src/$f.c &
    pids="$pids $!"
  fi
done
for p in $pids; do wait $p || { echo "COMPILE FAILED"; exit 1; }; done
$LCC -Wl-m -Wl-j -Wm-yn"BEASTRIDER" -Wl-yt0x02 -Wl-yo8 -Wl-ya1 -o build/game.gb build/main.o build/game.o build/objects.o build/bosses.o build/sound.o build/assets.o build/music_data.o build/title_data.o build/dragon_data.o build/mount_data.o $(for f in $LVL; do printf 'build/%s.o ' $f; done)
ls -l build/game.gb
# fail if any ROM bank overflows (the linker does not always complain)
python - <<'PY'
import re, sys
bad = False
for m in re.finditer(r'^(_CODE(?:_\d+)?)\s+([0-9A-F]{8})\s+([0-9A-F]{8}) =\s+(\d+)\. bytes', open('build/game.map').read(), re.M):
    name, size = m.group(1), int(m.group(4))
    limit = 16384
    print('  %-8s %5d / %d bytes' % (name, size, limit))
    if size > limit: bad = True
# bank 0 also holds _HOME, _INITIALIZER, _GSINIT, _GSFINAL after _CODE: all must end below 0x4000
end0 = 0
for m in re.finditer(r'^(_CODE|_HOME|_INITIALIZER|_GSINIT|_GSFINAL|_BASE)\s+([0-9A-F]{8})\s+([0-9A-F]{8})', open('build/game.map').read(), re.M):
    a, n = int(m.group(2), 16), int(m.group(3), 16)
    if a < 0x8000: end0 = max(end0, a + n)
print('  bank 0 ends at 0x%04X (limit 0x4000, %d bytes free)' % (end0, 0x4000 - end0))
if end0 > 0x4000: bad = True
sys.exit('BANK OVERFLOW' if bad else 0)
PY
