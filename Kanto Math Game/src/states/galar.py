"""Choose Pokemon Sword or Pokemon Shield when Galar starts (Jordan 12-06). The same screen as Kalos's X / Y
(src/states/kalos.py). The choice: story flag "galar_version" (src/world/galar_version.py)."""
import pygame

from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD
from src.world import galar_version as gv


class GalarVersionState(_MenuState):
    def __init__(self, game, next_state_factory):
        super().__init__(game, None)
        self.next_state_factory = next_state_factory
        self.art = {}
        for key, v in gv.VERSIONS.items():
            img = game.assets.get_pokemon_image(v["legend_id"], "normal", False)
            self.art[key] = pygame.transform.scale(img, (260, 260)) if img is not None else None

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(["Welcome to the Galar region!",
                  "Long ago, a sword and a shield saved Galar from the Darkest Day...",
                  "Which will your story follow?"], self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        specs = [(v["title"], (lambda k=key: self.choose(k)), v["accent"], None) for key, v in gv.VERSIONS.items()]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=320, height=70))

    def choose(self, key):
        self.game.story_manager.story_flags["galar_version"] = key
        from src.world import gym_swaps   # (Bea and Gordie lead Stow-on-Side's and Circhester's Gyms on Sword)
        gym_swaps.apply(self.game)
        v = gv.VERSIONS[key]
        self.say([f"You chose {v['title'].title()}!", f"{v['legend']} watches over your story.",
                  "Have a great time in Galar!"], self.finish)

    def finish(self):
        self.set_buttons([])
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        w = self.game.width
        screen.fill((20, 20, 30))
        half = w // 2
        pygame.draw.rect(screen, (24, 52, 110), (0, 0, half, self.box_rect.top))
        pygame.draw.rect(screen, (110, 24, 48), (half, 0, w - half, self.box_rect.top))
        Utils.draw_text_outline(screen, "CHOOSE YOUR STORY", self.game.assets.fonts["big"], GOLD, half, 50)
        for i, (key, v) in enumerate(gv.VERSIONS.items()):
            cx = half // 2 + i * half
            img = self.art.get(key)
            if img is not None:
                screen.blit(img, img.get_rect(center=(cx, 250)))
            Utils.draw_text_outline(screen, v["title"], self.game.assets.fonts["label"], WHITE, cx, 410)
            Utils.draw_text_outline(screen, v["legend"], self.game.assets.fonts["caption"], WHITE, cx, 455)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
