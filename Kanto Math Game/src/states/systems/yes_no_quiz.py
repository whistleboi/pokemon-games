"""A YES / NO math quiz (Jordan 11-15: Goldenrod Radio Tower's Radio Card quiz, "math related yes or no equation questions"):
an equation is shown, true or not; answer right N times in a row to win. A wrong answer ends the try.
YesNoQuizState(game, back, rounds, done): done(won) runs after (back is put back first)."""
import random

import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.rpg import RpgButton

ACCENT = (200, 120, 40)


def make_question(rng, level=1):
    """(text, is_true): "7 x 8 = 56?" - right about half the time; a wrong one is off by a little."""
    kind = rng.choice(["+", "-", "x"] if level >= 2 else ["+", "-"])
    if kind == "+":
        a, b = rng.randint(2, 50), rng.randint(2, 50); right = a + b
    elif kind == "-":
        a = rng.randint(10, 90); b = rng.randint(1, a); right = a - b
    else:
        a, b = rng.randint(2, 12), rng.randint(2, 12); right = a * b
    true = rng.random() < 0.5
    shown = right if true else right + rng.choice([-3, -2, -1, 1, 2, 3, 10, -10])
    return f"{a} {kind} {b} = {shown}", true


class YesNoQuizState(GameState):
    def __init__(self, game, back, rounds=5, done=None, title="RADIO CARD QUIZ", host="Quiz lady"):
        super().__init__(game)
        self.back, self.rounds, self.done, self.title, self.host = back, rounds, done, title, host
        self.rng = random.Random()
        level = 2 if len(game.story_manager.badges.get(game.story_manager.get_current_region(), [])) >= 2 else 1
        self.level = level
        self.n = 0
        self.q, self.truth = make_question(self.rng, level)
        self.note = ""
        f = game.assets.fonts
        w = game.width
        self.btn_yes = RpgButton((w // 2 - 320, 470, 300, 100), "YES", f["button"], lambda: self.answer(True), accent=(60, 150, 70))
        self.btn_no = RpgButton((w // 2 + 20, 470, 300, 100), "NO", f["button"], lambda: self.answer(False), accent=(176, 60, 50))
        self.finished = None

    def start(self):
        self.game.ui_manager.add_element(self.btn_yes)
        self.game.ui_manager.add_element(self.btn_no)

    def answer(self, yes):
        if self.finished is not None:
            return
        if yes == self.truth:
            self.n += 1
            if self.n >= self.rounds:
                self.finished = True
                return self._end()
            self.note = f"Correct! {self.rounds - self.n} to go."
            self.q, self.truth = make_question(self.rng, self.level)
        else:
            self.finished = False
            self._end()

    def _end(self):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        if self.done:
            self.done(bool(self.finished))

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_y, pygame.K_1, pygame.K_LEFT):
                    self.answer(True)
                elif e.key in (pygame.K_n, pygame.K_2, pygame.K_RIGHT):
                    self.answer(False)

    def update(self):
        pass

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        cx = self.game.width // 2
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, cx, 24, self.title, f["button"], ACCENT)
        rpg.gilded_frame(screen, pygame.Rect(cx - 400, 120, 800, 490), ACCENT)
        rpg.ink_text(screen, f"{self.host}: Is this right?", f["s_med"], cx, 172, align="center")
        for k in range(self.rounds):   # (a gem for each one right so far)
            rpg.corner_gem(screen, cx + int((k - (self.rounds - 1) / 2) * 44), 216, ACCENT if k < self.n else (74, 60, 46), 11)
        box = pygame.Rect(0, 0, max(460, f["big"].size(self.q)[0] + 120), 120)
        box.center = (cx, 314)
        rpg.inset(screen, box, fill=rpg.LEATHER_DARK, line=rpg.GOLD)
        theme.math_text(screen, self.q, f["big"], box.centerx, box.centery)
        if self.note:
            rpg.gold_text(screen, self.note, f["s_med"], cx, 418, align="center")
        for b in (self.btn_yes, self.btn_no):   # (12-06: the game draws no screen's buttons for it - each draws its own)
            b.draw(screen)
