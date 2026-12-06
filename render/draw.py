"""Draws entry.png: one 1024x1024 front page of Saturday 5 December 2026's world news.

Run from the repository root:  python3 render/draw.py
Needs Pillow and the PT Serif / PT Sans fonts (OFL, shipped with macOS under Supplemental). Everything is
drawn at 2x and scaled down, so lines and type come out smooth. The stories live in render/stories.py.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories as st  # noqa: E402

W = H = 1024
S = 2  # supersampling factor
FONT_DIR = "/System/Library/Fonts/Supplemental"

NAVY = (17, 27, 47)
NAVY2 = (28, 42, 70)
PAPER = (244, 239, 228)
CARD = (255, 255, 255)
INK = (22, 22, 26)
MUTED = (96, 96, 104)
GOLD = (245, 189, 72)
RED = (190, 36, 36)
RULE = (214, 206, 190)
TAGS = {
    "CONFIRMED": (36, 124, 66),
    "OFFICIAL": (30, 80, 160),
    "REPORTED": (196, 120, 10),
    "CLAIM": (112, 62, 160),
}

_fonts = {}


def font(kind, size):
    files = {
        "serif": ("PTSerif.ttc", 3),
        "serif-reg": ("PTSerif.ttc", 0),
        "sans": ("PTSans.ttc", 0),
        "sans-bold": ("PTSans.ttc", 7),
        "narrow": ("PTSans.ttc", 2),
        "narrow-reg": ("PTSans.ttc", 3),
    }
    key = (kind, size)
    if key not in _fonts:
        name, index = files[kind]
        _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), round(size * S), index=index)
    return _fonts[key]


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Page:
    """A drawing surface in 1024-unit coordinates, backed by a 2x canvas."""

    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), PAPER)
        self.d = ImageDraw.Draw(self.img)

    # -- primitives (all coordinates in page units) --
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=1, r=0):
        box = [x0 * S, y0 * S, x1 * S, y1 * S]
        if r:
            self.d.rounded_rectangle(box, radius=r * S, fill=fill, outline=outline, width=round(width * S))
        else:
            self.d.rectangle(box, fill=fill, outline=outline, width=round(width * S) if outline else 0)

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, round(width * S)), joint="curve")

    def poly(self, pts, fill, outline=None):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline)

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None, width=1):
        self.d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=outline,
                       width=round(width * S) if outline else 0)

    def circle(self, cx, cy, r, fill=None, outline=None, width=1):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def vgrad(self, x0, y0, x1, y1, top, bottom):
        for yy in range(round(y0 * S), round(y1 * S)):
            t = (yy - y0 * S) / max(1, (y1 - y0) * S)
            self.d.line([(x0 * S, yy), (x1 * S - 1, yy)], fill=mix(top, bottom, t))

    # -- type --
    def tw(self, s, f, track=0):
        return (self.d.textlength(s, font=f) + track * S * max(0, len(s) - 1)) / S

    def text(self, x, y, s, f, fill, track=0, anchor="la"):
        if track:
            if anchor[0] == "m":
                x -= self.tw(s, f, track) / 2
            elif anchor[0] == "r":
                x -= self.tw(s, f, track)
            cx = x * S
            for ch in s:
                self.d.text((cx, y * S), ch, font=f, fill=fill, anchor="l" + anchor[1])
                cx += self.d.textlength(ch, font=f) + track * S
        else:
            self.d.text((x * S, y * S), s, font=f, fill=fill, anchor=anchor)

    def wrap(self, s, f, maxw):
        words, lines, cur = s.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.tw(trial, f) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, f, fill, maxw, lh, max_lines=9):
        lines = self.wrap(s, f, maxw)
        if len(lines) > max_lines:
            raise ValueError(f"text too long for {max_lines} lines at width {maxw}: {s!r} -> {lines}")
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, f, fill)
        return len(lines)

    def pill(self, x, y, label, color, size=9.5, anchor="l", pad=4.5, h=14, fg=(255, 255, 255)):
        f = font("narrow", size)
        w = self.tw(label, f, 0.4) + 2 * pad
        if anchor == "r":
            x -= w
        self.rect(x, y, x + w, y + h, fill=color, r=2.5)
        self.text(x + pad, y + h / 2 + 0.5, label, f, fg, track=0.4, anchor="lm")
        return w


# ----------------------------------------------------------------- scenes
class Art:
    """Maps unit coordinates (u, v in 0..1) of a picture box onto the page."""

    def __init__(self, page, x0, y0, x1, y1):
        self.p, self.x0, self.y0, self.w, self.h = page, x0, y0, x1 - x0, y1 - y0

    def X(self, u):
        return self.x0 + u * self.w

    def Y(self, v):
        return self.y0 + v * self.h

    def pts(self, uv):
        return [(self.X(u), self.Y(v)) for u, v in uv]

    def sky(self, top, bottom, v0=0.0, v1=1.0):
        self.p.vgrad(self.x0, self.Y(v0), self.x0 + self.w, self.Y(v1), top, bottom)

    def rect(self, u0, v0, u1, v1, fill, r=0):
        self.p.rect(self.X(u0), self.Y(v0), self.X(u1), self.Y(v1), fill=fill, r=r)

    def poly(self, uv, fill):
        self.p.poly(self.pts(uv), fill)

    def line(self, uv, fill, width=1):
        self.p.line(self.pts(uv), fill, width)

    def circ(self, u, v, r, fill, outline=None, width=1):
        self.p.circle(self.X(u), self.Y(v), r, fill, outline, width)

    def ell(self, u0, v0, u1, v1, fill):
        self.p.ellipse(self.X(u0), self.Y(v0), self.X(u1), self.Y(v1), fill)

    def smoke(self, u, v, k=1.0, color=(70, 70, 76), n=5, drift=0.05):
        for i in range(n):
            r = (5 + i * 2.6) * k
            self.circ(u + drift * i * 0.9, v - 0.12 * i * k, r, mix(color, (150, 150, 155), i / (n + 2)))

    def flames(self, u, v, k=1.0):
        for du, dv, r, c in [(-0.02, 0.0, 6, (230, 81, 0)), (0.02, 0.01, 5, (230, 81, 0)),
                             (0.0, -0.06, 5, (255, 152, 0)), (0.0, -0.02, 4, (255, 214, 0))]:
            self.circ(u + du * k, v + dv * k, r * k, c)

    def stars(self, n, seed, color=(255, 255, 255), vmax=0.6):
        x = seed
        for _ in range(n):
            x = (x * 1103515245 + 12345) % 2147483648
            u = (x % 1000) / 1000
            x = (x * 1103515245 + 12345) % 2147483648
            v = (x % 1000) / 1000 * vmax
            self.circ(u, v, 0.7, color)


def flag_us(a, u, v, w, h):
    for i in range(7):
        a.rect(u, v + h * i * 2 / 13, u + w, v + h * (i * 2 + 1) / 13, (190, 30, 45))
        if i < 6:
            a.rect(u, v + h * (i * 2 + 1) / 13, u + w, v + h * (i * 2 + 2) / 13, (255, 255, 255))
    a.rect(u, v, u + w * 0.42, v + h * 7 / 13, (40, 55, 120))


def art_ukraine(a):
    a.sky((14, 22, 52), (52, 48, 96), 0, 0.78)
    a.stars(30, 7, (220, 220, 255), 0.45)
    # skyline
    xs = [0, .06, .11, .17, .22, .28, .33, .38, .44, .50]
    hs = [.46, .30, .52, .38, .60, .34, .44, .28, .50, .36]
    for i in range(len(xs) - 1):
        a.rect(xs[i], .78 - hs[i] * .9, xs[i + 1] - .006, .78, (24, 28, 44))
        for k in range(int(hs[i] * 10)):
            for j in range(2):
                if (i + k + j) % 3:
                    a.rect(xs[i] + .012 + j * .022, .78 - hs[i] * .9 + .05 + k * .07,
                           xs[i] + .022 + j * .022, .78 - hs[i] * .9 + .08 + k * .07, (250, 210, 110))
    # river and dam
    a.rect(0, .78, 1, 1, (40, 92, 160))
    a.rect(.52, .62, 1, .78, (120, 124, 136))
    for k in range(7):
        a.ell(.55 + k * .065, .70, .60 + k * .065, .86, (40, 92, 160))
    a.rect(.52, .60, 1, .63, (160, 164, 176))
    # missiles
    for (u0, v0, u1, v1) in [(.98, .02, .74, .40), (.86, .0, .58, .30), (.70, .02, .30, .26)]:
        a.line([(u0, v0), (u1, v1)], (255, 170, 60), 2)
        a.circ(u1, v1, 3.2, (255, 236, 160))
    # blast on the dam
    a.circ(.80, .58, 15, (255, 120, 0))
    a.circ(.80, .58, 9, (255, 210, 60))
    a.smoke(.84, .44, 1.0, (60, 60, 72), 4, .03)
    a.circ(.25, .40, 9, (255, 120, 0))
    a.circ(.25, .40, 5, (255, 220, 90))


def art_forthood(a):
    a.sky((150, 186, 214), (226, 232, 236), 0, .72)
    a.rect(0, .72, 1, 1, (186, 170, 132))
    # low base building
    a.rect(.08, .40, .78, .74, (214, 196, 160))
    a.rect(.08, .36, .78, .41, (150, 122, 92))
    for k in range(9):
        a.rect(.12 + k * .072, .48, .15 + k * .072, .60, (96, 110, 128))
    a.rect(.36, .58, .50, .74, (120, 96, 72))
    # sign
    a.rect(.14, .76, .62, .94, (44, 62, 44))
    a.p.text(a.X(.38), a.Y(.85), "FORT HOOD · TEXAS", font("narrow", 10.5 if a.w > 250 else 7.5),
             (240, 232, 200), track=0.8, anchor="mm")
    # flag
    a.rect(.86, .10, .868, .74, (90, 90, 96))
    flag_us(a, .868, .12, .12, .22)
    a.circ(.864, .10, 2, (200, 170, 60))


def art_rekodiq(a):
    a.sky((236, 150, 76), (250, 214, 150), 0, .7)
    a.poly([(0, .70), (.12, .40), (.24, .58), (.38, .30), (.52, .56), (.62, .46), (.76, .70)], (160, 92, 56))
    a.poly([(.5, .70), (.70, .36), (.86, .52), (1, .40), (1, .70)], (138, 76, 48))
    a.rect(0, .70, 1, 1, (214, 170, 110))
    # headframe and conveyor
    a.line([(.30, .78), (.38, .34), (.46, .78)], (60, 52, 48), 2.2)
    a.line([(.33, .62), (.43, .62)], (60, 52, 48), 1.6)
    a.line([(.34, .52), (.42, .52)], (60, 52, 48), 1.6)
    a.circ(.38, .34, 4, (60, 52, 48))
    a.line([(.44, .70), (.70, .56)], (80, 70, 60), 2.4)
    # smoke from the camp
    a.rect(.66, .56, .80, .74, (120, 104, 88))
    a.smoke(.73, .50, 1.1, (64, 60, 62), 5, .03)
    # armoured trucks
    for u in (.06, .76):
        a.rect(u, .78, u + .16, .90, (86, 98, 62), r=2)
        a.rect(u + .10, .74, u + .16, .80, (86, 98, 62))
        a.circ(u + .035, .91, 4, (30, 30, 30))
        a.circ(u + .125, .91, 4, (30, 30, 30))


def art_gambia(a):
    a.sky((252, 236, 196), (246, 220, 170))
    # flag band
    for v0, v1, c in [(0, .10, (206, 17, 38)), (.10, .12, (255, 255, 255)), (.12, .20, (12, 28, 140)),
                      (.20, .22, (255, 255, 255)), (.22, .32, (58, 117, 51))]:
        a.rect(0, v0, 1, v1, c)
    a.rect(0, .86, 1, 1, (196, 160, 112))
    colors = [(230, 180, 30), (40, 90, 170), (200, 50, 40), (50, 130, 70)]
    for k, c in enumerate(colors):
        u = .08 + k * .23
        a.rect(u, .48, u + .17, .88, c)
        a.ell(u, .42, u + .17, .54, mix(c, (255, 255, 255), .25))
        a.ell(u + .06, .46, u + .11, .50, (30, 30, 30))
        a.rect(u, .62, u + .17, .70, mix(c, (255, 255, 255), .55))
        a.circ(u + .085, .66, 4.2, (90, 70, 50))
    # a marble falling into the second drum
    a.circ(.395, .36, 4.2, (250, 250, 250), (110, 110, 110), 1)
    a.line([(.395, .26), (.395, .31)], (120, 120, 120), 1)


def art_sudan(a):
    a.sky((214, 190, 150), (238, 220, 186), 0, .66)
    a.rect(0, .66, 1, 1, (204, 168, 112))
    a.poly([(.30, 1), (.48, .66), (.56, .66), (.86, 1)], (150, 128, 96))
    # burnt vehicle
    a.rect(.14, .70, .40, .84, (52, 44, 40), r=2)
    a.rect(.19, .62, .34, .72, (52, 44, 40))
    a.circ(.19, .86, 4, (24, 24, 24))
    a.circ(.35, .86, 4, (24, 24, 24))
    a.flames(.27, .62, 1.0)
    a.smoke(.29, .50, 1.0, (80, 72, 70), 4, .04)
    # drone
    cx, cy = .64, .40
    a.poly([(cx - .14, cy), (cx + .02, cy - .03), (cx + .14, cy), (cx + .02, cy + .02)], (40, 40, 46))
    a.poly([(cx - .02, cy - .02), (cx + .03, cy - .12), (cx + .06, cy - .12), (cx + .04, cy - .02)], (40, 40, 46))
    a.poly([(cx - .02, cy + .01), (cx + .03, cy + .11), (cx + .06, cy + .11), (cx + .04, cy + .01)], (40, 40, 46))


def art_gaza(a):
    a.sky((92, 104, 118), (156, 166, 176), 0, .7)
    for k in range(26):
        u = (k * 0.047) % 1.05
        a.line([(u, .02 + (k % 3) * .08), (u - .04, .22 + (k % 3) * .08)], (196, 206, 218), 1)
    a.rect(0, .62, 1, 1, (170, 150, 120))
    for k in range(5):
        u = .04 + k * .2
        a.poly([(u, .78), (u + .08, .48), (u + .16, .78)], (236, 232, 222))
        a.poly([(u + .08, .48), (u + .16, .78), (u + .12, .78)], (204, 198, 186))
        a.poly([(u + .065, .78), (u + .08, .64), (u + .095, .78)], (90, 80, 70))
    a.rect(0, .74, 1, 1, (84, 130, 160))
    for k in range(6):
        a.line([(.05 + k * .17, .86), (.13 + k * .17, .86)], (170, 204, 224), 1.2)
        a.line([(.1 + k * .17, .94), (.16 + k * .17, .94)], (170, 204, 224), 1.2)


def art_riyadh(a):
    a.sky((10, 18, 46), (40, 54, 100), 0, .86)
    a.stars(24, 3, (230, 230, 255), .5)
    a.rect(0, .86, 1, 1, (30, 34, 48))
    for u, h in [(.02, .24), (.10, .36), (.20, .18), (.28, .30), (.70, .26), (.80, .40), (.90, .22)]:
        a.rect(u, .86 - h, u + .07, .86, (34, 40, 62))
    # Kingdom Centre-like tower with its sky bridge opening
    a.poly([(.44, .86), (.47, .30), (.53, .30), (.56, .86)], (52, 60, 90))
    a.poly([(.475, .30), (.50, .40), (.525, .30)], (24, 32, 70))
    a.line([(.47, .37), (.53, .37)], (120, 140, 200), 1.2)
    # missile track and intercept burst
    a.line([(0, .60), (.12, .40), (.24, .28), (.34, .22)], (255, 180, 80), 1.4)
    a.line([(.80, .86), (.62, .44), (.40, .20)], (180, 220, 255), 1.2)
    a.circ(.37, .21, 11, (255, 200, 80))
    a.circ(.37, .21, 6, (255, 250, 220))
    for k in range(8):
        ang = k * math.pi / 4
        a.line([(.37 + .05 * math.cos(ang), .21 + .10 * math.sin(ang)),
                (.37 + .09 * math.cos(ang), .21 + .18 * math.sin(ang))], (255, 210, 120), 1)


def tanker(a, u, v, k):
    a.poly([(u, v), (u + .34 * k, v), (u + .31 * k, v + .09 * k), (u + .02 * k, v + .09 * k)], (150, 40, 36))
    a.rect(u, v - .02 * k, u + .34 * k, v, (60, 60, 66))
    a.rect(u + .26 * k, v - .12 * k, u + .32 * k, v - .02 * k, (236, 236, 236))
    a.rect(u + .29 * k, v - .17 * k, u + .30 * k, v - .12 * k, (60, 60, 66))


def art_tankers(a):
    a.sky((250, 160, 90), (255, 220, 160), 0, .62)
    a.circ(.18, .34, 10, (255, 236, 190))
    a.rect(0, .62, 1, 1, (40, 92, 140))
    for k in range(5):
        a.line([(.04 + k * .2, .92), (.12 + k * .2, .92)], (120, 170, 210), 1)
    tanker(a, .06, .70, 1.0)
    tanker(a, .56, .66, .9)
    a.flames(.16, .66, 1.1)
    a.smoke(.18, .52, 1.0, (50, 46, 46), 5, .04)
    a.flames(.66, .62, 1.0)
    a.smoke(.68, .48, 1.0, (50, 46, 46), 5, .04)


def art_convoy(a):
    for v0, v1, c in [(0, .08, (255, 205, 0)), (.08, .16, (0, 56, 147)), (.16, .24, (207, 20, 43))]:
        a.rect(0, v0, 1, v1, c)
    a.sky((196, 222, 236), (226, 238, 230), .24, .52)
    a.poly([(0, .60), (.2, .42), (.45, .58), (.7, .40), (1, .56), (1, .70), (0, .70)], (96, 150, 86))
    a.rect(0, .66, 1, 1, (120, 120, 124))
    a.rect(0, .80, 1, .82, (236, 236, 236))
    for k in range(3):
        u = .06 + k * .31
        a.rect(u, .68, u + .25, .80, (28, 28, 32), r=2)
        a.rect(u + .04, .61, u + .19, .70, (28, 28, 32), r=2)
        a.rect(u + .06, .63, u + .17, .68, (120, 150, 180))
        a.circ(u + .05, .81, 4, (12, 12, 12))
        a.circ(u + .20, .81, 4, (12, 12, 12))
    for u, v in [(.30, .40), (.50, .34), (.62, .46), (.82, .36)]:
        a.circ(u, v, 3, (110, 104, 96))
        a.line([(u + .03, v + .04), (u + .08, v + .09)], (90, 90, 90), 0.8)


def art_tianwen(a):
    a.sky((4, 6, 20), (18, 22, 46))
    a.stars(40, 11, (230, 230, 255), 1.0)
    a.poly([(.52, 1), (.60, .70), (.72, .62), (.86, .60), (.98, .66), (1, 1)], (118, 104, 96))
    a.poly([(.60, .80), (.68, .72), (.76, .74), (.72, .82)], (90, 80, 74))
    for u, v in [(.66, .70), (.70, .66), (.63, .74)]:
        a.circ(u, v, 2.2, (200, 186, 170))
    cx, cy = .40, .38
    a.rect(cx - .06, cy - .08, cx + .06, cy + .08, (214, 170, 60))
    a.rect(cx - .30, cy - .04, cx - .07, cy + .04, (40, 80, 170))
    a.rect(cx + .07, cy - .04, cx + .30, cy + .04, (40, 80, 170))
    for k in range(4):
        a.line([(cx - .29 + k * .06, cy - .04), (cx - .29 + k * .06, cy + .04)], (120, 160, 230), 0.8)
        a.line([(cx + .08 + k * .06, cy - .04), (cx + .08 + k * .06, cy + .04)], (120, 160, 230), 0.8)
    a.line([(cx + .03, cy + .08), (.60, .66)], (200, 200, 210), 1.4)


def art_crypto(a):
    a.sky((8, 48, 60), (16, 86, 98))
    for k in range(7):
        v = .1 + k * .13
        a.line([(0, v), (.18, v), (.24, v + .06), (.32, v + .06)], (40, 140, 150), 1)
        a.line([(1, v), (.82, v), (.76, v - .06), (.68, v - .06)], (40, 140, 150), 1)
        a.circ(.32, v + .06, 1.6, (120, 220, 220))
        a.circ(.68, v - .06, 1.6, (120, 220, 220))
    # padlock
    a.p.ellipse(a.X(.40), a.Y(.10), a.X(.60), a.Y(.62), outline=(220, 230, 236), width=4.2 if a.w > 200 else 3.4)
    a.rect(.36, .40, .64, .90, (240, 196, 70), r=3)
    a.circ(.50, .58, 4, (60, 50, 30))
    a.poly([(.49, .60), (.51, .60), (.52, .76), (.48, .76)], (60, 50, 30))


def art_football(a):
    for k in range(8):
        a.rect(k / 8, 0, (k + 1) / 8, 1, (54, 140, 66) if k % 2 else (64, 154, 76))
    a.line([(.5, 0), (.5, 1)], (236, 246, 236), 1.4)
    a.p.ellipse(a.X(.40), a.Y(.26), a.X(.60), a.Y(.74), outline=(236, 246, 236), width=1.4)
    a.line([(.0, .24), (.14, .24), (.14, .76), (0, .76)], (236, 246, 236), 1.4)
    a.line([(1, .24), (.86, .24), (.86, .76), (1, .76)], (236, 246, 236), 1.4)
    # scoreboard
    a.rect(.50, .34, .92, .62, (14, 18, 28), r=2)
    f = font("narrow", 12 if a.w > 250 else 10.5)
    a.p.text(a.X(.71), a.Y(.48), "CHE 3-0 LIV", f, (255, 255, 255), track=0.5, anchor="mm")
    # red card held up
    a.poly([(.18, .30), (.30, .26), (.35, .56), (.23, .60)], (214, 30, 30))
    a.circ(.25, .66, 5, (236, 200, 170))


def art_f1(a):
    a.sky((52, 36, 96), (250, 140, 90), 0, .66)
    a.circ(.82, .50, 12, (255, 220, 150))
    # Yas-style gridshell hotel
    a.poly([(.02, .62), (.10, .40), (.46, .38), (.54, .62)], (70, 84, 120))
    for k in range(8):
        a.line([(.08 + k * .055, .40), (.06 + k * .06, .62)], (150, 170, 220), 0.8)
    a.rect(0, .62, 1, 1, (60, 62, 70))
    for k in range(6):
        a.rect(k * .18, .78, k * .18 + .09, .80, (240, 240, 240))
    a.rect(0, .62, 1, .65, (200, 40, 40))
    # car
    a.poly([(.40, .86), (.46, .76), (.62, .74), (.74, .76), (.92, .80), (.94, .86)], (24, 36, 90))
    a.rect(.36, .78, .40, .86, (24, 36, 90))
    a.rect(.90, .78, .96, .82, (220, 30, 40))
    a.circ(.48, .87, 5, (16, 16, 16))
    a.circ(.84, .87, 5, (16, 16, 16))
    a.rect(.60, .72, .66, .76, (250, 200, 40))


ARTS = {name[4:]: fn for name, fn in globals().items() if name.startswith("art_")}


# ----------------------------------------------------------------- blocks
def number_disc(p, x, y, n, r=10, color=NAVY):
    p.circle(x, y, r, fill=(255, 255, 255))
    p.circle(x, y, r - 1.6, fill=color)
    p.text(x, y + 0.5, str(n), font("sans-bold", 11 if n < 10 else 10), (255, 255, 255), anchor="mm")


def header(p):
    p.rect(0, 0, W, 98, fill=NAVY)
    p.text(12, 10, st.KICKER, font("narrow", 10.5), GOLD, track=0.6, anchor="lm")
    big = font("serif", 56)
    x = 12
    for part, col in [(st.DAY + " ", (255, 255, 255)), (st.DATE, GOLD), (" " + st.YEAR, (255, 255, 255))]:
        p.text(x, 50, part, big, col, anchor="lm")
        x += p.tw(part, big)
    p.text(13, 86, st.STRAP, font("sans", 14), (226, 230, 240), anchor="lm")
    # count box
    n = len(st.LEADS) + len(st.CARDS) + len(st.ALSO)
    p.rect(812, 18, 1012, 88, outline=GOLD, width=1.6, r=6)
    p.text(912, 38, f"{n} STORIES", font("serif", 25), GOLD, anchor="mm")
    p.text(912, 60, "6 continents + space", font("sans-bold", 13), (255, 255, 255), anchor="mm")
    p.text(912, 77, "all dated 5 Dec 2026", font("sans-bold", 13), GOLD, anchor="mm")


def numbers_row(p, y0=98, y1=146):
    p.rect(0, y0, W, y1, fill=(252, 249, 242))
    p.line([(0, y1), (W, y1)], RULE, 1)
    p.text(12, (y0 + y1) / 2 - 7, "SATURDAY", font("narrow", 12.5), RED, track=0.5, anchor="lm")
    p.text(12, (y0 + y1) / 2 + 8, "IN NUMBERS", font("narrow", 12.5), RED, track=0.5, anchor="lm")
    cw = (W - 100 - 8) / len(st.NUMBERS)
    for i, (fig, cap, n) in enumerate(st.NUMBERS):
        x = 100 + i * cw
        p.line([(x, y0 + 8), (x, y1 - 8)], RULE, 1)
        f = font("serif", 26)
        p.text(x + 8, (y0 + y1) / 2 + 1, fig, f, RED if i < 3 else NAVY2, anchor="lm")
        fx = x + 8 + p.tw(fig, f) + 6
        size = 11.5
        while max(p.tw(ln, font("sans", size)) for ln in cap.split("\n")) > x + cw - fx - 4 and size > 9:
            size -= 0.25
        for k, ln in enumerate(cap.split("\n")):
            p.text(fx, y0 + 17 + k * 13, ln, font("sans", size), INK, anchor="lm")


def timeline(p, y0=146, y1=190):
    p.rect(0, y0, W, y1, fill=NAVY2)
    p.text(12, (y0 + y1) / 2 - 7, "THE DAY", font("narrow", 12.5), GOLD, track=0.5, anchor="lm")
    p.text(12, (y0 + y1) / 2 + 8, "IN UTC", font("narrow", 12.5), GOLD, track=0.5, anchor="lm")
    ax0, ax1, ay = 100, 1008, (y0 + y1) / 2

    def X(h):
        return ax0 + (ax1 - ax0) * h / 24

    p.line([(ax0, ay), (ax1, ay)], (150, 164, 196), 1.4)
    for h in (0, 6, 12, 18, 24):
        p.line([(X(h), ay - 3), (X(h), ay + 3)], (150, 164, 196), 1.2)
    p.text(ax0 + 2, ay + 13, "00:00", font("sans", 9.5), (150, 164, 196), anchor="lm")
    p.text(ax1 - 2, ay + 13, "24:00", font("sans", 9.5), (150, 164, 196), anchor="rm")
    for h, label, above in st.TIMELINE:
        x = X(h)
        p.circle(x, ay, 4.2, fill=GOLD, outline=NAVY2, width=1.2)
        f = font("sans-bold", 12)
        tw = p.tw(label, f)
        lx = min(max(x - tw / 2, ax0 + 30), ax1 - 30 - tw)
        p.text(lx, ay - 11 if above else ay + 12, label, f, (255, 255, 255), anchor="lm")


def card_frame(p, x0, y0, x1, y1, s, ah, disc_r, badge_size, badge_h):
    """Card, its drawn scene, number disc, headline badge (top right) and how-sure tag (on the scene)."""
    p.rect(x0 + 1, y0 + 2, x1 + 1, y1 + 2, fill=(222, 214, 198), r=4)
    p.rect(x0, y0, x1, y1, fill=CARD, r=4)
    a = Art(p, x0, y0, x1, y0 + ah)
    ARTS[s["art"]](a)
    p.line([(x0, y0 + ah), (x1, y0 + ah)], hexrgb(s["color"]), 3 if ah > 80 else 2.4)
    number_disc(p, x0 + disc_r + 5, y0 + disc_r + 5, s["n"], disc_r, hexrgb(s["color"]))
    p.pill(x1 - 6, y0 + 6, s["badge"], RED, size=badge_size, anchor="r", h=badge_h, pad=5)
    p.pill(x1 - 6, y0 + ah - badge_h + 1, s["tag"], TAGS[s["tag"]], size=badge_size - 1, anchor="r",
           h=badge_h - 2, pad=4.5)


def lead_card(p, x0, y0, x1, y1, s):
    ah = 100
    card_frame(p, x0, y0, x1, y1, s, ah, 11, 11, 18)
    x, w = x0 + 11, x1 - x0 - 22
    y = y0 + ah + 13
    p.text(x, y, s["region"], font("narrow", 12), hexrgb(s["color"]), track=0.6, anchor="lm")
    p.text(x1 - 11, y, s["src"], font("sans", 10.5), MUTED, anchor="rm")
    y += 10
    n = p.para(x, y, s["head"], font("serif", 21), INK, w, 23, max_lines=2)
    y += n * 23 + 3
    n = p.para(x, y, s["dek"], font("sans", 12.5), (52, 52, 58), w, 14.5, max_lines=2)
    y = y1 - 21
    lab = font("narrow", 10.5)
    p.rect(x, y, x + 2.6, y + 15, fill=RED)
    p.text(x + 8, y + 7.5, "WHY IT MATTERS", lab, RED, track=0.4, anchor="lm")
    wx = x + 8 + p.tw("WHY IT MATTERS", lab, 0.4) + 7
    p.text(wx, y + 7.5, s["why"], font("sans-bold", 12), INK, anchor="lm")
    if wx + p.tw(s["why"], font("sans-bold", 12)) > x1 - 8:
        raise ValueError(f"why-line too long: {s['why']!r}")


def small_card(p, x0, y0, x1, y1, s):
    ah = 64
    card_frame(p, x0, y0, x1, y1, s, ah, 9.5, 9.5, 15)
    x, w = x0 + 8, x1 - x0 - 16
    y = y0 + ah + 11
    p.text(x, y, s["region"], font("narrow", 10.5), hexrgb(s["color"]), track=0.4, anchor="lm")
    y += 8
    n = p.para(x, y, s["head"], font("serif", 15.5), INK, w, 17, max_lines=2)
    y += n * 17 + 2
    p.para(x, y, s["dek"], font("sans", 11), (52, 52, 58), w, 12.5, max_lines=3)
    p.text(x, y1 - 8, s["src"], font("sans", 9.5), MUTED, anchor="lm")


# ----------------------------------------------------------------- map
LAND = [
    # North America
    [(-168, 66), (-162, 70), (-150, 71), (-140, 70), (-128, 70), (-115, 68), (-95, 72), (-82, 73), (-75, 68),
     (-64, 60), (-56, 52), (-60, 46), (-66, 44), (-70, 42), (-76, 38), (-76, 35), (-81, 31), (-80, 26),
     (-82, 29), (-84, 30), (-90, 29), (-97, 27), (-97, 22), (-92, 19), (-87, 21), (-88, 16), (-83, 15),
     (-83, 10), (-80, 8), (-84, 10), (-87, 13), (-92, 15), (-96, 16), (-105, 20), (-106, 23), (-112, 29),
     (-110, 23), (-115, 30), (-117, 33), (-121, 35), (-124, 40), (-124, 46), (-125, 50), (-132, 55),
     (-140, 60), (-150, 60), (-155, 58), (-165, 55), (-160, 59), (-166, 62)],
    # Greenland
    [(-73, 78), (-60, 82), (-30, 83), (-20, 80), (-18, 75), (-22, 70), (-30, 68), (-40, 65), (-44, 60),
     (-50, 63), (-54, 67), (-58, 75)],
    # South America
    [(-80, 9), (-75, 11), (-71, 12), (-62, 11), (-60, 8), (-52, 5), (-50, 0), (-44, -2), (-35, -5), (-35, -9),
     (-39, -15), (-41, -22), (-48, -26), (-53, -34), (-58, -38), (-62, -40), (-65, -45), (-68, -50), (-69, -55),
     (-72, -53), (-74, -48), (-73, -40), (-72, -30), (-71, -18), (-76, -14), (-81, -6), (-80, -2), (-78, 2),
     (-77, 7)],
    # Eurasia
    [(-9, 43), (-9, 37), (-5, 36), (0, 38), (3, 42), (8, 44), (12, 42), (16, 38), (18, 40), (14, 45), (20, 42),
     (23, 37), (26, 40), (29, 41), (36, 36), (35, 33), (34, 31), (32, 31), (34, 28), (39, 22), (43, 13),
     (45, 13), (52, 16), (57, 19), (59, 22), (56, 26), (51, 24), (50, 27), (48, 30), (50, 30), (56, 27),
     (58, 25), (62, 25), (67, 24), (70, 21), (73, 17), (76, 9), (78, 8), (80, 13), (80, 16), (87, 21),
     (91, 22), (94, 17), (98, 16), (98, 8), (100, 4), (103, 1), (104, 2), (101, 7), (100, 13), (103, 11),
     (105, 9), (109, 12), (108, 17), (106, 20), (110, 21), (115, 23), (120, 26), (122, 30), (121, 32),
     (119, 35), (122, 37), (118, 38), (121, 40), (125, 40), (127, 38), (129, 35), (129, 38), (130, 43),
     (135, 44), (140, 48), (141, 53), (137, 54), (141, 59), (150, 59), (156, 57), (156, 51), (160, 53),
     (163, 58), (162, 61), (170, 60), (178, 62), (180, 66), (180, 69), (170, 70), (160, 70), (150, 72),
     (140, 73), (130, 72), (120, 73), (113, 74), (105, 77), (95, 76), (80, 73), (70, 73), (68, 69),
     (60, 70), (55, 69), (45, 68), (40, 66), (35, 69), (30, 70), (25, 71), (18, 70), (14, 67), (10, 63),
     (5, 62), (5, 58), (8, 57), (10, 59), (12, 56), (8, 55), (9, 54), (4, 52), (2, 51), (-2, 48), (-5, 48),
     (-1, 46), (-2, 44)],
    # Africa
    [(-17, 21), (-16, 28), (-10, 30), (-6, 35), (0, 36), (10, 37), (11, 33), (20, 31), (25, 32), (32, 31),
     (34, 28), (37, 22), (39, 15), (43, 12), (51, 12), (48, 5), (40, -3), (40, -10), (35, -20), (32, -28),
     (27, -34), (20, -35), (18, -30), (14, -22), (12, -15), (13, -5), (9, -1), (9, 4), (5, 5), (-3, 5),
     (-8, 4), (-13, 8), (-17, 14)],
    [(44, -25), (47, -25), (50, -15), (49, -12), (44, -17)],
    # Britain, Ireland, Iceland, Japan, islands
    [(-5, 50), (1, 51), (2, 53), (0, 54), (-2, 56), (-2, 58), (-5, 59), (-6, 57), (-5, 55), (-3, 54), (-5, 52)],
    [(-10, 52), (-6, 52), (-6, 55), (-8, 55), (-10, 54)],
    [(-24, 65), (-14, 66), (-14, 64), (-22, 63)],
    [(130, 31), (132, 34), (136, 35), (140, 36), (141, 40), (140, 42), (142, 45), (144, 43), (141, 41),
     (141, 38), (139, 34), (135, 33)],
    [(95, 5), (98, 4), (104, -2), (106, -6), (102, -4), (97, 1)],
    [(109, 1), (110, -3), (116, -4), (119, 1), (117, 7), (113, 3)],
    [(105, -6), (114, -7), (114, -8), (106, -7)],
    [(131, -1), (138, -2), (147, -6), (150, -10), (142, -9), (137, -5), (132, -3)],
    [(120, 18), (122, 18), (124, 10), (126, 7), (122, 7), (120, 14)],
    [(80, 10), (82, 7), (80, 6)],
    # Australia, New Zealand
    [(114, -22), (114, -34), (118, -35), (124, -33), (132, -31), (136, -35), (140, -38), (146, -39),
     (150, -37), (153, -30), (153, -25), (146, -19), (142, -11), (141, -17), (136, -12), (131, -11),
     (126, -14), (122, -17)],
    [(172, -34), (178, -38), (175, -41), (171, -44), (167, -46), (170, -41)],
]

# Hand-placed label offsets so crowded Gulf pins stay readable: n -> (dx, dy) in page units
PIN_NUDGE = {6: (-15, -9), 7: (-5, 13), 8: (6, -15), 13: (15, 9), 3: (15, -3), 1: (-2, -9), 12: (-9, -7)}


def world_map(p, x0, y0, x1, y1):
    p.rect(x0 + 1, y0 + 2, x1 + 1, y1 + 2, fill=(222, 214, 198), r=4)
    p.rect(x0, y0, x1, y1, fill=CARD, r=4)
    p.text(x0 + 10, y0 + 12, "WHERE IT HAPPENED", font("narrow", 12), RED, track=0.6, anchor="lm")
    p.text(x1 - 10, y0 + 12, "pins = story numbers · dots = 14–31",
           font("sans", 10.5), MUTED, anchor="rm")
    mx0, my0, mx1, my1 = x0 + 8, y0 + 24, x1 - 8, y1 - 8
    p.rect(mx0, my0, mx1, my1, fill=(204, 225, 240), r=3)
    lon0, lon1, lat0, lat1 = -130, 162, 72, -46

    def P(lon, lat):
        return (mx0 + (lon - lon0) / (lon1 - lon0) * (mx1 - mx0), my0 + (lat0 - lat) / (lat0 - lat1) * (my1 - my0))

    # clip: draw land on a separate layer, then paste inside the map box
    layer = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for shape in LAND:
        ld.polygon([(P(lo, la)[0] * S, P(lo, la)[1] * S) for lo, la in shape], fill=(228, 216, 186, 255),
                   outline=(184, 168, 136, 255))
    mask = Image.new("L", p.img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([mx0 * S, my0 * S, mx1 * S, my1 * S], radius=3 * S, fill=255)
    clipped = Image.new("RGBA", p.img.size, (0, 0, 0, 0))
    clipped.paste(layer, (0, 0), mask)
    p.img.paste(clipped, (0, 0), clipped)
    p.d = ImageDraw.Draw(p.img)
    for n, place, line, src, lon, lat in st.ALSO:
        x, y = P(lon, lat)
        p.circle(x, y, 2.3, fill=(70, 80, 100))
    for s in st.LEADS + st.CARDS:
        if not s["pin"]:
            continue
        x, y = P(*s["pin"])
        dx, dy = PIN_NUDGE.get(s["n"], (0, 0))
        if dx or dy:
            p.line([(x, y), (x + dx, y + dy)], (60, 60, 70), 1)
            p.circle(x, y, 1.8, fill=(60, 60, 70))
        r = 8.0 if s["n"] <= 3 else 7.0
        col = RED if s["n"] <= 3 else hexrgb(s["color"])
        p.circle(x + dx, y + dy, r, fill=col, outline=(255, 255, 255), width=1.2)
        p.text(x + dx, y + dy + 0.4, str(s["n"]), font("sans-bold", 10 if s["n"] < 10 else 8.5), (255, 255, 255),
               anchor="mm")
    # story 10 happened in space: an orbit badge in the map's corner
    bx, by = mx0 + 22, my1 - 14
    p.ellipse(bx - 12, by - 6, bx + 12, by + 6, outline=(120, 130, 160), width=1)
    p.circle(bx, by, 6.2, fill=hexrgb(st.CARDS[6]["color"]), outline=(255, 255, 255), width=1.2)
    p.text(bx, by + 0.4, "10", font("sans-bold", 8), (255, 255, 255), anchor="mm")
    p.text(bx + 16, by, "in space", font("sans", 9.5), MUTED, anchor="lm")


def also_list(p, x0, y0, x1, y1):
    p.rect(x0, y0, x1, y1, fill=NAVY, r=4)
    p.text(x0 + 10, y0 + 12, f"ALSO ON SATURDAY 5 DECEMBER · {len(st.ALSO)} MORE", font("narrow", 12), GOLD,
           track=0.6, anchor="lm")
    p.text(x1 - 10, y0 + 12, "all dated 5 Dec · source in grey", font("sans", 10.5), (170, 180, 200),
           anchor="rm")
    half = (len(st.ALSO) + 1) // 2
    colw = (x1 - x0 - 20) / 2
    lh = (y1 - y0 - 30) / half
    for i, (n, place, line, src, lon, lat) in enumerate(st.ALSO):
        cx = x0 + 10 + (i // half) * (colw + 6)
        cy = y0 + 30 + (i % half) * lh + lh / 2 - 2
        p.text(cx, cy, str(n), font("sans-bold", 11), GOLD, anchor="lm")
        f_place = font("narrow", 11)
        p.text(cx + 18, cy, place, f_place, (255, 200, 120), anchor="lm")
        px = cx + 18 + p.tw(place, f_place) + 5
        f_line = font("sans", 11.5)
        p.text(px, cy, line, f_line, (255, 255, 255), anchor="lm")
        sx = px + p.tw(line, f_line) + 5
        p.text(sx, cy + 0.5, src, font("sans", 9.5), (150, 162, 186), anchor="lm")
        over = sx + p.tw(src, font("sans", 9.5)) - (cx + colw + 2)
        if over > 0:
            print(f"WARNING also-list line {n} overflows its column by {over:.0f}px", file=sys.stderr)


def footer(p, y0=966):
    p.rect(8, y0, W - 8, y0 + 24, fill=(250, 228, 224), r=3)
    lab = "DATE CHECK · NOT 5 DEC, SO LEFT OUT:"
    p.text(16, y0 + 12, lab, font("narrow", 11.5), RED, track=0.4, anchor="lm")
    p.text(22 + p.tw(lab, font("narrow", 11.5), 0.4), y0 + 12, st.DATE_CHECK, font("sans", 11.5), INK, anchor="lm")
    y = y0 + 30
    x = 10
    for name, desc in [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "govt, agency or company"),
                       ("REPORTED", "one outlet or local officials"), ("CLAIM", "one side, unverified")]:
        w = p.pill(x, y, name, TAGS[name], size=9.5)
        p.text(x + w + 4, y + 7.5, desc, font("sans", 10.5), INK, anchor="lm")
        x += w + 10 + p.tw(desc, font("sans", 10.5)) + 6
    p.text(W - 10, y + 7.5, "Drawn scenes and map, not photographs · compiled 6 Dec 2026 from 5 Dec reports",
           font("sans", 10.5), MUTED, anchor="rm")


def build(out_path):
    p = Page()
    header(p)
    numbers_row(p)
    timeline(p)
    gap = 7
    # three leads
    y0, y1 = 196, 422
    lw = (W - 16 - 2 * gap) / 3
    for i, s in enumerate(st.LEADS):
        x0 = 8 + i * (lw + gap)
        lead_card(p, x0, y0, x0 + lw, y1, s)
    # two rows of five
    sw = (W - 16 - 4 * gap) / 5
    for row in range(2):
        ry0 = 429 + row * 178
        for i in range(5):
            s = st.CARDS[row * 5 + i]
            x0 = 8 + i * (sw + gap)
            small_card(p, x0, ry0, x0 + sw, ry0 + 171, s)
    world_map(p, 8, 786, 404, 960)
    also_list(p, 411, 786, W - 8, 960)
    footer(p)
    img = p.img.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=40, threshold=2))
    img = img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) \
        if os.environ.get("PALETTE") else img
    img.save(out_path, optimize=True)
    return os.path.getsize(out_path)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    print(out, build(out), "bytes")
