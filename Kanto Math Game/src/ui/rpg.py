"""The Royal RPG kit (Jordan 12-20, style B of three mockups): warm dark leather, gilded double frames with corner gems in
the region's colour, ribbon-banner titles, gold buttons and hint chips. Drawn in code on top of the 11-21 dark theme
(src/ui/theme.py: same Power Clear font, same white text with a dark shadow), so the older screens and these sit together.

Play areas keep the games' own art (badges, sprites, wallpapers); only the chrome comes from here. Everything slow to
draw (textures, gradients) is made once per size and kept in _CACHE."""
import math
import random

import pygame

from src.ui import theme
from src.ui.panels import CommandButton

GOLD = (232, 196, 110)
GOLD_LIGHT = (255, 236, 186)
GOLD_DARK = (120, 86, 40)
BRONZE = (90, 64, 30)
LEATHER = (36, 28, 26)
LEATHER_DARK = (24, 20, 20)
INK = (255, 244, 220)          # text on leather: warm white
INK_DIM = (196, 176, 148)
PARCHMENT = (60, 46, 38)

_CACHE = {}

REGION_COLORS = {"KANTO": (196, 58, 52), "JOHTO": (52, 84, 170), "HOENN": (44, 140, 84),
                 "SINNOH": (110, 78, 168), "UNOVA": (70, 74, 86), "KALOS": (40, 112, 178),
                 "ALOLA": (214, 128, 40), "GALAR": (168, 44, 92), "PALDEA": (200, 82, 44),
                 "ORANGE": (226, 132, 30), "HISUI": (46, 70, 120), "ORRE": (150, 96, 52), "LUMIOSE": (40, 112, 178),
                 "SEVII": (40, 150, 170)}


def region_color(region, default=(150, 112, 60)):
    return REGION_COLORS.get(str(region or "").upper(), default)


# ---------------------------------------------------------------- backgrounds
def _vgrad(size, top, bot):
    s = pygame.Surface(size)
    h = max(1, size[1] - 1)
    for y in range(size[1]):
        k = y / h
        pygame.draw.line(s, [int(top[i] + (bot[i] - top[i]) * k) for i in range(3)], (0, y), (size[0], y))
    return s


def leather_background(surface, accent=None, rect=None):
    """The warm dark backdrop with a faint damask of diamonds and a soft glow of the region's colour at the centre."""
    rect = pygame.Rect(rect or surface.get_rect())
    key = ("bg", rect.size, tuple(accent or ()))
    bg = _CACHE.get(key)
    if bg is None:
        bg = _vgrad(rect.size, (44, 32, 27), (14, 10, 10))
        lay = pygame.Surface(rect.size, pygame.SRCALPHA)
        if accent:
            for r in range(max(rect.size) // 2, 0, -24):
                pygame.draw.ellipse(lay, (*accent, 5), pygame.Rect(0, 0, r * 2.2, r * 1.3).move(rect.w // 2 - r * 1.1, rect.h // 2 - r * 0.65))
        for i in range(0, rect.w + 64, 64):
            for j in range(0, rect.h + 64, 64):
                pygame.draw.polygon(lay, (255, 210, 140, 9), [(i + 32, j), (i + 64, j + 32), (i + 32, j + 64), (i, j + 32)], 1)
                pygame.draw.circle(lay, (255, 210, 140, 12), (i, j), 2)
        # a vignette
        for k in range(12):
            pygame.draw.rect(lay, (0, 0, 0, 10), pygame.Rect(0, 0, rect.w, rect.h).inflate(-k * 16, -k * 10), 10)
        bg.blit(lay, (0, 0))
        _CACHE[key] = bg
    surface.blit(bg, rect.topleft)


# ---------------------------------------------------------------- frames
def corner_gem(surface, x, y, color, r=9):
    pts = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
    pygame.draw.polygon(surface, theme.shade(color, 0.6), pts)
    pygame.draw.polygon(surface, color, [(x, y - r + 3), (x + r - 3, y), (x, y + r - 3), (x - r + 3, y)])
    pygame.draw.polygon(surface, theme.mix(color, (255, 255, 255), 0.6), [(x, y - r + 3), (x + r - 3, y), (x, y)])
    pygame.draw.polygon(surface, GOLD_LIGHT, pts, 1)


def gilded_frame(surface, rect, accent=None, fill=LEATHER, gems=True, radius=10, shadow=True, alpha=None):
    """A gilded double frame: dark bronze rim, a bright gold line, a thin inner line, gems on the corners."""
    rect = pygame.Rect(rect)
    if shadow:
        sh = pygame.Surface((rect.w + 12, rect.h + 12), pygame.SRCALPHA)
        pygame.draw.rect(sh, (0, 0, 0, 120), pygame.Rect(6, 8, rect.w, rect.h), border_radius=radius)
        surface.blit(sh, rect.topleft)
    if fill is not None:
        if alpha is None:
            pygame.draw.rect(surface, fill, rect, border_radius=radius)
        else:
            lay = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(lay, (*fill, alpha), lay.get_rect(), border_radius=radius)
            surface.blit(lay, rect.topleft)
    pygame.draw.rect(surface, GOLD_DARK, rect, 5, border_radius=radius)
    pygame.draw.rect(surface, GOLD, rect.inflate(-4, -4), 2, border_radius=max(0, radius - 1))
    pygame.draw.rect(surface, BRONZE, rect.inflate(-14, -14), 1, border_radius=max(0, radius - 4))
    if gems:
        col = accent or GOLD
        for (x, y) in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
            corner_gem(surface, x + (8 if x == rect.x else -8), y + (8 if y == rect.y else -8), col)


def inset(surface, rect, fill=PARCHMENT, line=(140, 104, 56), radius=6, alpha=None):
    """A recessed parchment-dark panel inside a frame."""
    rect = pygame.Rect(rect)
    if alpha is None:
        pygame.draw.rect(surface, fill, rect, border_radius=radius)
    else:
        lay = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(lay, (*fill, alpha), lay.get_rect(), border_radius=radius)
        surface.blit(lay, rect.topleft)
    pygame.draw.line(surface, (0, 0, 0), (rect.x + radius, rect.y + 1), (rect.right - radius, rect.y + 1), 2)
    pygame.draw.rect(surface, line, rect, 1, border_radius=radius)


def divider(surface, x, y, w, color=GOLD_DARK, gem=None):
    pygame.draw.line(surface, color, (x, y), (x + w, y), 1)
    if gem:
        corner_gem(surface, x + w // 2, y, gem, 5)


def ribbon(surface, cx, y, text, font, accent, min_w=320, h=54):
    """A ribbon banner title centred on cx: the band in the region's colour edged in gold, tails folded behind."""
    tw = font.size(text)[0]
    w = max(min_w, tw + 90)
    band = pygame.Rect(cx - w // 2, y, w, h)
    tail = theme.shade(accent, 0.6)
    for side in (-1, 1):
        x0 = band.x if side < 0 else band.right
        pts = [(x0 + side * 30, band.y + 12), (x0, band.y + 12), (x0, band.bottom + 8), (x0 + side * 30, band.bottom + 8),
               (x0 + side * 16, band.centery + 10)]
        pygame.draw.polygon(surface, tail, pts)
        pygame.draw.polygon(surface, GOLD_DARK, pts, 1)
        pygame.draw.polygon(surface, theme.shade(accent, 0.35), [(x0, band.bottom), (x0 + side * 10, band.bottom + 8), (x0, band.bottom + 8)])
    pygame.draw.rect(surface, accent, band)
    hi = pygame.Surface((w, h // 2), pygame.SRCALPHA)
    hi.fill((255, 255, 255, 26))
    surface.blit(hi, band.topleft)
    pygame.draw.rect(surface, GOLD, band, 2)
    pygame.draw.line(surface, GOLD_DARK, (band.x + 6, band.bottom - 6), (band.right - 6, band.bottom - 6), 1)
    ink_text(surface, text, font, cx, band.centery - 1, align="center")
    return band


def ink_text(surface, text, font, x, cy, align="left", color=INK):
    """Text with the theme's drop shadow, its middle on cy (the pixel font's get_height isn't its drawn height)."""
    if align == "center":
        return theme.shadow_text(surface, text, font, x, cy, color=color, align="center")
    h = font.size(str(text) or " ")[1]
    return theme.shadow_text(surface, text, font, x, cy - h // 2, color=color, align=align)


def gold_text(surface, text, font, x, cy, align="left", color=GOLD):
    return ink_text(surface, text, font, x, cy, align=align, color=color)


# ---------------------------------------------------------------- controls
def pointed(buttons):
    """The button you're on: the keyboard's or controller's highlight, else the one under the pointer; None."""
    kb = getattr(theme.GAME, "keyboard", None)
    if kb and kb.active and kb.focus:
        on = next((b for b in buttons if id(b) == kb.focus[0]), None)
        if on is not None:
            return on
    pos = pygame.mouse.get_pos()
    return next((b for b in buttons if b.rect.collidepoint(pos)), None)


def poke_ball(surface, center, r, color, alpha=40):
    """A faint Poke Ball behind a Pokemon or an item."""
    key = ("ball", r, tuple(color), alpha)
    lay = _CACHE.get(key)
    if lay is None:
        lay = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
        c, w = (*color, alpha), max(3, r // 14)
        pygame.draw.circle(lay, c, (r, r), r, w)
        pygame.draw.line(lay, c, (w, r), (r - r // 3, r), w)
        pygame.draw.line(lay, c, (r + r // 3, r), (2 * r - w, r), w)
        pygame.draw.circle(lay, c, (r, r), r // 3, w)
        pygame.draw.circle(lay, c, (r, r), r // 6)
        _CACHE[key] = lay
    surface.blit(lay, lay.get_rect(center=center))


def stage(surface, rect, color):
    """Where a Pokemon stands: a lit panel in the colour given, a faint Poke Ball behind, its shadow on the floor."""
    inset(surface, rect, fill=theme.mix(color, LEATHER_DARK, 0.76), line=GOLD_DARK)
    r = min(rect.w, rect.h) // 2 - 14
    poke_ball(surface, rect.center, r, GOLD, 30)
    floor = pygame.Surface((int(r * 1.5), int(r * 0.36)), pygame.SRCALPHA)
    pygame.draw.ellipse(floor, (0, 0, 0, 70), floor.get_rect())
    surface.blit(floor, floor.get_rect(center=(rect.centerx, rect.centery + int(r * 0.72))))


def type_color(t, default=(120, 120, 120)):
    from src.states.battle import TrainerBattleState
    return TrainerBattleState.TYPE_COLORS.get(t, default)


def coin(surface, center):
    """The little gold coin beside your money."""
    pygame.draw.circle(surface, GOLD_DARK, center, 13)
    pygame.draw.circle(surface, GOLD, center, 10)
    pygame.draw.circle(surface, GOLD_LIGHT, center, 6, 2)


def entry_box(surface, rect, text, font):
    """A box you type in: a gilded inset with the words and a blinking line."""
    inset(surface, rect, fill=LEATHER_DARK, line=GOLD)
    pygame.draw.rect(surface, GOLD, rect, 2, border_radius=6)
    ink_text(surface, text + ("_" if (pygame.time.get_ticks() // 400) % 2 == 0 else " "), font, rect.x + 22, rect.centery)


def wrapped(surface, text, font, x, y, width, step=26, rows=9, color=INK):
    """Text wrapped to width, its first line's middle at y. Returns the y after it."""
    from src.ui.dialogue import wrap_text
    for row in wrap_text(str(text), font, width)[:rows]:
        ink_text(surface, row, font, x, y, color=color)
        y += step
    return y


class RpgButton(CommandButton):
    """A gilded button: leather plate, gold rim, the region gem on the left; hovered it lights in the region's colour.
    A Button underneath (src/ui/widgets.py), so taps, the keyboard highlight and a controller all work as before."""

    def __init__(self, rect, text, font, callback, accent=GOLD, gem=True, **kw):
        super().__init__(rect, text, font, callback, bg_color=accent, autosize=False, **kw)
        self.accent, self.gem, self.active = accent, gem, False

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        hover = self.callback is not None and r.collidepoint(pygame.mouse.get_pos())
        lit = hover or self.active
        fill = theme.mix(self.accent, LEATHER, 0.45) if lit else LEATHER_DARK
        pygame.draw.rect(surface, (0, 0, 0), r.move(3, 4), border_radius=8)
        pygame.draw.rect(surface, fill, r, border_radius=8)
        if lit:
            hi = pygame.Surface((r.w, r.h // 2), pygame.SRCALPHA)
            hi.fill((255, 255, 255, 22))
            surface.blit(hi, r.topleft)
        pygame.draw.rect(surface, GOLD if lit else GOLD_DARK, r, 2, border_radius=8)
        pygame.draw.rect(surface, BRONZE, r.inflate(-8, -8), 1, border_radius=6)
        x = r.centerx
        room = 40
        if self.icon:
            surface.blit(self.icon, self.icon.get_rect(midleft=(r.x + 10, r.centery)))
            room = self.icon.get_width() + 28
            x = r.centerx + self.icon.get_width() // 2 + 2
        elif self.gem and r.w > 90 and self.font.size(str(self.text))[0] <= r.w - 58:
            corner_gem(surface, r.x + 18, r.centery, self.accent if self.callback else (110, 100, 90), 7)
            x = r.centerx + 9
        col = INK if self.callback is not None else (130, 120, 108)
        f = self.font if self.font.size(str(self.text))[0] <= r.w - room else theme.readable_font(self.font, str(self.text), r.inflate(-room, 0))
        ink_text(surface, str(self.text), f, x, r.centery, align="center", color=col)


def plate(surface, rect, text, font, accent=GOLD, gem=False, active=False):
    """A gilded button's look where the screen reads the tap itself (a plain rect of its own)."""
    key = ("plate", tuple(rect), text, tuple(accent), gem, id(font))
    b = _CACHE.get(key)
    if b is None:
        b = _CACHE[key] = RpgButton(rect, text, font, lambda: None, accent=accent, gem=gem)
    b.active = active
    b.draw(surface)


def message_bar(surface, rect, text, font, accent=None, room=None):
    """The gilded bar along the bottom and its line (smaller if it's too long for room)."""
    gilded_frame(surface, rect, accent, radius=10)
    room = (room or rect.w) - 60
    if font.size(text)[0] > room:
        font = theme.readable_font(font, text, pygame.Rect(0, 0, room, rect.h))
    ink_text(surface, text, font, rect.x + 30, rect.centery)


def page(surface, accent, title, font, min_w=380):
    """A whole page: the leather backdrop and its title on a ribbon at the top."""
    leather_background(surface, accent)
    ribbon(surface, surface.get_width() // 2, 14, title, font, accent, min_w=min_w)


def back_button(game, callback, text="BACK"):
    """A page's BACK, top left."""
    return RpgButton((16, 14, 140, 52), text, game.assets.fonts["label"], callback, accent=here())


def ask_box(surface, rect, title, font, accent):
    """The map dimmed and a gilded box over it, its question at the top (the buttons are the screen's own)."""
    dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    dim.fill((0, 0, 0, 160))
    surface.blit(dim, (0, 0))
    gilded_frame(surface, rect, accent, radius=14)
    gold_text(surface, title, font, rect.centerx, rect.y + 42, align="center", color=GOLD_LIGHT)
    divider(surface, rect.x + 40, rect.y + 70, rect.w - 80, gem=accent)


# ---------------------------------------------------------------- battles (batch 9, 12-20): kept as pictures, drawn every frame
def here():
    """The colour of the region you're in."""
    story = getattr(theme.GAME, "story_manager", None)
    now = pygame.time.get_ticks()
    if story is not None and now >= _CACHE.get("here_until", 0):
        try:
            _CACHE["here"] = region_color(story.get_current_region())
        except Exception:   # (no area yet: the title, a check)
            _CACHE["here"] = region_color(None)
        _CACHE["here_until"] = now + 500
    return _CACHE.get("here") or region_color(None)


def _kept(key, size, paint):
    """The picture paint(surface) makes, made once."""
    if len(_CACHE) > 900:   # (sliding or growing boxes: never without end)
        _CACHE.clear()
    s = _CACHE.get(key)
    if s is None:
        s = pygame.Surface(size, pygame.SRCALPHA)
        paint(s)
        _CACHE[key] = s
    return s


def _shaped(s, pts, top, bot):
    """A polygon filled from top's colour down to bot's."""
    mask = pygame.Surface(s.get_size(), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), pts)
    mask.blit(_vgrad(s.get_size(), top, bot), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    s.blit(mask, (0, 0))


def _round_pts(w, h, c):
    """A box's outline with small cut corners."""
    return [(c, 0), (w - 1 - c, 0), (w - 1, c), (w - 1, h - 1 - c), (w - 1 - c, h - 1), (c, h - 1), (0, h - 1 - c), (0, c)]


def text_box(surface, rect, accent=None, flush=False):
    """The message box: lit leather in a gilded double frame, a gem of the region at each corner. flush: a battle's, set
    right under the field - no shadow over it."""
    rect = pygame.Rect(rect)
    accent = tuple(accent or here())
    big = rect.h >= 80 and rect.w >= 200

    def paint(s):
        w, h = rect.size
        c = 0 if flush else min(10, h // 5)
        pts = _round_pts(w, h, c) if c else [(0, 0), (w - 1, 0), (w - 1, h - 1), (0, h - 1)]
        _shaped(s, pts, (52, 38, 32), (24, 18, 17))
        pygame.draw.polygon(s, GOLD_DARK, pts, 6)
        pygame.draw.polygon(s, GOLD, [(max(2, min(w - 3, x)), max(2, min(h - 3, y))) for x, y in pts], 2)
        if big:
            pygame.draw.rect(s, BRONZE, pygame.Rect(9, 9, w - 18, h - 18), 1)
            for x, y in ((9, 9), (w - 10, 9), (9, h - 10), (w - 10, h - 10)):
                corner_gem(s, x, y, accent, 8)
    if not flush:
        theme._shadow(surface, rect, 10)
    surface.blit(_kept(("tbox", rect.size, accent, flush), rect.size, paint), rect)


def enamel(surface, rect, color, lit=False):
    """A button's plate: enamel of its colour in a gold rim (greys: plain leather); lit, brighter with a pale rim."""
    rect = pygame.Rect(rect)
    color = tuple(int(c) for c in tuple(color)[:3])

    def paint(s):
        w, h = rect.size
        plain = max(color) - min(color) < 45
        base = theme.mix(LEATHER, color, 0.22) if plain else theme.mix(color, LEATHER_DARK, 0.18)
        if lit:
            base = theme.mix(base, (255, 255, 255), 0.16)
        c = max(4, min(10, h // 5))
        pts = _round_pts(w, h, c)
        _shaped(s, pts, theme.mix(base, (255, 255, 255), 0.14), theme.mix(base, (0, 0, 0), 0.38))
        pygame.draw.polygon(s, (30, 20, 12), pts, 5)
        rim = [(max(1, min(w - 2, x)), max(1, min(h - 2, y))) for x, y in pts]
        pygame.draw.polygon(s, GOLD_LIGHT if lit else GOLD, rim, 3 if lit else 2)
        if h >= 40 and w >= 60:
            pygame.draw.polygon(s, theme.mix(base, GOLD, 0.45), [(x + 6, y + 6) for x, y in _round_pts(w - 12, h - 12, max(2, c - 3))], 1)
    theme.alpha_poly(surface, (0, 0, 0), theme.chamfer(rect.move(3, 4), 8), 110)
    surface.blit(_kept(("enamel", rect.size, color, bool(lit)), rect.size, paint), rect)


def pointed_box(surface, rect, slant, accent=None, glow=False):
    """A battle's HP box: lit leather in a gold double frame, one end pointed toward the Pokemon ("right" for the foe's,
    "left" for yours) with the region's gem in the point. glow: a warm ring round it (the one whose turn it is to choose)."""
    rect = pygame.Rect(rect)
    accent = tuple(accent or here())
    m = 12

    def paint(s):
        w, h = rect.size
        cut = min(34, h // 2)
        if slant == "right":
            pts = [(0, 0), (w - cut, 0), (w - 1, h // 2), (w - cut, h - 1), (0, h - 1)]
        else:
            pts = [(cut, 0), (w - 1, 0), (w - 1, h - 1), (cut, h - 1), (0, h // 2)]
        pts = [(x + m, y + m) for x, y in pts]
        pygame.draw.polygon(s, (0, 0, 0, 95), [(x + 5, y + 6) for x, y in pts])
        mx, my = m + w / 2, m + h / 2
        if glow:
            for k, col in ((9, (120, 60, 0, 150)), (7, (255, 176, 32, 255)), (3, (*GOLD_LIGHT, 255))):
                pygame.draw.polygon(s, col, [(mx + (x - mx) * (1 + 2 * k / w), my + (y - my) * (1 + 2 * k / h)) for x, y in pts])
        _shaped(s, pts, (58, 42, 35), (24, 18, 17))
        pygame.draw.polygon(s, GOLD_DARK, pts, 5)
        ins = [(mx + (x - mx) * (1 - 5 / w), my + (y - my) * (1 - 5 / h)) for x, y in pts]
        pygame.draw.polygon(s, GOLD, ins, 2)
        ins = [(mx + (x - mx) * (1 - 16 / w), my + (y - my) * (1 - 14 / h)) for x, y in pts]
        pygame.draw.polygon(s, BRONZE, ins, 1)
        corner_gem(s, m + (w - 17 if slant == "right" else 16), m + h // 2, accent, 8 if h >= 60 else 6)
    size = (rect.w + 2 * m, rect.h + 2 * m)
    surface.blit(_kept(("pbox", rect.size, slant, accent, bool(glow)), size, paint), (rect.x - m, rect.y - m))


def small_box(surface, rect, line=GOLD):
    """A battle's little plate (a raid partner, a gauge, who acts next): leather and one gold line."""
    rect = pygame.Rect(rect)

    def paint(s):
        w, h = rect.size
        pts = _round_pts(w, h, 5)
        _shaped(s, pts, (50, 37, 31), (24, 18, 17))
        pygame.draw.polygon(s, (30, 20, 12), pts, 4)
        pygame.draw.polygon(s, line, [(max(1, min(w - 2, x)), max(1, min(h - 2, y))) for x, y in pts], 2)
    surface.blit(_kept(("sbox", rect.size, tuple(line)), rect.size, paint), rect)


def meter(surface, rect, share, color, ghost=0.0):
    """A bar in a gold rim: its colour up to share, what was just lost (ghost) paler behind it."""
    rect = pygame.Rect(rect)
    pygame.draw.rect(surface, (22, 14, 10), rect.inflate(6, 6), border_radius=5)
    pygame.draw.rect(surface, GOLD, rect.inflate(6, 6), 1, border_radius=5)
    pygame.draw.rect(surface, (74, 60, 52), rect, border_radius=3)
    if ghost > share:
        pygame.draw.rect(surface, (248, 178, 160), (rect.x, rect.y, int(rect.w * ghost), rect.h), border_radius=3)
    if share > 0:
        fill = pygame.Rect(rect.x, rect.y, max(3, int(rect.w * min(1.0, share))), rect.h)
        pygame.draw.rect(surface, theme.shade(color, 0.72), fill, border_radius=3)
        pygame.draw.rect(surface, color, (fill.x, fill.y, fill.w, max(2, fill.h * 2 // 3)), border_radius=3)
        pygame.draw.rect(surface, theme.mix(color, (255, 255, 255), 0.45), (fill.x + 1, fill.y + 1, max(1, fill.w - 2), max(1, fill.h // 5)))


def hint_chips(surface, hints, font, y=None, right=None):
    """Button hints along the bottom right: [(key, words)], each key in a small gold chip."""
    W = surface.get_width()
    y = surface.get_height() - 30 if y is None else y
    x = (W - 20) if right is None else right
    for key, words in reversed(hints):
        ww = font.size(words)[0]
        x -= ww
        ink_text(surface, words, font, x, y, color=INK_DIM)
        kw = font.size(key)[0] + 16
        x -= kw + 8
        chip = pygame.Rect(x, y - 13, kw, 26)
        pygame.draw.rect(surface, LEATHER_DARK, chip, border_radius=6)
        pygame.draw.rect(surface, GOLD, chip, 1, border_radius=6)
        gold_text(surface, key, font, chip.centerx, chip.centery, align="center", color=GOLD_LIGHT)
        x -= 22


def region_tabs(surface, regions, current, font, y, x0=None, x1=None, colors=None):
    """A row of small gilded tabs, one per region; the current one raised in its colour. Returns [(region, rect)]."""
    W = surface.get_width()
    x0 = 150 if x0 is None else x0
    x1 = W - 150 if x1 is None else x1
    if not regions:
        return []
    widths = [font.size(r)[0] + 26 for r in regions]
    gap = 6
    total = sum(widths) + gap * (len(widths) - 1)
    if total > x1 - x0:   # too many: shrink evenly
        k = (x1 - x0 - gap * (len(widths) - 1)) / sum(widths)
        widths = [int(w * k) for w in widths]
        total = sum(widths) + gap * (len(widths) - 1)
    x = (x0 + x1 - total) // 2
    out = []
    for r, w in zip(regions, widths):
        on = r == current
        col = (colors or {}).get(r) or region_color(r)
        rect = pygame.Rect(x, y - (4 if on else 0), w, 32 + (4 if on else 0))
        pygame.draw.rect(surface, col if on else LEATHER_DARK, rect, border_top_left_radius=8, border_top_right_radius=8)
        pygame.draw.rect(surface, GOLD if on else GOLD_DARK, rect, 2 if on else 1, border_top_left_radius=8, border_top_right_radius=8)
        if not on:
            pygame.draw.line(surface, col, (rect.x + 6, rect.bottom - 3), (rect.right - 6, rect.bottom - 3), 2)
        label = r
        f = font
        while f.size(label)[0] > w - 8 and len(label) > 3:
            label = label[:-1]
        ink_text(surface, label, f, rect.centerx, rect.centery, align="center",
                 color=INK if on else INK_DIM)
        out.append((r, rect))
        x += w + gap
    return out


def shine(surface, center, radius, color=GOLD, t=None):
    """A soft glow behind an earned badge, gently pulsing."""
    t = pygame.time.get_ticks() if t is None else t
    k = 0.75 + 0.25 * math.sin(t / 420.0 + center[0] * 0.05)
    lay = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 4, -4):
        pygame.draw.circle(lay, (*color, int(14 * k)), (radius, radius), r)
    surface.blit(lay, (center[0] - radius, center[1] - radius))


def sparkle(surface, x, y, s, color=GOLD_LIGHT):
    pygame.draw.line(surface, color, (x - s, y), (x + s, y), 1)
    pygame.draw.line(surface, color, (x, y - s), (x, y + s), 1)
    pygame.draw.line(surface, color, (x - s // 2, y - s // 2), (x + s // 2, y + s // 2), 1)
    pygame.draw.line(surface, color, (x - s // 2, y + s // 2), (x + s // 2, y - s // 2), 1)


# ---------------------------------------------------------------- materials (the badge cases' insides)
def material(size, kind, base, seed=7):
    """A texture the size given: velvet, wood, steel, crystal, silk, canvas, stone, sand, paper, carbon. Made once."""
    key = ("mat", tuple(size), kind, tuple(base), seed)
    s = _CACHE.get(key)
    if s is not None:
        return s
    w, h = size
    rnd = random.Random(seed)
    s = _vgrad(size, theme.mix(base, (255, 255, 255), 0.08), theme.shade(base, 0.7))
    lay = pygame.Surface(size, pygame.SRCALPHA)
    if kind == "velvet":
        for _ in range(w * h // 90):
            x, y = rnd.randrange(w), rnd.randrange(h)
            lay.set_at((x, y), (255, 255, 255, rnd.randrange(6, 18)) if rnd.random() < .5 else (0, 0, 0, rnd.randrange(10, 30)))
    elif kind == "wood":
        y = 0
        while y < h:
            amp, per = rnd.uniform(2, 6), rnd.uniform(90, 220)
            col = (0, 0, 0, rnd.randrange(16, 40)) if rnd.random() < .7 else (255, 220, 170, rnd.randrange(8, 18))
            pts = [(x, y + amp * math.sin(x / per + y)) for x in range(0, w + 8, 8)]
            pygame.draw.lines(lay, col, False, pts, rnd.choice((1, 1, 2)))
            y += rnd.randrange(4, 11)
    elif kind == "steel":
        for y in range(0, h, 2):
            pygame.draw.line(lay, (255, 255, 255, rnd.randrange(0, 12)), (0, y), (w, y))
        for x in range(30, w, 120):   # rivets on the rim
            for yy in (10, h - 10):
                pygame.draw.circle(lay, (0, 0, 0, 90), (x + 1, yy + 1), 4)
                pygame.draw.circle(lay, (220, 225, 235, 120), (x, yy), 4)
    elif kind == "crystal":
        for _ in range(26):
            cx, cy, r = rnd.randrange(w), rnd.randrange(h), rnd.randrange(40, 160)
            pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [rnd.uniform(0, 6.28) for _ in range(3)]]
            pygame.draw.polygon(lay, (255, 255, 255, rnd.randrange(6, 16)), pts)
            pygame.draw.polygon(lay, (255, 255, 255, 22), pts, 1)
    elif kind == "silk":
        for x in range(-h, w, 14):
            pygame.draw.line(lay, (255, 255, 255, 10), (x, 0), (x + h, h), 3)
        for y in range(0, h, 40):
            pts = [(x, y + 8 * math.sin(x / 50.0)) for x in range(0, w + 10, 10)]
            pygame.draw.lines(lay, (255, 240, 220, 14), False, pts, 2)
    elif kind == "canvas":
        for x in range(0, w, 4):
            pygame.draw.line(lay, (0, 0, 0, 14), (x, 0), (x, h))
        for y in range(0, h, 4):
            pygame.draw.line(lay, (255, 255, 255, 10), (0, y), (w, y))
        for x in range(10, w - 10, 14):   # stitched rim
            for yy in (10, h - 12):
                pygame.draw.line(lay, (255, 240, 210, 80), (x, yy), (x + 7, yy), 2)
    elif kind == "stone":
        for _ in range(60):
            x, y = rnd.randrange(w), rnd.randrange(h)
            pts = [(x, y)]
            for _ in range(rnd.randrange(2, 6)):
                x += rnd.randrange(-30, 31); y += rnd.randrange(-30, 31)
                pts.append((x, y))
            pygame.draw.lines(lay, (0, 0, 0, 40), False, pts, 1)
        for _ in range(w * h // 120):
            lay.set_at((rnd.randrange(w), rnd.randrange(h)), (255, 255, 255, 14))
    elif kind == "sand":
        for _ in range(w * h // 40):
            lay.set_at((rnd.randrange(w), rnd.randrange(h)), (255, 250, 220, rnd.randrange(10, 40)) if rnd.random() < .6 else (90, 60, 30, 30))
        for y in range(20, h, 46):
            pts = [(x, y + 6 * math.sin(x / 70.0 + y)) for x in range(0, w + 10, 10)]
            pygame.draw.lines(lay, (255, 255, 255, 24), False, pts, 2)
    elif kind == "paper":
        for _ in range(w * h // 60):
            lay.set_at((rnd.randrange(w), rnd.randrange(h)), (90, 70, 40, rnd.randrange(8, 24)))
        for y in range(36, h, 36):
            pygame.draw.line(lay, (90, 70, 40, 22), (16, y), (w - 16, y))
    elif kind == "carbon":
        for y in range(0, h, 6):
            for x in range(0, w, 6):
                if (x // 6 + y // 6) % 2:
                    pygame.draw.rect(lay, (255, 255, 255, 8), (x, y, 6, 3))
                else:
                    pygame.draw.rect(lay, (255, 255, 255, 8), (x, y + 3, 6, 3))
    s.blit(lay, (0, 0))
    _CACHE[key] = s
    return s


def shape_points(kind, center, r):
    """A pocket's outline: circle (None), hex, diamond, octagon, shield, star, shell."""
    cx, cy = center
    if kind == "hex":
        return [(cx + r * math.cos(math.pi / 6 + k * math.pi / 3), cy + r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    if kind == "diamond":
        return [(cx, cy - r * 1.08), (cx + r * 0.9, cy), (cx, cy + r * 1.08), (cx - r * 0.9, cy)]
    if kind == "octagon":
        return [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    if kind == "shield":
        return [(cx - r, cy - r * 0.85), (cx + r, cy - r * 0.85), (cx + r, cy + r * 0.1), (cx, cy + r * 1.05), (cx - r, cy + r * 0.1)]
    if kind == "square":
        return [(cx - r * .88, cy - r * .88), (cx + r * .88, cy - r * .88), (cx + r * .88, cy + r * .88), (cx - r * .88, cy + r * .88)]
    if kind == "star":
        return [(cx + (r if k % 2 == 0 else r * 0.5) * math.sin(math.pi * k / 5),
                 cy - (r if k % 2 == 0 else r * 0.5) * math.cos(math.pi * k / 5)) for k in range(10)]
    return None


def pocket(surface, kind, center, r, lining, rim, earned, accent):
    """A recessed pocket in a case: dark lining, a gold (earned) or bronze rim; the shape by kind."""
    pts = shape_points(kind, center, r)
    deep = theme.shade(lining, 0.55)
    if pts is None:
        pygame.draw.circle(surface, (0, 0, 0), (center[0] + 2, center[1] + 3), r)
        pygame.draw.circle(surface, deep, center, r)
        pygame.draw.circle(surface, lining, (center[0], center[1] + 2), r - 5)
        pygame.draw.circle(surface, rim if earned else theme.shade(rim, 0.5), center, r, 3 if earned else 2)
        if earned:
            pygame.draw.circle(surface, theme.mix(accent, (255, 255, 255), 0.4), center, r + 4, 1)
        return
    pygame.draw.polygon(surface, (0, 0, 0), [(x + 2, y + 3) for x, y in pts])
    pygame.draw.polygon(surface, deep, pts)
    inner = shape_points(kind, (center[0], center[1] + 2), r - 5)
    pygame.draw.polygon(surface, lining, inner)
    pygame.draw.polygon(surface, rim if earned else theme.shade(rim, 0.5), pts, 3 if earned else 2)
    if earned:
        pygame.draw.polygon(surface, theme.mix(accent, (255, 255, 255), 0.4), shape_points(kind, center, r + 4), 1)
