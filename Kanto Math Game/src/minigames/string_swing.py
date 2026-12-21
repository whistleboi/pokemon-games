"""String Swing (the Decolore Islands' Wayfarer Island, D5a 12-21; the anime's BW130): Caterpie's training. It swings from branch to
branch on its own String Shot; let go as it swings up toward the next one. An event on a map asks for it with
"minigame": "string_swing" and "win_flag"."""
import math
import os

import pygame

from src.minigames.base import Minigame
from src.config import FPS

CATERPIE = 10


class StringSwing(Minigame):
    key = "string_swing"
    title = "String Swing"
    how = "Caterpie swings on its String Shot. Let go while it's in the bright part, and it will catch the next branch!"
    controls = (("Tap anywhere", "Let go"), ("Space", "Let go"))
    accent = (96, 170, 70)
    in_pool = False
    win_line = "Tree to tree, and never touched the ground! Training done."
    SWINGS, MISSES = 6, 4
    WIDE, LONG = 0.95, 280             # how far it swings (radians), and how long its string is

    def target(self):
        return self.SWINGS

    def goal_text(self):
        return f"Swing to {self.SWINGS} branches (falls {self.missed}/{self.MISSES})"

    def setup(self):
        folder = os.path.join(self.game.assets.assets_dir, "graphics", "minigames", "string_swing")   # (Wayfarer Island's own 3D
        self.backdrop = None                                                                          #  scene, rendered: its lookout, and
        self.bg = pygame.transform.smoothscale(pygame.image.load(os.path.join(folder, "lookout.png")).convert(), (self.W, self.H))   # one of its trees)
        tree = pygame.image.load(os.path.join(folder, "tree.png")).convert_alpha()
        self.tree_pic = pygame.transform.smoothscale(tree, (580 * tree.get_width() // tree.get_height(), 580))
        self.missed, self.t, self.fly, self.fell = 0, 0.0, 0, 0
        self._new()

    def _new(self):
        self.half = max(0.13, 0.24 - self.score * 0.02)            # half the bright part's width (radians)
        self.mid = self.rng.uniform(0.38, 0.70)
        self.pace = (0.50 + self.score * 0.05) / FPS               # swings a frame

    def angle(self):
        """The string's angle: 0 straight down, + toward the next branch."""
        return -self.WIDE * math.cos(self.t * 2 * math.pi)

    def ready(self):
        return not self.fly and not self.fell and abs(self.angle() - self.mid) <= self.half

    def step(self):
        if self.fly:
            self.fly -= 1
            if not self.fly:
                self.t = 0.0
                self._new()
                self.check_goal()
        elif self.fell:
            self.fell -= 1
            if not self.fell:
                self.t = 0.0
                if self.missed >= self.MISSES:
                    self.lose("Bump! Caterpie shakes itself, and looks up at the branch. It wants to try again.")
        else:
            self.t += self.pace

    def let_go(self):
        if self.fly or self.fell:
            return
        if self.ready():
            self.score += 1
            self.fly = FPS // 2
        else:
            self.missed += 1
            self.fell = FPS // 2

    def on_tap(self, pos):
        self.let_go()

    def on_key(self, key):
        if key == pygame.K_SPACE:
            self.let_go()

    def _tree(self, screen, x, y):
        """One of the trees it swings from, its crown about (x, y)."""
        screen.blit(self.tree_pic, self.tree_pic.get_rect(midtop=(x, y - 150)))

    def render(self, screen):
        if not hasattr(self, "pic"):
            sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers", "%d.png" % CATERPIE)).convert_alpha()
            w, h = sheet.get_width() // 4, sheet.get_height() // 4
            self.pic = [pygame.transform.scale(sheet.subsurface((c * w, 2 * h, w, h)), (116, 116)) for c in range(4)]
        a = self.area
        px, py, gap = int(a.w * .36), a.top + 110, int(a.w * .36)
        n = FPS // 2
        k = 1 - self.fly / n if self.fly else 0.0                   # (letting go: the trees slide by under it)
        off = int(gap * k)
        for i in range(-1, 3):
            self._tree(screen, px + i * gap - off, py)
        ang = self.angle()
        end = lambda t, r=self.LONG: (px + r * math.sin(t), py + r * math.cos(t))
        if not self.fly:
            pts = [end(self.mid - self.half + 2 * self.half * i / 12) for i in range(13)]
            far = [end(self.mid + self.half - 2 * self.half * i / 12, self.LONG + 26) for i in range(13)]
            pygame.draw.polygon(screen, (255, 226, 92), pts + far)
            pygame.draw.polygon(screen, (255, 250, 210), pts + far, 3)
        x, y = end(ang)
        if self.fly:                                               # (through the air, and on to the next string)
            x0, y0 = end(self.mid)
            x1, y1 = end(-self.WIDE)
            x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - 90 * math.sin(math.pi * k)
        elif self.fell:
            y += (1 - self.fell / n) ** 2 * (a.bottom - 60 - y)
        else:
            pygame.draw.line(screen, (236, 240, 246), (px, py), (int(x), int(y)), 4)
        img = pygame.transform.rotate(self.pic[self.anim // 8 % 4], math.degrees(ang) * .5 if not self.fell else self.fell * 12)
        screen.blit(img, img.get_rect(center=(int(x), int(y) + 22)))


def play(state, ev, back, show, say_then):
    """Run a map event's training: its lines, the game, then back to the map; won, "win_flag" and its lines."""
    game = state.game

    def done(won):
        back()
        if won:
            game.story_manager.story_flags[ev["win_flag"]] = True
            show(ev.get("won") or ["Well done!"])
    say_then(lambda: game.change_state(StringSwing(game, done, level=2, partner=CATERPIE, team=[CATERPIE])))
