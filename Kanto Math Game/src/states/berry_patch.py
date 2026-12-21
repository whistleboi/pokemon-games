"""Berry screens (Jordan, 11-12: the berry patches): choosing a Berry to plant in soft soil (src/world/berries.py), and
the Pokeblock Kit (ORAS: Lisia's gift with the Contest Pass), which turns Berries into Pokeblocks.

The Kit: two to four different Berries make that many Pokeblocks, as Omega Ruby / Alpha Sapphire (blocks_from, Hoenn
G9 part 4): the colour used most, Rainbow from four colours, "+" more often from rarer Berries."""
import pygame

from src.states.poffin import _MenuState, _button_row
from src.pokemon.poffin import BERRIES, FLAVOR_COLOR, berry_name, berry_label
from src.config import WHITE, GRAY, RED, GREEN
from src.ui import rpg
from src.utils import Utils

BLOCK_OF = {"SPICY": "RED_POKEBLOCK", "DRY": "BLUE_POKEBLOCK", "SWEET": "PINK_POKEBLOCK",
            "BITTER": "GREEN_POKEBLOCK", "SOUR": "YELLOW_POKEBLOCK"}
MAX_KIT_BERRIES = 4
PER_PAGE = 8


# Omega Ruby / Alpha Sapphire's Kit (Hoenn G9 part 4, 12-14; Bulbapedia "Pokeblock"): two to four Berries make that many
# Pokeblocks, of the colour used most (one of them at random on a tie), or Rainbow from four colours; a rarer Berry makes
# "+" blocks more often. Each Berry's colour and rarity is the page's table; the chances for each rarity are ours (the
# page has none).
ORAS_BERRY = {   # rarity: {colour: Berries}
    "very_low": {"RED": "CHERI FIGY LEPPA RAZZ", "BLUE": "BLUK CHESTO ORAN WIKI", "PINK": "MAGO NANAB PECHA PERSIM",
                 "GREEN": "AGUAV RAWST WEPEAR", "YELLOW": "ASPEAR IAPAPA PINAP"},
    "low": {"RED": "POMEG TAMATO", "BLUE": "BELUE CORNN KELPSY PAMTRE", "PINK": "MAGOST QUALOT SPELON",
            "GREEN": "DURIN HONDEW LUM RABUTA WATMEL", "YELLOW": "GREPA NOMEL SITRUS"},
    "medium": {"RED": "CHOPLE HABAN OCCA PAYAPA ROSELI", "BLUE": "COBA PASSHO YACHE", "PINK": "COLBUR KASIB",
               "GREEN": "BABIRI KEBIA RINDO TANGA", "YELLOW": "CHARTI CHILAN SHUCA WACAN"},
    "medium_high": {"BLUE": "APICOT GANLON", "PINK": "KEE PETAYA", "GREEN": "SALAC", "YELLOW": "LIECHI MARANGA"},
    "high": {"RED": "CUSTAP", "BLUE": "ROWAP", "GREEN": "MICLE", "YELLOW": "ENIGMA JABOCA"},
    "sure": {"PINK": "LANSAT", "GREEN": "STARF"},
}
PLUS_CHANCE = {"very_low": 0.05, "low": 0.12, "medium": 0.25, "medium_high": 0.4, "high": 0.6, "sure": 1.0}
_COLOUR_BLOCK = {"RED": "RED_POKEBLOCK", "BLUE": "BLUE_POKEBLOCK", "PINK": "PINK_POKEBLOCK", "GREEN": "GREEN_POKEBLOCK",
                 "YELLOW": "YELLOW_POKEBLOCK"}
_FLAVOR_COLOUR = {"SPICY": "RED", "DRY": "BLUE", "SWEET": "PINK", "BITTER": "GREEN", "SOUR": "YELLOW"}
MIN_KIT_BERRIES = 2


def berry_colour(b):
    """(colour, rarity) of a Berry in ORAS (a Berry not on the page: its strongest flavour's colour, very low)."""
    name = str(b).replace("_BERRY", "")
    for tier, cols in ORAS_BERRY.items():
        for col, names in cols.items():
            if name in names.split():
                return col, tier
    fl = BERRIES.get(b) or {"SPICY": 1}
    return _FLAVOR_COLOUR[max(fl, key=fl.get)], "very_low"


def blocks_from(berries, rng=None):
    """{pokeblock: count} from these Berries (ORAS's Kit)."""
    import random as _random
    rng = rng or _random.Random()
    berries = [b for b in berries if b in BERRIES]
    if not berries:
        return {}
    info = [berry_colour(b) for b in berries]
    counts = {}
    for col, _ in info:
        counts[col] = counts.get(col, 0) + 1
    if len(counts) >= 4:
        block = "RAINBOW_POKEBLOCK"
    else:
        top = max(counts.values())
        block = _COLOUR_BLOCK[rng.choice(sorted(c for c, n in counts.items() if n == top))]
    plus = max(PLUS_CHANCE[t] for _, t in info)
    out = {}
    for _ in berries:
        k = block + ("_PLUS" if rng.random() < plus else "")
        out[k] = out.get(k, 0) + 1
    return out


class _BerryPick(_MenuState):
    """A page of the Bag's Berries as buttons over the map you came from."""
    title = ""

    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.page = 0

    def owned(self):
        return [b for b in BERRIES if self.story.inventory.get(b, 0) > 0]

    def berry_buttons(self, marks=()):
        owned = self.owned()
        self.page = min(self.page, max(0, (len(owned) - 1) // PER_PAGE))
        specs = []
        for b in owned[self.page * PER_PAGE:(self.page + 1) * PER_PAGE]:
            left = self.story.inventory[b] - list(marks).count(b)
            color = FLAVOR_COLOR[max(BERRIES[b], key=BERRIES[b].get)]
            specs.append((f"{'> ' if b in marks else ''}{berry_name(b)} x{left}", (lambda b=b: self.chose(b)), color, self.icon(b)))
        return _button_row(self.game, specs, self.box_rect.top + 14, width=270, height=56)

    def next_page(self):
        self.page = (self.page + 1) % max(1, -(-len(self.owned()) // PER_PAGE))
        self.show()

    def back(self):
        self.set_buttons([])
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.show()

    def draw(self):
        prev = self.previous_state
        if prev is not None and hasattr(prev, "draw"):
            prev.draw()
        veil = pygame.Surface((self.game.width, self.game.height), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 120))
        self.game.screen.blit(veil, (0, 0))
        rpg.ribbon(self.game.screen, self.game.width // 2, 14, self.title, self.game.assets.fonts["label"], (190, 60, 110), min_w=480)
        if not self.dialogue_box.visible and not self.game_on:
            Utils.draw_textbox(self.game.screen, *self.box_rect)
        self.game.ui_manager.draw(self.game.screen)


class PlantBerryState(_BerryPick):
    """Pick the Berry to plant; then(lines) runs back on the map."""
    title = "Which Berry will you plant?"

    def __init__(self, game, previous_state, plant):
        super().__init__(game, previous_state)
        self.plant = plant  # (berry -> lines said back on the map)

    def show(self):
        self.dialogue_box.set_visibility(False)
        controls = [("CANCEL", self.back, RED, None)]
        if len(self.owned()) > PER_PAGE:
            controls.insert(0, ("MORE BERRIES", self.next_page, (90, 90, 140), None))
        self.set_buttons(self.berry_buttons() + _button_row(self.game, controls, self.box_rect.top - 76, width=200, height=56))

    def chose(self, berry):
        self.set_buttons([])
        self.game.change_state(self.previous_state)
        self.plant(berry)


class PokeblockKitState(_BerryPick):
    title = "POKEBLOCK KIT: choose up to 4 different Berries"

    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.selected = []

    def show(self):
        self.dialogue_box.set_visibility(False)
        controls = [("MAKE!", self.make, GREEN if len(self.selected) >= MIN_KIT_BERRIES else GRAY, None), ("BACK", self.back, RED, None)]
        if len(self.owned()) > PER_PAGE:
            controls.insert(1, ("MORE BERRIES", self.next_page, (90, 90, 140), None))
        self.set_buttons(self.berry_buttons(self.selected) + _button_row(self.game, controls, self.box_rect.top - 76, width=200, height=56))

    def chose(self, berry):
        if berry in self.selected:
            self.selected.remove(berry)
        elif len(self.selected) < MAX_KIT_BERRIES:
            self.selected.append(berry)
        self.show()

    def make(self):
        if len(self.selected) < MIN_KIT_BERRIES:   # (ORAS: two to four Berries)
            if self.selected:
                self.say(["Put in at least two Berries!"], self.show)
            return
        inv = self.story.inventory
        for b in self.selected:
            inv[b] -= 1
            if inv[b] <= 0:
                del inv[b]
        made = blocks_from(self.selected)
        for k, n in made.items():
            inv[k] = inv.get(k, 0) + n
        names = ", ".join(berry_name(b) for b in self.selected)
        self.selected = []
        lines = [f"Into the Kit: {names}."] + [f"You made {n} {k.replace('_', ' ').title().replace('Pokeblock', 'Pokéblock').replace(' Plus', ' +')}{'s' if n > 1 else ''}!"
                                               for k, n in made.items()]
        self.game.data.save()
        self.say(lines, self.show if self.owned() else self.back)

    def draw(self):
        super().draw()
        if self.selected and not self.dialogue_box.visible:
            text = "In the Kit: " + ", ".join(f"{berry_name(b)} ({berry_label(b)})" for b in self.selected)
            Utils.draw_text_outline(self.game.screen, text, self.game.assets.fonts["caption"], WHITE, self.game.width // 2, 100)
