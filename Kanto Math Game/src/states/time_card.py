"""A time-skip title card (Orre canon gaps G5, Jordan's cards 12-13: "FIVE YEARS LATER" as an animated card, per the scenes
rule - Jordan 11-19, "all scenes should be animated"). Used by src/world/orre_skip.py.

The screen fades to night over a desert horizon; the sun rises and sets once for every year that passes (a counter ticks
up under it), then the title types out letter by letter and a subtitle fades in. A tap finishes what's playing; once
it's all shown, a tap fades the card out and calls then()."""
import math
import os

import pygame

from src.states.base import GameState
from src.ui import rpg, theme

FADE_MS = 600
YEAR_MS = 700      # (one sunrise to sunset)
TYPE_MS = 70       # (each letter of the title)
SUB_MS = 700       # (the subtitle fading in)
OUT_MS = 500


LIGHTS = ("_night", "_eve", "")
_DESERT = {}
GROUND = 163   # (the horizon, in the picture's pixels: a third of the screen's)


def desert(size):
    """Orre's own desert (its battle pictures: rocks on the horizon, sand in front) by night, at dusk and by day: (sky, land) of each."""
    if size not in _DESERT:
        out = []
        for n in LIGHTS:
            pic = pygame.image.load(os.path.join("assets", "graphics", "battle_bg", "ORRE", f"sand{n}.png")).convert()
            w, h = 427, 240
            land = pygame.Surface((w, h), pygame.SRCALPHA)
            land.blit(pic, (0, GROUND - 131), (40, 0, w, 131))
            for x in (0, 240):   # (its sand from the left, where the battle's platforms aren't)
                land.blit(pic, (x, GROUND), (0, 134, 240, h - GROUND))
            sky = pygame.Surface((w, h))
            top, low = pic.get_at((511, 2))[:3], pic.get_at((511, 96))[:3]
            for y in range(h):
                pygame.draw.line(sky, theme.mix(top, low, min(1, y / GROUND)), (0, y), (w, y))
            out.append((sky, land))
        day = out[2][1].copy()
        for y in range(GROUND):   # (where it's sky by day, the land lets the sun through)
            for x in range(427):
                r, g, b = day.get_at((x, y))[:3]
                if y < GROUND - 131 or b > r + 24:
                    for _s, land in out:
                        land.set_at((x, y), (0, 0, 0, 0))
        _DESERT[size] = [(pygame.transform.scale(a, size), pygame.transform.scale(b, size).convert_alpha()) for a, b in out]
    return _DESERT[size]


class TimeCardState(GameState):
    def __init__(self, game, title, then, years=5, subtitle=""):
        super().__init__(game)
        self.title, self.then, self.years, self.subtitle = title, then, max(0, int(years)), subtitle
        self.t0 = pygame.time.get_ticks()
        self.skip = 0
        self.out_at = None
        self.done = False

    def _t(self):
        speed = 40 if getattr(self.game, "quick_scenes", False) else 1   # (the checks fast-forward it)
        return (pygame.time.get_ticks() - self.t0) * speed + self.skip

    def _sun_end(self):
        return FADE_MS + YEAR_MS * self.years

    def _type_end(self):
        return self._sun_end() + TYPE_MS * len(self.title)

    def _all_end(self):
        return self._type_end() + (SUB_MS if self.subtitle else 0)

    def handle_events(self, events):
        for e in events:
            tap = (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1) or \
                  (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER))
            if not tap:
                continue
            t = self._t()
            if t < self._all_end():
                self.skip += self._all_end() - t
            elif self.out_at is None:
                self.out_at = t

    def update(self):
        if self.out_at is not None and not self.done and self._t() >= self.out_at + OUT_MS:
            self.done = True
            self.then()

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        t = self._t()
        f = self.game.assets.fonts
        ground_y = int(h * 0.68)
        year, up, k = 0, 0.0, None
        if self.years and t > FADE_MS:
            year = min(self.years, int((t - FADE_MS) // YEAR_MS))
            if t < self._sun_end():   # (the sun crossing: the desert lights up and darkens again)
                k = ((t - FADE_MS) % YEAR_MS) / YEAR_MS
                up = math.sin(k * math.pi)
        night, eve, day = desert((w, h))
        mix = [(night, 255)] + ([(eve, int(255 * min(1.0, up / 0.4)))] if up > 0 else []) + ([(day, int(255 * (up - 0.4) / 0.6))] if up > 0.4 else [])
        for part in (0, 1):   # (the skies, the sun, then the land over it)
            for pics, a in mix:
                pics[part].set_alpha(a)
                screen.blit(pics[part], (0, 0))
            if part == 0 and k is not None:
                at = (int(w * 0.1 + w * 0.8 * k), int(ground_y + 40 - up * h * 0.5))
                glow = pygame.Surface((240, 240), pygame.SRCALPHA)
                for r in range(120, 34, -6):
                    pygame.draw.circle(glow, (255, 214, 130, 12), (120, 120), r)
                screen.blit(glow, (at[0] - 120, at[1] - 120))
                pygame.draw.circle(screen, (255, 226, 146), at, 36)
                pygame.draw.circle(screen, (255, 244, 206), at, 28)
        accent = rpg.region_color("ORRE")
        if self.years and t > FADE_MS:
            tag = pygame.Rect(0, 0, 250, 56)
            tag.center = (w // 2, ground_y + 110)
            rpg.text_box(screen, tag, accent)
            rpg.ink_text(screen, f"{year} year{'s' if year != 1 else ''}...", f["button"], tag.centerx, tag.centery, align="center")
        if t >= self._sun_end():
            n = min(len(self.title), int((t - self._sun_end()) // TYPE_MS) + 1)
            card = pygame.Rect(0, 0, max(640, f["big"].size(self.title)[0] + 140), 190)
            card.center = (w // 2, int(h * 0.36))
            rpg.gilded_frame(screen, card, accent, radius=14)
            rpg.gold_text(screen, self.title[:n], f["big"], card.centerx, card.y + 76, align="center", color=rpg.GOLD_LIGHT)
            rpg.divider(screen, card.x + 60, card.y + 122, card.w - 120, gem=accent)
            if self.subtitle and t >= self._type_end():
                a = min(1.0, (t - self._type_end()) / SUB_MS)
                rpg.ink_text(screen, self.subtitle, f["label"], card.centerx, card.y + 152, align="center",
                             color=theme.mix(rpg.LEATHER, rpg.INK, a))
        fade = 1.0 - min(1.0, t / FADE_MS)   # (in from black)
        if self.out_at is not None:
            fade = min(1.0, (t - self.out_at) / OUT_MS)
        if fade > 0:
            veil = pygame.Surface((w, h))
            veil.fill((0, 0, 0))
            veil.set_alpha(int(255 * fade))
            screen.blit(veil, (0, 0))
