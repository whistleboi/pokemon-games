"""The flight between Paldea and Blueberry Academy (The Indigo Disk, D3; Jordan's pick 12-10: a flight scene after The
Teal Mask takes you from the Academy to Blueberry, and a desk at each academy flies you back and forth after).

Clicked through like every scene (feedback_animated_scenes): each beat animates while its words type out; a tap finishes
the words, the next tap moves on once the beat's motion is done. The checks fast-forward it (game.quick_scenes).
Pictures: Scarlet's own sky (assets/3d/paldea/_sky.png, the live-3D sky) scrolling behind; the sea, the plane and
Blueberry Academy are drawn here - stand-ins till Jordan has art for them (Paldea's final-pass list). Words are ours."""
import math
import os

import pygame

from src.states.base import GameState
from src.ui import theme

TYPE_MS = 24
TO_BLUEBERRY = [   # (beat, how long its motion plays (ms), the words)
    ("lift", 2200, "Director Cyrano's plane lifts off from Mesagoza, bound for Blueberry Academy."),
    ("sea", 2600, "Hours pass over the open ocean. Unova is a long way from Paldea."),
    ("academy", 2600, "There it is: Blueberry Academy, out in the middle of the sea. Most of the school lies under the waves!"),
    ("land", 2000, "The plane sets down by the academy's front gate."),
]
TO_PALDEA = [
    ("lift", 2200, "The plane lifts off from Blueberry Academy, bound for Paldea."),
    ("sea", 2600, "Hours pass over the open ocean."),
    ("coast", 2400, "Paldea's coast comes into view, and the towers of Mesagoza beyond it."),
    ("land", 2000, "The plane sets down in Mesagoza. The Academy's just up the steps."),
]


def _plane(scale=3):
    """The plane: a small white jet with Blueberry's blue tail (drawn; a stand-in)."""
    w, h = 40, 16
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    blue, dark, white, glass = (40, 90, 200), (30, 50, 110), (245, 248, 255), (120, 190, 240)
    pygame.draw.ellipse(s, white, (4, 5, 34, 7))           # body
    pygame.draw.polygon(s, blue, [(6, 7), (2, 0), (10, 0), (13, 6)])   # tail fin
    pygame.draw.polygon(s, dark, [(16, 9), (26, 9), (14, 15), (11, 15)])   # wing
    pygame.draw.polygon(s, blue, [(4, 9), (10, 9), (5, 12)])   # tail wing
    pygame.draw.line(s, blue, (8, 8), (36, 8))              # stripe
    for x in range(14, 33, 3):
        s.set_at((x, 7), glass)
    pygame.draw.polygon(s, glass, [(34, 6), (38, 8), (35, 8)])   # cockpit
    return pygame.transform.scale(s, (w * scale, h * scale))


def _academy(scale=3):
    """Blueberry Academy from the air: its round building on a ring of decks over the sea (drawn; a stand-in)."""
    w, h = 120, 46
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.ellipse(s, (70, 80, 100), (0, 30, 120, 16))      # the decks
    pygame.draw.ellipse(s, (150, 160, 180), (6, 30, 108, 12))
    pygame.draw.rect(s, (220, 230, 245), (34, 12, 52, 24))       # the building
    pygame.draw.ellipse(s, (60, 110, 210), (30, 2, 60, 22))      # its blue roof
    pygame.draw.ellipse(s, (110, 170, 240), (38, 5, 44, 10))
    for x in range(38, 84, 8):
        pygame.draw.rect(s, (90, 140, 220), (x, 20, 4, 8))       # windows
    pygame.draw.rect(s, (40, 60, 140), (55, 28, 10, 8))          # the front gate
    return pygame.transform.scale(s, (w * scale, h * scale))


class FlightState(GameState):
    def __init__(self, game, to_blueberry, then):
        super().__init__(game)
        self.beats = TO_BLUEBERRY if to_blueberry else TO_PALDEA
        self.then = then
        self.i = 0
        self.t0 = self.typed_from = pygame.time.get_ticks()
        self.out_t = None
        self.done = False
        try:
            self.sky = pygame.image.load(os.path.join(game.assets.assets_dir, "3d", "paldea", "_sky.png")).convert()
        except Exception:
            self.sky = None
        self.plane = _plane()
        self.academy = _academy()
        self.scroll = 0.0

    # ------------------------------------------------------------ timing
    def _speed(self):
        return 40 if getattr(self.game, "quick_scenes", False) else 1

    def _t(self):
        return (pygame.time.get_ticks() - self.t0) * self._speed()

    def _line(self):
        return self.beats[self.i][2]

    def _typed(self):
        n = int((pygame.time.get_ticks() - self.typed_from) * self._speed() / TYPE_MS)
        return self._line()[:n]

    def _advance(self):
        if self.out_t is not None:
            return
        if len(self._typed()) < len(self._line()):
            self.typed_from = -10 ** 9
            return
        if self._t() < self.beats[self.i][1]:
            return
        if self.i + 1 >= len(self.beats):
            self.out_t = pygame.time.get_ticks()
            return
        self.i += 1
        self.t0 = self.typed_from = pygame.time.get_ticks()

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z)):
                self._advance()

    def update(self):
        self.scroll += 0.6 * self._speed()
        if self.out_t is not None and (pygame.time.get_ticks() - self.out_t) * self._speed() > 700 and not self.done:
            self.done = True
            self.then()

    # ------------------------------------------------------------ drawing
    def _backdrop(self, screen, horizon):
        w, h = screen.get_size()
        if self.sky is not None:
            sh = int(horizon / 0.8)
            sky = getattr(self, "_sky_at", {}).get(sh)
            if sky is None:   # (scaled once for the screen's size: the sky's horizon line (80% down) on the sea's)
                sky = pygame.transform.smoothscale(self.sky, (int(self.sky.get_width() * sh / self.sky.get_height()), sh))
                self._sky_at = {sh: sky}
            x = -int(self.scroll) % sky.get_width()
            for k in (-1, 0, 1):
                screen.blit(sky, (x + k * sky.get_width(), 0))
        else:
            screen.fill((70, 150, 225))
        for y in range(horizon, h):   # the sea: deep blue to the horizon's haze
            k = (y - horizon) / max(1, h - horizon)
            pygame.draw.line(screen, (int(120 - 90 * k), int(180 - 110 * k), int(225 - 70 * k)), (0, y), (w, y))
        for j in range(14):   # wave glints drifting by
            yy = horizon + 10 + (j * 37) % max(1, h - horizon - 20)
            xx = (j * 173 - int(self.scroll * (1 + (yy - horizon) / 80))) % (w + 60) - 30
            pygame.draw.line(screen, (200, 230, 250), (xx, yy), (xx + 18 + (yy - horizon) // 10, yy), 2)

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        kind, dur = self.beats[self.i][0], self.beats[self.i][1]
        t = self._t()
        k = min(1.0, t / dur)
        horizon = int(h * 0.62)
        self._backdrop(screen, horizon)
        bob = int(4 * math.sin(pygame.time.get_ticks() / 260))
        if kind == "academy":   # the academy grows out of the sea toward you
            img = pygame.transform.smoothscale(self.academy, (int(self.academy.get_width() * (0.4 + 0.6 * k)),
                                                              int(self.academy.get_height() * (0.4 + 0.6 * k))))
            screen.blit(img, img.get_rect(midbottom=(int(w * 0.72), horizon + int(30 * k))))
        if kind == "coast":   # Paldea's coast rises at the horizon
            pygame.draw.polygon(screen, (120, 150, 90), [(int(w * (1 - 0.6 * k)), horizon), (w, horizon - int(60 * k)), (w, horizon)])
            for j in range(4):
                tx = int(w * (1 - 0.35 * k)) + j * 26
                pygame.draw.rect(screen, (230, 220, 200), (tx, horizon - int((40 + 12 * j) * k), 14, int((40 + 12 * j) * k)))
        if kind == "land":
            if self.beats is TO_BLUEBERRY:
                screen.blit(self.academy, self.academy.get_rect(midbottom=(int(w * 0.72), horizon + 30)))
        if kind == "lift":
            pos = (int(w * (0.1 + 0.4 * k)), int(h * (0.62 - 0.32 * k)))
            ang = 18 * (1 - k)
        elif kind == "land":
            pos = (int(w * (0.5 + 0.18 * k)), int(h * (0.3 + 0.26 * k)))
            ang = -12 * (1 - abs(0.5 - k) * 2)
        else:
            pos = (w // 2, int(h * 0.3) + bob)
            ang = 0
        pl = pygame.transform.rotate(self.plane, ang)
        if kind == "land":
            pl = pygame.transform.smoothscale(pl, (int(pl.get_width() * (1 - 0.5 * k)), int(pl.get_height() * (1 - 0.5 * k))))
        screen.blit(pl, pl.get_rect(center=pos))
        if self.i == 0 and t < 700:
            f = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            f.fill((0, 0, 0, int(255 * (1 - t / 700))))
            screen.blit(f, (0, 0))
        self._draw_words(screen)
        if self.out_t is not None:
            q = min(1.0, (pygame.time.get_ticks() - self.out_t) * self._speed() / 700)
            f = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            f.fill((0, 0, 0, int(255 * q)))
            screen.blit(f, (0, 0))

    def _draw_words(self, screen):
        w, h = screen.get_size()
        box = pygame.Rect(40, h - 140, w - 80, 116)
        theme.draw_textbox(screen, box)
        font = self.game.assets.fonts["button"]
        words, lines, cur = self._typed().split(" "), [], ""
        for wd in words:
            test = (cur + " " + wd).strip()
            if font.size(test)[0] > box.w - 60 and cur:
                lines.append(cur)
                cur = wd
            else:
                cur = test
        lines.append(cur)
        for n, part in enumerate(lines[:3]):
            theme.shadow_text(screen, part, font, box.x + 28, box.y + 16 + n * 34)
        if len(self._typed()) >= len(self._line()) and self._t() >= self.beats[self.i][1]:
            pygame.draw.polygon(screen, theme.TEXT_ARROW, [(box.right - 40, box.bottom - 28), (box.right - 24, box.bottom - 28),
                                                           (box.right - 32, box.bottom - 18)])
