"""The Royal RPG look for the Game Corner and the town's counters (UI polish batch 11, Jordan 12-20): the frame of a page
(title, purse, message), prize cards and the side panel that tells what one is, a slot machine's cabinet, reels, STOP
buttons and pay table, and a Game Corner's round chips. Built from src/ui/rpg.py; the games' own pictures go inside."""
import pygame

from src.ui import rpg, theme

FELT = (26, 92, 58)
CREAM = (250, 246, 234)


# ---------------------------------------------------------------- pages
def fit(font_list, text, room):
    """The first of the fonts the words fit in, else the last."""
    return next((f for f in font_list if f.size(str(text))[0] <= room), font_list[-1])


def purse(surface, words, fonts, right=None, coin=True):
    """What you have to spend, top right. Returns its box."""
    f = fonts["button"] if fonts["button"].size(words)[0] <= 250 else fonts["label"]
    box = pygame.Rect(0, 18, f.size(words)[0] + (64 if coin else 36), 46)
    box.right = (right or surface.get_width()) - 24
    rpg.inset(surface, box, fill=rpg.LEATHER_DARK, line=rpg.GOLD)
    if coin:
        rpg.coin(surface, (box.x + 26, box.centery))
    rpg.gold_text(surface, words, f, box.right - 16, box.centery, align="right", color=rpg.GOLD_LIGHT)
    return box


def page(surface, title, fonts, accent, words=None, coin=True):
    """The leather, the ribbon with the page's name, your purse."""
    rpg.leather_background(surface, accent)
    rpg.ribbon(surface, surface.get_width() // 2, 12, title, fit((fonts["button"], fonts["label"]), title, 520), accent, min_w=320, h=50)
    if words:
        purse(surface, words, fonts, coin=coin)


def message(surface, text, fonts, accent):
    """The line along the bottom."""
    rpg.message_bar(surface, pygame.Rect(16, surface.get_height() - 78, surface.get_width() - 32, 66), text, fonts["s_med"], accent)


def price(surface, words, font, cx, cy, color=rpg.GOLD, coin=False):
    """A price centred on cx, a small coin before it when it's paid in coins."""
    w = font.size(words)[0] + (22 if coin else 0)
    x = cx - w // 2
    if coin:
        pygame.draw.circle(surface, rpg.GOLD_DARK, (x + 8, cy), 9)
        pygame.draw.circle(surface, rpg.GOLD, (x + 8, cy), 7)
        pygame.draw.circle(surface, rpg.GOLD_LIGHT, (x + 8, cy), 4, 1)
        x += 22
    rpg.gold_text(surface, words, font, x, cy, color=color)


def tile(surface, rect, accent, on=False, dim=False):
    """A card on a counter: leather with a gold line; the one you're on is lit in the accent."""
    fill = theme.mix(accent, rpg.LEATHER, 0.55) if on else rpg.LEATHER_DARK if dim else rpg.LEATHER
    rpg.inset(surface, rect, fill=fill, line=rpg.GOLD if on else rpg.GOLD_DARK)
    if on:
        pygame.draw.rect(surface, rpg.GOLD, rect, 2, border_radius=6)


def prize_card(surface, rect, img, name, cost, fonts, accent, on=False, enough=True, coin=False):
    """A prize: its picture, its name, what it costs (dim red when you can't pay)."""
    tile(surface, rect, accent, on)
    tall = rect.h - 58
    if img is not None:
        rpg.poke_ball(surface, (rect.centerx, rect.y + 6 + tall // 2), max(18, tall // 2 - 2), rpg.GOLD, 26)
        surface.blit(img, img.get_rect(center=(rect.centerx, rect.y + 6 + tall // 2)))
    rpg.ink_text(surface, name, fit((fonts["label"], fonts["caption"]), name, rect.w - 16), rect.centerx, rect.bottom - 40, align="center")
    price(surface, cost, fonts["caption"], rect.centerx, rect.bottom - 17, color=rpg.GOLD if enough else (214, 120, 100), coin=coin)


def side_panel(surface, rect, accent, img, name, lines, text, fonts):
    """The side of a counter: the prize you're on, large, what it costs and what it does. Returns the y under the words."""
    rpg.gilded_frame(surface, rect, accent)
    spot = pygame.Rect(rect.x + 22, rect.y + 22, rect.w - 44, 164)
    rpg.inset(surface, spot, fill=theme.mix(accent, rpg.LEATHER_DARK, 0.82), line=rpg.GOLD_DARK)
    rpg.poke_ball(surface, spot.center, 70, rpg.GOLD, 34)
    if img is not None:
        rpg.shine(surface, spot.center, 66, accent)
        surface.blit(img, img.get_rect(center=spot.center))
    rpg.gold_text(surface, name, fit((fonts["s_med"], fonts["label"], fonts["caption"]), name, rect.w - 40), rect.centerx, spot.bottom + 30,
                  align="center", color=rpg.GOLD_LIGHT)
    y = spot.bottom + 60
    for words, color in lines:
        rpg.ink_text(surface, words, fonts["label"], rect.centerx, y, align="center", color=color)
        y += 28
    rpg.divider(surface, rect.x + 36, y, rect.w - 72, gem=accent)
    if text:
        y = rpg.wrapped(surface, text, fonts["caption"], rect.x + 26, y + 28, rect.w - 52, step=24, rows=max(1, (rect.bottom - y - 40) // 24))
    return y


# ---------------------------------------------------------------- machines
def cabinet(surface, rect, color):
    """A machine's body: enamel of its colour, a gold double rim, gems at the corners."""
    rect = pygame.Rect(rect)

    def paint(s):
        w, h = rect.size
        pts = rpg._round_pts(w, h, 22)
        rpg._shaped(s, pts, theme.mix(color, (255, 255, 255), 0.10), theme.mix(color, (0, 0, 0), 0.48))
        for x in range(-h, w, 46):   # (a faint sheen across the enamel)
            pygame.draw.line(s, (*theme.mix(color, (255, 255, 255), 0.2), 255), (x, h - 24), (x + h - 48, 24), 1)
        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(mask, (255, 255, 255, 255), pts)
        s.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        pygame.draw.polygon(s, rpg.GOLD_DARK, pts, 9)
        pygame.draw.polygon(s, rpg.GOLD, [(max(3, min(w - 4, x)), max(3, min(h - 4, y))) for x, y in pts], 3)
        pygame.draw.polygon(s, rpg.GOLD_DARK, [(x + 13, y + 13) for x, y in rpg._round_pts(w - 26, h - 26, 16)], 1)
        for x, y in ((20, 20), (w - 21, 20), (20, h - 21), (w - 21, h - 21)):
            rpg.corner_gem(s, x, y, rpg.here(), 10)
    surface.blit(rpg._kept(("cabinet", rect.size, tuple(color), rpg.here()), rect.size, paint), rect)


def reel_glass(surface, rect):
    """Over a reel's marks: the drum's shade at the top and bottom, the lit middle line, a gold rim."""
    rect = pygame.Rect(rect)

    def paint(s):
        w, h = rect.size
        for y in range(h):
            k = abs(y - h / 2) / (h / 2)
            pygame.draw.line(s, (30, 18, 10, int(150 * k ** 3)), (0, y), (w, y))
        pygame.draw.rect(s, rpg.BRONZE, s.get_rect(), 6, border_radius=6)
        pygame.draw.rect(s, rpg.GOLD, s.get_rect().inflate(-2, -2), 2, border_radius=6)
    surface.blit(rpg._kept(("reel", rect.size), rect.size, paint), rect)


def reel_bed(surface, rects, r=16):
    """The dark well the reels sit in."""
    bed = rects[0].unionall(rects[1:]).inflate(2 * r, 2 * r)
    pygame.draw.rect(surface, (18, 12, 14), bed, border_radius=12)
    pygame.draw.rect(surface, rpg.GOLD, bed, 2, border_radius=12)
    return bed


def win_line(surface, pts, color=(255, 214, 84)):
    """A pay line lit over the reels."""
    pygame.draw.lines(surface, (120, 40, 10), False, pts, 9)
    pygame.draw.lines(surface, color, False, pts, 4)
    for x, y in (pts[0], pts[-1]):
        rpg.corner_gem(surface, int(x), int(y), (230, 70, 50), 9)


def stop_button(surface, center, lit, fonts, r=33, word="STOP"):
    """The round STOP under a reel: red enamel in a gold ring, lit while its reel turns."""
    col = (214, 48, 44) if lit else (96, 44, 46)
    pygame.draw.circle(surface, (0, 0, 0), (center[0] + 2, center[1] + 4), r + 3)
    pygame.draw.circle(surface, rpg.GOLD_DARK, center, r + 3)
    pygame.draw.circle(surface, rpg.GOLD if lit else rpg.BRONZE, center, r + 1, 3)
    pygame.draw.circle(surface, theme.shade(col, 0.7), center, r - 2)
    pygame.draw.circle(surface, col, (center[0], center[1] - 2), r - 5)
    if lit:
        pygame.draw.circle(surface, theme.mix(col, (255, 255, 255), 0.35), (center[0], center[1] - 2), r - 5, 2)
    rpg.ink_text(surface, word, fonts["caption"], center[0], center[1] - 1, align="center", color=rpg.INK if lit else rpg.INK_DIM)


def pay_table(surface, rect, rows, fonts, accent, title="WINS"):
    """A gilded card of what the marks pay: rows of ([pictures], words); a None picture leaves a dash."""
    rect = pygame.Rect(rect)
    rpg.gilded_frame(surface, rect, accent)
    rpg.gold_text(surface, title, fonts["label"], rect.centerx, rect.y + 28, align="center", color=rpg.GOLD_LIGHT)
    rpg.divider(surface, rect.x + 24, rect.y + 48, rect.w - 48, gem=accent)
    step = min(50, (rect.h - 70) // max(1, len(rows)))
    for i, (pics, words) in enumerate(rows):
        y = rect.y + 60 + i * step + step // 2
        if i % 2 == 0:
            lay = pygame.Surface((rect.w - 28, step), pygame.SRCALPHA)
            lay.fill((255, 220, 150, 12))
            surface.blit(lay, (rect.x + 14, y - step // 2))
        x = rect.x + 26
        for p in pics:
            if p is None:
                pygame.draw.line(surface, rpg.BRONZE, (x + 10, y), (x + 26, y), 3)
            else:
                surface.blit(p, p.get_rect(center=(x + 18, y)))
            x += 40
        rpg.gold_text(surface, words, fonts["label"], rect.right - 26, y, align="right", color=rpg.GOLD_LIGHT)


def small_pic(img, size=34):
    """A mark's picture for the pay table."""
    if img is None:
        return None
    k = size / max(img.get_size())
    return pygame.transform.smoothscale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))


def side_bar(surface, rect, title, value, fonts):
    """A small gilded box in a machine's margin: a word and a number."""
    rpg.gilded_frame(surface, rect, None, gems=False)
    rpg.gold_text(surface, title, fonts["caption"], rect.centerx, rect.y + 26, align="center")
    f = fit((fonts["button"], fonts["s_med"], fonts["label"]), value, rect.w - 20)
    rpg.ink_text(surface, value, f, rect.centerx, rect.y + 62, align="center")


# ---------------------------------------------------------------- the card table
CHIP = {1: (206, 206, 214), 5: (196, 52, 48), 10: (48, 92, 190), 25: (40, 140, 84), 100: (40, 36, 48)}


def chip(surface, center, r, color):
    """A round chip: its colour, eight pale notches on the rim, a gold ring."""
    key = ("chip", r, tuple(color))
    size = (2 * r + 6, 2 * r + 6)

    def paint(s):
        import math
        c = (r + 2, r + 2)
        pygame.draw.circle(s, (0, 0, 0, 120), (c[0] + 2, c[1] + 3), r)
        pygame.draw.circle(s, theme.shade(color, 0.6), c, r)
        pygame.draw.circle(s, color, c, r - 1)
        for k in range(8):
            a = math.pi * k / 4
            p = [(c[0] + q * math.cos(a + d), c[1] + q * math.sin(a + d)) for q, d in ((r - 1, -0.16), (r - 1, 0.16), (r * 0.74, 0.18), (r * 0.74, -0.18))]
            pygame.draw.polygon(s, CREAM, p)
        pygame.draw.circle(s, rpg.GOLD, c, int(r * 0.68), max(1, r // 10))
        pygame.draw.circle(s, theme.shade(color, 0.8), c, int(r * 0.56))
        pygame.draw.circle(s, (24, 16, 12), c, r, 1)
    pic = rpg._kept(key, size, paint)
    surface.blit(pic, (center[0] - r - 2, center[1] - r - 2))


def chip_pile(surface, x, y, n, r=18):
    """A bet as piles of chips, the dearest first."""
    for worth in sorted(CHIP, reverse=True):
        count, n = divmod(n, worth)
        if not count:
            continue
        for k in range(min(count, 8)):
            chip(surface, (x, y - k * 6), r, CHIP[worth])
        x += 2 * r + 8


def felt(surface, rect, color=FELT):
    """A card table: green felt in a gilded wooden rail."""
    rect = pygame.Rect(rect)

    def paint(s):
        w, h = rect.size
        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=40)
        wood = rpg.material((w, h), "wood", (92, 54, 30)).convert_alpha()
        wood.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        s.blit(wood, (0, 0))
        pygame.draw.rect(s, rpg.GOLD, s.get_rect(), 3, border_radius=40)
        inner = s.get_rect().inflate(-40, -40)
        m2 = pygame.Surface(inner.size, pygame.SRCALPHA)
        pygame.draw.rect(m2, (255, 255, 255, 255), m2.get_rect(), border_radius=26)
        cloth = rpg.material(inner.size, "velvet", color).convert_alpha()
        cloth.blit(m2, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        s.blit(cloth, inner)
        pygame.draw.rect(s, (12, 30, 20), inner, 4, border_radius=26)
        pygame.draw.rect(s, rpg.GOLD_DARK, inner.inflate(6, 6), 2, border_radius=28)
        pygame.draw.rect(s, (*rpg.GOLD, 90), inner.inflate(-22, -22), 1, border_radius=18)
    pygame.draw.rect(surface, (0, 0, 0), rect.move(0, 8), border_radius=40)
    surface.blit(rpg._kept(("felt", rect.size, tuple(color)), rect.size, paint), rect)


def card_back(surface, rect, accent):
    """A face-down playing card: the region's colour, a gold Poke Ball."""
    pygame.draw.rect(surface, CREAM, rect, border_radius=12)
    inner = pygame.Rect(rect).inflate(-12, -12)
    pygame.draw.rect(surface, theme.shade(accent, 0.8), inner, border_radius=8)
    for d in range(-inner.h, inner.w, 16):
        a, b = max(0, d), min(inner.w, d + inner.h)
        pygame.draw.line(surface, accent, (inner.x + a, inner.y + a - d), (inner.x + b - 1, inner.y + b - d - 1), 2)
    pygame.draw.rect(surface, rpg.GOLD, inner, 2, border_radius=8)
    pygame.draw.circle(surface, theme.shade(accent, 0.6), inner.center, 30)
    rpg.poke_ball(surface, inner.center, 28, rpg.GOLD_LIGHT, 230)
    pygame.draw.rect(surface, (60, 44, 34), rect, 2, border_radius=12)


def medallion(surface, center, text, fonts, r=44):
    """A round gold-rimmed number: a hand's total."""
    pygame.draw.circle(surface, (0, 0, 0), (center[0] + 2, center[1] + 4), r)
    pygame.draw.circle(surface, rpg.LEATHER_DARK, center, r)
    pygame.draw.circle(surface, rpg.GOLD_DARK, center, r, 6)
    pygame.draw.circle(surface, rpg.GOLD, center, r - 1, 2)
    pygame.draw.circle(surface, rpg.BRONZE, center, r - 9, 1)
    rpg.ink_text(surface, text, fit((fonts["big"], fonts["button"], fonts["s_med"]), text, int(r * 1.45)), center[0], center[1], align="center")


class PicButton(rpg.RpgButton):
    """A larger gilded button with a picture at the left, its name, and a quieter second line."""

    def __init__(self, rect, text, sub, font, small, callback, accent=rpg.GOLD, pic=None, **kw):
        super().__init__(rect, text, font, callback, accent=accent, gem=False, **kw)
        self.sub, self.small, self.pic = sub, small, pic

    def draw(self, surface):
        if not self.visible:
            return
        r, on = self.rect, self.callback is not None
        lit = on and (r.collidepoint(pygame.mouse.get_pos()) or self.active)
        pygame.draw.rect(surface, (0, 0, 0), r.move(3, 4), border_radius=8)
        pygame.draw.rect(surface, theme.mix(self.accent, rpg.LEATHER, 0.45) if lit else rpg.LEATHER if on else rpg.LEATHER_DARK, r, border_radius=8)
        pygame.draw.rect(surface, rpg.GOLD if lit else rpg.GOLD_DARK, r, 2, border_radius=8)
        pygame.draw.rect(surface, rpg.BRONZE, r.inflate(-8, -8), 1, border_radius=6)
        x = r.x + 20
        if self.pic is not None:
            spot = pygame.Rect(r.x + 8, r.y + 8, r.h - 16, r.h - 16)
            pygame.draw.rect(surface, theme.mix(self.accent, rpg.LEATHER_DARK, 0.7 if on else 1.0), spot, border_radius=6)
            pygame.draw.rect(surface, rpg.GOLD_DARK, spot, 1, border_radius=6)
            p = self.pic() if callable(self.pic) else self.pic
            if p is not None:
                if not on:
                    p = p.copy()
                    p.set_alpha(90)
                surface.blit(p, p.get_rect(center=spot.center))
            x = spot.right + 14
        room = r.right - x - 12
        ink = rpg.INK if on else (130, 120, 108)
        up = 14 if self.sub else 0
        rpg.ink_text(surface, self.text, fit((self.font, self.small), self.text, room), x, r.centery - up, color=ink)
        if self.sub:
            rpg.ink_text(surface, self.sub, self.small, x, r.centery + 16, color=rpg.INK_DIM if on else (110, 100, 90))
