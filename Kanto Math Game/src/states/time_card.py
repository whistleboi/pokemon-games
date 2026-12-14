"""A time-skip title card (Orre canon gaps G5, Jordan's cards 12-13: "FIVE YEARS LATER" as an animated card, per the scenes
rule - Jordan 11-19, "all scenes should be animated"). Used by src/world/orre_skip.py.

The screen fades to night over a desert horizon; the sun rises and sets once for every year that passes (a counter ticks
up under it), then the title types out letter by letter and a subtitle fades in. A tap finishes what's playing; once
it's all shown, a tap fades the card out and calls then()."""
import math

import pygame

from src.states.base import GameState
from src.ui import theme

FADE_MS = 600
YEAR_MS = 700      # (one sunrise to sunset)
TYPE_MS = 70       # (each letter of the title)
SUB_MS = 700       # (the subtitle fading in)
OUT_MS = 500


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
        sky = (14, 16, 34)
        ground_y = int(h * 0.68)
        year = 0
        if self.years and t > FADE_MS:
            year = min(self.years, int((t - FADE_MS) // YEAR_MS))
            if t < self._sun_end():   # (the sun crossing: the sky warms while it's up)
                k = ((t - FADE_MS) % YEAR_MS) / YEAR_MS
                up = math.sin(k * math.pi)
                sky = (int(14 + 150 * up), int(16 + 110 * up), int(34 + 90 * up))
        screen.fill(sky)
        if self.years and FADE_MS < t < self._sun_end():
            k = ((t - FADE_MS) % YEAR_MS) / YEAR_MS
            up = math.sin(k * math.pi)
            pygame.draw.circle(screen, (255, 214, 120), (int(w * 0.1 + w * 0.8 * k), int(ground_y - up * h * 0.42)), 34)
        pygame.draw.rect(screen, (150, 104, 60), (0, ground_y, w, h - ground_y))   # (Orre's sands)
        for i in range(6):   # (dunes)
            cx = int((i + 0.5) * w / 6)
            pygame.draw.ellipse(screen, (172, 124, 74), (cx - w // 7, ground_y - 22, w // 3.5, 60))
        if self.years and t > FADE_MS:
            theme.shadow_text(screen, f"{year} year{'s' if year != 1 else ''}...", f["button"], w // 2, ground_y + 40,
                              color=(250, 236, 210), shadow=(60, 40, 20), align="center")
        if t >= self._sun_end():
            n = min(len(self.title), int((t - self._sun_end()) // TYPE_MS) + 1)
            theme.shadow_text(screen, self.title[:n], f.get("title", f["label"]), w // 2, int(h * 0.3),
                              color=(255, 246, 220), shadow=(30, 20, 10), align="center")
        if self.subtitle and t >= self._type_end():
            a = min(1.0, (t - self._type_end()) / SUB_MS)
            c = tuple(int(x * a + y * (1 - a)) for x, y in zip((230, 220, 200), sky))
            theme.shadow_text(screen, self.subtitle, f["caption"], w // 2, int(h * 0.3) + 60, color=c, shadow=sky, align="center")
        fade = 1.0 - min(1.0, t / FADE_MS)   # (in from black)
        if self.out_at is not None:
            fade = min(1.0, (t - self.out_at) / OUT_MS)
        if fade > 0:
            veil = pygame.Surface((w, h))
            veil.fill((0, 0, 0))
            veil.set_alpha(int(255 * fade))
            screen.blit(veil, (0, 0))
