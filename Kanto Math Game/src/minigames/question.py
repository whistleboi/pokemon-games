"""A minigame that asks quick questions as you play: the question at the top of the play area, three answers under it, taps or 1 / 2 / 3
(12-17; Mantine Surf, the Balloon Race and Pikachu's Beach each had their own copy). When it asks, what an answer is worth and the
rest of the game stay with each. src/core/pad.py finds the answers for a gamepad through _answer_rects."""
import pygame

from src.minigames.base import Minigame
from src.ui import theme

ANSWER_KEYS = ((pygame.K_1, pygame.K_KP1), (pygame.K_2, pygame.K_KP2), (pygame.K_3, pygame.K_KP3))


class QuestionGame(Minigame):
    question = None       # [text, answer, options, answered: None / True / False], or None
    question_drop = 14    # (how far below the box's middle line the question's words start)

    def _ask(self):
        """A question from the game's own generator, at the player's level."""
        story = self.game.story_manager
        try:
            text, ans, opts = self.game.math.generate(story.get_math_level(), num_options=3)
        except Exception:   # (no math engine: a plain sum)
            a, b = self.rng.randint(1, 9), self.rng.randint(1, 9)
            text, ans = f"{a} + {b} = ?", a + b
            opts = sorted({ans, ans + 1, max(0, ans - 2)})
        self.question = [text, ans, list(opts), None]
        from src.core import math_off
        if math_off.on(self.game):   # (math OFF, 12-17: never shown - it counts as answered right, and the game goes on)
            self.question[3] = True
            self._answered()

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
        self._answered()

    def _answered(self):
        """An answer is in (self.question[3]): for a game that acts on it at once."""

    def _tap_answer(self, pos):
        """A tap on an answer: True if it was one."""
        from src.core import math_off
        if math_off.on(self.game):
            return False
        for i, r in enumerate(self._answer_rects()):
            if r.collidepoint(pos):
                self._answer(i)
                return True
        return False

    def _key_answer(self, key):
        """1 / 2 / 3: True if it was one of them."""
        for i, keys in enumerate(ANSWER_KEYS):
            if key in keys:
                self._answer(i)
                return True
        return False

    def _draw_question(self, screen):
        """The question and its answers (once answered, the right one green, the others grey); its box, or None with no question."""
        q, f = self.question, self.fonts
        from src.core import math_off
        if not q or math_off.on(self.game):
            return None
        box = pygame.Rect(0, 0, 560, 64)
        box.midtop = (self.W // 2, self.area.top + 14)
        theme.draw_textbox(screen, box)
        theme.shadow_text(screen, q[0], f["button"], box.centerx, box.centery - f["button"].get_height() // 2 + self.question_drop,
                          align="center")
        for i, r in enumerate(self._answer_rects()):
            col = theme.POKEMON
            if q[3] is not None:
                col = (70, 170, 90) if str(q[2][i]) == str(q[1]) else theme.BACK
            theme.command_button(screen, r, f"{i + 1}:  {q[2][i]}", f["label"], col)
        return box
