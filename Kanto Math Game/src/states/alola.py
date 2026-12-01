"""Choose the Sun side or the Moon side when Alola starts (Jordan 11-30, kanto_handoff/questions/ALOLA.md 1: each merges
Sun / Moon with its Ultra game). The same screen as Kalos's X / Y (src/states/kalos.py). The choice: story flag
"alola_version" (src/world/alola_version.py)."""
import pygame

from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD
from src.world import alola_version as av


class AlolaVersionState(_MenuState):
    def __init__(self, game, next_state_factory):
        super().__init__(game, None)
        self.next_state_factory = next_state_factory
        self.art = {}
        for key, v in av.VERSIONS.items():
            img = game.assets.get_pokemon_image(v["legend_id"], "normal", False)
            self.art[key] = pygame.transform.scale(img, (260, 260)) if img is not None else None

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(["Alola! Welcome to the Alola region!",
                  "Here the sun and the moon both watch over the islands...",
                  "Which will watch over your story?"], self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        specs = [(v["title"], (lambda k=key: self.choose(k)), v["accent"], None) for key, v in av.VERSIONS.items()]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=320, height=70))

    def choose(self, key):
        self.game.story_manager.story_flags["alola_version"] = key
        v = av.VERSIONS[key]
        self.say([f"You chose the {v['title'].title()} side!", f"{v['legend']} watches over your story.",
                  "Have a great time in Alola!"], self.finish)

    def finish(self):
        self.set_buttons([])
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        w = self.game.width
        screen.fill((20, 20, 30))
        half = w // 2
        pygame.draw.rect(screen, (92, 52, 18), (0, 0, half, self.box_rect.top))
        pygame.draw.rect(screen, (40, 26, 84), (half, 0, w - half, self.box_rect.top))
        Utils.draw_text_outline(screen, "CHOOSE YOUR STORY", self.game.assets.fonts["big"], GOLD, half, 50)
        for i, (key, v) in enumerate(av.VERSIONS.items()):
            cx = half // 2 + i * half
            img = self.art.get(key)
            if img is not None:
                screen.blit(img, img.get_rect(center=(cx, 250)))
            Utils.draw_text_outline(screen, v["title"], self.game.assets.fonts["label"], WHITE, cx, 410)
            Utils.draw_text_outline(screen, v["legend"], self.game.assets.fonts["caption"], WHITE, cx, 455)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
