"""The cooking mini-games, played as the games do (UI polish batch 5, 12-20; Jordan: "those mechanics should work as canon",
no math): Platinum's Poffin stirring, Shield's three curry stages (fan, stir, put your heart into it) and the Berry Blender.

Each game: handle(event), update(dt ms), draw(screen), .done, and grade() - 0 poor, 1 good, 2 perfect. Mouse or finger,
keyboard or a controller (Left / Right stir while held; Enter, Space or a tap for a press)."""
import math

import pygame

from src.ui import rpg, show_art

PRESS_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
GOOD, TOO_SLOW, TOO_FAST = (90, 200, 90), (90, 150, 230), (230, 80, 60)
DIRECTIONS = {1: "RIGHT", -1: "LEFT"}


def is_press(e):
    return (e.type == pygame.KEYDOWN and e.key in PRESS_KEYS) or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1)


def band_bar(screen, rect, value, band, top):
    """A speed (or heat) bar: the good band green, a gold marker at the value."""
    rpg.inset(screen, rect, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
    x = lambda v: rect.x + 6 + int((rect.w - 12) * max(0.0, min(1.0, v / top)))
    pygame.draw.rect(screen, (50, 74, 116), (rect.x + 6, rect.y + 6, x(band[0]) - rect.x - 6, rect.h - 12), border_radius=4)
    pygame.draw.rect(screen, (120, 50, 40), (x(band[1]), rect.y + 6, rect.right - 6 - x(band[1]), rect.h - 12), border_radius=4)
    pygame.draw.rect(screen, GOOD, (x(band[0]), rect.y + 6, x(band[1]) - x(band[0]), rect.h - 12), border_radius=4)
    pygame.draw.rect(screen, rpg.GOLD_LIGHT, (x(value) - 4, rect.y - 4, 8, rect.h + 8), border_radius=3)
    pygame.draw.rect(screen, (30, 20, 14), (x(value) - 4, rect.y - 4, 8, rect.h + 8), 1, border_radius=3)


class Spoon:
    """The spoon in the pot: dragged round the middle, or pushed round by a held arrow. spin: turns a second, + clockwise."""
    HELD_SPIN = 2.6      # (a held arrow works up to this)

    def __init__(self, center):
        self.center, self.angle, self.spin = center, 0.0, 0.0
        self.last, self.moved, self.held = None, 0.0, None

    def handle(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            self.last = self._at(e.pos)
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            self.last = None
        elif e.type == pygame.MOUSEMOTION and self.last is not None:
            a = self._at(e.pos)
            self.moved += (a - self.last + math.pi) % math.tau - math.pi
            self.last = a
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_LEFT, pygame.K_RIGHT):
            self.held = 1 if e.key == pygame.K_RIGHT else -1
        elif e.type == pygame.KEYUP and e.key in (pygame.K_LEFT, pygame.K_RIGHT):
            if self.held == (1 if e.key == pygame.K_RIGHT else -1):
                self.held = None

    def _at(self, pos):
        return math.atan2(pos[1] - self.center[1], pos[0] - self.center[0])

    def update(self, dt):
        if dt <= 0:
            return
        if self.last is not None:     # (dragged: its real speed, smoothed)
            self.angle += self.moved
            now = self.moved / math.tau / (dt / 1000)
            self.spin += (now - self.spin) * min(1.0, dt / 160)
        else:                         # (an arrow held speeds it up, let go it slows: tapping holds a speed)
            goal = self.HELD_SPIN * (self.held or 0)
            self.spin += (goal - self.spin) * min(1.0, dt / (900 if self.held else 1100))
            self.angle += self.spin * math.tau * dt / 1000
        self.moved = 0.0


class StirGame:
    """Stir one way at the right speed for ms: faster than the band spills, slower burns. A moment to get going first."""
    TOP, GRACE = 3.0, 900

    def __init__(self, spoon, band, ms, way=1):
        self.spoon, self.band, self.ms, self.way = spoon, band, ms, way
        self.t = self.good = self.fast = 0

    @property
    def done(self):
        return self.t >= self.ms + self.GRACE

    def speed(self):
        """The spoon's speed the asked way (0 the wrong way)."""
        return max(0.0, self.spoon.spin * self.way)

    def state(self):
        v = self.speed()
        return "slow" if v < self.band[0] else "fast" if v > self.band[1] else "good"

    def handle(self, e):
        self.spoon.handle(e)

    def update(self, dt):
        self.spoon.update(dt)
        self.t += dt
        if self.t > self.GRACE:
            s = self.state()
            self.good += dt * (s == "good")
            self.fast += dt * (s == "fast")

    def grade(self):
        share = self.good / self.ms
        return 2 if share >= 0.7 else 1 if share >= 0.4 else 0

    def spilled(self):
        return self.fast > self.ms * 0.3

    def draw_bar(self, screen, rect):
        band_bar(screen, rect, self.speed(), self.band, self.TOP)


class FanGame:
    """Fan the flames: each press raises the fire, which dies down by itself; keep it in the band."""
    BAND, MS = (0.45, 0.78), 5000

    def __init__(self):
        self.t = self.good = 0
        self.heat = 0.25

    @property
    def done(self):
        return self.t >= self.MS

    def handle(self, e):
        if is_press(e):
            self.heat = min(1.0, self.heat + 0.13)

    def update(self, dt):
        self.t += dt
        self.heat = max(0.0, self.heat - 0.42 * dt / 1000)
        if self.t > 800:     # (a moment to get it going)
            self.good += dt * (self.BAND[0] <= self.heat <= self.BAND[1])

    def grade(self):
        share = self.good / (self.MS - 800)
        return 2 if share >= 0.65 else 1 if share >= 0.35 else 0

    def draw_bar(self, screen, rect):
        band_bar(screen, rect, self.heat, self.BAND, 1.0)


class HeartGame:
    """Put your heart into it: a ring closes on the heart; press as they meet. Three rings, then it's too late."""
    LOOP, RINGS, HIT = 1500, 3, 0.8     # (the ring meets the heart this far through its loop)

    def __init__(self):
        self.t, self.off = 0, None      # (how far off the press was, ms)

    @property
    def done(self):
        return self.off is not None or self.t >= self.LOOP * self.RINGS

    def handle(self, e):
        if self.off is None and self.t > 250 and is_press(e):
            self.off = abs(self.t % self.LOOP - self.LOOP * self.HIT)

    def update(self, dt):
        self.t += dt

    def grade(self):
        return 0 if self.off is None or self.off > 220 else 2 if self.off <= 90 else 1

    def draw(self, screen, center, img):
        cx, cy = center
        if img is not None:
            screen.blit(img, img.get_rect(center=center))
        base = (img.get_width() // 2 if img else 50) + 8
        k = (self.t % self.LOOP) / self.LOOP
        r = int(base + (self.HIT - k) * 190)
        pygame.draw.circle(screen, rpg.GOLD_DARK, (cx, cy), base, 3)
        if r > 6:
            pygame.draw.circle(screen, rpg.GOLD_LIGHT if abs(self.HIT - k) * self.LOOP <= 220 else (255, 255, 255), (cx, cy), r, 6)


class BlendGame:
    """The Berry Blender: the arrow goes round, and you press as it points at you (the bottom). Good presses speed it up, a
    miss slows it; your three partners press at their own sides."""
    MS, PERFECT, NEAR = 14000, 11, 27     # (degrees off your mark)

    def __init__(self, rng):
        self.rng, self.t = rng, 0
        self.angle, self.speed = 0.0, 0.45      # (turns, turns a second; 0.5 is the bottom, yours)
        self.points = self.passes = 0
        self.pressed = False
        self.said = {}                          # side -> (word, ms)

    @property
    def done(self):
        return self.t >= self.MS

    def off(self):
        """Degrees from your mark now."""
        return abs((self.angle % 1.0) - 0.5) * 360

    def handle(self, e):
        if is_press(e) and not self.pressed and not self.done:
            self.pressed = True
            d = self.off()
            got = 2 if d <= self.PERFECT else 1 if d <= self.NEAR else 0
            self.points += got
            self.speed = max(0.35, min(1.5, self.speed + (0.09, 0.05, -0.12)[2 - got]))
            self.said[2] = (("Miss", "Good", "Perfect!")[got], self.t)

    def update(self, dt):
        before = self.angle
        self.t += dt
        self.angle += self.speed * dt / 1000
        for side in (0, 1, 3):          # (the partners, at the top, right and left)
            if math.floor(before - side / 4) != math.floor(self.angle - side / 4):
                self.said[side] = (self.rng.choice(("Perfect!", "Good", "Good")), self.t)
        if math.floor(before) != math.floor(self.angle):     # (past the top: a new go at your mark)
            self.pressed = False
        if math.floor(before - 0.5) != math.floor(self.angle - 0.5):
            self.passes += 1

    def right(self):
        """0 to 3, as the blend's quality."""
        share = self.points / max(1, 2 * self.passes)
        return 3 if share >= 0.75 else 2 if share >= 0.5 else 1 if share >= 0.25 else 0

    def draw(self, screen, center, r, font, names):
        cx, cy = center
        plate = pygame.Rect(0, 0, 2 * r + 420, 2 * r + 116)
        plate.center = (cx, cy)
        rpg.gilded_frame(screen, plate, (190, 60, 110))
        pygame.draw.circle(screen, rpg.GOLD_DARK, (cx, cy), r + 12)
        pygame.draw.circle(screen, rpg.GOLD, (cx, cy), r + 12, 3)
        pygame.draw.circle(screen, rpg.LEATHER_DARK, (cx, cy), r)
        for side, col in enumerate(((220, 90, 80), (90, 130, 230), rpg.GOLD, (90, 190, 100))):
            a = math.radians(side * 90 - 90)
            rect = pygame.Rect(0, 0, 2 * r - 14, 2 * r - 14)
            rect.center = center
            for wide, shade in ((self.NEAR, 0.55), (self.PERFECT, 1.0)):
                w = math.radians(wide)
                pygame.draw.arc(screen, tuple(int(c * shade) for c in col), rect, -a - w, -a + w, 20)
            x, y = cx + math.cos(a) * (r + 40), cy + math.sin(a) * (r + 34)
            word, at = self.said.get(side, ("", -9999))
            text = word if self.t - at < 700 else names[side]
            rpg.gold_text(screen, text, font, int(x), int(y), align={1: "left", 3: "right"}.get(side, "center"),
                          color=rpg.GOLD_LIGHT if self.t - at < 700 else rpg.INK_DIM)
        a = self.angle * math.tau - math.pi / 2
        tip = (cx + math.cos(a) * (r - 26), cy + math.sin(a) * (r - 26))
        s = [(cx + math.cos(a + d) * 26, cy + math.sin(a + d) * 26) for d in (math.pi / 2, math.pi, -math.pi / 2)]
        pygame.draw.polygon(screen, (236, 226, 206), [tip] + s)
        pygame.draw.polygon(screen, (40, 28, 20), [tip] + s, 3)
        pygame.draw.circle(screen, rpg.GOLD, (cx, cy), 14)


def draw_pot(game, screen, center, batter, heat, spoon=None, scale=2, cloth=True):
    """Platinum's pot from above: the cloth, the flames (0 low to 2 high), the rim, the batter turned with the spoon."""
    cx, cy = center
    for name, on in (("pot", cloth), ("flame%d" % (2 - heat), True), ("rim", True)):
        if on:
            show_art.blit(screen, show_art.pic(game, "poffin/" + name, scale), center=center)
    img = show_art.pic(game, "poffin/batter%d" % batter, scale)
    if img is not None:
        turned = pygame.transform.rotate(img, -math.degrees(spoon.angle)) if spoon else img
        screen.blit(turned, turned.get_rect(center=center))
    if spoon:
        x, y = cx + math.cos(spoon.angle) * 38 * scale, cy + math.sin(spoon.angle) * 38 * scale
        pygame.draw.line(screen, (120, 82, 48), (x, y), (x + 34 * scale, y - 60 * scale), 6 * scale)
        pygame.draw.line(screen, (200, 156, 104), (x, y), (x + 34 * scale, y - 60 * scale), 3 * scale)
        pygame.draw.circle(screen, (120, 82, 48), (int(x), int(y)), 9 * scale)
        pygame.draw.circle(screen, (214, 172, 120), (int(x), int(y)), 7 * scale)


def draw_way(game, screen, center, way, scale=2):
    """Platinum's stir arrow: green clockwise, blue the other way."""
    show_art.blit(screen, show_art.pic(game, "poffin/arrow%d" % (0 if way > 0 else 1), scale), center=center)
