"""Contact sheets for reviewing the generated art: python3 contact.py <outdir>"""
import sys
from PIL import Image
S = sys.argv[1] + '/'; A = '../../src/Brasslight/Assets/Art/Sprites/'
def big(n, k, bg='#3a4c4c'):
    i = Image.open(A + n + '.png').convert('RGBA'); b = Image.new('RGBA', i.size, bg); b.alpha_composite(i)
    return b.resize((i.width * k, i.height * k), 0)
W = Image.new('RGB', (1560, 1152)); W.paste(big('leaders', 4), (0, 0)); W.paste(big('structures', 3), (780, 0)); W.save(S + 'm1.png')
W = Image.new('RGB', (1800, 1240)); W.paste(big('icons', 4, '#2a3340'), (0, 0)); W.paste(big('props', 3), (1032, 0))
for w in range(4):
    g = Image.open(A + f'ground_{w}.png'); t = Image.new('RGB', (256, 256)); [t.paste(g, (x, y)) for x in (0, 128) for y in (0, 128)]
    W.paste(t.resize((445, 445), 0), (w * 450, 790))
W.save(S + 'm2.png')
