"""Structures (64 px), pickups/projectiles (24 px), icons (32 px) and world props (64 px)."""
from math import sin, cos, pi
import numpy as np
from pixelkit import Sprite

BRASS, IRON, COPPER, WOOD = '#d3a044', '#6d7384', '#b8653a', '#8a5f35'


def ph(t, o=0.0):
    return sin((t / 4 + o) * 2 * pi)


# ---- structures ------------------------------------------------------------
def barricade(s, t):
    for x in (12, 26, 40):
        s.part(s.poly([(x - 3, 60), (x - 3, 24), (x + 2, 16), (x + 7, 24), (x + 7, 60)]), WOOD)
        s.part(s.poly([(x - 1.6, 22), (x + 2, 8), (x + 5.6, 22)]), '#b9c2d2')
    s.part(s.limb([(5, 34), (59, 30)], 7), '#a97843')
    s.part(s.limb([(5, 49), (59, 52)], 7), '#a97843')
    s.part(s.rect(29, 26, 36, 57), IRON)
    s.dots([(8, 34), (18, 33), (46, 31), (55, 30), (8, 49), (18, 50), (46, 51), (55, 52), (32, 29), (32, 41), (32, 54)], '#ffe6a3')


def steam_turret(s, t):
    r = [0, 3, 1, 0][t]
    s.part(s.limb([(32, 40), (16, 60)], 5) | s.limb([(32, 40), (48, 60)], 5), IRON)
    s.part(s.limb([(32, 40), (32, 61)], 5), '#8a93a6')
    s.part(s.ell(28, 32, 15, 13), BRASS)
    s.part(s.rect(26, 20, 30, 44), COPPER)
    s.dots([(18, 28), (18, 36), (22, 24), (22, 40)], '#fff0bd')
    s.part(s.rect(38 - r, 26, 60 - r, 35), IRON)
    s.part(s.rect(54 - r, 24, 61 - r, 37), BRASS)
    s.part(s.ell(28, 32, 6), COPPER); s.flat(s.ell(28, 32, 4), '#ff9c3d', True); s.flat(s.ell(27, 31, 1.6), '#fff3c0', True)
    s.part(s.rect(17, 9, 23, 22), IRON); s.part(s.rect(15.6, 7, 24.4, 11), BRASS)
    s.flat(s.ell(20, 4 - (t % 2), 2.6 + t % 2), '#e9eef2')


def mine_field(s, t):
    for i, (x, y) in enumerate([(16, 34), (44, 32), (30, 46), (12, 54), (50, 54)]):
        for dx, dy in ((-7, 0), (7, 0), (0, -6), (-5, -5), (5, -5)):
            s.part(s.limb([(x, y), (x + dx, y + dy)], 2), '#b9c2d2')
        s.part(s.ell(x, y, 6.4, 5.4), '#4d5363')
        s.part(s.limb([(x - 6, y), (x + 6, y)], 2), COPPER)
        s.flat(s.ell(x, y - 2, 1.8), '#ff4f45' if (i + t) % 2 else '#ffb14f', True)


def lightning_mast(s, t):
    s.part(s.poly([(20, 61), (28, 24), (36, 24), (44, 61)]), IRON)
    s.px[s.poly([(27, 61), (31, 40), (33, 40), (37, 61)])] = 0
    for y in (52, 42, 33):
        s.part(s.limb([(32 - (y - 14) * .24, y), (32 + (y - 14) * .24, y)], 3.4), BRASS)
    for i in range(3):
        s.part(s.ell(32, 25 - i * 4.4, 10 - i * 2, 2.8), COPPER)
    s.part(s.ell(32, 9, 6.6), '#dfe7f4')
    s.flat(s.ell(32, 9, 3.6), '#8fe9ff', True)
    a = [(38, 6), (46, 2 + t), (44, 9), (54, 8 - t)]
    b = [(26, 11), (18, 14 - t), (20, 7), (10, 10 + t)]
    s.flat(s.limb(a if t % 2 else b, 1.6), '#d8fbff', True)


def lure_beacon(s, t):
    s.part(s.poly([(20, 61), (25, 34), (39, 34), (44, 61)]), '#a23a35')
    s.flat(s.on(s.poly([(22.6, 50), (24, 43), (40, 43), (41.4, 50)])), '#f0e4cc')
    s.part(s.rect(20, 31, 44, 36), BRASS)
    s.part(s.rect(24, 14, 40, 32), '#4d5363')
    s.flat(s.rect(26, 16, 38, 30), '#ffd257', True)
    s.flat(s.ell(32, 23, 3.4 + (t % 2)), '#fffbe0', True)
    for x in (24, 32, 40):
        s.part(s.limb([(x, 14), (x, 32)], 1.4), IRON)
    s.part(s.poly([(20, 15), (32, 4), (44, 15)]), BRASS)
    s.part(s.ell(32, 4, 2.6), COPPER)


def field_workshop(s, t):
    s.part(s.poly([(4, 58), (12, 26), (32, 12), (52, 26), (60, 58)]), '#c9b48a')
    for x in (0, 1):
        s.part(s.poly([(32, 12), (12 + 40 * x, 26), (4 + 56 * x, 58), (18 + 28 * x, 58)]), '#3f8f8a')
    s.flat(s.poly([(32, 22), (22, 58), (42, 58)]), '#2a2230')
    s.part(s.rect(25, 48, 39, 52), IRON); s.part(s.rect(29, 52, 35, 59), IRON)
    k = [0, -5, -7, -3][t]
    s.part(s.limb([(36, 44 + k), (45, 40 + k * .4)], 2.4), WOOD); s.part(s.rect(32, 41 + k, 37, 46 + k), '#b9c2d2')
    if t == 0:
        s.dots([(27, 45), (29, 43), (24, 46), (31, 46)], '#ffe07a', True)
    s.part(s.limb([(32, 13), (32, 4)], 2), WOOD); s.part(s.poly([(33, 3), (45, 6 + t % 2), (33, 10)]), '#d8433a')


STRUCTURES = [barricade, steam_turret, mine_field, lightning_mast, lure_beacon, field_workshop]


# ---- small things (24 px) ----------------------------------------------------
def crystal(s, t, c='#46c8ff', hi='#eafcff'):
    w = [6, 5, 3.4, 5][t]
    s.part(s.poly([(12, 2), (12 + w, 10), (12, 22), (12 - w, 10)]), c, bulge=.5)
    s.flat(s.poly([(12, 4), (12 + w * .3, 10), (12, 18), (12 - w * .5, 10)]), hi, True)
    s.glow |= s.px[..., 3] > 0


def crystal2(s, t):
    crystal(s, t, '#7dff8a', '#f0fff0')


def crystal3(s, t):
    crystal(s, t, '#ff6fd0', '#fff0fb')


def cog(s, t, c=BRASS):
    a0 = t * pi / 16
    m = s.ell(12, 12, 7)
    for i in range(8):
        a = a0 + i * pi / 4
        m |= s.limb([(12, 12), (12 + cos(a) * 9.6, 12 + sin(a) * 9.6)], 4)
    s.part(m, c)
    s.px[s.ell(12, 12, 2.8)] = 0
    s.dots([(8, 7), (9, 6)], '#fff6d0')


def tea_tin(s, t):
    s.part(s.rect(4, 7, 20, 22), '#b23a3a'); s.part(s.rect(3, 4, 21, 9), BRASS)
    s.flat(s.rect(7, 12, 17, 18), '#f4e8cc'); s.part(s.ell(12, 15, 3.6, 2.6), '#4f9a5c')


def bolt(s, t):
    s.flat(s.ell(12, 12, 6), '#ff9c2e', True); s.flat(s.ell(12, 12, 4.4), '#ffd766', True); s.flat(s.ell(11, 11, 2.2), '#fffbe6', True)


def turret_bolt(s, t):
    s.flat(s.ell(12, 12, 5), '#37b7ff', True); s.flat(s.ell(12, 12, 3), '#e6fbff', True)


def enemy_shot(s, t):
    r = 6 + (t % 2)
    s.flat(s.ell(12, 12, r), '#8b0f3c', True); s.flat(s.ell(12, 12, r - 1.6), '#ff2f62', True); s.flat(s.ell(12, 12, 2.4), '#ffe3ea', True)


def shell(s, t):
    s.part(s.ell(12, 13, 6.4, 7.4), '#4d5363'); s.part(s.rect(8, 4, 16, 8), BRASS); s.flat(s.ell(12, 3, 1.8), '#ff9c3d', True)


def blade(s, t):
    a0 = t * pi / 12
    m = s.ell(12, 12, 5)
    for i in range(6):
        a = a0 + i * pi / 3
        m |= s.poly([(12 + cos(a - .4) * 5, 12 + sin(a - .4) * 5), (12 + cos(a + .1) * 11.6, 12 + sin(a + .1) * 11.6), (12 + cos(a + .6) * 5, 12 + sin(a + .6) * 5)])
    s.part(m, '#c3ccd9'); s.part(s.ell(12, 12, 3.4), BRASS); s.dots([(11, 11)], '#fff')


def blade_evo(s, t):
    blade(s, t)
    m = (s.px[..., 3] > 0) & ~s.ell(12, 12, 7.4)
    s.flat(m, '#7df3ff', True)


SMALL = [crystal, crystal2, crystal3, cog, tea_tin, bolt, turret_bolt, enemy_shot, shell, blade, blade_evo]


# ---- icons (32 px) -------------------------------------------------------------
def i_cannon(s, c=IRON, evo=False):
    s.part(s.limb([(9, 20), (26, 10)], 9, 7), c); s.part(s.limb([(24, 11), (27, 9.4)], 10), BRASS)
    s.part(s.ell(11, 24, 6), WOOD); s.part(s.ell(11, 24, 2.4), BRASS); s.flat(s.ell(28, 8.4, 2), '#ff9c3d', True)
    if evo: s.part(s.limb([(11, 12), (24, 4)], 5), c)


def i_coil(s, c=COPPER, evo=False):
    s.part(s.rect(10, 26, 22, 30), IRON)
    for i in range(4): s.part(s.ell(16, 25 - i * 4, 7 - i, 2.6), c)
    s.part(s.ell(16, 8, 4.4), '#dfe7f4'); s.flat(s.limb([(20, 7), (25, 3), (24, 8), (30, 6)], 1.6) | s.limb([(12, 9), (7, 13), (8, 7), (2, 10)], 1.6), '#8fe9ff', True)


def i_blades(s, c='#c3ccd9', evo=False):
    for i in range(6 if evo else 4):
        a = i * 2 * pi / (6 if evo else 4) + .3
        s.part(s.poly([(16 + cos(a - .5) * 4, 16 + sin(a - .5) * 4), (16 + cos(a) * 14.6, 16 + sin(a) * 14.6), (16 + cos(a + .9) * 7, 16 + sin(a + .9) * 7)]), c)
    s.part(s.ell(16, 16, 4.6), BRASS); s.flat(s.ell(16, 16, 2), '#59e0ff' if evo else '#7a5420', evo)


def i_mortar(s, c='#59616f', evo=False):
    s.part(s.poly([(5, 28), (9, 12), (21, 8), (25, 26)]), c); s.part(s.limb([(8, 12), (22, 7.6)], 4), BRASS); s.part(s.rect(3, 26, 29, 30), WOOD)
    s.part(s.ell(22, 4.4, 3.6), '#33394a'); s.flat(s.ell(26, 2.4, 1.4), '#ff9c3d', True)
    if evo: s.part(s.ell(28, 12, 3.2), '#33394a'); s.part(s.ell(6, 5, 3.2), '#33394a')


def i_bellows(s, c='#8a4a2c', evo=False):
    s.part(s.poly([(2, 10), (15, 13), (15, 19), (2, 26)]), c); s.part(s.limb([(2, 9), (14, 13)], 3), WOOD); s.part(s.limb([(2, 27), (14, 19)], 3), WOOD); s.part(s.rect(14, 14, 19, 18.6), BRASS)
    s.flat(s.poly([(18, 13), (31, 6 if evo else 9), (28, 16), (31, 26 if evo else 23), (18, 19)]), '#ff7a2e', True); s.flat(s.poly([(19, 14), (27, 12), (25, 16), (27, 20), (19, 18)]), '#ffe07a', True)


def i_pulse(s, c='#8d5bff', evo=False):
    for r, col in ((14.6, '#5b34b8'), (11, c), (7, '#b48aff')): s.flat(s.ell(16, 16, r) & ~s.ell(16, 16, r - 2), col, True)
    s.part(s.ell(16, 16, 4), '#efe4ff')
    if evo:
        for i in range(4): s.flat(s.curve((16 + cos(i * pi / 2) * 5, 16 + sin(i * pi / 2) * 5), (16 + cos(i * pi / 2 + .8) * 12, 16 + sin(i * pi / 2 + .8) * 12), (16 + cos(i * pi / 2 + 1.5) * 15, 16 + sin(i * pi / 2 + 1.5) * 15), 2.4, 1), '#ff9cf0', True)


def evo(f, c):
    return lambda s: f(s, c, True)


def p_might(s): s.part(s.limb([(6, 27), (17, 15)], 4), WOOD); s.part(s.poly([(12, 8), (20, 3), (29, 13), (21, 19)]), '#b9c2d2')
def p_haste(s): cogat(s, 12, 13, 8, BRASS); cogat(s, 22, 22, 6, COPPER); s.flat(s.poly([(25, 3), (28, 8), (26, 11), (23, 10), (22.4, 7)]), '#ffd257', True)
def p_speed(s): s.part(s.poly([(9, 4), (18, 4), (18, 16), (28, 19), (28, 24), (9, 24)]), '#8a4a2c'); s.part(s.rect(8, 23, 29, 26), '#33261f'); s.flat(s.limb([(11, 27), (15, 30), (19, 27), (23, 30), (27, 27)], 1.8), '#b9c2d2'); s.part(s.limb([(4, 9), (8, 9)], 1.8) | s.limb([(2, 14), (8, 14)], 1.8), '#eafcff')
def p_magnet(s): s.part((s.ell(16, 17, 12) & ~s.ell(16, 17, 5.4) & s.rect(0, 0, 32, 18)) | s.rect(4, 17, 10.6, 24) | s.rect(21.4, 17, 28, 24), '#c23a35'); s.part(s.rect(4, 23, 10.6, 28) | s.rect(21.4, 23, 28, 28), '#dfe7f4')
def p_plating(s): s.part(s.poly([(16, 2), (28, 7), (27, 19), (16, 30), (5, 19), (4, 7)]), '#8a93a6'); s.part(s.poly([(16, 6), (24, 9.4), (23, 18), (16, 25), (9, 18), (8, 9.4)]), BRASS); s.dots([(7, 9), (24, 9), (16, 27)], '#fff6d0')
def p_area(s):
    for i in range(8): s.part(s.limb([(16 + cos(i * pi / 4) * 6, 16 + sin(i * pi / 4) * 6), (16 + cos(i * pi / 4) * 14, 16 + sin(i * pi / 4) * 14)], 4.4, 1), '#ff9c3d')
    s.part(s.ell(16, 16, 6.4), '#ffd257')
def p_engineering(s): s.part(s.poly([(4, 6), (16, 9), (28, 6), (28, 25), (16, 28), (4, 25)]), '#f0e4cc'); s.part(s.limb([(16, 9), (16, 28)], 1.6), '#8a4a2c'); cogat(s, 10, 16, 4, '#5a7fc2'); s.flat(s.rect(19, 12, 26, 13.4) | s.rect(19, 16, 26, 17.4) | s.rect(19, 20, 24, 21.4), '#5a7fc2')
def p_charisma(s): s.part(s.ell(15, 13, 13, 10), '#f4e8cc'); s.part(s.poly([(8, 20), (18, 21), (7, 30)]), '#f4e8cc', edge=False); s.part(s.ell(11, 12, 3.4) | s.ell(17.4, 12, 3.4) | s.poly([(8, 13), (20.4, 13), (14.2, 20)]), '#d8433a')
def m_hull(s): s.part(s.poly([(2, 14), (30, 14), (25, 27), (7, 27)]), COPPER); s.part(s.rect(8, 8, 22, 14), BRASS); s.part(s.rect(13, 2, 18, 9), IRON); s.dots([(7, 19), (13, 19), (19, 19), (25, 19), (10, 23), (22, 23)], '#ffe6a3')
def m_munitions(s):
    for x in (6, 13, 20): s.part(s.rect(x, 12, x + 6, 28), BRASS); s.part(s.poly([(x, 12), (x + 3, 3), (x + 6, 12)]), COPPER)
def m_gearing(s): cogat(s, 16, 16, 11, BRASS); s.part(s.ell(16, 16, 4.4), IRON)
def m_berths(s): s.part(s.rect(3, 5, 6, 28) | s.rect(26, 5, 29, 28), WOOD); s.part(s.rect(5, 12, 27, 16), '#3f8f8a'); s.part(s.rect(5, 22, 27, 26), '#3f8f8a'); s.part(s.rect(6, 9, 12, 13) | s.rect(6, 19, 12, 23), '#f4e8cc')
def m_supply_crate(s): s.part(s.rect(3, 8, 29, 29), '#a97843'); s.part(s.limb([(4, 9), (28, 28)], 3.6) | s.limb([(28, 9), (4, 28)], 3.6), WOOD); s.part((s.rect(3, 8, 29, 29) & ~s.rect(6, 11, 26, 26)), WOOD); cogat(s, 16, 18, 5, BRASS)
def m_lodestone(s): p_magnet(s); s.flat(s.limb([(7, 30), (7, 31)], 1.4) | s.limb([(25, 30), (25, 31)], 1.4), '#8fe9ff', True)
def m_second_wind(s): s.part(s.ell(10.6, 11, 7.4) | s.ell(21.4, 11, 7.4) | s.poly([(3.6, 13.4), (28.4, 13.4), (16, 28)]), '#d8433a'); s.flat(s.poly([(18, 5), (10, 16), (15, 16), (13, 25), (22, 13), (17, 13)]), '#ffe98a', True)
def g_crew(s): s.part(s.ell(11, 11, 5) , '#a5adbd'); s.part(s.ell(11, 24, 8, 7), '#a5adbd'); s.part(s.ell(21, 12, 5.4), BRASS); s.part(s.ell(21, 26, 8.6, 8), BRASS)
def g_skull(s): s.part(s.ell(16, 13, 11.4, 10.4), '#f0ece2'); s.part(s.rect(10, 20, 22, 28), '#f0ece2', edge=False); s.flat(s.ell(11.6, 14, 3.2) | s.ell(20.4, 14, 3.2) | s.poly([(14.4, 21), (16, 17), (17.6, 21)]) | s.rect(13, 24, 14, 29) | s.rect(16, 24, 17, 29) | s.rect(19, 24, 20, 29), '#2a2230')
def g_brass(s): cogat(s, 16, 16, 12, BRASS)
def g_heal(s): s.part(s.rect(6, 9, 26, 29), '#b23a3a'); s.part(s.rect(5, 5, 27, 11), BRASS); s.flat(s.rect(9, 14, 23, 25), '#f4e8cc'); s.part(s.ell(14.6, 19.4, 4, 3.4), '#4f9a5c'); s.flat(s.on(s.limb([(12, 21), (20, 17)], 1)), '#2f6a3c')
def g_flask(s): s.part(s.poly([(13, 3), (19, 3), (19, 12), (28, 28), (4, 28), (13, 12)]), '#cfeaff'); s.flat(s.on(s.poly([(11, 17), (21, 17), (26, 27), (6, 27)])), '#b06bff', True); s.part(s.rect(11, 1, 21, 5), WOOD); s.dots([(13, 21), (18, 24), (16, 19)], '#fff', True)


def cogat(s, x, y, r, c):
    m = s.ell(x, y, r * .72)
    for i in range(8): m |= s.limb([(x, y), (x + cos(i * pi / 4) * r, y + sin(i * pi / 4) * r)], r * .36)
    s.part(m, c); s.flat(s.ell(x, y, r * .26), '#2a2230')


ICONS = {
    'steam_cannon': i_cannon, 'arc_coil': i_coil, 'gyro_blades': i_blades, 'mortar': i_mortar, 'flame_bellows': i_bellows, 'aether_pulse': i_pulse,
    'evo_steam_cannon': evo(i_cannon, '#a23a35'), 'evo_arc_coil': evo(i_coil, '#8d5bff'), 'evo_gyro_blades': evo(i_blades, '#7df3ff'),
    'evo_mortar': evo(i_mortar, '#a23a35'), 'evo_flame_bellows': evo(i_bellows, '#c23a35'), 'evo_aether_pulse': evo(i_pulse, '#ff6fd0'),
    'might': p_might, 'haste': p_haste, 'speed': p_speed, 'magnet': p_magnet, 'plating': p_plating, 'area': p_area, 'engineering': p_engineering, 'charisma': p_charisma,
    'hull': m_hull, 'munitions': m_munitions, 'gearing': m_gearing, 'berths': m_berths, 'supply_crate': m_supply_crate, 'lodestone': m_lodestone, 'second_wind': m_second_wind,
    'crew': g_crew, 'kills': g_skull, 'brass': g_brass, 'heal': g_heal, 'research': g_flask,
}


# ---- world props (64 px billboards) ------------------------------------------------
def shroom(c, glow):
    def f(s):
        for x, h, r in ((20, 26, 11), (40, 42, 17), (52, 18, 7)):
            s.part(s.limb([(x, 62), (x + 1, 62 - h)], 7 if r > 9 else 4, 5 if r > 9 else 3), '#d9c7a0')
            s.part(s.ell(x + 1, 62 - h, r, r * .74) & s.rect(0, 0, 64, 64 - h), c)
            for k in range(3): s.flat(s.on(s.ell(x + 1 + (k - 1) * r * .5, 60 - h - (k == 1) * r * .3, r * .13 + .6)), glow, True)
    return f


def fern(c):
    def f(s):
        for i in range(7):
            a = (i - 3) * .42
            ex, ey = 32 + sin(a) * 29, 60 - cos(a) * 34 + abs(i - 3) * 3
            s.part(s.curve((32, 62), (32 + sin(a) * 12, 34), (ex, ey), 6, 1.4), c)
    return f


def crystals(c):
    def f(s):
        for x, h, w in ((14, 24, 5), (24, 44, 7), (50, 28, 6), (38, 56, 8.4)):
            s.part(s.poly([(x - w, 62), (x - w * .9, 62 - h * .7), (x, 62 - h), (x + w * .9, 62 - h * .62), (x + w, 62)]), c, bulge=.6)
            s.flat(s.on(s.limb([(x - w * .3, 62 - h * .82), (x - w * .5, 58)], 1.8)), '#ffffff', True)
    return f


def bones(s):
    for i in range(5): s.part(s.curve((12 + i * 8, 60), (6 + i * 9, 24 + abs(i - 2) * 4), (26 + i * 6, 18 + abs(i - 2) * 5), 5, 2.4), '#e4d9bc')
    s.part(s.limb([(6, 60), (58, 58)], 6), '#cfc19a')


def coral(c, tip):
    def f(s):
        for x, y, x2, y2, w in ((32, 62, 30, 34, 8), (30, 40, 14, 22, 6), (31, 36, 46, 16, 6), (15, 24, 8, 10, 4), (16, 23, 22, 8, 4), (45, 18, 38, 5, 4), (46, 17, 56, 7, 4), (32, 54, 50, 40, 5)):
            s.part(s.limb([(x, y), (x2, y2)], w, w * .7), c, edge=False); s.flat(s.ell(x2, y2, 2), tip, True)
    return f


def kelp(s):
    for i, x in enumerate((14, 26, 38, 50)): s.part(s.limb([(x + sin(k * .9 + i) * 4, 62 - k * (4.6 + i % 2)) for k in range(12)], 6, 2), '#2f8f6a' if i % 2 else '#23705a')


def column(s):
    s.part(s.rect(18, 14, 46, 58), '#a9b8b4'); s.px[s.poly([(16, 12), (34, 20), (40, 14), (48, 24), (48, 8), (16, 8)])] = 0
    for x in (23, 30, 37, 42): s.flat(s.on(s.rect(x, 14, x + 1.4, 58)), '#6f8583')
    s.part(s.rect(13, 56, 51, 63), '#8fa19d'); s.part(s.ell(20, 57, 6, 4), '#2f8f6a')


def chest(s):
    s.part(s.rect(12, 38, 52, 61), WOOD); s.part(s.ell(32, 38, 20, 12) & s.rect(0, 0, 64, 39), '#a97843'); s.part(s.rect(12, 36, 52, 40), BRASS); s.part(s.rect(28, 36, 36, 46), BRASS); s.flat(s.rect(31, 40, 33, 44), '#2a2230')


def redweed(s):
    for i in range(6): s.part(s.curve((32, 62), (10 + i * 9, 48), (6 + i * 10.4, 20 + (i % 3) * 9), 6, 2.4), '#b3262f' if i % 2 else '#8e1f2c'); s.flat(s.ell(6 + i * 10.4, 20 + (i % 3) * 9, 2.8), '#ff7a4d', True)


def lamp(s):
    s.part(s.limb([(32, 62), (32, 18)], 4), '#3f4552'); s.part(s.rect(26, 58, 38, 63), '#3f4552'); s.part(s.limb([(24, 24), (40, 24)], 2), '#3f4552')
    s.flat(s.poly([(26, 18), (38, 18), (36, 6), (28, 6)]), '#ffd98a', True); s.flat(s.ell(32, 12, 3), '#fffbe0', True); s.part(s.poly([(25, 7), (32, 1), (39, 7)]), '#3f4552')


def ruin(s):
    s.part(s.poly([(6, 62), (6, 22), (14, 16), (20, 26), (30, 10), (36, 24), (46, 20), (52, 40), (58, 62)]), '#8a5a4a')
    for y in range(20, 62, 6):
        s.flat(s.on(s.rect(4, y, 60, y + .9)), '#5c3a35')
        for x in range(8 + (y // 6 % 2) * 4, 60, 9): s.flat(s.on(s.rect(x, y, x + .9, y + 6)), '#5c3a35')
    s.flat(s.on(s.rect(14, 36, 24, 50)), '#2a1a20'); s.flat(s.on(s.rect(36, 36, 45, 50)), '#ff8a3d', True)


def crate(s):
    s.part(s.rect(10, 26, 46, 62), '#a97843'); s.part(s.limb([(12, 28), (44, 60)], 5), WOOD); s.part(s.rect(10, 26, 46, 62) & ~s.rect(15, 31, 41, 57), WOOD); s.part(s.rect(38, 44, 58, 62), '#8a7352')


def mooncrag(s): s.part(s.poly([(4, 62), (10, 36), (20, 30), (26, 10), (38, 6), (44, 30), (56, 38), (60, 62)]), '#8d8aa8'); s.flat(s.on(s.ell(30, 28, 4) | s.ell(46, 48, 5) | s.ell(18, 50, 3)), '#5f5c80')


def moonshroom(s):
    for x, h, r in ((18, 40, 9), (44, 30, 13)):
        s.part(s.limb([(x, 62), (x - 2, 62 - h)], 4, 3), '#cfd0ee'); s.part(s.ell(x - 2, 62 - h, r, r), '#7ddfe6'); s.flat(s.on(s.ell(x - 5, 58 - h, r * .4)), '#e8ffff', True)


PROPS = [shroom('#b8528f', '#ffc4e1'), fern('#4f9a5c'), crystals('#ff9c4a'), bones,
         coral('#f0708a', '#ffd9c0'), kelp, column, chest,
         redweed, lamp, ruin, crate,
         crystals('#a994ff'), mooncrag, moonshroom, fern('#6f78c9')]


# ---- ground textures (128 px, tiling) --------------------------------------------
def noise(rng, n, cells):
    g = rng.random((cells, cells)); y, x = np.mgrid[0:n, 0:n] * cells / n
    x0, y0 = x.astype(int), y.astype(int); fx, fy = x - x0, y - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); g2 = lambda a, b: g[a % cells, b % cells]
    return (g2(y0, x0) * (1 - fx) + g2(y0, x0 + 1) * fx) * (1 - fy) + (g2(y0 + 1, x0) * (1 - fx) + g2(y0 + 1, x0 + 1) * fx) * fy


def voronoi(rng, n, k):
    pts = rng.random((k, 2)) * n; y, x = np.mgrid[0:n, 0:n]
    d = []
    for px, py in pts:
        dx, dy = np.abs(x - px), np.abs(y - py); d.append(np.hypot(np.minimum(dx, n - dx), np.minimum(dy, n - dy)))
    d = np.array(d); o = np.argsort(d, 0); s = np.sort(d, 0)
    return o[0], s[1] - s[0]


def ground(world, n=128):
    from pixelkit import ramp
    rng = np.random.default_rng(world + 11)
    v = noise(rng, n, 4) * .5 + noise(rng, n, 9) * .3 + noise(rng, n, 24) * .2
    base = ['#566a70', '#33688a', '#7a6560', '#6f6c94'][world]
    if world in (0, 2, 3):
        cell, gap = voronoi(rng, n, [70, 150, 150, 46][world])
        tone = rng.random(200)[cell] * .26 + v * .36 + .20
        gx = np.roll(cell, 1, 0) != cell
        tone = np.where(gap < [1.5, 0, 1.6, 1.1][world], tone - .22, np.where(gx | (np.roll(cell, 1, 1) != cell), tone + .12, tone))
    else:
        y, x = np.mgrid[0:n, 0:n]
        tone = .36 + v * .34 + .10 * np.sin((y + 7 * np.sin(x / n * 4 * pi) + v * 26) / n * 2 * pi * 11)
    R = ramp(base, 7, .8); img = R[np.clip((tone * 7).astype(int), 0, 6)]
    acc = [('#9bd68a', '#ffb25e'), ('#e6d8a8', '#8ff0ea'), ('#c22e36', '#e5533f'), ('#b9a8ff', '#e8e6ff')][world]
    for i in range(46):
        x, y = rng.integers(0, n, 2); c = acc[i % 6 == 0]
        for k in range(rng.integers(1, 4)):
            img[(y - k) % n, (x + k * int(rng.integers(-1, 2))) % n] = np.array([int(c[j:j + 2], 16) / 255 for j in (1, 3, 5)])
    if world == 3:
        for _ in range(7):
            cx, cy, r = rng.integers(0, n), rng.integers(0, n), rng.integers(5, 13); y, x = np.mgrid[0:n, 0:n]
            dx, dy = (x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2; d = np.hypot(dx, dy * 1.2)
            img[d < r] = R[1]; img[(d < r) & (dy > r * .2)] = R[2]; img[(d >= r) & (d < r + 1.6)] = R[5]
    return img
