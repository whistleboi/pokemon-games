# [REF-0077b: Version choice]
"""Choose a region's story when it starts: Black 2 / White 2, X / Y, the Sun or Moon side, Sword / Shield, Scarlet / Violet
(Jordan: "like Hoenn is Ruby or Sapphire"). One screen for the five (12-17; each had its own copy). What a version is and the
story flag that holds it ("kalos_version"...) stay in src/world/<region>_version.py; the words and colours are SCREENS'.
Hoenn's, Sinnoh's and Orange's starts are screens of their own (hoenn.py, sinnoh.py, orange_start.py).

    needed(story)                            the region whose version is still to be picked ("KALOS"), else None
    VersionState(game, region, next_state)   the screen; next_state() is the state it goes on to
"""
from importlib import import_module

from src.states.poffin import _MenuState
from src.ui import spot_stage
from src.ui.story_page import StoryPage
from src.utils import Utils

WATCHES = "{legend} watches over your story."
# "hello": before the pick; "bye": after it ({title}: as on the button, {name}: "Pokemon X", and the version's own words);
# "back": the two halves' colours; "caption": under the title (the legend's name alone, if not said)
SCREENS = {
    "UNOVA": {"hello": ["Welcome to Unova!",
                        "Two years have passed since Team Plasma's plan. Now the legendary dragons stir again...",
                        "Which story will you play?"],
              "bye": ["You chose {title}!", "{legend} watches over your story, and {kyurem} waits at its end.",
                      "Good luck on your journey!"],
              "back": ((34, 34, 42), (214, 218, 228)), "caption": "{legend}  -  {city}"},
    "KALOS": {"hello": ["Welcome to Kalos!", "Legend tells of a Pokemon of life, and a Pokemon of destruction...",
                        "Which story will you play?"],
              "bye": ["You chose {name}!", WATCHES, "Good luck on your journey!"],
              "back": ((24, 40, 78), (78, 22, 30))},
    "ALOLA": {"hello": ["Alola! Welcome to the Alola region!", "Here the sun and the moon both watch over the islands...",
                        "Which will watch over your story?"],
              "bye": ["You chose the {name} side!", WATCHES, "Have a great time in Alola!"],
              "back": ((92, 52, 18), (40, 26, 84))},
    "GALAR": {"hello": ["Welcome to the Galar region!", "Long ago, a sword and a shield saved Galar from the Darkest Day...",
                        "Which will your story follow?"],
              "bye": ["You chose {name}!", WATCHES, "Have a great time in Galar!"],
              "back": ((24, 52, 110), (110, 24, 48))},
    "PALDEA": {"hello": ["Welcome to Paldea!", "Deep in the Great Crater, the past and the future wait...",
                         "Which story will you play?"],
               "bye": ["You chose {name}!", "Welcome to {academy}. {legend} is waiting for you.", "Your treasure hunt begins!"],
               "back": ((88, 26, 22), (52, 30, 88)), "caption": "{legend}  -  {academy}"},
}


def _module(region):
    return import_module("src.world.%s_version" % region.lower())


def needed(story):
    region = story.get_current_region()
    return region if region in SCREENS and _module(region).needs_choice(story) else None


class VersionState(_MenuState):
    def __init__(self, game, region, next_state_factory):
        super().__init__(game, None)
        self.region, self.screen_of = region, SCREENS[region]
        self.versions = _module(region).VERSIONS
        self.next_state_factory = next_state_factory
        cards = []
        for (key, v), back in zip(self.versions.items(), self.screen_of["back"]):
            night = region == "ALOLA" and "MOON" in key.upper()   # (Moon's story is lit by night)
            cards.append({"accent": v["accent"], "title": v["title"], "caption": self.screen_of.get("caption", "{legend}").format(**v),
                          "img": game.assets.get_pokemon_image(v["legend_id"], "normal", False), "back": back,
                          "place": spot_stage.STORY.get(region), "tint": spot_stage.NIGHT if night else None})
        self.page = StoryPage(game, region, "CHOOSE YOUR STORY", cards)

    def loading(self):
        return self.page.loading()

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(list(self.screen_of["hello"]), self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(self.page.buttons([(v["title"], (lambda k=key: self.choose(k))) for key, v in self.versions.items()]))

    def choose(self, key):
        self.game.story_manager.story_flags[self.region.lower() + "_version"] = key
        if self.region == "GALAR":
            from src.world import gym_swaps   # (Bea and Gordie lead Stow-on-Side's and Circhester's Gyms on Sword)
            gym_swaps.apply(self.game)
        v = self.versions[key]
        self.say([s.format(name=v["title"].title(), **v) for s in self.screen_of["bye"]], self.finish)

    def finish(self):
        self.set_buttons([])
        self.page.release()
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen = self.game.screen
        self.page.draw(screen)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
