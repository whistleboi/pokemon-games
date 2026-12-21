# [REF-0077b: Version choice]
"""Choose a region's story when it starts: Black 2 / White 2, X / Y, the Sun or Moon side, Sword / Shield, Scarlet / Violet
(Jordan: "like Hoenn is Ruby or Sapphire"). One screen for the five (12-17; each had its own copy). What a version is and the
story flag that holds it ("kalos_version"...) stay in src/world/<region>_version.py; the words and colours are SCREENS'.
Hoenn's, Sinnoh's and Orange's starts are screens of their own (hoenn.py, sinnoh.py, orange_start.py).

    needed(story)                            the region whose version is still to be picked ("KALOS"), else None
    VersionState(game, region, next_state)   the screen; next_state() is the state it goes on to
"""
from importlib import import_module

import pygame

from src.states.poffin import _MenuState, _button_row
from src.ui import rpg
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
        self.art = {}
        for key, v in self.versions.items():
            img = game.assets.get_pokemon_image(v["legend_id"], "normal", False)
            self.art[key] = pygame.transform.scale(img, (260, 260)) if img is not None else None

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(list(self.screen_of["hello"]), self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        specs = [(v["title"], (lambda k=key: self.choose(k)), v["accent"], None) for key, v in self.versions.items()]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=320, height=70))

    def choose(self, key):
        self.game.story_manager.story_flags[self.region.lower() + "_version"] = key
        if self.region == "GALAR":
            from src.world import gym_swaps   # (Bea and Gordie lead Stow-on-Side's and Circhester's Gyms on Sword)
            gym_swaps.apply(self.game)
        v = self.versions[key]
        self.say([s.format(name=v["title"].title(), **v) for s in self.screen_of["bye"]], self.finish)

    def finish(self):
        self.set_buttons([])
        self.game.change_state(self.next_state_factory())

    def draw(self):
        screen, f = self.game.screen, self.game.assets.fonts
        w = self.game.width
        rpg.leather_background(screen, rpg.region_color(self.region))
        rpg.ribbon(screen, w // 2, 14, "CHOOSE YOUR STORY", f["button"], rpg.region_color(self.region), min_w=420)
        half = w // 2
        for i, (key, v) in enumerate(self.versions.items()):
            card = pygame.Rect(24 + i * half - (10 if i else 0), 92, half - 34, self.box_rect.top - 92 - 16)
            rpg.gilded_frame(screen, card, v["accent"])
            rpg.stage(screen, pygame.Rect(card.x + 18, card.y + 18, card.w - 36, card.h - 124), self.screen_of["back"][i])
            img = self.art.get(key)
            if img is not None:
                screen.blit(img, img.get_rect(center=(card.centerx, card.y + 18 + (card.h - 124) // 2)))
            rpg.gold_text(screen, v["title"], f["s_med"], card.centerx, card.bottom - 74, align="center", color=rpg.GOLD_LIGHT)
            words = self.screen_of.get("caption", "{legend}").format(**v)
            rpg.ink_text(screen, words, f["label"], card.centerx, card.bottom - 38, align="center", color=rpg.INK_DIM)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
