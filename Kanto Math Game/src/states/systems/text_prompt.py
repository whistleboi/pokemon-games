"""A short text prompt (11-21, Join Avenue's phrases): a title, a question, a box you type in (up to max_len letters);
OK / CANCEL. done(text) gets what was typed, or None. Built like the Name Rater's box (name_rater.py)."""
import pygame

from src.states.base import GameState
from src.ui import rpg
from src.ui.rpg import RpgButton
from src.utils import Utils

ACCENT = (52, 140, 84)


class TextPromptState(GameState):
    uses_keyboard = True

    def text_input_rect(self):   # (a phone's keyboard opens on a tap: src/core/android.py)
        return self.box

    def __init__(self, game, previous_state, title, question, done, max_len=8, start_text=""):
        super().__init__(game)
        self.previous_state, self.title, self.question, self.done, self.max_len = previous_state, title, question, done, max_len
        self.text = start_text[:max_len]
        w = game.width
        self.box = pygame.Rect(w // 2 - 260, 310, 520, 70)
        fonts = game.assets.fonts
        self.btn_ok = RpgButton((w // 2 - 260, 450, 250, 66), "OK", fonts["button"], self.confirm, accent=(60, 150, 70))
        self.btn_cancel = RpgButton((w // 2 + 10, 450, 250, 66), "CANCEL", fonts["button"], self.cancel, accent=(176, 60, 50))

    def start(self):
        for b in (self.btn_ok, self.btn_cancel):
            self.game.ui_manager.add_element(b)

    def stop(self):
        for b in (self.btn_ok, self.btn_cancel):
            if b in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(b)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_RETURN:
                    self.confirm()
                elif event.key == pygame.K_ESCAPE:
                    self.cancel()
                elif len(self.text) < self.max_len and event.unicode and event.unicode.isprintable():
                    self.text = (self.text + Utils.typable(self.game, event.unicode))[:self.max_len]

    def confirm(self):
        text = self.text.strip()
        self._close()
        self.done(text or None)

    def cancel(self):
        self._close()
        self.done(None)

    def _close(self):
        self.stop()
        self.game.change_state(self.previous_state)

    def update(self):
        pass

    def draw(self):
        screen, fonts = self.game.screen, self.game.assets.fonts
        cx = self.game.width // 2
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, cx, 24, self.title, fonts["button"], ACCENT)
        rpg.gilded_frame(screen, pygame.Rect(cx - 400, 170, 800, 390), ACCENT)
        f = fonts["s_med"] if fonts["s_med"].size(self.question)[0] <= 740 else fonts["label"]
        rpg.ink_text(screen, self.question, f, cx, 244, align="center")
        rpg.entry_box(screen, self.box, self.text, fonts["button"])
        rpg.ink_text(screen, f"Up to {self.max_len} letters.", fonts["label"], cx, self.box.bottom + 28, align="center", color=rpg.INK_DIM)
        self.game.ui_manager.draw(screen)
