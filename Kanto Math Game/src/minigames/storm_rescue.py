"""The storm rescue (the Decolore Islands' Pirate Isles, D4 12-21; the anime's BW129): three Darumaka adrift on rafts in a storm.
Croconaw swims; you call the way. Four lanes of rough sea roll in: keep clear of the big waves, and swim into a raft's lane to
bring its Darumaka aboard. The sea is the island's own (Ultra Moon's), darkened. An event on a map asks for it with "minigame": "storm_rescue" and "win_flag"."""
import math
import os

import pygame

from src.minigames.base import Minigame, icon
from src.config import FPS

CROCONAW, DARUMAKA = 159, 554


def _curve(*pts, n=14):
    """A smooth line through the points (Catmull-Rom)."""
    p, out = [pts[0], *pts, pts[-1]], []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(n):
            t = i / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out + [pts[-1]]


class StormRescue(Minigame):
    key = "storm_rescue"
    title = "Storm Rescue"
    how = "Three Darumaka are adrift in the storm! Swim up and down to miss the big waves, and swim into each raft to save its Darumaka."
    controls = (("Tap above or below", "Swim that way"), ("Up / Down", "Swim that way"))
    accent = (40, 110, 190)
    in_pool = False
    win_line = "All three are safe! The storm rescue is a success."
    LANES, HITS, RESCUES = 4, 4, 3
    ME = .16                           # how far across the screen Croconaw swims

    def target(self):
        return self.RESCUES

    def goal_text(self):
        return f"Save {self.RESCUES} Darumaka (knocked back {self.hits}/{self.HITS})"

    def setup(self):
        self.lane, self.hits, self.dizzy = 1, 0, 0
        self.things = []               # [kind "wave" | "raft", lane, x 0..1]
        self.next_wave, self.rows = FPS // 2, 0
        self.y = None                  # where he's drawn (he glides between lanes)

    def lane_y(self, lane):
        top = self.area.top + 90
        return top + lane * (self.area.h - 180) / (self.LANES - 1)

    def speed(self):
        return (.42 + .07 * self.score) / FPS     # screen widths a frame

    def step(self):
        self.dizzy = max(0, self.dizzy - 1)
        self.next_wave -= 1
        if self.next_wave <= 0:
            self.rows += 1
            self.next_wave = int(FPS * (1.25 - .12 * self.score))
            lanes = list(range(self.LANES))
            self.rng.shuffle(lanes)
            for lane in lanes[:2 if self.rng.random() < .3 + .2 * self.score else 1]:   # (two lanes of four at most: there's always a way)
                self.things.append(["wave", lane, 1.08])
            if self.rows % 4 == 0 and not any(t[0] == "raft" for t in self.things):
                self.things.append(["raft", lanes[3], 1.08])
        for t in list(self.things):
            t[2] -= self.speed()
            if t[1] == self.lane and abs(t[2] - self.ME) < .035:
                if t[0] == "raft":
                    self.things.remove(t)
                    self.score += 1
                    self.check_goal()
                elif not self.dizzy:
                    self.things.remove(t)
                    self.hits += 1
                    self.dizzy = FPS
                    if self.hits >= self.HITS:
                        self.lose("The waves are too rough! Croconaw shakes off the water. It wants to try again.")
                        return
            elif t[2] < -.1:
                self.things.remove(t)

    def _swim(self, by):
        self.lane = max(0, min(self.LANES - 1, self.lane + by))

    def on_tap(self, pos):
        y = self.lane_y(self.lane)
        if abs(pos[1] - y) > 20:
            self._swim(-1 if pos[1] < y else 1)

    def on_key(self, key):
        if key in (pygame.K_UP, pygame.K_w):
            self._swim(-1)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self._swim(1)

    def _art(self):
        """The dark sea, a breaking wave cut from it, and the swimmers' own walking sheets."""
        folder = self.game.assets.assets_dir
        sea = pygame.image.load(os.path.join(folder, "graphics", "minigames", "storm_rescue", "sea.png")).convert()
        dark = sea.copy()
        dark.fill((112, 128, 160), special_flags=pygame.BLEND_RGB_MULT)
        crest = _curve((176, 118), (150, 74), (118, 30), (78, 10), (40, 18), (16, 46))
        inner = _curve((16, 46), (44, 40), (66, 56), (66, 86), (40, 108), (6, 118))
        mask = pygame.Surface((184, 124), pygame.SRCALPHA)
        pygame.draw.polygon(mask, (190, 214, 235, 255), crest + inner)
        wave = pygame.Surface((184, 124), pygame.SRCALPHA)
        for x in range(0, 184, 256):
            wave.blit(sea, (x, 0))
        wave.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        for k in range(1, 5):            # (the water drawn up its back)
            pygame.draw.lines(wave, (150, 196, 224), False, [(x + (90 - x) * k * .09, y + k * 11 + 4) for x, y in crest[8:52]], 2)
        for k, (x, y) in enumerate(crest[10:]):   # (foam along the crest, thickest at the lip)
            pygame.draw.circle(wave, (236, 246, 252), (int(x), int(y) + 2), 3 + k // 9 + k % 3)
        for k, (x, y) in enumerate(inner[-26:]):
            pygame.draw.circle(wave, (214, 232, 244), (int(x), int(y)), 3 + k % 4)

        def mon(pid, row, size):
            sheet = pygame.image.load(os.path.join(folder, "graphics", "dungeon", "followers", "%d.png" % pid)).convert_alpha()
            w, h = sheet.get_width() // 4, sheet.get_height() // 4
            return [pygame.transform.scale(sheet.subsurface((c * w, row * h, w, h)), (size, size)) for c in range(4)]
        self.art = {"sea": dark, "wave": wave, "me": mon(CROCONAW, 2, 128), "raft": mon(DARUMAKA, 0, 112)}

    def render(self, screen):
        a, t = self.area, self.anim
        if not hasattr(self, "art"):
            self._art()
        sea, by = self.art["sea"], int(6 * math.sin(t * .04))
        for y in range(a.top - 256 + (by % 256), a.bottom, 256):
            for x in range(-((t * 4) % 256), a.w, 256):
                screen.blit(sea, (x, y))
        for kind, lane, x in sorted(self.things, key=lambda q: q[1]):
            px, y = int(x * a.w), int(self.lane_y(lane) + 5 * math.sin(t * .08 + lane))
            if kind == "raft":
                pygame.draw.ellipse(screen, (170, 204, 226), (px - 68, y + 24, 136, 30), 3)
                for i in range(4):
                    r = pygame.Rect(px - 56 + i * 28, y + 14, 27, 28)
                    pygame.draw.rect(screen, (150, 104, 58), r, border_radius=6)
                    pygame.draw.rect(screen, (92, 60, 32), r, 2, border_radius=6)
                img = self.art["raft"][t // 10 % 4]
                screen.blit(img, img.get_rect(midbottom=(px, y + 36)))
            else:
                screen.blit(self.art["wave"], self.art["wave"].get_rect(midbottom=(px + 24, y + 46)))
        want = self.lane_y(self.lane)
        self.y = want if self.y is None else self.y + (want - self.y) * .3
        mx, my = int(self.ME * a.w), int(self.y + 4 * math.sin(t * .15))
        if self.dizzy % 8 < 5:
            img = self.art["me"][t // 7 % 4]
            body = img.subsurface((0, 0, img.get_width(), int(img.get_height() * .74)))   # (in the water to its waist)
            screen.blit(body, body.get_rect(midbottom=(mx, my + 40)))
        pygame.draw.ellipse(screen, (226, 240, 250), (mx - 50, my + 28, 100, 20), 4)
        for k in range(3):             # (its wake)
            pygame.draw.arc(screen, (190, 216, 234), (mx - 92 - k * 26 - t % 8, my + 28, 46, 18), 1.2, 4.6, 3)
        for k in range(60):            # (the rain)
            x, y = (k * 197 + t * -9) % a.w, a.top + (k * 131 + t * 23) % a.h
            pygame.draw.line(screen, (164, 190, 216), (x, y), (x - 5, min(a.bottom, y + 18)), 1)
        for k in range(self.score):
            screen.blit(icon(self.game, DARUMAKA, 56), (a.left + 20 + k * 58, a.bottom - 66))


def play(state, ev, back, show, say_then):
    """Run a map event's rescue: its lines, the rescue, then back to the map; won, "win_flag" and its lines."""
    game = state.game

    def done(won):
        back()
        if won:
            game.story_manager.story_flags[ev["win_flag"]] = True
            show(ev.get("won") or ["All safe!"])
    say_then(lambda: game.change_state(StormRescue(game, done, level=2, partner=CROCONAW, team=[CROCONAW, DARUMAKA])))
