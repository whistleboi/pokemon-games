"""Sinnoh's version screen (Jordan 12-13): Diamond, Pearl and Platinum's covers with Platinum lit, one line saying it is
the Platinum story, then OK. Nothing to choose: src/world/sinnoh_version.py."""
import pygame

from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD
from src.world import sinnoh_version as sv


class SinnohVersionState(_MenuState):
    def __init__(self, game, next_state_factory):
        super().__init__(game, None)
        self.next_state_factory = next_state_factory
        self.art = []
        for title, pid, lit in sv.COVERS:
            img = game.assets.get_pokemon_image(pid, "normal", False, placeholder=False)
            if img is None and pid > 2000:
                img = game.assets.get_pokemon_image(487, "normal", False)
            img = pygame.transform.scale(img, (220, 220)) if img is not None else None
            if img is not None and not lit:   # (the other two games, dimmed)
                img = img.copy()
                img.fill((90, 90, 90), special_flags=pygame.BLEND_RGB_MULT)
            self.art.append(img)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say([sv.LINE], self.show_ok)

    def show_ok(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [("OK", self.finish, GOLD, None)], self.box_rect.top + 40, width=220, height=70))

    def finish(self):
        self.game.story_manager.story_flags["sinnoh_version"] = sv.VERSION
        self.set_buttons([])
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        w = self.game.width
        top = self.box_rect.top
        screen.fill((16, 16, 26))
        third = w // 3
        for i, (title, _pid, lit) in enumerate(sv.COVERS):
            x = i * third
            pygame.draw.rect(screen, (70, 74, 96) if lit else (30, 30, 40), (x + 12, 90, third - 24, top - 110), border_radius=10)
            if lit:
                pygame.draw.rect(screen, GOLD, (x + 12, 90, third - 24, top - 110), 4, border_radius=10)
            cx = x + third // 2
            img = self.art[i]
            if img is not None:
                screen.blit(img, img.get_rect(center=(cx, 240)))
            Utils.draw_text_outline(screen, title, self.game.assets.fonts["label"], WHITE if lit else (120, 120, 130), cx, 390)
        Utils.draw_text_outline(screen, "SINNOH", self.game.assets.fonts["big"], GOLD, w // 2, 50)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
