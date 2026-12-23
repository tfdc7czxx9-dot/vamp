"""Builds every sprite sheet into src/Brasslight/Assets/Art/Sprites. Run: python3 tools/art/build.py"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import creatures, heroes, things
from pixelkit import Sprite, sheet

OUT = os.path.join(os.path.dirname(__file__), '../../src/Brasslight/Assets/Art/Sprites')
os.makedirs(OUT, exist_ok=True)


def save(name, rows, cell):
    a, g = sheet(rows, cell)
    a.save(f'{OUT}/{name}.png', optimize=True); g.save(f'{OUT}/{name}_glow.png', optimize=True)


def draw(f, size, *args):
    s = Sprite(size, size); f(s, *args); return s.outline()


small = [i for i in range(24) if i not in creatures.BOSSES]
bosses = sorted(creatures.BOSSES)
save('creatures', [creatures.frames(i) for i in small], 48)
save('bosses', [creatures.frames(i) for i in bosses], 96)
save('leaders', [heroes.frames(i) for i in range(6)], 48)
save('structures', [[draw(f, 64, t) for t in range(4)] for f in things.STRUCTURES], 64)
save('small', [[draw(f, 24, t) for t in range(4)] for f in things.SMALL], 24)
save('props', [[draw(f, 64) for f in things.PROPS[w * 4:w * 4 + 4]] for w in range(4)], 64)
icons = list(things.ICONS)
save('icons', [[draw(things.ICONS[k], 32) for k in icons[r:r + 8]] for r in range(0, len(icons), 8)], 32)
for w in range(4):
    Image.fromarray((things.ground(w) * 255).clip(0, 255).astype('uint8')).save(f'{OUT}/ground_{w}.png', optimize=True)
json.dump({'creatures': small, 'bosses': bosses, 'icons': icons,
           'small': [f.__name__ for f in things.SMALL]}, open(f'{OUT}/sprites.json', 'w'), indent=1)


def app_icon(path, size=1024):
    """App icon: the engineer in front of a brass gear."""
    from math import cos, sin, pi
    s = Sprite(64, 64); s.flat(s.rect(0, 0, 64, 64), '#12403f')
    m = s.ell(32, 32, 23)
    for i in range(12): m |= s.limb([(32, 32), (32 + cos(i * pi / 6) * 28, 32 + sin(i * pi / 6) * 28)], 7)
    s.part(m, '#d3a044'); s.flat(s.ell(32, 32, 18), '#0b2524'); s.flat(s.ell(32, 32, 16), '#1d5a57')
    img = s.image(); img.alpha_composite(heroes.frames(0)[0].image(), (8, 9)); img.convert('RGB').resize((size, size), Image.NEAREST).save(path, optimize=True)


app_icon(os.path.join(os.path.dirname(__file__), '../../platform/desktop/icon.png'))
print('sprites written to', os.path.normpath(OUT))
