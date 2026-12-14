"""The Journal drawn as a leather notebook (Jordan picked mockup A, 12-13; claude.ai artifact "Journal as a notebook"):
parchment pages in a leather cover (one colour per region), ribbon tabs at the right edge, a wax-seal GUIDE ME.

Fonts: Patrick Hand (the handwriting) and Alegreya SC (the small capitals), both SIL Open Font License, in assets/fonts;
without them the game's own font is used."""

import math
import os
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
def desk(surface):
    surface.fill(WOOD)
    w, h = surface.get_size()
    for x in range(0, w, 90):
        pygame.draw.line(surface, mix(WOOD, (0, 0, 0), 0.12), (x, 0), (x, h), 2)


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


def _quarter(sx, sy):
    a = {(1, 1): math.pi / 2, (-1, 1): 0, (1, -1): math.pi, (-1, -1): 3 * math.pi / 2}[(sx, sy)]
    return a, a + math.pi / 2


def page(surface, rect, left):
    """A parchment page; its shading on the spine side."""
    pygame.draw.rect(surface, PARCH, rect, border_radius=8)
    for i in range(18):
        c = mix(PARCH, (150, 118, 76), (1 - i / 18) ** 2 * 0.45)
        x = rect.right - 1 - i if left else rect.x + i
        pygame.draw.line(surface, c, (x, rect.y + 2), (x, rect.bottom - 3))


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
        f = caps(self.game, 22)
        text(surface, self.text.title(), f, r.x + 22, r.centery - f.get_height() // 2, (248, 233, 200))


class SealButton(Button):
    """GUIDE ME as a wax seal; GUIDING in gold."""

    def __init__(self, rect, game, callback):
        super().__init__(rect, "GUIDE ME", None, callback, autosize=False)
        self.game, self.colour = game, (163, 49, 47)

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        on = self.text == "GUIDING"
        base = (176, 132, 40) if on else self.colour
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
        pygame.draw.rect(surface, (78, 52, 32) if hover else (58, 37, 22), r, border_radius=r.h // 2)
        pygame.draw.rect(surface, (232, 215, 168), r, 2, border_radius=r.h // 2)
        f = caps(self.game, 20)
        text(surface, "Close", f, r.x + 18, r.centery - f.get_height() // 2, PARCH)
        x, y = r.right - 30, r.centery
        pygame.draw.line(surface, PARCH, (x - 7, y - 7), (x + 7, y + 7), 3)
        pygame.draw.line(surface, PARCH, (x + 7, y - 7), (x - 7, y + 7), 3)
