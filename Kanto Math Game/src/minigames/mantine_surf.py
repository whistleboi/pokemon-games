"""Mantine Surf (Ultra Sun / Ultra Moon's beaches; Jordan 11-30, questions/ALOLA.md 15: option A).

A short side-on run across the sea on a Mantine's back, from one island's beach to the next - USUM's four courses:
Big Wave Beach -> Heahea Beach, Heahea Beach -> Ula'ula Beach, Ula'ula Beach -> Poni Beach, Poni Beach -> Big Wave Beach,
each a little longer and busier than the one before. As in USUM: lean down the face of the wave to gather speed and
up to its crest, jump off the crest (more speed, more air), and dodge the big Pokemon in the water - a hit is a wipeout
(the speed and the combo are lost). Our math: each jump asks a quick question from the game's own question generator
(the same levels as battles, game.math); answered right before Mantine lands, the trick lands - its points times the
combo - and the combo grows; wrong or too late, no trick. The score pays Battle Points (BP_PER points a BP, up to
BP_MAX a run; src/world/battle_points.py), and the best score of each course is kept (story flag mantine_surf_best_<n>).

Played from a beach's Mantine Surf attendant (common._run_story_event, event {"minigame": "mantine_surf", "course": n,
"travel": the next beach's area}); after the run you are on the far beach. Leaving mid-run (Escape): back on the
beach you set out from."""
import math
import os

import pygame

from src.config import FPS
from src.minigames.base import Minigame
from src.ui import theme

# course -> (from, to, length in percent units a frame base, obstacles (species), obstacle gap seconds)
COURSES = {
    1: ("Big Wave Beach", "Heahea Beach", 1.00, (72, 320), 2.6),
    2: ("Heahea Beach", "Ula'ula Beach", 0.90, (72, 320, 319), 2.2),
    3: ("Ula'ula Beach", "Poni Beach", 0.82, (72, 320, 319, 321), 1.9),
    4: ("Poni Beach", "Big Wave Beach", 0.75, (72, 73, 320, 319, 321), 1.6),
}
FINISH = 100.0
BASE_SPEED = 1.0 / FPS            # (percent of the course a frame at the slowest: about 100 seconds)
MAX_SPEED = 2.2 / FPS
LEAN = 1.0 / (0.9 * FPS)          # (the whole wave face in 0.9 seconds)
CREST = 0.85                      # (y on the wave face from 0 the trough to 1 the lip: a jump from here)
AIR_MIN, AIR_MAX = int(1.3 * FPS), int(2.3 * FPS)
TRICK = 120                       # (a trick's points, times the speed factor and the combo)
BP_PER, BP_MAX = 400, 40
BEST_FLAG = "mantine_surf_best_%d"
WIPEOUT = int(1.6 * FPS)


def bp_for(score):
    """Battle Points for a run's score."""
    return max(0, min(BP_MAX, int(score) // BP_PER))


class MantineSurf(Minigame):
    key = "mantine_surf"
    title = "Mantine Surf"
    how = ("Lean down the wave to build speed and up to its crest, then JUMP! In the air, answer the question to land a "
           "trick - tricks in a row build a combo. Dodge the Pokemon in the water. Reach the far beach!")
    controls = (("Tap top / bottom", "Lean up / down"), ("Tap JUMP", "Jump off the crest"), ("Tap an answer", "Answer"),
                ("Up / Down", "Lean"), ("Space", "Jump"), ("1 / 2 / 3", "Answer"))
    accent = (40, 150, 210)
    in_pool = False   # (only at the beaches' Mantine Surf attendants)
    win_line = "Mantine glides in to the beach!"

    def __init__(self, game, on_done, course=1, **kw):
        self.course = int(course) if int(course) in COURSES else 1
        super().__init__(game, on_done, **kw)

    def goal_text(self):
        a, b, *_ = COURSES[self.course]
        return f"{a} to {b}"

    def progress(self):
        return int(self.dist), int(FINISH)

    # ---- a run
    def setup(self):
        self.dist = 0.0
        self.speed = BASE_SPEED
        self.y = 0.3              # (on the wave face: 0 the trough, 1 the lip)
        self.lean = 0             # (-1 down, 1 up, 0 none: held)
        self.air = 0
        self.air_len = 0
        self.combo = 0
        self.points = 0
        self.question = None      # [text, answer, options, answered: None / True / False]
        self.obstacles = []       # [x (0..1 of the screen), y (wave face), species, hit]
        self.next_obstacle = int(COURSES[self.course][4] * FPS)
        self.wipe = 0
        self.popups = []
        self.scroll = 0.0
        self.final = 0
        self.got_bp = 0

    # ---- input
    def _answer_rects(self):
        n = len(self.question[2]) if self.question else 0
        w, gap = 200, 24
        x0 = self.W // 2 - (n * w + (n - 1) * gap) // 2
        return [pygame.Rect(x0 + i * (w + gap), self.area.top + 86, w, 70) for i in range(n)]

    def _jump_rect(self):
        return pygame.Rect(self.W - 230, self.area.bottom - 150, 200, 110)

    def _answer(self, i):
        q = self.question
        if not q or q[3] is not None or i >= len(q[2]):
            return
        q[3] = str(q[2][i]) == str(q[1])

    def jump(self):
        """Off the crest (only from up near the lip, on the water, not wiped out)."""
        if self.air or self.wipe or self.y < CREST:
            return False
        k = (self.speed - BASE_SPEED) / (MAX_SPEED - BASE_SPEED)
        self.air = self.air_len = int(AIR_MIN + (AIR_MAX - AIR_MIN) * max(0.0, min(1.0, k)))
        self._ask()
        return True

    def on_tap(self, pos):
        for i, r in enumerate(self._answer_rects()):
            if r.collidepoint(pos):
                return self._answer(i)
        if self._jump_rect().collidepoint(pos):
            return self.jump()
        self.lean = 1 if pos[1] < self.area.centery else -1

    def on_release(self, pos):
        self.lean = 0

    def on_key(self, key):
        if key in (pygame.K_UP, pygame.K_w):
            self.lean = 1
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.lean = -1
        elif key in (pygame.K_SPACE, pygame.K_RETURN):
            self.jump()
        elif key in (pygame.K_1, pygame.K_KP1):
            self._answer(0)
        elif key in (pygame.K_2, pygame.K_KP2):
            self._answer(1)
        elif key in (pygame.K_3, pygame.K_KP3):
            self._answer(2)

    def handle_events(self, events):
        for e in events:   # (a key let go stops the lean)
            if e.type == pygame.KEYUP and e.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.lean = 0
        return super().handle_events(events)

    # ---- play
    def _ask(self):
        story = self.game.story_manager
        try:
            text, ans, opts = self.game.math.generate(story.get_math_level(), num_options=3)
        except Exception:   # (no math engine: a plain sum)
            a, b = self.rng.randint(1, 9), self.rng.randint(1, 9)
            text, ans = f"{a} + {b} = ?", a + b
            opts = sorted({ans, ans + 1, max(0, ans - 2)})
        self.question = [text, ans, list(opts), None]

    def _land(self):
        q = self.question
        if q and q[3]:
            self.combo += 1
            k = 1.0 + (self.speed - BASE_SPEED) / (MAX_SPEED - BASE_SPEED)
            pts = int(TRICK * k) * self.combo
            self.points += pts
            self.popups.append([self._px(), self._py() - 110, f"Trick! +{pts}" + (f"  x{self.combo}" if self.combo > 1 else ""),
                                int(1.2 * FPS)])
        else:
            if self.combo:
                self.popups.append([self._px(), self._py() - 110, "Combo lost", int(1.0 * FPS)])
            self.combo = 0
        self.question = None
        self.y = 0.7

    def _wipeout(self):
        self.wipe = WIPEOUT
        self.speed = BASE_SPEED
        self.combo = 0
        self.popups.append([self._px(), self._py() - 110, "Wipeout!", int(1.2 * FPS)])

    def step(self):
        _a, _b, scale, species, gap = COURSES[self.course]
        if self.wipe:
            self.wipe -= 1
        if self.air:
            self.air -= 1
            if self.air == 0:
                self._land()
        else:
            if not self.wipe:   # (leaning: down the face gathers speed, up it loses a little)
                self.y = max(0.0, min(1.0, self.y + self.lean * LEAN))
                if self.lean < 0:
                    self.speed = min(MAX_SPEED, self.speed + 0.012 / FPS)
                elif self.lean > 0:
                    self.speed = max(BASE_SPEED, self.speed - 0.004 / FPS)
        go = self.speed * scale * (0.4 if self.wipe else 1.0)
        self.dist += go * (1.0 if not self.air else 1.15)
        self.scroll += 5 + go * FPS * 4
        # the Pokemon in the water: they come at you
        self.next_obstacle -= 1
        if self.next_obstacle <= 0:
            self.obstacles.append([1.05, self.rng.uniform(0.05, 0.95), self.rng.choice(species), False])
            self.next_obstacle = int(gap * FPS * self.rng.uniform(0.7, 1.3))
        px = self._px() / self.W
        for o in self.obstacles:
            o[0] -= (0.006 + go * 0.6)
            if not o[3] and not self.air and not self.wipe and abs(o[0] - px) < 0.04 and abs(o[1] - self.y) < 0.14:
                o[3] = True
                self._wipeout()
        self.obstacles = [o for o in self.obstacles if o[0] > -0.1]
        for p in self.popups:
            p[1] -= 2
            p[3] -= 1
        self.popups = [p for p in self.popups if p[3] > 0]
        if self.dist >= FINISH:
            self.dist = FINISH
            self.finish()

    def finish(self):
        """At the far beach: the score, its Battle Points, the course's best."""
        from src.world import battle_points
        story = self.game.story_manager
        self.final = self.points
        self.got_bp = battle_points.add_bp(story, bp_for(self.final))
        flag = BEST_FLAG % self.course
        best = int(story.story_flags.get(flag, 0) or 0)
        self.message = f"Score {self.final}! You earned {self.got_bp} BP."
        if self.final > best:
            story.story_flags[flag] = self.final
            self.message += " A new best!"
        else:
            self.message += f" (Best: {best})"
        self.win()

    def win(self):
        msg = self.message
        super().win()
        self.message = msg or self.win_line

    # ---- drawing
    def _px(self):
        return int(self.W * 0.3)

    def _face_top(self):
        return self.area.top + int(self.area.h * 0.44)

    def _face_bottom(self):
        return self.area.bottom - 40

    def _wave_y(self, y):
        return int(self._face_bottom() - y * (self._face_bottom() - self._face_top()))

    def _py(self):
        if self.air:
            t = 1 - self.air / max(1, self.air_len)
            return self._wave_y(1.0) - int(math.sin(math.pi * t) * self.area.h * 0.17)
        return self._wave_y(self.y) + int(math.sin(self.frames / 5) * 3)

    def _mon(self, sid, size):
        cache = MantineSurf.__dict__.get("_imgs")
        if cache is None:
            cache = MantineSurf._imgs = {}
        key = (sid, size)
        if key not in cache:
            img = None
            try:
                sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers", f"{sid}.png")).convert_alpha()
                fw, fh = sheet.get_width() // 4, sheet.get_height() // 4
                frame = sheet.subsurface((0, 2 * fh, fw, fh)).copy()   # (facing right)
                img = pygame.transform.scale(frame, (size, size))
            except (pygame.error, FileNotFoundError, ValueError):
                surf = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.ellipse(surf, (60, 90, 160), surf.get_rect().inflate(-8, -size // 3))
                img = surf
            cache[key] = img
        return cache[key]

    def render(self, screen):
        a = self.area
        top, bot = self._face_top(), self._face_bottom()
        for i in range(0, top - a.top, 8):   # (sky)
            k = i / max(1, top - a.top)
            pygame.draw.rect(screen, (int(110 + 110 * k), int(185 + 50 * k), 255), (0, a.top + i, self.W, 8))
        pygame.draw.rect(screen, (30, 110, 200), (0, top, self.W, a.bottom - top))   # (the wave's face, the lip at top)
        for j in range(6):
            y = top + 12 + j * ((bot - top) // 6)
            for x in range(-160, self.W + 160, 180):
                xx = int((x - self.scroll * (0.5 + j * 0.15)) % (self.W + 320)) - 160
                pygame.draw.arc(screen, (90 + j * 12, 165 + j * 8, 240), (xx, y, 110, 26), 0.3, 2.8, 3)
        lip = [(x, top + int(math.sin((x + self.scroll) / 50.0) * 7)) for x in range(0, self.W + 20, 20)]
        pygame.draw.lines(screen, (245, 252, 255), False, lip, 7)
        crest_y = self._wave_y(CREST)
        pygame.draw.line(screen, (200, 230, 255), (0, crest_y), (self.W, crest_y), 1)
        for o in self.obstacles:   # (the Pokemon in the water)
            img = self._mon(o[2], 150)
            screen.blit(pygame.transform.flip(img, True, False), img.get_rect(center=(int(o[0] * self.W), self._wave_y(o[1]))))
        if self.dist > FINISH - 10:   # (the far beach coming in)
            sx = int(self.W - (self.dist - (FINISH - 10)) / 10 * self.W * 0.45)
            pygame.draw.rect(screen, (240, 216, 150), (sx, top - 40, self.W - sx, a.bottom - top + 40))
        from src.world import rides
        img = rides.picture(self.game, "mantine", (1, 0)) or self._mon(226, 190)   # (Mantine, you on its back: 12-12)
        rot = 18 if self.air else (-10 if self.lean < 0 else 10 if self.lean > 0 else 0)
        if self.wipe and not self.air:
            rot = 90
        if self.air and self.question and self.question[3]:
            rot = int(360 * (1 - self.air / max(1, self.air_len)))
        img = pygame.transform.rotate(img, rot)
        screen.blit(img, img.get_rect(center=(self._px(), self._py())))
        f = self.fonts
        if self.question:
            q = self.question
            box = pygame.Rect(0, 0, 560, 64)
            box.midtop = (self.W // 2, a.top + 14)
            theme.draw_textbox(screen, box)
            theme.shadow_text(screen, q[0], f["button"], box.centerx, box.centery - f["button"].get_height() // 2 + 14, align="center")
            for i, r in enumerate(self._answer_rects()):
                col = theme.POKEMON
                if q[3] is not None:
                    col = (70, 170, 90) if str(q[2][i]) == str(q[1]) else theme.BACK
                theme.command_button(screen, r, f"{i + 1}:  {q[2][i]}", f["label"], col)
        jr = self._jump_rect()
        theme.command_button(screen, jr, "JUMP", f["button"],
                             theme.POKEMON if (self.y >= CREST and not self.air and not self.wipe) else theme.BACK)
        theme.shadow_text(screen, f"SCORE {self.points}", f["button"], 30, a.bottom - 60, color=(255, 255, 255))
        if self.combo > 1:
            theme.shadow_text(screen, f"COMBO x{self.combo}", f["label"], 30, a.bottom - 100, color=(255, 236, 120))
        for x, y, text, _t in self.popups:
            theme.shadow_text(screen, text, f["button"], x, y, align="center", color=(255, 240, 120))
