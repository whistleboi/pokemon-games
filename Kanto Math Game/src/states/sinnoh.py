"""Sinnoh's version screen (Jordan 12-13): Diamond, Pearl and Platinum's covers with Platinum lit, one line saying it is
the Platinum story, then OK. Nothing to choose: src/world/sinnoh_version.py."""
from src.states.poffin import _MenuState
from src.ui import spot_stage
from src.ui.story_page import StoryPage
from src.utils import Utils
from src.config import GOLD
from src.world import sinnoh_version as sv


class SinnohVersionState(_MenuState):
    def __init__(self, game, next_state_factory):
        super().__init__(game, None)
        self.next_state_factory = next_state_factory
        cards = []
        for title, pid, lit in sv.COVERS:   # (the other two games, dimmed)
            img = game.assets.get_pokemon_image(pid, "normal", False, placeholder=False)
            if img is None and pid > 2000:
                img = game.assets.get_pokemon_image(487, "normal", False)
            cards.append({"accent": GOLD if lit else (96, 92, 110), "title": title, "img": img, "lit": lit, "place": spot_stage.STORY["SINNOH"]})
        self.page = StoryPage(game, "SINNOH", "SINNOH", cards)

    def loading(self):
        return self.page.loading()

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say([sv.LINE], self.show_ok)

    def show_ok(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(self.page.buttons([("OK", self.finish)]))

    def finish(self):
        self.game.story_manager.story_flags["sinnoh_version"] = sv.VERSION
        self.set_buttons([])
        self.page.release()
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        self.page.draw(screen)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
