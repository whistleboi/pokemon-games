"""The Journal drawn as a leather notebook (Jordan picked mockup A, 12-13; claude.ai artifact "Journal as a notebook"):
parchment pages in a leather cover (one colour per region), ribbon tabs at the right edge, a wax-seal GUIDE ME.
12-14 "something of folklore": aged, foxed pages with ink vines in the corners and a faint sun-and-moon woodcut,
a gilt-tooled cover, illuminated first letters and ornamental rules, candlelight on the desk.

Fonts: Patrick Hand (the handwriting) and Alegreya SC (the small capitals), both SIL Open Font License, in assets/fonts;
without them the game's own font is used."""

import math
import os
import random
import pygame
from src.ui.widgets import Button

INK = (59, 42, 30)
MUTED = (104, 84, 62)
FADED = (128, 110, 90)
PARCH = (243, 231, 204)
CARD = (255, 250, 240)
RULE = (217, 199, 159)
GOLD = (201, 162, 74)
BRASS = (184, 137, 46)
WOOD = (91, 59, 37)
DONE = (63, 122, 58)
TABS = {"STORY": (163, 49, 47), "SIDE": (47, 93, 138), "FEATS": (63, 122, 58), "FAME": (150, 104, 36)}   # (FAME: Kanto's Fame Checker, G10)
COVERS = {"KANTO": (122, 31, 36), "JOHTO": (31, 63, 102), "HOENN": (47, 90, 43), "SINNOH": (74, 47, 107),
          "UNOVA": (52, 54, 62), "KALOS": (20, 84, 96), "ALOLA": (18, 108, 112), "GALAR": (104, 30, 62),
          "PALDEA": (150, 62, 24), "HISUI": (96, 70, 44), "ORANGE": (168, 86, 26), "SEVII": (36, 88, 120)}

_FONTS = {}


def _font_file(game, name):
    path = os.path.join(game.assets.assets_dir, "fonts", name)
    return path if os.path.exists(path) else None


def hand(game, size):
    """The handwriting font at size px (the game's label font without the file)."""
    return _font(game, "PatrickHand-Regular.ttf", size, "label" if size < 30 else "s_med")


def caps(game, size):
    """The small-capitals font (headings, labels)."""
    return _font(game, "AlegreyaSC-Bold.ttf", size, "caption" if size < 20 else ("label" if size < 28 else "s_med"))


def _font(game, name, size, fallback):
    key = (name, size)
    if key not in _FONTS:
        path = _font_file(game, name)
        try:
            _FONTS[key] = pygame.font.Font(path, size) if path else game.assets.fonts[fallback]
        except Exception:
            _FONTS[key] = game.assets.fonts[fallback]
    return _FONTS[key]


def text(surface, words, font, x, y, color=INK, align="left"):
    surf = font.render(str(words), True, color)
    w, h = surf.get_size()
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    surface.blit(surf, (x, y))
    return pygame.Rect(x, y, w, h)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------------------------------------------- the book
_CACHE = {}


def desk(surface):
    """The wooden desk, its grain, lit by a candle off the top-left."""
    w, h = surface.get_size()
    key = ("desk", w, h)
    if key not in _CACHE:
        d = pygame.Surface((w, h))
        d.fill(WOOD)
        rnd = random.Random(7)
        for x in range(0, w, 90):
            pygame.draw.line(d, mix(WOOD, (0, 0, 0), 0.14), (x, 0), (x, h), 2)
        for _ in range(140):   # the grain: long thin wavering streaks
            x, c = rnd.randrange(w), mix(WOOD, (0, 0, 0) if rnd.random() < 0.6 else (150, 100, 60), rnd.uniform(0.05, 0.12))
            pts = [(x + int(3 * math.sin(y / rnd.uniform(40, 90))), y) for y in range(0, h + 20, 20)]
            pygame.draw.lines(d, c, False, pts, 1)
        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(14, 0, -1):   # candlelight: warm near the top-left...
            pygame.draw.circle(glow, (255, 190, 110, 5), (w // 6, h // 8), int(i / 14 * max(w, h) * 0.8))
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(30):   # ...dark toward the edges
            pygame.draw.rect(shade, (0, 0, 0, 4), pygame.Rect(0, 0, w, h).inflate(-i * 16, -i * 16), 8)
        d.blit(glow, (0, 0))
        d.blit(shade, (0, 0))
        _CACHE[key] = d
    surface.blit(_CACHE[key], (0, 0))


def cover(surface, rect, colour):
    sh = pygame.Surface((rect.w + 40, rect.h + 44), pygame.SRCALPHA)
    for i in range(10):   # a soft shadow: ten fading rings
        pygame.draw.rect(sh, (0, 0, 0, 14), sh.get_rect().inflate(-i * 4, -i * 4), border_radius=28 - i)
    surface.blit(sh, (rect.x - 20, rect.y - 4))
    pygame.draw.rect(surface, colour, rect, border_radius=18)
    pygame.draw.rect(surface, mix(colour, (0, 0, 0), 0.3), rect, 4, border_radius=18)
    for cx, cy, sx, sy in ((rect.x + 10, rect.y + 10, 1, 1), (rect.right - 11, rect.y + 10, -1, 1),
                           (rect.x + 10, rect.bottom - 11, 1, -1), (rect.right - 11, rect.bottom - 11, -1, -1)):
        pygame.draw.line(surface, GOLD, (cx, cy + sy * 10), (cx, cy + sy * 34), 4)
        pygame.draw.line(surface, GOLD, (cx + sx * 10, cy), (cx + sx * 34, cy), 4)
        pygame.draw.arc(surface, GOLD, pygame.Rect(min(cx, cx + sx * 22), min(cy, cy + sy * 22), 22, 22),
                        *_quarter(sx, sy), 4)
    tool = rect.inflate(-16, -16)   # the gilt tooling: a thin fillet set with small diamonds
    pygame.draw.rect(surface, mix(GOLD, colour, 0.35), tool, 1, border_radius=12)
    for i in range(1, 12):
        for x, y in ((tool.x + tool.w * i // 12, tool.y), (tool.x + tool.w * i // 12, tool.bottom - 1)):
            pygame.draw.polygon(surface, mix(GOLD, colour, 0.2), [(x, y - 4), (x + 4, y), (x, y + 4), (x - 4, y)])
    for i in range(1, 8):
        for x, y in ((tool.x, tool.y + tool.h * i // 8), (tool.right - 1, tool.y + tool.h * i // 8)):
            pygame.draw.polygon(surface, mix(GOLD, colour, 0.2), [(x, y - 4), (x + 4, y), (x, y + 4), (x - 4, y)])


def _quarter(sx, sy):
    a = {(1, 1): math.pi / 2, (-1, 1): 0, (1, -1): math.pi, (-1, -1): 3 * math.pi / 2}[(sx, sy)]
    return a, a + math.pi / 2


def page(surface, rect, left, region=None):
    """An old parchment page: shaded at the spine, browned at the edges, foxed, an ink vine in its outer corners
    and a faint woodcut behind the writing: the region's two games (MOTIFS), one on each page."""
    key = ("page", rect.w, rect.h, left, region)
    if key not in _CACHE:
        _CACHE[key] = _aged_page(rect.w, rect.h, left, region)
    surface.blit(_CACHE[key], rect.topleft)


def _aged_page(w, h, left, region=None):
    p = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(p, PARCH, p.get_rect(), border_radius=8)
    body = pygame.Surface((w, h), pygame.SRCALPHA)
    rnd = random.Random(31 if left else 47)
    for i in range(14):   # browned edges
        pygame.draw.rect(body, (140, 100, 50, 7), pygame.Rect(0, 0, w, h).inflate(-i * 3, -i * 3), 3, border_radius=8)
    for _ in range(26):   # foxing: small rust-brown spots, a few larger stains
        r = rnd.choice((2, 2, 3, 4, 6, 14))
        pygame.draw.circle(body, (150, 104, 52, 14 if r > 6 else 26), (rnd.randrange(w), rnd.randrange(h)), r)
    for _ in range(900):   # the paper's grain
        body.set_at((rnd.randrange(w), rnd.randrange(h)), (120, 90, 50, rnd.randrange(10, 26)))
    name, colour = MOTIFS.get(str(region or "").upper(), DEFAULT_MOTIF)[0 if left else 1]
    r = min(w, h) // 3
    _motif(body, name, colour, w // 2 + (8 if left else -8), h // 2 + 30, r)
    ink = (96, 70, 44, 150)
    _vine(body, 14, 14, 1, 1, ink) if left else _vine(body, w - 15, 14, -1, 1, ink)
    _vine(body, 14, h - 15, 1, -1, ink) if left else _vine(body, w - 15, h - 15, -1, -1, ink)
    p.blit(body, (0, 0))
    for i in range(18):   # the spine's shadow
        c = mix(PARCH, (150, 118, 76), (1 - i / 18) ** 2 * 0.45)
        x = w - 1 - i if left else i
        pygame.draw.line(p, (*c, 255), (x, 2), (x, h - 3))
    return p


def _vine(s, x, y, sx, sy, ink):
    """An ink vine curling out of a page corner: two arms, a spiral and leaves."""
    for ax, ay in ((1, 0), (0, 1)):   # one arm along each edge
        pts = []
        for i in range(40):
            t = i / 39
            along, off = 70 * t, 6 * math.sin(t * math.pi * 2)
            pts.append((x + sx * (along if ax else off), y + sy * (along if ay else off)))
        pygame.draw.lines(s, ink, False, pts, 2)
        for t in (0.35, 0.7):   # leaves
            lx, ly = pts[int(t * 39)]
            leaf = pygame.Rect(0, 0, 12, 6) if ax else pygame.Rect(0, 0, 6, 12)
            leaf.center = (lx + (0 if ax else sx * 6), ly + (sy * 6 if ax else 0))
            pygame.draw.ellipse(s, ink, leaf)
    pts = [(x + sx * (4 + r * math.cos(a)), y + sy * (4 + r * math.sin(a)))   # the corner spiral
           for a, r in ((k / 6, 14 - k * 0.45) for k in range(28))]
    pygame.draw.lines(s, ink, False, pts, 2)
    pygame.draw.circle(s, ink, (int(x + sx * 4), int(y + sy * 4)), 3)


def _star(s, x, y, r, c):
    pygame.draw.polygon(s, c, [(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28),
                               (x, y + r), (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)])


# Each region's pair of woodcuts, from its games' names (Jordan 12-14: "a flame and leaf in Kanto for FireRed and
# LeafGreen"): (left page, right page), each a shape and its ink.
MOTIFS = {
    "KANTO": (("flame", (196, 72, 40)), ("leaf", (70, 132, 60))),            # FireRed / LeafGreen
    "SEVII": (("seven", (150, 112, 52)), ("wave", (52, 104, 150))),          # the Sevii Islands
    "JOHTO": (("heart", (190, 140, 40)), ("feather", (120, 130, 150))),      # HeartGold / SoulSilver
    "HOENN": (("ruby", (178, 46, 58)), ("sapphire", (44, 82, 168))),         # (Omega) Ruby / (Alpha) Sapphire
    "SINNOH": (("diamond", (70, 120, 170)), ("pearl", (176, 120, 150))),     # Diamond / Pearl
    "UNOVA": (("bolt", (60, 60, 70)), ("sun", (170, 150, 110))),             # Black / White
    "KALOS": (("x", (40, 94, 160)), ("y", (176, 44, 52))),                   # X / Y
    "ALOLA": (("sun", (210, 120, 30)), ("moon", (80, 80, 160))),             # Sun / Moon
    "GALAR": (("sword", (52, 108, 176)), ("shield", (178, 40, 70))),         # Sword / Shield
    "PALDEA": (("orange", (214, 112, 30)), ("grapes", (110, 60, 140))),      # Scarlet / Violet: Naranja and Uva
    "HISUI": (("mountain", (90, 100, 110)), ("star4", (170, 140, 60))),     # Legends: the mountain and the sky
    "ORANGE": (("orange", (214, 112, 30)), ("shell", (190, 120, 110))),      # the Orange Islands
}
DEFAULT_MOTIF = (("sun", (140, 100, 56)), ("moon", (110, 90, 70)))


def _motif(s, name, colour, cx, cy, r):
    """A woodcut: the shape printed in the ink, its details carved out in the paper's colour, laid on faintly."""
    t = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
    c, o = (*colour, 255), r + 4
    cut = (*PARCH, 255)
    _SHAPES.get(name, _sun)(t, o, o, r, c, cut)
    t.set_alpha(26)
    s.blit(t, (cx - o, cy - o))


def _pts(cx, cy, r, pts):
    return [(cx + x * r, cy + y * r) for x, y in pts]


def _flame(t, cx, cy, r, c, cut):
    out = [(0, -1), (0.22, -0.62), (0.5, -0.55), (0.42, -0.2), (0.62, 0.1), (0.55, 0.55), (0.25, 0.85), (0, 0.9),
           (-0.3, 0.84), (-0.58, 0.5), (-0.6, 0.05), (-0.38, -0.3), (-0.42, -0.6), (-0.12, -0.45)]
    pygame.draw.polygon(t, c, _pts(cx, cy, r, out))
    pygame.draw.polygon(t, cut, _pts(cx, cy, r, [(0, -0.25), (0.25, 0.1), (0.3, 0.45), (0, 0.68), (-0.3, 0.45),
                                                (-0.22, 0.05)]))
    pygame.draw.polygon(t, c, _pts(cx, cy, r, [(0, 0.05), (0.14, 0.3), (0, 0.55), (-0.14, 0.3)]))


def _leaf(t, cx, cy, r, c, cut):
    pts = [(math.sin(a) * 0.55 * math.sin(a / 2) ** 0.3, -math.cos(a) * 0.95) for a in [k * math.pi / 20 for k in range(21)]]
    pts += [(-x, y) for x, y in reversed(pts)]
    pygame.draw.polygon(t, c, _pts(cx, cy, r, pts))
    pygame.draw.line(t, cut, (cx, cy - r * 0.85), (cx, cy + r * 1.0), max(2, r // 30))
    for k in range(-3, 4):
        y = cy + k * r * 0.2
        for sx in (-1, 1):
            pygame.draw.line(t, cut, (cx, y), (cx + sx * r * 0.36, y - r * 0.2), max(1, r // 50))


def _heart(t, cx, cy, r, c, cut):
    for sx in (-1, 1):
        pygame.draw.circle(t, c, (cx + sx * r * 0.36, cy - r * 0.3), r * 0.42)
    pygame.draw.polygon(t, c, _pts(cx, cy, r, [(-0.76, -0.18), (0.76, -0.18), (0, 0.85)]))
    pygame.draw.arc(t, cut, (cx - r * 0.62, cy - r * 0.58, r * 0.5, r * 0.5), 1.6, 3.0, max(2, r // 25))
    for k in range(5):   # a little gold leaf hatching
        y = cy + r * (0.05 + k * 0.13)
        w = r * (0.6 - k * 0.12)
        pygame.draw.line(t, cut, (cx - w, y), (cx + w, y), 1)


def _feather(t, cx, cy, r, c, cut):
    spine = [(cx + r * 0.25 * math.sin(k / 20 * 2.2), cy + r * (-0.95 + k / 20 * 1.9)) for k in range(21)]
    for i, (x, y) in enumerate(spine[1:-3]):
        f = math.sin((i + 1) / 18 * math.pi) * 0.5 + 0.1
        for sx in (-1, 1):
            pygame.draw.line(t, c, (x, y), (x + sx * r * f, y - r * 0.16), max(3, r // 18))
    pygame.draw.lines(t, cut, False, spine, max(2, r // 30))
    pygame.draw.lines(t, c, False, spine[-4:], max(3, r // 20))


def _gem(t, cx, cy, r, c, cut, tall):
    if tall:   # sapphire: a teardrop cut
        out = [(0, -0.95), (0.5, -0.35), (0.55, 0.25), (0.3, 0.75), (0, 0.9), (-0.3, 0.75), (-0.55, 0.25), (-0.5, -0.35)]
        pygame.draw.polygon(t, c, _pts(cx, cy, r, out))
        for a, b in (((0, -0.95), (0, 0.9)), ((-0.5, -0.35), (0.3, 0.75)), ((0.5, -0.35), (-0.3, 0.75)),
                     ((-0.55, 0.25), (0.55, 0.25))):
            pygame.draw.line(t, cut, *_pts(cx, cy, r, (a, b)), max(1, r // 45))
    else:      # ruby: a cushion cut
        out = [(-0.45, -0.75), (0.45, -0.75), (0.8, -0.3), (0.8, 0.3), (0.45, 0.75), (-0.45, 0.75), (-0.8, 0.3),
               (-0.8, -0.3)]
        pygame.draw.polygon(t, c, _pts(cx, cy, r, out))
        inner = [(x * 0.5, y * 0.5) for x, y in out]
        pygame.draw.polygon(t, cut, _pts(cx, cy, r, inner), max(1, r // 45))
        for (a, b) in zip(out, inner):
            pygame.draw.line(t, cut, *_pts(cx, cy, r, (a, b)), max(1, r // 45))


def _diamond(t, cx, cy, r, c, cut):
    crown = [(-0.85, -0.25), (-0.45, -0.7), (0.45, -0.7), (0.85, -0.25)]
    pygame.draw.polygon(t, c, _pts(cx, cy, r, crown + [(0, 0.95)]))
    lw = max(1, r // 45)
    pygame.draw.line(t, cut, *_pts(cx, cy, r, ((-0.85, -0.25), (0.85, -0.25))), lw)
    for x in (-0.45, -0.15, 0.15, 0.45):
        pygame.draw.line(t, cut, *_pts(cx, cy, r, ((x, -0.25), (0, 0.95))), lw)
    for a, b in (((-0.45, -0.7), (-0.25, -0.25)), ((0.45, -0.7), (0.25, -0.25)), ((-0.15, -0.7), (0, -0.25)),
                 ((0.15, -0.7), (0, -0.25))):
        pygame.draw.line(t, cut, *_pts(cx, cy, r, (a, b)), lw)


def _pearl(t, cx, cy, r, c, cut):
    _shell(t, cx, cy - r * 0.1, int(r * 0.95), c, cut)   # a pearl resting in front of its open shell
    p = (cx, cy + r * 0.55)
    pygame.draw.circle(t, cut, p, r * 0.34)
    pygame.draw.circle(t, c, p, r * 0.28)
    pygame.draw.circle(t, cut, (p[0] - r * 0.09, p[1] - r * 0.09), r * 0.07)


def _bolt(t, cx, cy, r, c, cut):
    pts = [(0.15, -0.95), (-0.45, 0.1), (-0.05, 0.1), (-0.25, 0.95), (0.5, -0.2), (0.08, -0.2), (0.35, -0.95)]
    pygame.draw.polygon(t, c, _pts(cx, cy, r, pts))
    pygame.draw.lines(t, cut, False, _pts(cx, cy, r, [(0.2, -0.75), (-0.2, 0.0)]), max(1, r // 40))


def _sun(t, cx, cy, r, c, cut):
    for k in range(24):
        a = k * math.pi / 12
        r0, r1, w = r * 0.55, r * (1.0 if k % 2 else 0.82), 0.09
        pygame.draw.polygon(t, c, [(cx + r0 * math.cos(a - w), cy + r0 * math.sin(a - w)),
                                   (cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                                   (cx + r0 * math.cos(a + w), cy + r0 * math.sin(a + w))])
    pygame.draw.circle(t, c, (cx, cy), r * 0.52)
    pygame.draw.circle(t, cut, (cx, cy), r * 0.42, max(2, r // 30))


def _moon(t, cx, cy, r, c, cut):
    pygame.draw.circle(t, c, (cx, cy), r * 0.6)
    pygame.draw.circle(t, (0, 0, 0, 0), (cx + r * 0.28, cy - r * 0.12), r * 0.52)
    rnd = random.Random(5)
    for _ in range(9):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(r * 0.72, r * 0.98)
        _star(t, cx + d * math.cos(a), cy + d * math.sin(a), rnd.choice((4, 6, 8)), c)


def _bar(t, c, a, b, w):
    (x0, y0), (x1, y1) = a, b
    d = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
    pygame.draw.polygon(t, c, [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])


def _x(t, cx, cy, r, c, cut):
    for a, b in (((-0.7, -0.8), (0.7, 0.8)), ((0.7, -0.8), (-0.7, 0.8))):
        _bar(t, c, *_pts(cx, cy, r, (a, b)), r * 0.28)
    for x, y in ((-0.7, -0.8), (0.7, -0.8), (-0.7, 0.8), (0.7, 0.8)):   # antler tips
        pygame.draw.circle(t, c, _pts(cx, cy, r, [(x, y)])[0], r * 0.16)
    pygame.draw.circle(t, cut, (cx, cy), r * 0.12)


def _y(t, cx, cy, r, c, cut):
    _bar(t, c, *_pts(cx, cy, r, ((0, 0), (0, 0.95))), r * 0.26)
    for sx in (-1, 1):   # the arms as wings, feathered at the ends
        _bar(t, c, *_pts(cx, cy, r, ((0, 0.05), (sx * 0.8, -0.8))), r * 0.26)
        for k in range(3):
            _bar(t, c, *_pts(cx, cy, r, ((sx * (0.35 + k * 0.15), -0.35 - k * 0.15),
                                         (sx * (0.75 + k * 0.08), -0.25 - k * 0.2))), r * 0.08)
    pygame.draw.circle(t, cut, (cx, cy + r * 0.05), r * 0.1)


def _sword(t, cx, cy, r, c, cut):
    pygame.draw.polygon(t, c, _pts(cx, cy, r, [(0, -0.98), (0.13, -0.8), (0.13, 0.35), (-0.13, 0.35), (-0.13, -0.8)]))
    _bar(t, c, *_pts(cx, cy, r, ((-0.5, 0.4), (0.5, 0.4))), r * 0.12)
    _bar(t, c, *_pts(cx, cy, r, ((0, 0.4), (0, 0.82))), r * 0.12)
    pygame.draw.circle(t, c, _pts(cx, cy, r, [(0, 0.9)])[0], r * 0.1)
    pygame.draw.line(t, cut, *_pts(cx, cy, r, ((0, -0.8), (0, 0.3))), max(1, r // 40))


def _shield(t, cx, cy, r, c, cut):
    out = [(-0.75, -0.8), (0.75, -0.8), (0.75, 0.0), (0.45, 0.6), (0, 0.95), (-0.45, 0.6), (-0.75, 0.0)]
    pygame.draw.polygon(t, c, _pts(cx, cy, r, out))
    pygame.draw.polygon(t, cut, _pts(cx, cy, r, [(x * 0.8, y * 0.8) for x, y in out]), max(2, r // 30))
    _bar(t, cut, *_pts(cx, cy, r, ((0, -0.6), (0, 0.7))), r * 0.06)
    _bar(t, cut, *_pts(cx, cy, r, ((-0.55, -0.15), (0.55, -0.15))), r * 0.06)


def _orange(t, cx, cy, r, c, cut):
    pygame.draw.circle(t, c, (cx, cy + r * 0.1), r * 0.72)
    rnd = random.Random(3)
    for _ in range(26):   # the peel's pores
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, r * 0.62)
        pygame.draw.circle(t, cut, (cx + d * math.cos(a), cy + r * 0.1 + d * math.sin(a)), max(1, r // 50))
    leaf = [(0, -0.6), (0.25, -0.85), (0.6, -0.9), (0.4, -0.65)]
    pygame.draw.polygon(t, c, _pts(cx, cy, r, leaf))
    pygame.draw.line(t, c, *_pts(cx, cy, r, ((0, -0.6), (0, -0.78))), max(2, r // 30))


def _grapes(t, cx, cy, r, c, cut):
    rows = ((-0.45, 0.0, 0.45), (-0.22, 0.22), (-0.45, 0.0, 0.45), (-0.22, 0.22), (0.0,))
    for i, row in enumerate(rows):
        for x in row:
            p = _pts(cx, cy, r, [(x, -0.35 + i * 0.3)])[0]
            pygame.draw.circle(t, c, p, r * 0.2)
            pygame.draw.circle(t, cut, (p[0] - r * 0.06, p[1] - r * 0.06), max(1, r // 30))
    pygame.draw.line(t, c, *_pts(cx, cy, r, ((0, -0.55), (0.1, -0.9))), max(2, r // 25))
    pygame.draw.polygon(t, c, _pts(cx, cy, r, [(0.05, -0.65), (0.5, -0.95), (0.7, -0.6), (0.35, -0.5)]))


def _mountain(t, cx, cy, r, c, cut):
    pygame.draw.polygon(t, c, _pts(cx, cy, r, [(-0.95, 0.7), (-0.35, -0.35), (-0.1, -0.05), (0.2, -0.8), (0.95, 0.7)]))
    pygame.draw.polygon(t, cut, _pts(cx, cy, r, [(0.2, -0.8), (0.36, -0.45), (0.25, -0.5), (0.12, -0.38), (0.05, -0.5)]))
    for k in range(4):   # hatching down the shaded side
        y = -0.3 + k * 0.25
        pygame.draw.line(t, cut, *_pts(cx, cy, r, ((0.3 + k * 0.08, y), (0.5 + k * 0.1, y + 0.18))), max(1, r // 45))


def _star4(t, cx, cy, r, c, cut):
    _star(t, cx, cy, r * 0.95, c)
    pygame.draw.circle(t, c, (cx, cy), r * 0.62, max(2, r // 30))
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        _star(t, cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a), r * 0.08, c)
    pygame.draw.circle(t, cut, (cx, cy), r * 0.1)


def _shell(t, cx, cy, r, c, cut):
    base = (cx, cy + r * 0.75)
    pts = [base] + [(cx + r * 0.9 * math.cos(math.pi * (1 + k / 24)), cy + r * 0.2 + r * 0.95 * math.sin(math.pi * (1 + k / 24)))
                    for k in range(25)]
    pygame.draw.polygon(t, c, pts)
    for k in range(1, 8):
        a = math.pi * (1 + k / 8)
        pygame.draw.line(t, cut, base, (cx + r * 0.88 * math.cos(a), cy + r * 0.2 + r * 0.92 * math.sin(a)), max(1, r // 40))
    pygame.draw.polygon(t, c, [(cx - r * 0.25, cy + r * 0.62), (cx + r * 0.25, cy + r * 0.62), (cx + r * 0.15, cy + r * 0.9),
                               (cx - r * 0.15, cy + r * 0.9)])


def _seven(t, cx, cy, r, c, cut):
    for k in range(7):   # seven islands as seven stars in a ring, one in the middle
        if k == 6:
            _star(t, cx, cy, r * 0.3, c)
        else:
            a = k * math.pi / 3 - math.pi / 2
            _star(t, cx + r * 0.65 * math.cos(a), cy + r * 0.65 * math.sin(a), r * 0.2, c)
    pygame.draw.circle(t, c, (cx, cy), r * 0.65, max(1, r // 45))


def _wave(t, cx, cy, r, c, cut):
    for row in range(3):
        y0 = cy - r * 0.45 + row * r * 0.42
        pts = [(cx - r + k * r / 20, y0 + r * 0.12 * math.sin(k / 20 * 2 * math.pi * 1.5)) for k in range(41)]
        pygame.draw.lines(t, c, False, pts, max(4, r // 12))
        for k in range(0, 41, 10):   # curling crests
            x, y = pts[k]
            pygame.draw.arc(t, c, (x - r * 0.1, y - r * 0.2, r * 0.2, r * 0.2), 0, math.pi, max(2, r // 30))


_SHAPES = {"flame": _flame, "leaf": _leaf, "heart": _heart, "feather": _feather, "diamond": _diamond, "pearl": _pearl,
           "ruby": lambda *a: _gem(*a, False), "sapphire": lambda *a: _gem(*a, True), "bolt": _bolt, "sun": _sun,
           "moon": _moon, "x": _x, "y": _y, "sword": _sword, "shield": _shield, "orange": _orange, "grapes": _grapes,
           "mountain": _mountain, "star4": _star4, "shell": _shell, "seven": _seven, "wave": _wave}


def orn_rule(surface, x0, x1, y, colour):
    """An ornamental rule: two lines meeting at a diamond, a curl at each end."""
    cx = (x0 + x1) // 2
    pygame.draw.line(surface, colour, (x0 + 10, y), (cx - 12, y), 2)
    pygame.draw.line(surface, colour, (cx + 12, y), (x1 - 10, y), 2)
    pygame.draw.polygon(surface, colour, [(cx, y - 6), (cx + 8, y), (cx, y + 6), (cx - 8, y)])
    pygame.draw.polygon(surface, PARCH, [(cx, y - 2), (cx + 3, y), (cx, y + 2), (cx - 3, y)])
    for x, sx in ((x0, 1), (x1, -1)):
        pygame.draw.arc(surface, colour, pygame.Rect(x - (0 if sx > 0 else 10), y - 10, 10, 10),
                        *((math.pi, 2 * math.pi) if sx > 0 else (math.pi, 2 * math.pi)), 2)
        pygame.draw.circle(surface, colour, (x + sx * 5, y - 5), 2)


def initial(surface, words, x, y, colour, game, size=30):
    """A heading with an illuminated first letter: the letter gilded on a coloured square with a vine."""
    if not words:
        return pygame.Rect(x, y, 0, 0)
    big = caps(game, int(size * 1.5))
    box = pygame.Rect(x, y - 6, int(size * 1.45), int(size * 1.45))
    pygame.draw.rect(surface, colour, box, border_radius=3)
    pygame.draw.rect(surface, GOLD, box, 2, border_radius=3)
    pygame.draw.rect(surface, mix(GOLD, colour, 0.5), box.inflate(-6, -6), 1)
    for cx, cy in (box.topleft, box.topright, box.bottomleft, box.bottomright):
        pygame.draw.circle(surface, GOLD, (cx, cy), 3)
    letter = big.render(words[0], True, (247, 222, 150))
    surface.blit(letter, letter.get_rect(center=(box.centerx, box.centery + 1)))
    rest = text(surface, words[1:], caps(game, size), box.right + 6, y, colour)
    return box.union(rest)


def ruled(surface, x0, x1, y0, y1, step):
    y = y0 + step - 1
    while y < y1:
        pygame.draw.line(surface, RULE, (x0, y), (x1, y))
        y += step


def ribbon(surface, x, y, w, h, colour):
    pygame.draw.polygon(surface, colour, [(x, y), (x + w, y), (x + w, y + h), (x + w // 2, y + h - h // 16), (x, y + h)])
    pygame.draw.line(surface, mix(colour, (0, 0, 0), 0.25), (x + w - 2, y), (x + w - 2, y + h - 2), 2)


def strip(surface, rect, label, words, game, colour):
    """The note along the bottom: who's being guided."""
    sh = rect.move(0, 3)
    pygame.draw.rect(surface, (40, 26, 16), sh, border_radius=6)
    pygame.draw.rect(surface, (239, 224, 189), rect, border_radius=6)
    pygame.draw.rect(surface, BRASS, rect, 2, border_radius=6)
    pygame.draw.rect(surface, mix(BRASS, PARCH, 0.5), rect.inflate(-10, -10), 1, border_radius=4)
    cy = rect.centery
    pygame.draw.circle(surface, colour, (rect.x + 26, cy), 10, 3)
    pygame.draw.circle(surface, colour, (rect.x + 26, cy), 3)
    lf, hf = caps(game, 17), hand(game, 23)
    x = rect.x + 48
    if label:
        x = text(surface, label, lf, x, cy - lf.get_height() // 2, MUTED).right + 10
    from src.ui.slot_list import fit
    text(surface, fit(hf, words, rect.right - 16 - x), hf, x, cy - hf.get_height() // 2 - 1)


# ---------------------------------------------------------------------------------------------------- marks
def box(surface, x, y, ticked, colour=INK):
    pygame.draw.rect(surface, colour, (x, y, 18, 18), 2, border_radius=3)
    if ticked:
        pygame.draw.lines(surface, DONE, False, [(x + 4, y + 9), (x + 8, y + 13), (x + 15, y + 4)], 3)


def dot(surface, cx, cy, state):
    """A chapter's mark: done (green, ticked), now (gold ring), later (an empty ring)."""
    if state == "done":
        pygame.draw.circle(surface, DONE, (cx, cy), 9)
        pygame.draw.lines(surface, PARCH, False, [(cx - 4, cy), (cx - 1, cy + 3), (cx + 4, cy - 3)], 2)
    elif state == "now":
        pygame.draw.circle(surface, GOLD, (cx, cy), 9)
        pygame.draw.circle(surface, PARCH, (cx, cy), 4)
    else:
        pygame.draw.circle(surface, FADED, (cx, cy), 8, 2)


def medal(surface, cx, cy, r, colour, got, dashed=False):
    if got:
        pygame.draw.circle(surface, colour, (cx, cy), r)
        pygame.draw.circle(surface, mix(colour, (0, 0, 0), 0.35), (cx, cy), r, 3)
    elif dashed:
        for k in range(12):
            a0 = k * math.pi / 6
            pygame.draw.arc(surface, colour, (cx - r, cy - r, 2 * r, 2 * r), a0, a0 + math.pi / 10, 3)
    else:
        pygame.draw.circle(surface, colour, (cx, cy), r, 2)


def strike(surface, rect, colour):
    y = rect.y + rect.h // 2 + 1
    pygame.draw.line(surface, colour, (rect.x, y), (rect.right, y), 2)


def stamp(surface, cx, cy, words, game, colour):
    """A rubber stamp (NOW, DONE), a little tilted."""
    f = caps(game, 20)
    tw, th = f.size(words)
    s = pygame.Surface((tw + 26, th + 10), pygame.SRCALPHA)
    pygame.draw.rect(s, colour, s.get_rect(), 3, border_radius=8)
    s.blit(f.render(words, True, colour), (13, 5))
    s = pygame.transform.rotate(s, 8)
    surface.blit(s, s.get_rect(center=(cx, cy)))


def dashed_rect(surface, rect, colour, dash=8):
    for x in range(rect.x, rect.right, dash * 2):
        pygame.draw.line(surface, colour, (x, rect.y), (min(x + dash, rect.right), rect.y), 2)
        pygame.draw.line(surface, colour, (x, rect.bottom - 1), (min(x + dash, rect.right), rect.bottom - 1), 2)
    for y in range(rect.y, rect.bottom, dash * 2):
        pygame.draw.line(surface, colour, (rect.x, y), (rect.x, min(y + dash, rect.bottom)), 2)
        pygame.draw.line(surface, colour, (rect.right - 1, y), (rect.right - 1, min(y + dash, rect.bottom)), 2)


def pin(surface, cx, cy, colour):
    pygame.draw.circle(surface, colour, (cx, cy - 4), 10)
    pygame.draw.polygon(surface, colour, [(cx - 8, cy + 1), (cx + 8, cy + 1), (cx, cy + 15)])
    pygame.draw.circle(surface, PARCH, (cx, cy - 4), 4)


def tag(surface, rect, label, words, game):
    """A reward's luggage tag."""
    pygame.draw.polygon(surface, (233, 207, 134), [(rect.x + 16, rect.y), (rect.right, rect.y), (rect.right, rect.bottom),
                                                   (rect.x + 16, rect.bottom), (rect.x, rect.centery)])
    pygame.draw.circle(surface, PARCH, (rect.x + 14, rect.centery), 4)
    lf, hf = caps(game, 14), hand(game, 23)
    text(surface, label, lf, rect.x + 30, rect.y + 6, (94, 74, 46))
    text(surface, words, hf, rect.x + 30, rect.y + 22)


def card(surface, rect, colour):
    """An index card taped to the page."""
    sh = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(sh, (60, 40, 20, 70), sh.get_rect(), border_radius=4)
    surface.blit(sh, rect.move(2, 5))
    pygame.draw.rect(surface, CARD, rect, border_radius=4)
    pygame.draw.line(surface, (226, 160, 160), (rect.x, rect.y + 60), (rect.right - 1, rect.y + 60), 2)
    tape = pygame.Surface((110, 28), pygame.SRCALPHA)
    tape.fill((230, 215, 160, 215))
    tape = pygame.transform.rotate(tape, 3)
    surface.blit(tape, tape.get_rect(center=(rect.centerx, rect.y)))


# ---------------------------------------------------------------------------------------------------- buttons
class TabButton(Button):
    """A ribbon tab sticking out of the book's right edge; the open one sticks out further."""

    def __init__(self, rect, label, game, callback, colour):
        super().__init__(rect, label, None, callback, autosize=False)
        self.game, self.colour, self.on = game, colour, False

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect.move(10 if self.on else 0, 0)
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        c = self.colour if self.on else mix(self.colour, (40, 30, 20), 0.18 if not hover else 0.05)
        pygame.draw.rect(surface, mix(c, (0, 0, 0), 0.35), r.move(0, 4), border_top_right_radius=12,
                         border_bottom_right_radius=12)
        pygame.draw.rect(surface, c, r, border_top_right_radius=12, border_bottom_right_radius=12)
        pygame.draw.lines(surface, GOLD if self.on or hover else mix(c, GOLD, 0.45), False,   # (gilt stitched round its edge)
                          [(r.x, r.y + 5), (r.right - 12, r.y + 5), (r.right - 6, r.y + 11), (r.right - 6, r.bottom - 12),
                           (r.right - 12, r.bottom - 6), (r.x, r.bottom - 6)], 2 if self.on else 1)
        f = caps(self.game, 22)
        text(surface, self.text.title(), f, r.x + 22, r.centery - f.get_height() // 2, (248, 233, 200))
        n = getattr(self, "news", 0)
        if n:   # (what's waiting on it: src/world/journal_news.py)
            at = (self.rect.x + 14, self.rect.y + 4)
            pygame.draw.circle(surface, (206, 48, 44), at, 13)
            pygame.draw.circle(surface, (255, 246, 226), at, 13, 2)
            nf = caps(self.game, 18)
            w = nf.render(str(n) if n < 10 else "9+", True, (255, 255, 255))
            surface.blit(w, w.get_rect(center=at))


class SealButton(Button):
    """GUIDE ME as a wax seal; GUIDING in gold; COLLECT (a Feat's reward) in green."""

    def __init__(self, rect, game, callback):
        super().__init__(rect, "GUIDE ME", None, callback, autosize=False)
        self.game, self.colour = game, (163, 49, 47)

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        on = self.text == "GUIDING"
        base = (176, 132, 40) if on else (52, 122, 62) if self.text == "COLLECT" else self.colour
        if r.collidepoint(pygame.mouse.get_pos()):
            base = mix(base, (255, 255, 255), 0.12)
        cx, cy, rad = r.centerx, r.centery, r.w // 2
        pygame.draw.circle(surface, mix(base, (0, 0, 0), 0.45), (cx, cy + 4), rad)
        for i in range(rad, 0, -2):
            t = i / rad
            pygame.draw.circle(surface, mix(mix(base, (255, 255, 255), 0.18), mix(base, (0, 0, 0), 0.25), t),
                               (cx - (rad - i) // 5, cy - (rad - i) // 4), i)
        pygame.draw.circle(surface, mix(base, (255, 230, 200), 0.25), (cx, cy), rad - 10, 2)
        f = caps(self.game, 21)
        words = self.text.split(" ") if not on else ["GUIDING"]
        words = [w.title() for w in words]
        y = cy - len(words) * f.get_height() // 2
        for w in words:
            text(surface, w, f, cx, y, (248, 233, 200), align="center")
            y += f.get_height()


class PageButton(Button):
    """A word at the page's foot ("Earlier", "Later") with a little arrow."""

    def __init__(self, rect, label, game, callback, colour, arrow):
        super().__init__(rect, label, None, callback, autosize=False)
        self.game, self.colour, self.arrow = game, colour, arrow

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        c = self.colour if not r.collidepoint(pygame.mouse.get_pos()) else mix(self.colour, (0, 0, 0), 0.3)
        f = caps(self.game, 18)
        tw = f.size(self.text)[0]
        cy = r.centery
        if self.arrow < 0:
            pygame.draw.polygon(surface, c, [(r.x + 4, cy), (r.x + 14, cy - 7), (r.x + 14, cy + 7)])
            text(surface, self.text, f, r.x + 22, cy - f.get_height() // 2, c)
        else:
            pygame.draw.polygon(surface, c, [(r.right - 4, cy), (r.right - 14, cy - 7), (r.right - 14, cy + 7)])
            text(surface, self.text, f, r.right - 22 - tw, cy - f.get_height() // 2, c)


class CloseButton(Button):
    def __init__(self, rect, game, callback):
        super().__init__(rect, "BACK", None, callback, autosize=False)
        self.game = game

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        hover = r.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(surface, (0, 0, 0), r.move(3, 4), border_radius=8)
        pygame.draw.rect(surface, (78, 52, 32) if hover else (36, 26, 22), r, border_radius=8)
        pygame.draw.rect(surface, (232, 196, 110) if hover else BRASS, r, 2, border_radius=8)
        f = caps(self.game, 20)
        text(surface, "Close", f, r.x + 18, r.centery - f.get_height() // 2, PARCH)
        x, y = r.right - 30, r.centery
        pygame.draw.line(surface, PARCH, (x - 7, y - 7), (x + 7, y + 7), 3)
        pygame.draw.line(surface, PARCH, (x + 7, y - 7), (x - 7, y + 7), 3)
