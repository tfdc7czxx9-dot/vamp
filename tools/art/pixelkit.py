"""Small pixel-art toolkit: shapes become shaded, outlined pixel parts (light from the upper left)."""
import colorsys
import math
import numpy as np
from PIL import Image

LIGHT = np.array([-0.55, -0.83])


def hexrgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = ''.join(x * 2 for x in c) if len(c) == 3 else c
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.array(c, float)


def ramp(color, steps=5, contrast=1.0):
    """Tone ramp with hue shift: shadows drift to blue-violet, highlights to warm yellow."""
    r, g, b = hexrgb(color)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    out = []
    for i in range(steps):
        t = (i / (steps - 1) - 0.5) * 2 * contrast
        target = 0.70 if t < 0 else 0.13
        d = ((target - h + 0.5) % 1) - 0.5
        hh = (h + d * abs(t) * 0.16) % 1
        ll = min(0.97, max(0.03, l * (1 + 0.62 * t) if t < 0 else l + (1 - l) * 0.46 * t))
        ss = min(1, s * (1 + (0.12 if t < 0 else -0.10) * abs(t)))
        out.append(colorsys.hls_to_rgb(hh, ll, ss))
    return np.array(out)


class Sprite:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = np.zeros((h, w, 4))
        self.glow = np.zeros((h, w), bool)
        yy, xx = np.mgrid[0:h, 0:w]
        self.X, self.Y = xx + 0.5, yy + 0.5

    # ---- masks -------------------------------------------------------------
    def ell(self, cx, cy, rx, ry=None, rot=0):
        ry = rx if ry is None else ry
        a = math.radians(rot)
        dx, dy = self.X - cx, self.Y - cy
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        return (u / rx) ** 2 + (v / ry) ** 2 <= 1

    def rect(self, x0, y0, x1, y1):
        return (self.X >= x0) & (self.X <= x1) & (self.Y >= y0) & (self.Y <= y1)

    def poly(self, pts):
        inside = np.zeros((self.h, self.w), bool)
        n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if y1 == y2:
                continue
            c = ((y1 > self.Y) != (y2 > self.Y)) & (self.X < (x2 - x1) * (self.Y - y1) / (y2 - y1) + x1)
            inside ^= c
        return inside

    def limb(self, pts, w0, w1=None):
        """Tapered polyline (tentacle, leg, neck)."""
        w1 = w0 if w1 is None else w1
        m = np.zeros((self.h, self.w), bool)
        n = len(pts) - 1
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            dx, dy = x2 - x1, y2 - y1
            L = dx * dx + dy * dy or 1e-6
            t = np.clip(((self.X - x1) * dx + (self.Y - y1) * dy) / L, 0, 1)
            d = np.hypot(self.X - x1 - t * dx, self.Y - y1 - t * dy)
            wid = w0 + (w1 - w0) * (i + t) / n
            m |= d <= np.maximum(wid / 2, 0.62)
        return m

    def curve(self, p0, p1, p2, w0, w1=None, n=10):
        pts = [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]) for t in np.linspace(0, 1, n)]
        return self.limb(pts, w0, w1)

    # ---- painting ----------------------------------------------------------
    @staticmethod
    def _dist(mask, limit=14):
        d = np.zeros(mask.shape)
        cur = mask.copy()
        while cur.any() and limit > 0:
            d += cur
            p = np.pad(cur, 1)
            cur = cur & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
            limit -= 1
        return d

    def part(self, mask, color, bulge=1.0, steps=5, contrast=1.0, edge=True, dither=False):
        """Paints a shaded volume. bulge: how round it reads (0 = flat)."""
        if not mask.any():
            return self
        R = ramp(color, steps, contrast)
        d = self._dist(mask)
        k = np.pad(np.sqrt(d), 1, mode='edge')
        k = (k[:-2, 1:-1] + k[2:, 1:-1] + k[1:-1, :-2] + k[1:-1, 2:] + 2 * k[1:-1, 1:-1]) / 6
        gy, gx = np.gradient(k)
        s = (gx * LIGHT[0] + gy * LIGHT[1]) * -1
        s = -s * 1.5 * bulge
        ys, xs = np.nonzero(mask)
        y0, y1 = ys.min(), max(ys.max(), ys.min() + 1)
        s = s + (0.5 - (self.Y - y0) / (y1 - y0)) * 0.55
        t = 0.52 + s * 0.55
        if dither:
            t = t + (((self.X + self.Y).astype(int) % 2) - 0.5) * 0.10
        idx = np.clip((t * steps).astype(int), 0, steps - 1)
        if edge:
            under = self.px[..., 3] > 0
            rim = mask & (d <= 1)
            p = np.pad(under & ~mask, 1)
            near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
            idx = np.where(rim & near, 0, idx)
        self.px[mask, :3] = R[idx[mask]]
        self.px[mask, 3] = 1
        self.glow[mask] = False
        return self

    def flat(self, mask, color, glow=False):
        self.px[mask, :3] = hexrgb(color)
        self.px[mask, 3] = 1
        self.glow[mask] = glow
        return self

    def dots(self, pts, color, glow=False):
        for x, y in pts:
            x, y = int(x), int(y)
            if 0 <= x < self.w and 0 <= y < self.h:
                self.px[y, x, :3] = hexrgb(color)
                self.px[y, x, 3] = 1
                self.glow[y, x] = glow
        return self

    def on(self, mask):
        """Restricts a mask to already painted pixels (surface details)."""
        return mask & (self.px[..., 3] > 0)

    def eye(self, x, y, color='#ffe27a', r=1):
        self.flat(self.rect(x, y, x + r + 0.6, y + r + 0.6), color, True)
        return self

    def outline(self, color='#17121f'):
        a = self.px[..., 3] > 0
        p = np.pad(a, 1)
        rim = ~a & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
        self.px[rim, :3] = hexrgb(color)
        self.px[rim, 3] = 1
        return self

    def image(self):
        return Image.fromarray((np.clip(self.px, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA')

    def glow_image(self):
        g = self.px.copy()
        g[~self.glow] = 0
        return Image.fromarray((np.clip(g, 0, 1) * 255 + 0.5).astype('uint8'), 'RGBA')


def sheet(rows, cell):
    """rows: list of lists of Sprites. Returns (colour sheet, glow sheet)."""
    cols = max(len(r) for r in rows)
    a = Image.new('RGBA', (cols * cell, len(rows) * cell))
    g = Image.new('RGBA', a.size)
    for y, r in enumerate(rows):
        for x, s in enumerate(r):
            a.paste(s.image(), (x * cell, y * cell))
            g.paste(s.glow_image(), (x * cell, y * cell))
    return a, g
