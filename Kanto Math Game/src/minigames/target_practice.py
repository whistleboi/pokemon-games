"""Target practice (Pokemon Legends: Arceus's practice field; request #26 "Aim for the Big Leagues!", Jordan 12-02).

Pokemon-shaped targets pop up around the field, each carrying a number. The question at the top asks a sum from the
game's own question generator (game.math, the battles' level): hit the target with the right answer. A hit scores more
the quicker it is (up to MAX_HIT); a wrong target costs MISS points. Score GOAL (PLA's 10,000) before the time runs out
to win. The best score is kept (story flag "target_best").

Played from the practice field's host (common._run_story_event, event {"minigame": "target_practice"}; the first win's
prize and flag from the event's "prize" / "prize_flag": dev/builders/town_maps/hisui.py)."""
import os

import pygame

from src.config import FPS
from src.minigames.base import Minigame
from src.ui import theme

SECONDS = 60
GOAL = 10000
MAX_HIT = 1600
MIN_HIT = 600
MISS = 300
TARGETS = 4
BEST_FLAG = "target_best"
LOOKS = (399, 396, 403, 25, 133, 446, 77, 418)   # (the field's cut-out targets: Bidoof, Starly, Shinx, Pikachu, ...)


class TargetPractice(Minigame):
    key = "target_practice"
    title = "Target Practice"
    how = ("Targets pop up around the field, each with a number. Hit the one that answers the question - the quicker, the"
           " more points! A wrong target costs points. Score 10,000 before the time runs out.")
    controls = (("Tap a target", "Throw"), ("1 - 4", "Throw at a target"))
    accent = (210, 150, 70)
    in_pool = False   # (only at the practice field)
    win_line = "A real Survey Corps throwing arm!"

    def target(self):
        return GOAL

    def goal_text(self):
        return f"Score {GOAL:,} in {SECONDS}s"

    def progress(self):
        return self.score, GOAL

    # ---- a round
    def setup(self):
        self.score = 0
        self.left = SECONDS * FPS
        self.popups = []
        self.final = 0
        self._new_question()

    def _new_question(self):
        story = self.game.story_manager
        try:
            text, ans, opts = self.game.math.generate(story.get_math_level(), num_options=TARGETS)
        except Exception:   # (no math engine: a plain sum)
            a, b = self.rng.randint(1, 9), self.rng.randint(1, 9)
            text, ans = f"{a} + {b} = ?", a + b
            opts = [ans, ans + 1, max(0, ans - 2), ans + 3]
        opts = list(opts)[:TARGETS]
        if str(ans) not in [str(o) for o in opts]:
            opts[self.rng.randrange(len(opts))] = ans
        self.rng.shuffle(opts)
        self.question = [text, ans]
        self.asked = getattr(self, "frames", 0)
        self.targets = []   # [rect, number, look]
        cols = self._spots()
        for i, n in enumerate(opts):
            self.targets.append([cols[i], n, self.rng.choice(LOOKS)])

    def _spots(self):
        a = self.area
        w, h = 150, 150
        xs = [a.left + a.w * k // (TARGETS + 1) for k in range(1, TARGETS + 1)]
        out = []
        for i, x in enumerate(xs):
            y = a.top + 140 + (i % 2) * 120 + self.rng.randint(0, 60)
            out.append(pygame.Rect(x - w // 2, y, w, h))
        return out

    # ---- input
    def _throw(self, i):
        if i >= len(self.targets):
            return
        rect, n, _look = self.targets[i]
        if str(n) == str(self.question[1]):
            secs = (self.frames - self.asked) / FPS
            pts = max(MIN_HIT, int(MAX_HIT - secs * 200))
            self.score += pts
            self.popups.append([rect.centerx, rect.top, "+%d" % pts, int(0.9 * FPS), (255, 240, 120)])
            self._new_question()
        else:
            self.score = max(0, self.score - MISS)
            self.popups.append([rect.centerx, rect.top, "-%d" % MISS, int(0.9 * FPS), (255, 120, 120)])
        if self.score >= GOAL:
            self.finish()

    def on_tap(self, pos):
        for i, t in enumerate(self.targets):
            if t[0].collidepoint(pos):
                return self._throw(i)

    def on_key(self, key):
        keys = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)
        pads = (pygame.K_KP1, pygame.K_KP2, pygame.K_KP3, pygame.K_KP4)
        for i in range(TARGETS):
            if key in (keys[i], pads[i]):
                return self._throw(i)

    # ---- play
    def step(self):
        self.left -= 1
        for p in self.popups:
            p[1] -= 2
            p[3] -= 1
        self.popups = [p for p in self.popups if p[3] > 0]
        if self.left <= 0:
            self.finish()

    def finish(self):
        story = self.game.story_manager
        self.final = self.score
        best = int(story.story_flags.get(BEST_FLAG, 0) or 0)
        if self.final > best:
            story.story_flags[BEST_FLAG] = self.final
        if self.final >= GOAL:
            msg = f"{self.final:,} points! " + ("A new best!" if self.final > best else f"(Best: {max(best, self.final):,})")
            super().win()
            self.message = msg
        else:
            self.lose(f"{self.final:,} points - {GOAL:,} wins it. Keep practising!")

    # ---- drawing
    def _look(self, pid, size):
        cache = TargetPractice.__dict__.get("_imgs")
        if cache is None:
            cache = TargetPractice._imgs = {}
        if (pid, size) not in cache:
            img = None
            try:
                img = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "sprites", "pokemon", "%d.png" % pid)).convert_alpha()
                img = pygame.transform.scale(img, (size, size))
            except (pygame.error, FileNotFoundError):
                img = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(img, (200, 120, 60), (size // 2, size // 2), size // 2 - 4)
            cache[(pid, size)] = img
        return cache[(pid, size)]

    def render(self, screen):
        a = self.area
        for i in range(0, a.h, 8):   # (the field: sky above, grass below)
            k = i / max(1, a.h)
            col = (int(130 + 80 * k), int(190 + 40 * k), 250) if k < 0.45 else (int(90 + 30 * k), int(150 + 30 * k), 80)
            pygame.draw.rect(screen, col, (0, a.top + i, self.W, 8))
        f = self.fonts
        from src.core import math_off
        off = math_off.on(self.game)   # (math OFF, 12-17: no numbers - the one to hit has a gold ring, as quick as ever)
        for i, (rect, n, look) in enumerate(self.targets):
            pygame.draw.line(screen, (110, 80, 50), (rect.centerx, rect.bottom - 20), (rect.centerx, rect.bottom + 40), 6)
            pygame.draw.circle(screen, (245, 240, 230), rect.center, rect.w // 2)
            gold = off and str(n) == str(self.question[1])
            pygame.draw.circle(screen, (240, 190, 40) if gold else (200, 60, 60), rect.center, rect.w // 2, 12 if gold else 6)
            screen.blit(self._look(look, rect.w - 40), (rect.x + 20, rect.y + 10))
            if off:
                theme.shadow_text(screen, str(i + 1), f["label"], rect.x + 8, rect.y + 4, color=(255, 255, 255))
                continue
            badge = pygame.Rect(0, 0, 90, 44)
            badge.midtop = (rect.centerx, rect.bottom - 30)
            theme.draw_textbox(screen, badge)
            theme.shadow_text(screen, str(n), f["button"], badge.centerx, badge.y + 6, align="center")
            theme.shadow_text(screen, str(i + 1), f["label"], rect.x + 8, rect.y + 4, color=(255, 255, 255))
        box = pygame.Rect(0, 0, 560, 64)
        box.midtop = (self.W // 2, a.top + 14)
        theme.draw_textbox(screen, box)
        theme.shadow_text(screen, "Hit the gold target!" if off else self.question[0], f["button"], box.centerx, box.centery - f["button"].get_height() // 2,
                          align="center")
        theme.shadow_text(screen, f"SCORE {self.score:,} / {GOAL:,}", f["button"], 30, a.bottom - 60, color=(255, 255, 255))
        theme.shadow_text(screen, f"TIME {max(0, self.left) // FPS}", f["button"], self.W - 220, a.bottom - 60, color=(255, 255, 255))
        for x, y, text, _t, col in self.popups:
            theme.shadow_text(screen, text, f["button"], x, y, align="center", color=col)
