"""The balloon race (Pokemon Legends: Arceus's balloon races, Taggart's; Jordan 12-02: "build it now").

On Braviary's back across one of Hisui's areas, side on: balloons drift in on the wind, and you steer Braviary up and
down into them. Each balloon you reach asks a quick question from the game's own question generator (the same levels
as battles, game.math); answered right while you still hold it, it pops (+1). Wrong, or too slow, and it floats away.
Pop the course's target before the time runs out to win. Each course keeps its best (story flag balloon_best_<area>),
and its first win pays its prize (Taggart's, given by the event that starts the race).

Played from a balloon-race host on the walked Hisui maps (common._run_story_event, event {"minigame": "balloon_race",
"course": "ha_area01".."ha_area05"}; the host's own flags and prize come from the event's "flag" / "gift_item" on a
win: dev/builders/town_maps/hisui.py)."""
import math
import os

import pygame

from src.config import FPS
from src.minigames.base import Minigame
from src.ui import theme

# course -> (area name, balloons to pop, seconds, balloon gap seconds, wind speed (screen widths a second))
COURSES = {
    "ha_area01": ("the Obsidian Fieldlands", 12, 60, 1.6, 0.20),
    "ha_area03": ("the Cobalt Coastlands", 16, 60, 1.4, 0.24),
    "ha_area04": ("the Coronet Highlands", 18, 60, 1.3, 0.26),
    "ha_area05": ("the Alabaster Icelands", 20, 60, 1.2, 0.28),
    "ultimate": ("all of Hisui", 40, 120, 0.9, 0.30),   # (PLA's Ultimate Balloon Race, request 105: forty balloons)
}
BEST_FLAG = "balloon_best_%s"
CLIMB = 1.0 / (0.8 * FPS)         # (Braviary across the whole sky in 0.8 seconds)
HOLD = int(3.5 * FPS)             # (how long you hold a balloon while you answer)
REACH = 0.06                      # (how near counts as reaching one: screen widths / sky heights)
COLOURS = ((230, 70, 70), (250, 200, 60), (80, 150, 235), (120, 200, 90), (220, 120, 220))


class BalloonRace(Minigame):
    key = "balloon_race"
    title = "Balloon Race"
    how = ("Steer Braviary up and down into the balloons. Reach one and answer its question to pop it - quickly, before"
           " it slips away! Pop enough balloons before the time runs out.")
    controls = (("Tap top / bottom", "Fly up / down"), ("Tap an answer", "Answer"),
                ("Up / Down", "Fly"), ("1 / 2 / 3", "Answer"))
    accent = (200, 90, 90)
    in_pool = False   # (only at the balloon-race hosts)
    win_line = "Braviary swoops down, proud of you!"

    def __init__(self, game, on_done, course="ha_area01", **kw):
        self.course = course if course in COURSES else "ha_area01"
        super().__init__(game, on_done, **kw)

    def target(self):
        return COURSES[self.course][1]

    def goal_text(self):
        _name, goal, secs, *_ = COURSES[self.course]
        return f"Pop {goal} balloons in {secs}s"

    def progress(self):
        return self.popped, self.target()

    # ---- a race
    def setup(self):
        self.y = 0.5              # (Braviary's height: 0 the bottom of the sky, 1 the top)
        self.climb = 0            # (-1 down, 1 up, 0 none: held)
        self.popped = 0
        self.balloons = []        # [x (0..1 of the screen), y (0..1 of the sky), colour, bob phase]
        self.next_balloon = int(0.6 * FPS)
        self.held = None          # [balloon, frames left]
        self.question = None      # [text, answer, options, answered: None / True / False]
        self.popups = []
        self.scroll = 0.0
        self.left = int(COURSES[self.course][2] * FPS)
        self.final = 0

    # ---- input
    def _answer_rects(self):
        n = len(self.question[2]) if self.question else 0
        w, gap = 200, 24
        x0 = self.W // 2 - (n * w + (n - 1) * gap) // 2
        return [pygame.Rect(x0 + i * (w + gap), self.area.top + 86, w, 70) for i in range(n)]

    def _answer(self, i):
        q = self.question
        if not q or q[3] is not None or i >= len(q[2]):
            return
        q[3] = str(q[2][i]) == str(q[1])
        self._settle()

    def on_tap(self, pos):
        for i, r in enumerate(self._answer_rects()):
            if r.collidepoint(pos):
                return self._answer(i)
        self.climb = 1 if pos[1] < self._sky_y(0.5) else -1

    def on_release(self, pos):
        self.climb = 0

    def on_key(self, key):
        if key in (pygame.K_UP, pygame.K_w):
            self.climb = 1
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.climb = -1
        elif key in (pygame.K_1, pygame.K_KP1):
            self._answer(0)
        elif key in (pygame.K_2, pygame.K_KP2):
            self._answer(1)
        elif key in (pygame.K_3, pygame.K_KP3):
            self._answer(2)

    def handle_events(self, events):
        for e in events:   # (a key let go: Braviary glides level)
            if e.type == pygame.KEYUP and e.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.climb = 0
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

    def grab(self, balloon):
        """Braviary reaches a balloon: hold it, and its question comes up."""
        self.balloons.remove(balloon)
        self.held = [balloon, HOLD]
        self._ask()

    def _settle(self):
        """The held balloon's answer is in (or its time is up): popped, or away on the wind."""
        q, held = self.question, self.held
        if held is None:
            return
        if q and q[3]:
            self.popped += 1
            self.popups.append([self._px(), self._sky_y(self.y) - 90, "POP! %d" % self.popped, int(1.0 * FPS)])
        else:
            self.popups.append([self._px(), self._sky_y(self.y) - 90, "It slipped away...", int(1.0 * FPS)])
        self.held, self.question = None, None

    def step(self):
        _name, goal, _secs, gap, wind = COURSES[self.course]
        self.left -= 1
        self.y = max(0.0, min(1.0, self.y + self.climb * CLIMB))
        self.scroll += 4
        if self.held is not None:
            self.held[1] -= 1
            if self.held[1] <= 0:
                self._settle()
        self.next_balloon -= 1
        if self.next_balloon <= 0:   # (a balloon on the wind: never quite where the last one was)
            self.balloons.append([1.05, self.rng.uniform(0.08, 0.92), self.rng.choice(COLOURS), self.rng.uniform(0, 6.3)])
            self.next_balloon = int(gap * FPS * self.rng.uniform(0.7, 1.2))
        px = self._px() / self.W
        for b in list(self.balloons):
            b[0] -= wind / FPS
            if self.held is None and abs(b[0] - px) < REACH and abs(self._bob(b) - self.y) < REACH * 2:
                self.grab(b)
        self.balloons = [b for b in self.balloons if b[0] > -0.1]
        for p in self.popups:
            p[1] -= 2
            p[3] -= 1
        self.popups = [p for p in self.popups if p[3] > 0]
        if self.popped >= goal:
            self.finish()
        elif self.left <= 0:
            self.finish()

    def finish(self):
        """Time's up (or the target's reached): the course's best, and a win at the target."""
        story = self.game.story_manager
        self.final = self.popped
        flag = BEST_FLAG % self.course
        best = int(story.story_flags.get(flag, 0) or 0)
        if self.final > best:
            story.story_flags[flag] = self.final
        if self.final >= self.target():
            self.message = f"{self.final} balloons popped! " + ("A new best!" if self.final > best else f"(Best: {max(best, self.final)})")
            msg = self.message
            super().win()
            self.message = msg
        else:
            self.lose(f"{self.final} of {self.target()} balloons popped. So close!")

    # ---- drawing
    def _px(self):
        return int(self.W * 0.28)

    def _sky_y(self, y):
        top, bot = self.area.top + 40, self.area.bottom - 60
        return int(bot - y * (bot - top))

    def _bob(self, b):
        return b[1] + 0.02 * math.sin(self.frames / 12.0 + b[3])

    def _braviary(self, size):
        cache = BalloonRace.__dict__.get("_imgs")
        if cache is None:
            cache = BalloonRace._imgs = {}
        if size not in cache:
            img = None
            for name in ("2050.png", "628.png"):   # (Hisuian Braviary's following sheet, else Braviary's)
                try:
                    sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers", name)).convert_alpha()
                    fw, fh = sheet.get_width() // 4, sheet.get_height() // 4
                    img = pygame.transform.scale(sheet.subsurface((0, 2 * fh, fw, fh)).copy(), (size, size))   # (facing right)
                    break
                except (pygame.error, FileNotFoundError, ValueError):
                    continue
            if img is None:
                img = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.ellipse(img, (190, 120, 200), img.get_rect().inflate(-10, -size // 3))
            cache[size] = img
        return cache[size]

    def _balloon(self, screen, x, y, col, held=False):
        r = pygame.Rect(0, 0, 46, 56)
        r.center = (x, y)
        pygame.draw.line(screen, (90, 90, 90), (x, r.bottom), (x - 6 if held else x + 4, r.bottom + 34), 2)
        pygame.draw.ellipse(screen, col, r)
        pygame.draw.ellipse(screen, (255, 255, 255), (r.x + 9, r.y + 9, 12, 16))
        pygame.draw.ellipse(screen, (40, 40, 40), r, 2)

    def render(self, screen):
        a = self.area
        for i in range(0, a.h, 8):   # (the sky)
            k = i / max(1, a.h)
            pygame.draw.rect(screen, (int(120 + 90 * k), int(180 + 50 * k), 255), (0, a.top + i, self.W, 8))
        for j, (yy, sp) in enumerate(((0.75, 0.3), (0.5, 0.5), (0.3, 0.8))):   # (clouds going by)
            for x in range(-200, self.W + 200, 360):
                xx = int((x - self.scroll * sp + j * 140) % (self.W + 400)) - 200
                pygame.draw.ellipse(screen, (250, 252, 255), (xx, self._sky_y(yy) - 18, 160, 40))
        ground = self.area.bottom - 40   # (the land far below)
        pygame.draw.rect(screen, (90, 150, 90), (0, ground, self.W, a.bottom - ground))
        for b in self.balloons:
            self._balloon(screen, int(b[0] * self.W), self._sky_y(self._bob(b)), b[2])
        img = self._braviary(150)
        tilt = 14 if self.climb > 0 else (-14 if self.climb < 0 else 0)
        rimg = pygame.transform.rotate(img, tilt)
        py = self._sky_y(self.y) + int(math.sin(self.frames / 6.0) * 4)
        screen.blit(rimg, rimg.get_rect(center=(self._px(), py)))
        if self.held is not None:
            self._balloon(screen, self._px() + 60, py - 70, self.held[0][2], held=True)
        f = self.fonts
        if self.question:
            q = self.question
            box = pygame.Rect(0, 0, 560, 64)
            box.midtop = (self.W // 2, a.top + 14)
            theme.draw_textbox(screen, box)
            theme.shadow_text(screen, q[0], f["button"], box.centerx, box.centery - f["button"].get_height() // 2 + 14, align="center")
            for i, r in enumerate(self._answer_rects()):
                theme.command_button(screen, r, f"{i + 1}:  {q[2][i]}", f["label"], theme.POKEMON)
            if self.held is not None:   # (the time left to answer)
                w = int(560 * self.held[1] / HOLD)
                pygame.draw.rect(screen, (255, 220, 90), (box.x, box.bottom + 4, w, 6))
        theme.shadow_text(screen, f"POPPED {self.popped} / {self.target()}", f["button"], 30, a.bottom - 60, color=(255, 255, 255))
        theme.shadow_text(screen, f"TIME {max(0, self.left) // FPS}", f["button"], self.W - 220, a.bottom - 60, color=(255, 255, 255))
        for x, y, text, _t in self.popups:
            theme.shadow_text(screen, text, f["button"], x, y, align="center", color=(255, 240, 120))
