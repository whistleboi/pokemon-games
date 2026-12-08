"""Choose Pokemon Scarlet (Koraidon) or Pokemon Violet (Miraidon) when Paldea starts (Jordan 12-06,
kanto_handoff/questions/PALDEA.md 7: the story pick at the start, like other regions). The same screen as Kalos's X / Y
(src/states/kalos.py). The choice: story flag "paldea_version" (src/world/paldea_version.py)."""
import pygame

from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD
from src.world import paldea_version as pv


class PaldeaVersionState(_MenuState):
    def __init__(self, game, next_state_factory):
        super().__init__(game, None)
        self.next_state_factory = next_state_factory
        self.art = {}
        for key, v in pv.VERSIONS.items():
            img = game.assets.get_pokemon_image(v["legend_id"], "normal", False)
            self.art[key] = pygame.transform.scale(img, (260, 260)) if img is not None else None

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(["Welcome to Paldea!",
                  "Deep in the Great Crater, the past and the future wait...",
                  "Which story will you play?"], self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        specs = [(v["title"], (lambda k=key: self.choose(k)), v["accent"], None) for key, v in pv.VERSIONS.items()]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=320, height=70))

    def choose(self, key):
        self.game.story_manager.story_flags["paldea_version"] = key
        v = pv.VERSIONS[key]
        self.say([f"You chose {v['title'].title()}!",
                  f"Welcome to {v['academy']}. {v['legend']} is waiting for you.",
                  "Your treasure hunt begins!"], self.finish)

    def finish(self):
        self.set_buttons([])
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        w = self.game.width
        screen.fill((20, 20, 30))
        half = w // 2
        pygame.draw.rect(screen, (88, 26, 22), (0, 0, half, self.box_rect.top))
        pygame.draw.rect(screen, (52, 30, 88), (half, 0, w - half, self.box_rect.top))
        Utils.draw_text_outline(screen, "CHOOSE YOUR STORY", self.game.assets.fonts["big"], GOLD, half, 50)
        for i, (key, v) in enumerate(pv.VERSIONS.items()):
            cx = half // 2 + i * half
            img = self.art.get(key)
            if img is not None:
                screen.blit(img, img.get_rect(center=(cx, 250)))
            Utils.draw_text_outline(screen, v["title"], self.game.assets.fonts["label"], WHITE, cx, 410)
            Utils.draw_text_outline(screen, f"{v['legend']}  -  {v['academy']}", self.game.assets.fonts["caption"],
                                    WHITE, cx, 455)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
