"""Fly into or out of Hisui (Jordan 12-17, src/world/hisui_travel.py): the space-time rift instead of the carrier's flight -
the way Legends: Arceus takes you between times. The screen you leave is swallowed by the game's own distortion art (the
warp_area pack baked to assets/graphics/hisui_fx: the iridescent shell from inside, its motes in the rainbow ramp, the
little lightning bits - src/world/hisui_distortion_fx.py), then a white flash and the landing. A tap skips it."""
import math
import random
import types

import pygame

from src.states.base import GameState

LENGTH = 96     # (frames: about three seconds at 30 fps)
SWALLOW = 0.55  # (the share of it spent closing over the old screen)


class RiftScene(GameState):
    def __init__(self, game, go):
        super().__init__(game)
        self.go, self.t, self.done = go, 0, False
        self.snapshot = game.screen.copy()
        self.ds = types.SimpleNamespace(game=game)   # (the distortion art's loader wants a map state: only .game is read)
        rng = random.Random(17)
        self.motes = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.15, 1.1), rng.uniform(0.6, 1.6), rng.random(),
                       rng.randint(28, 64)) for _ in range(70)]
        self.sparks = [(rng.uniform(0.1, 0.9), rng.uniform(0.15, 0.85), rng.randint(0, LENGTH), rng.randint(40, 90))
                       for _ in range(10)]

    def finish(self):
        if not self.done:
            self.done = True
            self.go()

    def handle_events(self, events):
        if any(e.type == pygame.MOUSEBUTTONDOWN or e.type == pygame.KEYDOWN for e in events):
            self.finish()

    def update(self):
        self.t += 1
        if self.t >= LENGTH:
            self.finish()

    def draw(self):
        from src.world import hisui_distortion_fx as fx
        screen, W, H = self.game.screen, self.game.width, self.game.height
        k = self.t / LENGTH
        screen.blit(self.snapshot, (0, 0))
        close = min(1.0, k / SWALLOW)
        try:
            shell = fx._vignette(self.ds, (W, H), self.t / 30.0)
        except Exception:   # (no numpy / no art: a plain tinted fade)
            shell = None
        if shell is not None:
            shell = shell.copy()
            shell.set_alpha(int(255 * close))
            screen.blit(shell, (0, 0))
        else:
            veil = pygame.Surface((W, H))
            veil.fill((150, 120, 200))
            veil.set_alpha(int(220 * close))
            screen.blit(veil, (0, 0))
        cx, cy = W / 2, H / 2
        for ang, r0, speed, hue, size in self.motes:   # (motes spiralling in, the ramp's colours)
            a = ang + k * 3.2 * speed
            r = max(0.0, r0 - k * 0.9 * speed) * max(W, H) * 0.6
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.75
            try:
                col = tuple(int(c) for c in fx._ramp(self.ds, (hue + k * 0.5) % 1.0))
                img = fx._sprite(self.ds, "mote", size, col, 230)
            except Exception:
                img = None
            if img is not None:
                screen.blit(img, img.get_rect(center=(int(x), int(y))))
        for sx, sy, at, size in self.sparks:   # (the game's lightning bits, flickering a moment)
            if at <= self.t < at + 6 and self.t % 2 == 0:
                try:
                    img = fx._sprite(self.ds, "spark", size, (255, 255, 255), 255)
                except Exception:
                    img = None
                if img is not None:
                    screen.blit(img, img.get_rect(center=(int(sx * W), int(sy * H))))
        if k > 0.75:   # (through: white)
            white = pygame.Surface((W, H))
            white.fill((255, 255, 255))
            white.set_alpha(int(255 * min(1.0, (k - 0.75) / 0.25)))
            screen.blit(white, (0, 0))
