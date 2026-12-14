"""Where a new Orange game begins (Jordan 12-13, the optional prologue): at home in Pallet Town, as Orange Islands Beta 5.7
does - Mom, Professor Oak's GS Ball errand and his Pikachu, then the blimp south - or straight off the blimp on Valencia
Island (the usual start, Ivy's partner). Pallet here is Orange's own area ORANGE_PALLET (kanto_handoff/orange_rom_tools
o_batch26.py, odata29.py), not Kanto's: walked once, then never again. Picking it sets story flag orange_pallet_prologue."""
import pygame

from src.states.poffin import _MenuState, _button_row
from src.utils import Utils
from src.config import WHITE, GOLD

PALLET = "ORANGE_PALLET"
PROLOGUE = "orange_pallet_prologue"
WAKE = ("home_2", (4, 6))   # (your room upstairs, 5.7's 4.1)
CHOICES = [("PALLET TOWN", "Start at home: Professor Oak, Pikachu and the blimp", (200, 60, 40)),
           ("VALENCIA ISLAND", "Start off the blimp, with Professor Ivy's partner", (230, 140, 30))]


def needs_choice(game, region):
    """A brand-new Orange game, with the Pallet map built."""
    story = game.story_manager
    if region != "ORANGE":
        return False
    flags = story.story_flags or {}
    if flags.get(PROLOGUE) or flags.get("orange_ivy_met") or flags.get("received_starter_orange"):
        return False
    from src.states.overworld import walk_town as _wt
    return bool(_wt.available(game, PALLET))


def pallet_state(game):
    """Wake up in your room in Pallet Town."""
    from src.states.overworld import AreaTransitionState
    story = game.story_manager
    story.story_flags[PROLOGUE] = True
    story.current_area_key = PALLET
    room, (x, y) = WAKE
    game.walk_town_pos = (PALLET, (x, y), (0, 1))
    game.walk_town_room = (PALLET, room)
    return AreaTransitionState(game, PALLET, initial_message=[
        "You're home in Pallet Town, back from the Indigo League.",
        "Mom's calling from downstairs..."])


class OrangeStartState(_MenuState):
    def __init__(self, game, valencia_factory):
        super().__init__(game, None)
        self.valencia_factory = valencia_factory
        self.art = {}
        for key, pid in (("PALLET TOWN", 25), ("VALENCIA ISLAND", 131)):
            img = game.assets.get_pokemon_image(pid, "normal", False)
            self.art[key] = pygame.transform.scale(img, (220, 220)) if img is not None else None

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(["Welcome to the Orange Islands!",
                  "Your story can begin at home in Pallet Town, where Professor Oak has an errand for you...",
                  "...or right on Valencia Island, the moment the blimp sets you down. Where will you start?"], self.show_choices)

    def show_choices(self):
        self.dialogue_box.set_visibility(False)
        specs = [(title, (lambda t=title: self.choose(t)), accent, None) for title, _sub, accent in CHOICES]
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 40, width=320, height=70))

    def choose(self, title):
        self.set_buttons([])
        if title == "PALLET TOWN":
            self.game.change_state(pallet_state(self.game))
        else:
            self.game.change_state(self.valencia_factory())

    def draw(self):
        screen = self.game.screen
        w = self.game.width
        screen.fill((20, 20, 30))
        half = w // 2
        pygame.draw.rect(screen, (40, 90, 60), (0, 0, half, self.box_rect.top))
        pygame.draw.rect(screen, (30, 90, 140), (half, 0, w - half, self.box_rect.top))
        Utils.draw_text_outline(screen, "WHERE DOES YOUR STORY START?", self.game.assets.fonts["big"], GOLD, half, 50)
        for i, (title, sub, _a) in enumerate(CHOICES):
            cx = half // 2 + i * half
            img = self.art.get(title)
            if img is not None:
                screen.blit(img, img.get_rect(center=(cx, 240)))
            Utils.draw_text_outline(screen, title, self.game.assets.fonts["label"], WHITE, cx, 400)
            Utils.draw_text_outline(screen, sub, self.game.assets.fonts["caption"], WHITE, cx, 445)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
