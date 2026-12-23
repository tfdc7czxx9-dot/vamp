"""Six expedition leaders (original characters). Chibi proportions, 4-frame walk, facing right."""
from math import sin, pi
from pixelkit import Sprite

BRASS = '#d3a044'


def base(s, t, skin, coat, pants, boots, bob, arm=True, skirt=False):
    k = [0, 3, 0, -3][t]
    s.part(s.limb([(21, 34 + bob), (20 - k, 40), (20 - k, 44)], 5.4, 5), pants)
    s.part(s.limb([(27, 34 + bob), (28 + k, 40), (28 + k, 44)], 5.4, 5), pants)
    s.part(s.rect(17 - k, 42, 24 - k, 46), boots)
    s.part(s.rect(25 + k, 42, 32 + k, 46), boots)
    s.part(s.limb([(17, 26 + bob), (14 - k * .6, 31 + bob), (14 - k, 35 + bob)], 5, 4), coat)
    s.part(s.ell(14 - k, 36 + bob, 2.2), skin)
    s.part(s.poly([(17, 23 + bob), (31, 23 + bob), (33, 38 + bob if skirt else 36 + bob), (15, 38 + bob if skirt else 36 + bob)]), coat)


def front_arm(s, t, skin, coat, bob):
    k = [0, 3, 0, -3][t]
    s.part(s.limb([(30, 26 + bob), (33 + k * .6, 31 + bob), (33 + k, 34 + bob)], 5, 4), coat)
    s.part(s.ell(33 + k, 35.4 + bob, 2.2), skin)
    return 33 + k, 35 + bob


def head(s, skin, bob):
    s.part(s.ell(24.6, 15 + bob, 9.4, 8.8), skin)
    s.dots([(28, 16 + bob), (28, 17 + bob), (31, 16 + bob), (31, 17 + bob)], '#241a2b')
    s.dots([(28, 15 + bob), (31, 15 + bob)], '#fff')


def ines(s, t):
    b = [0, -1, 0, -1][t]
    skin, coat = '#c98d63', '#b4572f'
    s.part(s.poly([(14, 14 + b), (17, 26 + b), (12, 28 + b), (9, 18 + b)]), '#3d2430')
    base(s, t, skin, coat, '#4a4458', '#3a2a26', b)
    s.part(s.rect(20, 24 + b, 28, 35 + b), '#e8d6ae')
    s.part(s.rect(16, 31 + b, 32, 33.6 + b), '#5a3a26')
    s.dots([(24, 32 + b), (25, 32 + b)], '#ffe08a')
    head(s, skin, b)
    s.part(s.ell(23, 11 + b, 10.4, 7) & s.rect(0, 0, 48, 13.4 + b), '#54303d')
    s.part(s.limb([(14, 9 + b), (34, 9.4 + b)], 2.4), '#5a3a26')
    s.part(s.ell(26, 9 + b, 3.4), BRASS); s.flat(s.ell(26, 9 + b, 2), '#7ee8ff', True)
    s.part(s.ell(32.4, 9 + b, 3), BRASS); s.flat(s.ell(32.4, 9 + b, 1.7), '#7ee8ff', True)
    x, y = front_arm(s, t, skin, coat, b)
    s.part(s.limb([(x, y + 1), (x + 5, y - 8)], 2.4), '#9aa3b5')
    s.part(s.ell(x + 5.6, y - 9.4, 3.2), '#b9c2d2')
    s.px[s.rect(x + 5, y - 13, x + 7.4, y - 9)] = 0


def otto(s, t):
    b = [0, -1, 0, -1][t]
    skin, coat = '#f0c6a0', '#4f7a4a'
    base(s, t, skin, coat, '#8a7352', '#4d3a2a', b, skirt=True)
    s.part(s.rect(21, 24 + b, 28, 30 + b), '#f2ead2')
    s.part(s.poly([(23, 25 + b), (26.6, 25 + b), (25, 29 + b)]), '#b23a3a')
    s.part(s.limb([(17, 24 + b), (31, 36 + b)], 2), '#6b4a2c')
    s.part(s.rect(14, 32 + b, 21, 38 + b), '#8a5f35')
    head(s, skin, b)
    s.part(s.poly([(20, 17 + b), (33, 18 + b), (31, 25 + b), (26, 28 + b), (20, 24 + b)]), '#d8d3cc')
    s.part(s.limb([(26, 19 + b), (34, 19.4 + b)], 2.4), '#f0ece4')
    s.flat(s.ell(28.6, 16 + b, 2.6) | s.ell(32.6, 16 + b, 2.2), '#c9a24a')
    s.flat(s.ell(28.6, 16 + b, 1.6) | s.ell(32.6, 16 + b, 1.3), '#e2fbff')
    s.part(s.ell(24, 7.4 + b, 9, 6.6) & s.rect(0, 0, 48, 10 + b), '#d9c08a')
    s.part(s.ell(24.6, 10.4 + b, 13, 2.8), '#c4a66c')
    s.part(s.limb([(16, 8.6 + b), (32, 8.6 + b)], 1.8), '#7a4b2e')
    x, y = front_arm(s, t, skin, coat, b)
    s.part(s.limb([(x, y + 6), (x + 2, y - 14)], 1.8), '#a98a5c')
    s.part(s.ell(x + 3, y - 19, 5, 5.4), '#e9f3ee')
    s.flat(s.ell(x + 3, y - 19, 3.4, 3.8), '#bcd8d2')


def mara(s, t):
    b = [0, -1, 0, -1][t]
    skin, coat = '#e8b48c', '#2f5597'
    f = [0, 1.5, 2.5, 1][t]
    s.part(s.curve((18, 23 + b), (8, 24 + b - f), (3, 30 + b + f), 5, 3), '#d8433a')
    base(s, t, skin, coat, '#e6dcc4', '#5a3424', b, skirt=True)
    s.dots([(22, 26 + b), (22, 29 + b), (22, 32 + b), (27, 26 + b), (27, 29 + b), (27, 32 + b)], '#ffe08a')
    s.part(s.limb([(17, 23.4 + b), (31, 23.4 + b)], 4), '#d8433a')
    head(s, skin, b)
    s.part(s.poly([(14, 10 + b), (12, 20 + b), (17, 23 + b), (19, 14 + b)]), '#d9772f')
    s.part(s.ell(23.6, 10 + b, 10.4, 7.4) & s.rect(0, 0, 48, 12.6 + b), '#7a4b2e')
    s.part(s.ell(15.4, 15 + b, 3.4, 4.6), '#8f5a37')
    s.part(s.limb([(15, 9 + b), (34, 10 + b)], 2), '#3c2620')
    s.part(s.ell(28, 9 + b, 3.6, 3), BRASS); s.flat(s.ell(28, 9 + b, 2.2, 1.7), '#ffc46b', True)
    x, y = front_arm(s, t, skin, coat, b)
    s.part(s.limb([(x, y), (x + 9, y - 3)], 2.6, 3.4), BRASS)


def aurelie(s, t):
    b = [0, -1, 0, -1][t]
    skin, coat = '#8a5a3c', '#6f7f8f'
    s.part(s.rect(8, 21 + b, 17, 35 + b), '#9a6b3c')
    s.part(s.rect(8, 19 + b, 17, 23 + b), '#c9b48a')
    base(s, t, skin, coat, '#5b4a3a', '#33261f', b)
    s.part(s.rect(16, 30 + b, 32, 33 + b), '#3f2f26')
    s.part(s.rect(19, 24 + b, 22, 36 + b), '#e3b23c')
    head(s, skin, b)
    s.part(s.ell(15, 16 + b, 5, 6), '#1f1722')
    s.part(s.ell(23.6, 9 + b, 10.4, 7.6) & s.rect(0, 0, 48, 11.4 + b), '#e3b23c')
    s.part(s.limb([(13, 11 + b), (36, 11.4 + b)], 2.8), '#c08f28')
    s.part(s.ell(31, 6.6 + b, 3.4), IRON); s.flat(s.ell(31.6, 6.6 + b, 2.2), '#fff6b8', True)
    x, y = front_arm(s, t, skin, coat, b)
    s.part(s.limb([(x - 1, y + 5), (x + 3, y - 12)], 2.2), '#a9794a')
    s.part(s.curve((x - 4, y - 10), (x + 3, y - 16), (x + 9, y - 8), 2, 2.4), '#c3ccd9')


IRON = '#6d7384'


def kasimir(s, t):
    b = [0, -1, 0, -1][t]
    skin, coat = '#d9a27c', '#6a3f8f'
    base(s, t, skin, coat, '#2f2a44', '#1f1a2c', b, skirt=True)
    s.part(s.poly([(20, 24 + b), (28, 24 + b), (27, 35 + b), (21, 35 + b)]), '#c9b3e6')
    s.part(s.ell(24.4, 29 + b, 3), BRASS); s.flat(s.ell(24.4, 29 + b, 1.9), '#b48aff', True)
    head(s, skin, b)
    s.part(s.limb([(27, 20.4 + b), (33, 20 + b)], 2), '#241a2b')
    s.part(s.rect(16, -1 + b, 32, 9 + b), '#2c2440')
    s.part(s.rect(16, 5 + b, 32, 8 + b), '#8b5fc4')
    s.part(s.ell(24.4, 9 + b, 13, 2.8), '#2c2440')
    s.part(s.ell(31.6, 16 + b, 2.8), BRASS); s.flat(s.ell(31.6, 16 + b, 1.6), '#d8c2ff', True)
    x, y = front_arm(s, t, skin, coat, b)
    s.part(s.limb([(x, y + 8), (x + 1, y - 9)], 2), '#3a3048')
    s.flat(s.ell(x + 1.2, y - 12, 3.4), '#8d5bff', True)
    s.flat(s.ell(x + .6, y - 12.6, 1.6), '#efe4ff', True)


def sefa(s, t):
    b = [0, -1, 0, -1][t]
    skin, coat = '#5f3a2a', '#f0ece2'
    base(s, t, skin, coat, '#2f5a63', '#2a2230', b, skirt=True)
    s.part(s.rect(20, 23 + b, 28, 28 + b), '#2f8f8a')
    # No red cross on white: the emblem is protected by law (Geneva Conventions).
    s.part(s.limb([(21, 30 + b), (24.4, 34 + b), (28, 30 + b)], 1.6), '#2f8f8a')
    s.part(s.ell(24.6, 35 + b, 1.8), '#d3a044')
    head(s, skin, b)
    s.part(s.ell(20, 7 + b, 9, 7.6), '#241722')
    s.part(s.ell(14, 11 + b, 6, 7), '#2d1d2a')
    s.part(s.limb([(14, 11 + b), (33, 9 + b)], 3), '#2f8f8a')
    x, y = front_arm(s, t, skin, coat, b)
    s.part(s.rect(x - 5, y, x + 5, y + 7), '#8a5230')
    s.part(s.rect(x - 5, y + 2.4, x + 5, y + 4), '#d3a044')


ORDER = [ines, otto, mara, aurelie, kasimir, sefa]


def frames(i):
    out = []
    for t in range(4):
        s = Sprite(48, 48)
        ORDER[i](s, t)
        out.append(s.outline())
    return out
