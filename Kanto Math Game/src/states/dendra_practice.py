"""Tulip's Emotional Spectrum Practice (Alfornada's Gym Test; F10, 12-13): Dendra strikes a pose and you copy the feeling
before the beat runs out, as in Scarlet - its four expression buttons are four here (the arrows, 1-4, or a tap: up Anger,
right Joy, down Surprise, left Excitement, where X, A, B and Y sit on a Switch). You and your lead Pokemon pose along.
PracticeState(game, back, poses, seconds, then): poses [(words, feeling)]; then(passed) runs after back is put back. A
pose missed (wrong or too late) comes round again at the end; the practice is over when every one's been copied."""
import math

import pygame

from src.states.base import GameState
from src.ui import theme
from src.utils import Utils

FEELINGS = [("Anger", "X", (214, 70, 60), (0, -1)), ("Joy", "A", (240, 180, 50), (1, 0)),
            ("Surprise", "B", (80, 160, 230), (0, 1)), ("Excitement", "Y", (230, 110, 180), (-1, 0))]
COLOR = {f[0]: f[2] for f in FEELINGS}
KEYS = {pygame.K_UP: 0, pygame.K_w: 0, pygame.K_RIGHT: 1, pygame.K_d: 1, pygame.K_DOWN: 2, pygame.K_s: 2, pygame.K_LEFT: 3, pygame.K_a: 3,
        pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3}
SHOW = 0.9   # (seconds your pose holds before Dendra's next)


class PracticeState(GameState):
    def __init__(self, game, back, poses, seconds, then):
        super().__init__(game)
        self.back, self.then, self.seconds = back, then, float(seconds)
        self.todo, self.total = [tuple(p) for p in poses], len(poses)
        self.done, self.misses = 0, 0
        self.phase, self.t = "ready", 0.0      # ready -> pose -> answer -> ... -> over
        self.mine, self.good = None, False
        self.last = pygame.time.get_ticks()
        self.backdrop = getattr(back, "_menu_backdrop", None) or game.screen.copy()
        w, h = game.width, game.height
        self.panel = pygame.Rect(0, 0, min(w - 24, 760), min(h - 24, 560))
        self.panel.center = (w // 2, h // 2)
        cx, cy = self.panel.centerx, self.panel.bottom - 112
        self.buttons = [pygame.Rect(0, 0, 168, 48) for _ in FEELINGS]
        for r, f in zip(self.buttons, FEELINGS):
            r.center = (cx + f[3][0] * 178, cy + f[3][1] * 54)
        self.dendra = self._person("dendra.png", 220)
        self.lead = next((p for p in game.story_manager.player_team if p and getattr(p, "current_hp", 1) > 0), None)

    def _person(self, name, size):
        from src.states.overworld.stream_overlay import _host_img
        return _host_img(name, size)

    # ---------------------------------------------------------------- playing
    def answer(self, i):
        """You pose: FEELINGS[i]."""
        if self.phase != "pose":
            return
        self._settle(FEELINGS[i][0])

    def _settle(self, mine):
        want = self.todo.pop(0)
        self.mine, self.good = mine, mine == want[1]
        if self.good:
            self.done += 1
        else:
            self.misses += 1
            self.todo.append(want)
        self.shown = want
        self.phase, self.t = "answer", 0.0

    def leave(self, passed):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.then(passed)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.leave(False)
                if self.phase == "ready":
                    self.phase, self.t = "pose", 0.0
                elif e.key in KEYS:
                    self.answer(KEYS[e.key])
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.phase == "ready":
                    self.phase, self.t = "pose", 0.0
                    continue
                for i, r in enumerate(self.buttons):
                    if r.collidepoint(e.pos):
                        self.answer(i)

    def update(self):
        now = pygame.time.get_ticks()
        self.t += min(0.2, (now - self.last) / 1000)
        self.last = now
        if self.phase == "pose" and self.t >= self.seconds:
            self._settle(None)
        elif self.phase == "answer" and self.t >= SHOW:
            if not self.todo:
                return self.leave(True)
            self.phase, self.t = "pose", 0.0

    # ---------------------------------------------------------------- drawing
    def draw(self):
        screen, f, p = self.game.screen, self.game.assets.fonts, self.panel
        screen.blit(self.backdrop, (0, 0))
        from src.ui import rpg
        accent = (232, 120, 40)   # (Dendra's orange - batch 15)
        dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dim.fill((8, 6, 10, 120))
        screen.blit(dim, (0, 0))
        rpg.gilded_frame(screen, p, accent, radius=14)
        rpg.stage(screen, pygame.Rect(p.x + 22, p.y + 76, p.w - 44, 262), accent)

        def words(text, x, y, col=(255, 255, 255), font="label", align="left"):
            Utils.draw_text_outline(screen, text, f[font], col, x, y, align=align, outline_color=(14, 14, 18), thickness=2)
        rpg.gold_text(screen, "Emotional Spectrum Practice", f["label"], p.x + 28, p.y + 30, color=rpg.GOLD_LIGHT)
        rpg.gold_text(screen, "{}/{}".format(self.done, self.total), f["label"], p.right - 28, p.y + 30, align="right")
        floor = p.y + 318
        pose = self.todo[0] if self.phase == "pose" else getattr(self, "shown", None) if self.phase == "answer" else None
        self._figure(screen, self.dendra, (p.x + p.w * 27 // 100, floor), pose[1] if pose else None)
        mine = self.mine if self.phase == "answer" else None
        self._figure(screen, self._me(), (p.x + p.w * 64 // 100, floor), mine)
        if self.lead is not None and getattr(self.lead, "image", None) is not None:
            self._figure(screen, self._mon(), (p.x + p.w * 83 // 100, floor), mine, small=True)
        if self.phase == "ready":
            line = "Copy my feeling before the beat runs out! Press any key."
        elif self.phase == "pose":
            line = pose[0]
        else:
            line = "Perfect!" if self.good else "Too slow! We'll do that one again." if self.mine is None else "Not quite - that was {}!".format(self.shown[1])
        words(line, p.centerx, floor + 24, (150, 235, 150) if self.phase == "answer" and self.good else (255, 255, 255), align="center")
        if self.phase == "pose":   # (the beat running out)
            left = max(0.0, 1 - self.t / self.seconds)
            rpg.meter(screen, pygame.Rect(p.x + 28, p.y + 54, p.w - 56, 10), left, (90, 200, 120) if left > 0.35 else (230, 90, 70))
        mouse = pygame.mouse.get_pos()
        for r, (name, key, col, _w) in zip(self.buttons, FEELINGS):
            rpg.plate(screen, r, name.upper(), f["caption"], accent=col, active=r.collidepoint(mouse))

    def _me(self):
        """You, big: your walking figure facing the front."""
        if not hasattr(self, "_me_img"):
            st, img = self.back, None
            try:
                was, st.facing = getattr(st, "facing", (0, 1)), (0, 1)
                try:
                    img = st._player_img()
                finally:
                    st.facing = was
            except (AttributeError, pygame.error):
                img = None
            self._me_img = None
            if img is not None:
                box = img.get_bounding_rect()
                img = img.subsurface(box).copy()
                k = max(1, int(180 / max(1, img.get_height())))
                self._me_img = pygame.transform.scale(img, (img.get_width() * k, img.get_height() * k))
        return self._me_img

    def _mon(self):
        if not hasattr(self, "_mon_img"):
            img = self.lead.image
            box = img.get_bounding_rect()
            img = img.subsurface(box) if box.w and box.h else img
            k = 130 / max(img.get_size())
            self._mon_img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
        return self._mon_img

    def _figure(self, screen, img, feet, feeling, small=False):
        """Someone posing: Joy sways, Anger shakes, Surprise jumps back, Excitement bounces - a mark of it by their head."""
        if img is None:
            return
        t, dx, dy = pygame.time.get_ticks() / 1000, 0, 0
        if feeling == "Joy":
            dx = int(10 * math.sin(t * 6))
        elif feeling == "Anger":
            dx = int(4 * math.sin(t * 45))
        elif feeling == "Surprise":
            dy = -int(26 * abs(math.sin(min(1.0, self.t / 0.35) * math.pi)))
        elif feeling == "Excitement":
            dy = -int(20 * abs(math.sin(t * 9)))
        r = img.get_rect(midbottom=(feet[0] + dx, feet[1] + dy))
        pygame.draw.ellipse(screen, (20, 22, 32), (feet[0] - r.w // 3, feet[1] - 7, r.w * 2 // 3, 14))
        screen.blit(img, r)
        if feeling:
            self._mark(screen, feeling, (r.right - r.w // 6, r.y + (6 if small else 12)))

    def _mark(self, screen, feeling, at):
        x, y = at
        col = COLOR[feeling]
        pygame.draw.circle(screen, (20, 20, 30), at, 21)
        pygame.draw.circle(screen, (255, 255, 255), at, 18)
        if feeling == "Joy":         # (a note)
            pygame.draw.circle(screen, col, (x - 4, y + 7), 6)
            pygame.draw.lines(screen, col, False, [(x + 1, y + 7), (x + 1, y - 10), (x + 9, y - 6)], 4)
        elif feeling == "Anger":     # (the cross of creases)
            for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                pygame.draw.lines(screen, col, False, [(x + sx * 3, y + sy * 11), (x + sx * 3, y + sy * 3), (x + sx * 11, y + sy * 3)], 3)
        elif feeling == "Surprise":  # (!)
            pygame.draw.line(screen, col, (x, y - 11), (x, y + 2), 6)
            pygame.draw.circle(screen, col, (x, y + 9), 4)
        else:                        # (a star)
            pts = [(x + math.sin(i * math.pi / 5) * (12 if i % 2 == 0 else 5), y - math.cos(i * math.pi / 5) * (12 if i % 2 == 0 else 5)) for i in range(10)]
            pygame.draw.polygon(screen, col, pts)
