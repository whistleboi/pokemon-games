"""Amarys's Elite Trial (The Indigo Disk, D3-F, paldea-2 12-10; IGN's "Canyon Biome Elite Four"): fly the Canyon's course
to the finish before 30 seconds run out; each Magnemite ring you fly through adds time. Your ride never loses height or
speed: up / down (the arrow keys, W / S, or hold the mouse above / below your rider) steer it.
Drawn here (the canyon's walls, the rings, the rider) - stand-ins till Jordan has art (Paldea's final-pass list).
The checks fly it themselves (game.quick_scenes: steered to each ring, at the checks' speed)."""
import math
import random

import pygame

from src.states.base import GameState
from src.ui import theme

TIME = 30.0          # seconds to start with
RING_BONUS = 3.0     # seconds a ring adds
LENGTH = 11500       # the course's length: 32 s at SPEED - a ring or two needed
SPEED = 360.0        # pixels a second, never less
CLIMB = 300.0        # pixels a second up or down
RINGS = 22


class RingFlightState(GameState):
    def __init__(self, game, then):
        super().__init__(game)
        self.then = then   # then(won: bool)
        w, h = game.screen.get_size()
        self.w, self.h = w, h
        rng = random.Random(4242)
        self.rings = [{"x": 900 + i * (LENGTH - 1200) / RINGS, "y": int(h * (0.22 + 0.5 * rng.random())), "got": False}
                      for i in range(RINGS)]
        self.x, self.y = 0.0, h * 0.45
        self.left = TIME
        self.state = "ready"   # ready -> fly -> done
        self.won = False
        self.last = pygame.time.get_ticks()
        self.until = None
        self.steer = 0
        self.got = 0

    def _quick(self):
        return getattr(self.game, "quick_scenes", False)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_UP, pygame.K_w):
                self.steer = -1
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_DOWN, pygame.K_s):
                self.steer = 1
            elif e.type == pygame.KEYUP and e.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.steer = 0
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if self.state == "ready":
                    self.state = "fly"
                    self.last = pygame.time.get_ticks()
                elif self.state == "done":
                    self._finish()
                else:
                    self.steer = -1 if e.pos[1] < self.y else 1
            elif e.type == pygame.MOUSEBUTTONUP:
                self.steer = 0
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                if self.state == "ready":
                    self.state = "fly"
                    self.last = pygame.time.get_ticks()
                elif self.state == "done":
                    self._finish()

    def _finish(self):
        if self.until is None:
            self.until = 0
            self.then(self.won)

    def update(self):
        now = pygame.time.get_ticks()
        if self.state == "ready" and self._quick():
            self.state = "fly"
        if self.state != "fly":
            self.last = now
            if self.state == "done" and self._quick():
                self._finish()
            return
        dt = 1 / 30 if self._quick() else min(0.1, (now - self.last) / 1000.0)   # (the checks: a steady 30 frames a second)
        self.last = now
        if self._quick():   # (the checks steer for the next ring)
            nxt = next((r for r in self.rings if not r["got"] and r["x"] > self.x + 120), None)
            self.steer = 0 if nxt is None or abs(nxt["y"] - self.y) < 8 else (1 if nxt["y"] > self.y else -1)
        else:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                self.steer = -1
            elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
                self.steer = 1
        self.x += SPEED * dt
        self.y = max(self.h * 0.12, min(self.h * 0.78, self.y + self.steer * CLIMB * dt))
        self.left -= dt
        px = self.x + 160   # (the rider's place on the course: a fixed point on the screen)
        for r in self.rings:
            if not r["got"] and abs(r["x"] - px) < 14 and abs(r["y"] - self.y) < 44:
                r["got"] = True
                self.got += 1
                self.left += RING_BONUS
        if self.x >= LENGTH:
            self.state, self.won = "done", True
        elif self.left <= 0:
            self.left, self.state, self.won = 0, "done", False

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        screen.fill((236, 178, 120))   # the canyon's sky
        for k, col, sp in ((0, (196, 120, 80), 0.25), (1, (166, 96, 64), 0.5)):   # its walls, far and near
            for i in range(-1, w // 120 + 2):
                bx = int(i * 120 - (self.x * sp) % 120)
                top = int(h * (0.08 + 0.05 * math.sin((i + int(self.x * sp) // 120) * 1.7 + k)))
                pygame.draw.rect(screen, col, (bx, 0, 122, top))
                bot = int(h * (0.86 - 0.05 * math.cos((i + int(self.x * sp) // 120) * 1.3 + k)))
                pygame.draw.rect(screen, col, (bx, bot, 122, h - bot))
        for r in self.rings:   # Magnemite rings
            sx = int(r["x"] - self.x)
            if -60 < sx < w + 60:
                c = (120, 200, 120) if r["got"] else (190, 200, 215)
                pygame.draw.ellipse(screen, c, (sx - 14, r["y"] - 44, 28, 88), 6)
                pygame.draw.circle(screen, (150, 160, 175), (sx, r["y"] - 50), 8)
                pygame.draw.circle(screen, (255, 255, 255), (sx, r["y"] - 50), 3)
        fx = int(LENGTH + 160 - self.x)   # the finish line
        if fx < w + 20:
            for yy in range(0, h, 24):
                pygame.draw.rect(screen, (255, 255, 255) if (yy // 24) % 2 == 0 else (30, 30, 30), (fx, yy, 12, 24))
        rx, ry = 160, int(self.y)   # the rider: you on your ride
        pygame.draw.polygon(screen, (230, 60, 50), [(rx - 30, ry), (rx + 26, ry - 6), (rx + 30, ry + 6), (rx - 24, ry + 10)])
        pygame.draw.polygon(screen, (250, 200, 60), [(rx - 4, ry - 2), (rx - 20, ry - 26), (rx + 6, ry - 4)])
        pygame.draw.circle(screen, (60, 60, 80), (rx, ry - 12), 7)
        font = self.game.assets.fonts["button"]
        theme.shadow_text(screen, "TIME %4.1f" % max(0.0, self.left), font, 24, 18)
        theme.shadow_text(screen, "RINGS %d" % self.got, font, 24, 54)
        pygame.draw.rect(screen, (40, 40, 40), (w - 324, 24, 300, 14))
        pygame.draw.rect(screen, (250, 220, 90), (w - 324, 24, int(300 * min(1.0, self.x / LENGTH)), 14))
        if self.state in ("ready", "done"):
            box = pygame.Rect(40, h - 140, w - 80, 116)
            theme.draw_textbox(screen, box)
            msg = ("Amarys's course: reach the finish within 30 seconds. Rings add time! Up / down to steer. Tap to start."
                   if self.state == "ready" else
                   ("You made it to the finish! Tap to go on." if self.won else "Time's up! Tap to go on."))
            words, lines, cur = msg.split(" "), [], ""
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
