"""Render sprite art strings to an enlarged PNG sheet for review.
Usage: python tools/art_preview.py NAME [NAME ...]  (names from art_spr.SPR)  -> build/preview/art.png"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import art_spr

PAL = {'.': (224, 248, 208), '-': (136, 192, 112), '+': (52, 104, 86), '#': (8, 24, 32)}


def render(names, scale=6, out='build/preview/art.png', bg=(255, 255, 255)):
    arts = []
    for n in names:
        a = art_spr.SPR.get(n) or getattr(art_spr, n)
        rows = [r for r in a.strip('\n').split('\n')]
        for r in rows:
            assert len(r) == len(rows[0]), (n, len(r), r)
        arts.append(rows)
    W = sum(len(r[0]) for r in arts) + 2 * (len(arts) + 1)
    H = max(len(r) for r in arts) + 4
    im = Image.new('RGB', (W, H), bg)
    x = 2
    for rows in arts:
        for y, r in enumerate(rows):
            for i, ch in enumerate(r):
                im.putpixel((x + i, 2 + y), PAL[ch])
        x += len(rows[0]) + 2
    im.resize((W * scale, H * scale), Image.NEAREST).save(out)


if __name__ == '__main__':
    render(sys.argv[1:])
