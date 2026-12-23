"""Every creature is drawn by one function f(s, t): s = Sprite, t = frame 0..3. Facing right, feet near the bottom."""
from math import sin, cos, pi, radians
from pixelkit import Sprite

BRASS, IRON, COPPER = '#c9963e', '#6d7384', '#b8653a'


def ph(t, o=0.0):
    return sin((t / 4 + o) * 2 * pi)


# ---------------------------------------------------------------- The Hollow Earth
def cave_crawler(s, t):
    for i in range(3):
        k = ph(t, i / 3) * 2.2
        x = 15 + i * 8
        s.part(s.limb([(x, 34), (x - 3 + k, 39), (x - 1 + k, 45)], 2.6, 1.6), '#4d6b57')
    for i in range(4):
        s.part(s.ell(12 + i * 6.2, 33 - [0, 2.4, 2.6, .6][i], 6.4, 7.6 - abs(i - 1.5)), '#5f9b77')
        s.flat(s.on(s.limb([(10 + i * 6.2, 28 - [0, 2, 2, 0][i]), (8.5 + i * 6.2, 36)], 1)), '#33594b')
    s.part(s.ell(37, 34, 6, 5.4), '#7dbb85')
    s.part(s.limb([(41, 37), (46, 38 + ph(t)), (44, 41)], 2.2, 1.2), '#e4d9a6')
    s.part(s.limb([(38, 29), (42, 24 + ph(t, .3)), (46, 25)], 1.4, 1), '#4d6b57')
    s.eye(38, 32, '#ffd65c', 1.6)
    s.dots([(14, 29), (20, 27), (26, 27), (32, 29)], '#c4f2b0', True)


def spore_puff(s, t):
    b = ph(t) * 1.6
    for i in range(4):
        x = 17 + i * 4.6
        s.part(s.curve((x, 32 + b), (x + ph(t, i / 4) * 4, 38 + b), (x + ph(t, i / 4 + .2) * 3, 44), 2.4, 1), '#d9c7a0')
    s.part(s.ell(24, 29 + b, 9, 6), '#e6d8b4')
    s.part(s.ell(24, 22 + b, 15, 11.5) & s.rect(0, 0, 48, 26.5 + b), '#b8528f')
    for x, y, r in [(16, 20, 2.4), (24, 15, 3), (32, 20, 2.2), (27, 23, 1.5), (12.5, 24, 1.4)]:
        s.flat(s.ell(x, y + b, r), '#ffc4e1', True)
    s.eye(27, 28 + b, '#2b1830', 1.4)
    s.eye(21, 28 + b, '#2b1830', 1.4)


def armoured_trilobite(s, t):
    for i in range(5):
        k = ph(t, i / 5) * 1.6
        s.part(s.limb([(12 + i * 6, 38), (11 + i * 6 + k, 45)], 2.4, 1.4), '#5c4a4a')
    s.part(s.ell(23, 40, 20, 17) & s.rect(0, 0, 48, 40.5), '#8a6f58')
    for i in range(6):
        x = 7 + i * 5.2
        s.part(s.poly([(x, 40.5), (x + 1.4, 28 - 5.2 * sin((i + 1) / 7 * pi)), (x + 5.2, 27.5 - 5.2 * sin((i + 1.4) / 7 * pi)), (x + 5, 40.5)]), '#b08b62')
    s.part(s.ell(36.5, 36, 8.5, 8.6) & s.rect(0, 0, 48, 41), '#cfa671')
    s.part(s.poly([(40, 30), (47, 24), (43.5, 33)]), '#e6d2a4')
    s.eye(38, 34, '#8ff0ff', 2)
    for i in range(5):
        s.dots([(9 + i * 5, 31 - 5 * sin((i + 1) / 7 * pi))], '#f1dba9')


def sea_saurian(s, t):
    n = ph(t) * 1.8
    s.part(s.curve((12, 34), (3, 33), (1.5, 26 + n), 6, 1.4), '#3f7c86')
    s.part(s.poly([(16, 37), (8 + n, 45), (15 + n, 45), (23, 38)]), '#2f6270')
    s.part(s.ell(20, 33, 13, 8.6), '#4d98a0')
    s.part(s.curve((28, 30), (37, 27), (34, 13 + n * .5), 8.4, 5), '#4d98a0')
    s.part(s.ell(37, 11 + n * .5, 7, 4.6, 8), '#5fb0b2')
    s.part(s.poly([(37, 13 + n * .5), (46, 13.5 + n * .5), (38, 16.5 + n * .5)]), '#d7ead0')
    s.dots([(41, 15 + n * .5), (43, 14 + n * .5)], '#ffffff')
    s.part(s.poly([(24, 38), (30 - n, 46), (36 - n, 44), (30, 36)]), '#3a7480')
    for x, y in [(12, 26), (17, 24.6), (22, 24.6), (27, 24), (31, 20)]:
        s.part(s.poly([(x - 2, y + 2), (x, y - 3.4), (x + 2.4, y + 2)]), '#e58c4a')
    s.flat(s.on(s.ell(21, 39, 9, 3)), '#bfe3cf')
    s.eye(38, 9 + n * .5, '#ffe27a', 1.6)


def glow_moth(s, t):
    f = [1, .55, .2, .6][t]
    y = 24 - [0, 1.5, 0, -1.5][t]
    for sx in (-1, 1):
        s.part(s.poly([(24, y), (24 + sx * 9, y - 14 * f - 2), (24 + sx * 21, y - 13 * f), (24 + sx * 20, y - 2), (24 + sx * 7, y + 4)]), '#5a7fc2')
        s.part(s.poly([(24, y + 2), (24 + sx * 14, y + 2), (24 + sx * 13, y + 5 + 8 * f), (24 + sx * 5, y + 9)]), '#7b62b8')
        s.flat(s.on(s.ell(24 + sx * 14.5, y - 7 * f, 3, 3 * max(.4, f))), '#bff3ff', True)
        s.flat(s.on(s.ell(24 + sx * 14.5, y - 7 * f, 1.3, 1.3 * max(.4, f))), '#2a3570')
    s.part(s.ell(24, y + 6, 3.4, 8), '#f2c14e')
    s.flat(s.on(s.rect(20, y + 8, 28, y + 13)), '#fff2a8', True)
    s.part(s.ell(24, y - 4, 4, 4), '#d9c2a3')
    s.part(s.limb([(23, y - 7), (19, y - 13)], 1.2), '#d9c2a3')
    s.part(s.limb([(25, y - 7), (29, y - 13)], 1.2), '#d9c2a3')
    s.eye(21, y - 5, '#1d1430', 1.2)
    s.eye(25.4, y - 5, '#1d1430', 1.2)


def primeval_giant(s, t):
    k = ph(t) * 2.4
    s.part(s.limb([(19, 34), (17 - k, 40), (18 - k, 45)], 7, 6), '#6b4a3a')
    s.part(s.limb([(30, 34), (31 + k, 40), (33 + k, 45)], 7, 6), '#7d5743')
    s.part(s.limb([(13, 20), (7, 28 + k * .5), (9, 36)], 7.4, 5.4), '#6b4a3a')
    s.part(s.ell(24, 25, 13, 12.6), '#8d6248')
    s.flat(s.on(s.ell(27, 27, 6.4, 7)), '#c99a74')
    s.part(s.ell(30, 12, 7.4, 7), '#8d6248')
    s.part(s.ell(33, 14, 5.2, 4.4), '#d2a580')
    s.part(s.limb([(28, 10), (37, 10.4)], 2.4), '#4d3329')
    s.dots([(33, 16), (35, 16), (37, 16)], '#fff6dc')
    s.part(s.limb([(36, 34 - k), (46, 11 - k)], 3.4, 7.4), '#a98a5c')
    s.part(s.limb([(34, 21), (39, 27), (37.5, 33 - k)], 7.4, 5.6), '#7d5743')
    s.eye(34, 11.4, '#ffb347', 1.2)


def magma_leviathan(s, t):
    n = ph(t) * 2.4
    for i in range(7):
        x = 10 + i * 9.4
        y = 62 + sin(i * .9 + t / 4 * 2 * pi) * 5 - i * 2.2
        s.part(s.ell(x, y, 12.5 - abs(i - 4) * .8, 14.5 - abs(i - 4)), '#54444f')
        s.part(s.poly([(x - 5, y - 10), (x - 1, y - 23 - i % 2 * 3), (x + 5, y - 10)]), '#3a2f3d')
        s.flat(s.on(s.limb([(x - 5, y - 6), (x + 1, y), (x - 3, y + 7)], 1.8)), '#ff8a2b', True)
        s.flat(s.on(s.limb([(x + 1, y), (x + 6, y + 4)], 1.4)), '#ffd257', True)
    s.part(s.poly([(24, 72), (10 + n, 91), (24 + n, 92), (38, 74)]), '#463743')
    s.part(s.poly([(52, 70), (50 - n, 92), (64 - n, 91), (66, 68)]), '#54444f')
    s.part(s.poly([(58, 58), (92, 60 + n), (84, 71 + n), (60, 72)]), '#6a5560')
    s.flat(s.poly([(66, 53), (90, 54), (89, 61 + n), (66, 62 + n)]), '#ff6a1f', True)
    s.flat(s.poly([(70, 55), (88, 56), (86, 59 + n), (70, 60)]), '#ffe07a', True)
    s.part(s.poly([(52, 44), (64, 33), (82, 38), (95, 51), (91, 56), (62, 57)]), '#6f5965')
    for i in range(5):
        s.part(s.poly([(69 + i * 5, 55), (71 + i * 5, 61), (73 + i * 5, 55)]), '#f6e6c4', edge=False)
        s.part(s.poly([(70 + i * 4.6, 63 + n), (72 + i * 4.6, 57 + n), (74 + i * 4.6, 63 + n)]), '#e8d3ab', edge=False)
    for x, h in [(56, 14), (63, 18), (71, 13)]:
        s.part(s.poly([(x - 4, 42), (x - 6, 42 - h), (x + 5, 38)]), '#3a2f3d')
    s.flat(s.ell(75, 45, 3.6, 2.6, 15), '#ffe98a', True)
    s.dots([(76, 44), (76, 45), (76, 46)], '#4a1408')


# ---------------------------------------------------------------- Twenty Thousand Leagues Down
def abyssal_eel(s, t):
    pts = [(4 + i * 3.4, 32 + sin(i * .75 - t / 4 * 2 * pi) * 5 * (1 - i / 16)) for i in range(11)]
    s.part(s.limb([(x, y - 4) for x, y in pts], 1.4, 6), '#3a8f86')
    s.part(s.limb([(x, y + 3.4) for x, y in pts], 1.4, 5), '#2b6a72')
    s.part(s.limb(pts, 2, 9.4), '#2d5f8c')
    s.flat(s.on(s.limb([(x, y) for x, y in pts], 1.2)), '#7ff0e4', True)
    hx, hy = pts[-1]
    s.part(s.ell(hx + 2, hy, 7, 5.6), '#3c79a8')
    s.part(s.poly([(hx + 3, hy + 1), (hx + 9.5, hy + 1), (hx + 4, hy + 5)]), '#0f1d33')
    s.dots([(hx + 5, hy + 1), (hx + 7, hy + 1), (hx + 6, hy + 3)], '#ffffff')
    s.eye(hx + 3, hy - 3, '#fff08a', 1.6)


def lantern_fish(s, t):
    b = ph(t) * 1.4
    s.part(s.poly([(11, 28 + b), (2, 20 + b + ph(t, .25) * 3), (4, 28 + b), (2, 37 + b - ph(t, .25) * 3)]), '#7a3f73')
    s.part(s.ell(23, 28 + b, 14, 12.4), '#5b3a78')
    s.part(s.poly([(20, 18 + b), (15, 9 + b), (28, 16 + b)]), '#7a3f73')
    s.flat(s.on(s.poly([(24, 31 + b), (42, 25 + b), (42, 39 + b), (27, 39 + b)])), '#1a0d26')
    for i in range(4):
        s.part(s.poly([(26 + i * 3, 30.6 + b - i), (27 + i * 3, 35 + b - i), (28.6 + i * 3, 30 + b - i)]), '#f7efd6', edge=False)
        s.part(s.poly([(26 + i * 2.6, 39 + b - i * .8), (27 + i * 2.6, 35.4 + b - i * .8), (28.6 + i * 2.6, 39 + b - i * .8)]), '#f7efd6', edge=False)
    s.part(s.curve((25, 17 + b), (33, 3 + b), (42, 13 + b), 1.8, 1.2), '#8d5a9c')
    s.flat(s.ell(42, 15 + b, 3.6), '#ffe98a', True)
    s.flat(s.ell(41.4, 14.4 + b, 1.5), '#ffffff', True)
    s.part(s.ell(28, 23 + b, 3.6), '#e8e2c8')
    s.dots([(29, 22 + b), (29, 23 + b), (30, 22 + b), (30, 23 + b)], '#1a0d26')
    s.part(s.poly([(17, 32 + b), (11, 39 + b), (20, 37 + b)]), '#7a3f73')


def crab_automaton(s, t):
    k = ph(t) * 1.6
    for sx, o in ((-1, 0), (1, .5)):
        for i in range(3):
            q = ph(t, i / 3 + o) * 1.6
            s.part(s.limb([(24 + sx * 9, 34), (24 + sx * (15 + i * 2.6), 31 + i * 2.4 + q * .4), (24 + sx * (16 + i * 2) + q, 45)], 3, 1.8), IRON)
    s.part(s.ell(24, 32, 14.5, 10), BRASS)
    s.flat(s.on(s.limb([(10, 34), (38, 34)], 1)), '#7a5420')
    s.dots([(14, 30), (18, 26), (24, 24), (30, 26), (34, 30), (14, 37), (24, 39), (34, 37)], '#ffe6a3')
    s.part(s.ell(24, 30, 5.6), IRON)
    s.flat(s.ell(24, 30, 3.8), '#59e0ff', True)
    s.flat(s.ell(23, 29, 1.4), '#eaffff', True)
    for sx in (-1, 1):
        s.part(s.limb([(24 + sx * 12, 28), (24 + sx * 18, 21 + k * sx)], 3.4), COPPER)
        cx, cy = 24 + sx * 18.4, 15 + k * sx
        s.part(s.ell(cx, cy, 5, 6), BRASS)
        s.flat(s.poly([(cx - 1.6, cy - 7), (cx + 1.6, cy - 7), (cx, cy)]), (0, 0, 0))
        s.px[s.poly([(cx - 1.6, cy - 7), (cx + 1.6, cy - 7), (cx, cy)])] = 0
    s.part(s.rect(18, 17, 21, 24), COPPER)
    s.flat(s.ell(19.5, 13 - t % 3, 2 + t % 3 * .6), '#e9eef2')


def giant_cephalopod(s, t):
    for i in range(6):
        x = 12 + i * 4.8
        q = ph(t, i / 6) * 4
        s.part(s.curve((x, 29), (x + (i - 2.5) * 1.6 + q, 37), (x + (i - 2.5) * 3 - q, 45.4), 5, 1.4), '#c2476a' if i % 2 else '#a63a62')
        s.dots([(x + (i - 2.5) * .9, 35), (x + (i - 2.5) * 1.6 + q * .4, 39)], '#ffc9cf')
    s.part(s.ell(24, 16.5, 13, 15), '#d4587a')
    s.part(s.ell(24, 29, 13, 5.4), '#c2476a')
    for x, y, r in [(18, 8, 2), (28, 6, 1.6), (31, 13, 2.2), (17, 15, 1.4)]:
        s.flat(s.on(s.ell(x, y, r)), '#f08a94')
    for x in (18, 30):
        s.part(s.ell(x, 25, 4.4, 4), '#ffe9a6')
        s.flat(s.rect(x - 2.6, 24.4, x + 2.6, 26), '#30101f')


def wreck_diver(s, t):
    k = ph(t) * 2
    s.part(s.limb([(20, 34), (18 - k, 43)], 7), '#5d6b57')
    s.part(s.limb([(29, 34), (31 + k, 43)], 7), '#6b7b63')
    s.part(s.rect(13 - k, 41, 23 - k, 46), IRON)
    s.part(s.rect(27 + k, 41, 37 + k, 46), IRON)
    s.part(s.limb([(14, 24), (8, 31 + k)], 6.4), '#5d6b57')
    s.part(s.ell(8, 34 + k, 3.6), COPPER)
    s.part(s.ell(24, 28, 11.6, 10.4), '#7d8f72')
    s.part(s.rect(20, 25, 28, 33), COPPER)
    s.dots([(21, 26), (27, 26), (21, 32), (27, 32)], '#ffd9a0')
    s.part(s.limb([(34, 24), (40, 30 - k)], 6.4), '#7d8f72')
    s.part(s.limb([(41, 34 - k), (41, 19 - k)], 2.6), IRON)
    s.part(s.poly([(36.6, 21 - k), (41, 9 - k), (45.4, 21 - k)]), '#b9c2cf')
    s.part(s.ell(24.6, 12, 10.6, 10.4), BRASS)
    s.part(s.ell(27, 12, 6.4, 6.4), COPPER)
    s.flat(s.ell(27, 12, 4.8, 4.8), '#1b4a44')
    s.flat(s.ell(27.6, 12, 2.8, 3), '#7dffb8', True)
    s.dots([(17, 7), (17, 17), (21, 4), (30, 3)], '#fff0bd')
    s.part(s.limb([(16, 20), (33, 20)], 3), COPPER)


def maelstrom_matriarch(s, t):
    for i in range(8):
        x = 24 + i * 7
        q = ph(t, i / 8) * 7
        s.part(s.curve((x, 58), (x + (i - 3.5) * 5 + q, 74), (x + (i - 3.5) * 6 - q, 92), 11, 2), '#2f6f8f' if i % 2 else '#255873')
        for j in range(3):
            s.flat(s.on(s.ell(x + (i - 3.5) * (2.4 + j * 1.4) + q * .3, 66 + j * 7, 1.6)), '#a7f0ea', j == 1)
    s.part(s.ell(48, 34, 27, 30), '#3a86a8')
    s.part(s.ell(48, 58, 26, 10), '#2f6f8f')
    for x, h in [(28, 15), (37, 22), (48, 27), (59, 22), (68, 15)]:
        s.part(s.limb([(x, 18 + abs(x - 48) * .4), (x + (x - 48) * .2, 22 + abs(x - 48) * .3 - h)], 5, 2), '#f08f6e')
        s.flat(s.ell(x + (x - 48) * .2, 21 + abs(x - 48) * .3 - h, 2.2), '#fff0a8', True)
    for x in (36, 60):
        s.part(s.ell(x, 45, 8.6, 7), '#f7eeb4')
        s.flat(s.ell(x + 1, 45, 4.6, 5), '#ff9b3d', True)
        s.flat(s.rect(x, 41, x + 2, 50), '#1c0d25')
        d = 1 if x < 48 else -1
        s.part(s.limb([(x - d * 10, 34), (x + d * 8, 42)], 5), '#255873')
    for x, y in [(30, 27), (42, 22), (55, 21), (66, 28), (48, 30)]:
        s.flat(s.on(s.ell(x, y, 2.4)), '#7fd6df')
    s.part(s.poly([(43, 55), (53, 55), (48, 64)]), '#1c0d25')


# ---------------------------------------------------------------- The Martian Invasion
def red_weed_creeper(s, t):
    for i in range(5):
        x = 10 + i * 7
        q = ph(t, i / 5) * 3
        s.part(s.curve((24, 38), (x, 40), (x - 3 + q, 46), 4, 1.6), '#8e1f2c')
    for i, (x, h) in enumerate([(12, 15), (19, 24), (27, 28), (35, 20)]):
        q = ph(t, i / 4) * 2.6
        s.part(s.curve((22 + (x - 22) * .4, 40), (x + q, 40 - h * .6), (x + q * 1.6, 41 - h), 5, 2), '#c22e36')
        s.part(s.ell(x + q * 1.6, 40 - h, 3.8, 3.4), '#e5533f')
        s.flat(s.ell(x + q * 1.6 + .6, 39.6 - h, 1.4), '#ffd27a', True)
    s.part(s.ell(23, 38, 11, 7), '#a3252f')
    s.flat(s.on(s.poly([(17, 37), (31, 35), (30, 41), (18, 41)])), '#2c060d')
    for i in range(4):
        s.part(s.poly([(18 + i * 3.4, 36), (19 + i * 3.4, 40), (20.6 + i * 3.4, 36)]), '#ffe4b8', edge=False)


def martian_drone(s, t):
    b = ph(t) * 1.6
    for i in range(3):
        s.part(s.curve((18 + i * 6, 28 + b), (17 + i * 6 + ph(t, i / 3) * 4, 36 + b), (19 + i * 6 + ph(t, i / 3 + .3) * 4, 43 + b), 2.2, 1), '#8a93a6')
    s.part(s.ell(24, 21 + b, 11, 10), '#a9b1c2')
    s.part(s.ell(24, 25 + b, 19, 5.4), '#7c8598')
    for i in range(5):
        s.flat(s.ell(9 + i * 7.5, 25.6 + b, 1.4), '#ff5a4d' if (i + t) % 2 else '#ffc05c', True)
    s.part(s.ell(27, 18 + b, 5, 4.4), '#4a5163')
    s.flat(s.ell(28, 18 + b, 3, 2.8), '#ff4f45', True)
    s.dots([(27, 17 + b)], '#fff0e0', True)


def handling_machine(s, t):
    for i, x in enumerate((8, 16, 32, 40)):
        q = ph(t, i / 4) * 2
        s.part(s.limb([(24, 28), (x + (x - 24) * .1, 22 + q * .5), (x + q, 45.4)], 3.2, 1.8), '#8a93a6')
        s.dots([(x + (x - 24) * .1, 22 + q * .5)], '#ffe1a1')
    s.part(s.ell(24, 26, 12, 8.6), '#a5512f')
    s.part(s.ell(24, 22, 9, 6), '#c96b3a')
    s.dots([(15, 27), (20, 31), (28, 31), (33, 27)], '#ffd39a')
    s.part(s.ell(27, 23, 4.4, 3.8), '#33394a')
    s.flat(s.ell(27.8, 23, 2.6, 2.2), '#a4ff6b', True)
    k = ph(t) * 3
    s.part(s.limb([(32, 24), (40, 15 + k), (45, 21 + k)], 2.8, 2), '#8a93a6')
    s.part(s.limb([(16, 22), (9, 11 - k), (15, 7 - k)], 2.8, 2), '#8a93a6')
    s.part(s.limb([(45, 21 + k), (43, 26 + k)], 1.6) | s.limb([(45, 21 + k), (47, 26 + k)], 1.6), '#d5dbe6')
    s.part(s.limb([(15, 7 - k), (19, 5 - k)], 1.6) | s.limb([(15, 7 - k), (19, 9 - k)], 1.6), '#d5dbe6')


def heat_ray_walker(s, t):
    for i, (x, c) in enumerate([(10, '#6f7688'), (37, '#8a93a6'), (24, '#a5adbd')]):
        q = ph(t, i / 3) * 3
        s.part(s.limb([(24, 19), (x * .6 + 24 * .4 + (x - 24) * .3, 27 + q * .3), (x + q, 45.6)], 3.6, 2), c)
        s.part(s.ell(x + q, 45, 3, 1.6), '#4d5363')
    s.part(s.ell(24, 14, 14, 8.4), '#b3482d')
    s.part(s.ell(24, 11, 11, 6.4), '#d56a3c')
    s.part(s.rect(13, 14, 35, 17), '#7c8598')
    s.dots([(15, 15), (20, 15), (25, 15), (30, 15), (33, 15)], '#ffe1a1')
    s.part(s.rect(19, 2, 22.6, 8), IRON)
    s.flat(s.ell(20.6, 1.6 + t % 2, 1.6), '#cfd6de')
    s.part(s.limb([(33, 17), (41, 20)], 4.4, 5.6), '#4d5363')
    s.flat(s.ell(43, 20.6, 3, 3), '#ff7a2e', True)
    s.flat(s.ell(43, 20.4, 1.5), '#fff3b8', True)
    s.eye(28, 10, '#fff07a', 2)
    s.eye(23, 10, '#fff07a', 2)


def smoke_canister(s, t):
    for i, (x, y, r) in enumerate([(12, 14, 6), (22, 8, 7), (32, 13, 6), (24, 16, 6)]):
        s.part(s.ell(x + ph(t, i / 4) * 2, y + ph(t, i / 4 + .3) * 1.6, r), '#3b3547', contrast=.8)
    s.part(s.rect(12, 21, 36, 43), '#59616f')
    s.part(s.ell(24, 21, 12, 4), '#7c8598')
    s.part(s.rect(11, 25, 37, 28.6), '#b3482d')
    s.part(s.rect(11, 37, 37, 40.6), '#b3482d')
    s.flat(s.ell(24, 33, 4), '#c8ff5e', True)
    s.flat(s.on(s.ell(22.4, 32.4, 1) | s.ell(25.8, 32.4, 1) | s.rect(22.8, 34.4, 25.4, 35.6)), '#1f2a12')
    q = t % 2
    s.part(s.limb([(15, 43), (13 - q, 46)], 3) | s.limb([(33, 43), (35 + q, 46)], 3), '#3f4552')


def great_engine(s, t):
    for i, (x, c) in enumerate([(14, '#565d70'), (82, '#6b7388'), (34, '#7f889d'), (62, '#929bb0')]):
        q = ph(t, i / 4) * 3
        s.part(s.limb([(48, 46), (48 + (x - 48) * 1.12, 52 + q * .4), (x + q, 91)], 8, 4.4), c)
        s.part(s.ell(48 + (x - 48) * 1.1, 52 + q * .4, 5), BRASS)
        s.part(s.ell(x + q, 91, 6.4, 3), '#3f4552')
    s.part(s.ell(48, 40, 34, 18), '#8f2f26')
    s.part(s.ell(48, 31, 27, 19), '#bb4a30')
    s.part(s.rect(15, 40, 81, 47), '#7f889d')
    for i in range(9):
        s.flat(s.ell(20 + i * 7, 43.6, 1.8), '#ffcf66' if (i + t) % 3 else '#ff5a3d', True)
    for x, h in [(28, 16), (38, 21), (60, 21)]:
        s.part(s.rect(x, 22 - h, x + 6, 22), IRON)
        s.part(s.rect(x - 1, 21 - h, x + 7, 24 - h), BRASS)
    s.part(s.ell(56, 32, 13, 11), '#3a3f52')
    s.flat(s.ell(57, 32, 9.6, 8), '#ff3f35', True)
    s.flat(s.ell(58, 32, 5.6, 4.8), '#ffb14f', True)
    s.flat(s.ell(59, 31, 2.4), '#fff7d0', True)
    k = ph(t) * 3
    s.part(s.limb([(78, 38), (90, 32 + k)], 7, 9), '#565d70')
    s.flat(s.ell(92, 32 + k, 3.6), '#ffd257', True)
    s.part(s.curve((20, 44), (4, 50 + k), (8, 68 + k), 5, 2.4), '#929bb0')
    s.part(s.curve((74, 47), (90, 56 - k), (84, 72 - k), 5, 2.4), '#929bb0')


# ---------------------------------------------------------------- The Lunar Caverns
def selenite_worker(s, t):
    k = ph(t) * 2.4
    s.part(s.limb([(21, 33), (17 - k, 39), (19 - k, 45.4)], 2.8, 1.8), '#7a80a8')
    s.part(s.limb([(27, 33), (30 + k, 39), (30 + k, 45.4)], 2.8, 1.8), '#8f96c0')
    s.part(s.ell(20, 31, 7, 5.6, -20), '#6f76a3')
    s.part(s.ell(25, 26, 5, 5.6), '#8f96c0')
    s.part(s.limb([(28, 25), (35, 29 - k), (39, 25 - k)], 2.2, 1.6), '#a9b0d6')
    s.part(s.limb([(39, 31 - k), (39, 14 - k)], 2), '#a98a5c')
    s.part(s.limb([(33, 15 - k), (39, 13 - k), (45, 16 - k)], 2.8, 2), '#c9d2e6')
    s.part(s.ell(26, 14, 8.6, 9), '#a9b0d6')
    s.part(s.ell(24, 10, 8, 5.6), '#c3c9ea')
    s.eye(28, 14, '#8dffef', 2.4)
    s.dots([(29, 14)], '#ffffff', True)
    s.part(s.limb([(22, 6), (17, 1 + ph(t, .2))], 1.4) | s.limb([(28, 5), (31, 0 + ph(t, .5))], 1.4), '#8f96c0')


def crystal_mite(s, t):
    for i in range(3):
        q = ph(t, i / 3) * 2
        s.part(s.limb([(16 + i * 8, 36), (13 + i * 9 + q, 45.4)], 2.4, 1.4), '#544b78')
    s.part(s.ell(24, 35, 15, 7.4), '#6b5f96')
    for x, h, w, c in [(14, 14, 4, '#8d7bff'), (21, 24, 5, '#a994ff'), (30, 19, 4.6, '#8d7bff'), (25, 13, 4, '#d3c5ff')]:
        s.part(s.poly([(x - w, 34), (x - w * .8, 34 - h * .7), (x, 34 - h), (x + w * .9, 34 - h * .62), (x + w, 34)]), c, bulge=.6)
        s.flat(s.on(s.limb([(x - 1, 34 - h * .8), (x - 1.6, 31)], 1)), '#f4eeff', True)
    s.eye(35, 34, '#fff07a', 1.4)
    s.eye(31.6, 35, '#fff07a', 1.4)


def moon_calf(s, t):
    k = ph(t) * 1.6
    for x, o in ((11, 0), (18, .5), (29, .25), (36, .75)):
        s.part(s.limb([(x, 37), (x + ph(t, o) * 1.8, 45.4)], 5.4, 4.6), '#9a93a8')
    s.part(s.ell(22, 29 + k * .3, 19, 12.6), '#cfc7d6')
    for x, y, r in [(12, 24, 3.4), (22, 20, 4), (30, 26, 3), (17, 32, 2.6)]:
        s.flat(s.on(s.ell(x, y + k * .3, r)), '#a79fba')
        s.flat(s.on(s.ell(x + .8, y + .8 + k * .3, r * .6)), '#8d85a5')
    s.part(s.ell(39, 31 + k, 8, 7.4), '#ddd5e2')
    s.part(s.ell(43, 34 + k, 4.6, 3.8), '#f0b7bd')
    s.dots([(43, 33 + k), (45, 33 + k)], '#7a3f55')
    s.part(s.limb([(36, 25 + k), (33, 19 + k)], 3, 1.6) | s.limb([(41, 24 + k), (43, 18 + k)], 3, 1.6), '#f0e3b8')
    s.eye(38, 29 + k, '#2b1f3d', 1.6)
    s.part(s.curve((4, 27), (0, 24 + k), (3, 19 - k), 2.4, 1.6), '#9a93a8')


def selenite_soldier(s, t):
    k = ph(t) * 2.6
    s.part(s.limb([(20, 32), (15 - k, 38), (18 - k, 45.4)], 4, 2.4), '#5b4a86')
    s.part(s.limb([(27, 32), (31 + k, 38), (31 + k, 45.4)], 4, 2.4), '#6d5a9c')
    s.part(s.ell(18, 31, 7.4, 6, -20), '#4d3f75')
    s.part(s.ell(24.6, 25, 7.6, 8), '#8f7fd0')
    s.part(s.poly([(18, 19), (31, 19), (29, 29), (20, 29)]), '#d9b65a')
    s.part(s.ell(27, 11, 7, 7.6), '#a99be0')
    s.part(s.poly([(19, 10), (22, 1), (28, 3), (35, 9), (28, 8)]), '#d9b65a')
    s.eye(29, 11, '#ff7be0', 2.2)
    s.part(s.limb([(12, 41 - k * .4), (45, 13 - k * .4)], 2), '#6b5a4a')
    s.part(s.poly([(40, 15 - k * .4), (48, 6 - k * .4), (45, 18 - k * .4)]), '#cfeaff')
    s.flat(s.on(s.limb([(43, 13 - k * .4), (47, 8 - k * .4)], 1)), '#ffffff', True)
    s.part(s.limb([(28, 23), (34, 26 - k * .3)], 3.6, 2.6), '#a99be0')
    s.part(s.limb([(19, 23), (18, 31), (21, 34)], 3.4, 2.4), '#8f7fd0')


def grand_lunar(s, t):
    p = ph(t) * 1.2
    s.part(s.poly([(14, 92), (22, 58), (74, 58), (82, 92)]), '#544b78')
    s.part(s.poly([(22, 92), (28, 64), (68, 64), (74, 92)]), '#6b5f96')
    for x in (14, 82):
        s.part(s.poly([(x - 6, 92), (x - 4, 48), (x, 38), (x + 4, 48), (x + 6, 92)]), '#a994ff', bulge=.6)
        s.flat(s.on(s.limb([(x - 1, 46), (x - 2, 84)], 1.6)), '#f1eaff', True)
    s.part(s.ell(48, 66, 12, 12), '#b3b6df')
    for sx in (-1, 1):
        s.part(s.curve((48 + sx * 9, 62), (48 + sx * 26, 62 + p * 2 * sx), (48 + sx * 25, 78 + p * 2), 4.6, 2.6), '#9aa0cf')
    s.part(s.ell(48, 32 + p, 34, 26 - p), '#c9c4ec')
    for pts in ([(20, 28), (30, 18), (42, 24), (48, 12)], [(48, 12), (56, 24), (68, 18), (77, 29)], [(24, 40), (34, 32), (44, 38)], [(52, 38), (62, 31), (73, 40)], [(48, 14), (48, 40)]):
        s.flat(s.on(s.limb([(x, y + p) for x, y in pts], 1.8)), '#8f88c4')
    for x, y in [(30, 25), (48, 20), (65, 25), (38, 33), (58, 33)]:
        s.flat(s.on(s.ell(x, y + p, 1.6 + (t % 2) * .5)), '#aef9ff', True)
    s.part(s.ell(48, 51 + p, 14, 9), '#dcd8f4')
    for x in (42, 54):
        s.flat(s.ell(x, 50 + p, 3.6, 3), '#5ffff0', True)
        s.dots([(x, 50 + p), (x, 49 + p)], '#10303a')
    s.flat(s.rect(45, 56 + p, 51, 57.4 + p), '#544b78')
    for x, h in [(34, 8), (48, 12), (62, 8)]:
        s.part(s.poly([(x - 4, 11 + abs(x - 48) * .24 + p), (x, 9 - h + abs(x - 48) * .24 + p), (x + 4, 11 + abs(x - 48) * .24 + p)]), '#ffd66e')


ORDER = [cave_crawler, spore_puff, armoured_trilobite, sea_saurian, glow_moth, primeval_giant, magma_leviathan,
         abyssal_eel, lantern_fish, crab_automaton, giant_cephalopod, wreck_diver, maelstrom_matriarch,
         red_weed_creeper, martian_drone, handling_machine, heat_ray_walker, smoke_canister, great_engine,
         selenite_worker, moon_calf, selenite_soldier, crystal_mite, grand_lunar]
BOSSES = {6, 12, 18, 23}


def frames(i):
    size = 96 if i in BOSSES else 48
    out = []
    for t in range(4):
        s = Sprite(size, size)
        ORDER[i](s, t)
        out.append(s.outline())
    return out
