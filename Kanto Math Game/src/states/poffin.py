# [REF-0073: Poffin House and Poffin Case]
"""
Hearthome's Poffin House: pick up to three different berries, then stir the
batter through its three stages as in Platinum (12-20: no math): follow the
arrow, slowly while it's runny (too fast spills) and faster as it thickens (too
slow burns). How well it's stirred sets the Poffin's level and smoothness. The Poffin Case feeds Poffins to Pokemon.
"""
import math
import random
import pygame

from src.states.base import GameState
from src.ui.dialogue import ClassicDialogueBox
from src.ui import cook_games, rpg, show_art
from src.utils import Utils
from src.config import WHITE, GOLD, GRAY, RED, GREEN
from src.pokemon.poffin import (
    BERRIES, FLAVORS, FLAVOR_COLOR, COOK_STAGES, STIRS_PER_STAGE, STIR_MS, MAX_BERRIES_PER_POFFIN, MAX_POFFINS,
    BASIC_BERRIES, berry_name, berry_label, cook, poffin_label, poffin_color, feed_poffin,
)


def _kitchen(surface, width, height):
    surface.fill((70, 45, 35))
    pygame.draw.rect(surface, (120, 85, 60), (0, int(height * 0.55), width, height))
    for x in range(0, width, 80):
        pygame.draw.line(surface, (95, 65, 45), (x, int(height * 0.55)), (x, height), 2)
    pygame.draw.rect(surface, (230, 210, 170), (0, 0, width, 30))


POT_Y, POT_SCALE = 278, 3


def _cloth(game, surface):
    """Platinum's checked tablecloth over the whole screen."""
    img = show_art.pic(game, "poffin/pot", POT_SCALE)
    if img is None:
        return surface.fill((250, 214, 160))
    n = 16 * POT_SCALE
    tile = img.subsurface((0, 0, n, n))
    ox, oy = (surface.get_width() // 2 - img.get_width() // 2) % n - n, (POT_Y - img.get_height() // 2) % n - n
    for y in range(oy, surface.get_height(), n):
        for x in range(ox, surface.get_width(), n):
            surface.blit(tile, (x, y))


def _button_row(game, specs, top, width=230, height=60, per_row=4):
    """specs: (text, callback, color, icon). Returns the Buttons laid out centred in rows."""
    buttons = []
    for r in range(0, len(specs), per_row):
        row = specs[r:r + per_row]
        total = len(row) * (width + 14) - 14
        x = game.width // 2 - total // 2
        for i, (text, cb, color, icon) in enumerate(row):
            buttons.append(rpg.RpgButton((x + i * (width + 14), top + (r // per_row) * (height + 10), width, height),
                                         text, game.assets.fonts["caption"], cb, accent=color or (60, 90, 200), icon=icon))
    return buttons


class _MenuState(GameState):
    """Shared plumbing: a dialogue box plus a set of menu buttons, and a mini-game played in their place."""

    game_on = None      # (the mini-game being played: src/ui/cook_games.py)
    game_then = None
    own_arrows = property(lambda self: "enter" if self.game_on else None)   # (its arrows and Enter stir and press)

    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.box_rect = Utils.get_full_dialogue_rect(game)
        self.dialogue_box = ClassicDialogueBox(self.box_rect, [], game.assets.fonts["med"], visible=False)
        self.buttons = []

    def set_buttons(self, buttons):
        for btn in self.buttons:
            if btn in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(btn)
        self.buttons = buttons
        for btn in buttons:
            self.game.ui_manager.add_element(btn)

    def say(self, lines, then):
        self.set_buttons([])
        self.dialogue_box.reset(lines)
        self.dialogue_box.callback = then

    def play_game(self, game, then):
        """Plays a mini-game in the menu's place; then() runs when it's done."""
        self.dialogue_box.set_visibility(False)
        self.set_buttons([])
        self.game_on, self.game_then = game, then
        self.clock = pygame.time.get_ticks()

    def tick_game(self, ms):
        """The mini-game goes on by ms."""
        self.game_on.update(ms)
        if self.game_on.done:
            then, self.game_then = self.game_then, None
            then()
            if self.game_then is None:
                self.game_on = None

    def icon(self, item):
        img = self.game.assets.get_item_image(item)
        return pygame.transform.scale(img, (32, 32)) if img else None

    def handle_events(self, events):
        if self.game_on:
            for e in events:
                self.game_on.handle(e)

    def update(self):
        self.dialogue_box.update()
        if self.game_on:
            now = pygame.time.get_ticks()
            ms, self.clock = min(100, now - self.clock), now
            self.tick_game(ms)


# ---------------------------------------------------------------------------
class PoffinHouseState(_MenuState):
    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.npc_sprite = game.assets.get_trainer_image("beauty.png")
        self.pending = self._welcome()

    def _welcome(self):
        flags, inv = self.story.story_flags, self.story.inventory
        if flags.get("poffin_case_received"):
            return ["Welcome back to the Poffin House!", "Shall we cook something tasty?"]
        flags["poffin_case_received"] = True
        inv["POFFIN_CASE"] = 1
        lines = ["Welcome to the Poffin House!",
                 "Poffins are treats cooked from berries. Pokemon adore them!",
                 "Each flavor raises a contest condition: Spicy for Cool, Dry for Beauty,",
                 "Sweet for Cute, Bitter for Smart and Sour for Tough.",
                 "Stir round the way the arrow points. Too fast spills it, too slow burns it!",
                 "And never use the same berry twice in one batch. It turns out foul!",
                 "Here, take this POFFIN CASE to keep your Poffins in."]
        if not flags.get("has_berry_pouch"):
            flags["has_berry_pouch"] = True
            inv["BERRY_POUCH"] = 1
            for b in BASIC_BERRIES:
                inv[b] = inv.get(b, 0) + 2
            lines.append("You don't have berries? Have a BERRY POUCH and a few to start!")
        lines.append("You received the POFFIN CASE!")
        return lines

    def show_menu(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [
            ("COOK POFFINS", self.cook, (200, 110, 60), self.icon("POFFIN_CASE")),
            ("POFFIN CASE", self.open_case, (170, 120, 200), None),
            ("LEAVE", self.leave, RED, None)], self.box_rect.top + 45))

    def cook(self):
        if not any(self.story.inventory.get(b, 0) for b in BERRIES):
            self.say(["You don't have any berries!",
                      "Pick them from berry trees on Sinnoh's routes, or buy some in Floaroma."],
                     self.show_menu)
            return
        if len(self.story.poffins) >= MAX_POFFINS:
            self.say(["Your Poffin Case is full! Feed some Poffins to your Pokemon first."], self.show_menu)
            return
        self.set_buttons([])
        self.game.change_state(PoffinCookState(self.game, self))

    def open_case(self):
        self.set_buttons([])
        self.game.change_state(PoffinCaseState(self.game, self))

    def leave(self):
        self.set_buttons([])
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, self.show_menu)
        else:
            self.show_menu()

    def draw(self):
        room = show_art.pic(self.game, "poffin/room", 5)
        self.game.screen.fill((255, 211, 160))
        if room:
            self.game.screen.blit(room, (0, -100))
        rpg.ribbon(self.game.screen, self.game.width // 2, 14, "POFFIN HOUSE", self.game.assets.fonts["button"], (200, 110, 60), min_w=380)
        if self.npc_sprite:
            img = pygame.transform.smoothscale(self.npc_sprite, (240, 240))
            self.game.screen.blit(img, img.get_rect(midbottom=(self.game.width // 2, self.box_rect.top - 10)))
        if not self.dialogue_box.visible:
            Utils.draw_textbox(self.game.screen, *self.box_rect)
        self.game.ui_manager.draw(self.game.screen)


# ---------------------------------------------------------------------------
class PoffinCookState(_MenuState):
    def __init__(self, game, house):
        super().__init__(game, house)
        self.house = house
        self.phase = "SELECT"
        self.selected = []
        self.page = 0

    # -- choosing berries -------------------------------------------------
    def owned_berries(self):
        return [b for b in BERRIES if self.story.inventory.get(b, 0) > 0]

    def show_select(self):
        self.phase = "SELECT"
        self.dialogue_box.set_visibility(False)
        owned = self.owned_berries()
        per_page = 8
        self.page = min(self.page, max(0, (len(owned) - 1) // per_page))
        specs = []
        for b in owned[self.page * per_page:(self.page + 1) * per_page]:
            left = self.story.inventory[b] - self.selected.count(b)
            mark = "> " if b in self.selected else ""
            color = FLAVOR_COLOR[max(BERRIES[b], key=BERRIES[b].get)]
            specs.append((f"{mark}{berry_name(b)} x{left}", (lambda b=b: self.toggle(b)), color, self.icon(b)))
        buttons = _button_row(self.game, specs, self.box_rect.top + 14, width=270, height=56)
        y = self.box_rect.top - 76
        controls = [("COOK!", self.begin_cooking, GREEN if self.selected else GRAY, None),
                    ("BACK", self.back, RED, None)]
        if len(owned) > per_page:
            controls.insert(1, ("MORE BERRIES", self.next_page, (90, 90, 140), None))
        buttons += _button_row(self.game, controls, y, width=200, height=56)
        self.set_buttons(buttons)

    def toggle(self, berry):
        if berry in self.selected:
            self.selected.remove(berry)
        elif len(self.selected) < MAX_BERRIES_PER_POFFIN:
            self.selected.append(berry)
        self.show_select()

    def next_page(self):
        self.page = (self.page + 1) % max(1, math.ceil(len(self.owned_berries()) / 8))
        self.show_select()

    def back(self):
        self.set_buttons([])
        self.game.change_state(self.house)

    # -- cooking -----------------------------------------------------------
    def begin_cooking(self):
        if not self.selected:
            return
        inv = self.story.inventory
        for b in self.selected:
            inv[b] -= 1
            if inv[b] <= 0:
                del inv[b]
        self.berries = list(self.selected)
        self.selected = []
        self.stir = 0
        self.good = self.quick = self.mistakes = 0
        self.last_result = ""
        self.spoon = cook_games.Spoon((self.game.width // 2, POT_Y))
        self.way = 1
        self.phase = "COOK"
        names = ", ".join(berry_name(b) for b in self.berries)
        self.say([f"Into the pot: {names}!", "Drag round the pot (or hold an arrow key) the way the arrow points!",
                  COOK_STAGES[0][0]], self.next_stir)

    def stage(self):
        return min(self.stir // STIRS_PER_STAGE, len(COOK_STAGES) - 1)

    def next_stir(self):
        """The next stretch of stirring; the arrow may turn round (Platinum's does)."""
        if self.stir:
            self.way = random.choice((1, -1))
        self.phase = "STIR"
        self.play_game(cook_games.StirGame(self.spoon, COOK_STAGES[self.stage()][1], STIR_MS, self.way), self.stirred)

    def stirred(self):
        g = self.game_on
        grade = g.grade()
        if grade == 0:
            self.mistakes += 1
            self.last_result = "Oops! Some batter spilled out!" if g.spilled() else "Too slow... the batter burned a little!"
        else:
            self.good += 1
            self.quick += grade == 2
            self.last_result = "Perfect stirring!" if grade == 2 else "Nice stirring!"
        self.stir += 1
        if self.stir >= STIRS_PER_STAGE * len(COOK_STAGES):
            self.phase = "COOK"
            self.say([self.last_result, "Done! The Poffin is ready!"], self.finish)
        else:
            self.next_stir()

    def finish(self):
        poffin = cook(self.berries, self.good, self.quick, self.mistakes)
        self.story.poffins.append(poffin)
        try:
            from src.world import feats as _feats
            _feats.note(self.story, "poffins")   # (a Feat: Poffins cooked; Sinnoh)
        except Exception:
            pass
        flav = ", ".join(f"{f.title()} {v}" for f, v in poffin["flavors"].items())
        lines = [f"You made a {poffin['name']}! (Level {poffin['level']})", f"Flavors: {flav}."]
        if poffin["name"] == "Foul Poffin":
            lines.append("Hmm... use different berries and stir carefully next time.")
        elif poffin["name"] == "Mild Poffin":
            lines.append("A Mild Poffin! That's master-chef quality!")
            self.story.story_flags["made_mild_poffin"] = True
        lines.append("It went into your POFFIN CASE.")
        self.game.data.save()
        self.say(lines, self.show_select if self.owned_berries() else self.back)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.phase == "SELECT":
            self.show_select()

    def draw(self):
        screen = self.game.screen
        cx, f = self.game.width // 2, self.game.assets.fonts
        _cloth(self.game, screen)
        cooking = self.phase in ("COOK", "STIR")
        berries = self.berries if cooking else self.selected
        batter = self.stage() if cooking else 0
        cook_games.draw_pot(self.game, screen, (cx, POT_Y), batter, batter, self.spoon if cooking else None, POT_SCALE, cloth=False)
        for i, b in enumerate(berries if not cooking or self.stir == 0 else ()):   # (the berries, till they've melted in)
            a = i * math.tau / max(1, len(berries)) - math.pi / 2 + (self.spoon.angle * 0.6 if cooking else 0)
            img = self.game.assets.get_item_image(b)
            if img:
                img = pygame.transform.scale(img, (72, 72))
                screen.blit(img, img.get_rect(center=(cx + int(90 * math.cos(a)), POT_Y + int(90 * math.sin(a)))))
        if self.phase == "SELECT":
            rpg.ribbon(screen, cx, 14, "CHOOSE UP TO %d BERRIES" % MAX_BERRIES_PER_POFFIN, f["button"], (200, 110, 60))
            if self.selected:
                text = "In the pot: " + ", ".join(f"{berry_name(b)} ({berry_label(b)})" for b in self.selected)
                box = pygame.Rect(0, 0, f["caption"].size(text)[0] + 60, 44)
                box.midtop = (cx, 82)
                rpg.gilded_frame(screen, box, (200, 110, 60), gems=False)
                rpg.ink_text(screen, text, f["caption"], cx, box.centery, align="center")
        else:
            rpg.ribbon(screen, cx, 14, "STAGE %d / %d" % (self.stage() + 1, len(COOK_STAGES)), f["button"], (200, 110, 60))
            side = pygame.Rect(24, 96, 250, 176)
            rpg.gilded_frame(screen, side, (200, 110, 60))
            for k, (name, n) in enumerate((("Good", self.good), ("Perfect", self.quick), ("Spills, burns", self.mistakes))):
                rpg.ink_text(screen, name, f["caption"], side.x + 24, side.y + 40 + k * 46)
                rpg.gold_text(screen, str(n), f["label"], side.right - 24, side.y + 40 + k * 46, align="right")
            if self.game_on:
                cook_games.draw_way(self.game, screen, (cx, POT_Y - 10), self.way, 3)
                self._draw_gauge(screen, f)
        if not self.dialogue_box.visible and self.phase != "STIR":
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)

    def _draw_gauge(self, screen, f):
        bar = self.box_rect.inflate(-32, -20)
        rpg.gilded_frame(screen, bar, (200, 110, 60))
        words = {"good": ("Just right!", rpg.GOLD_LIGHT), "slow": ("Stir faster!", (150, 190, 250)), "fast": ("Slow down!", (250, 140, 110))}
        word, col = words[self.game_on.state()]
        if self.spoon.spin * self.way < -0.15:
            word, col = "The other way!", (250, 140, 110)
        rpg.ink_text(screen, COOK_STAGES[self.stage()][0], f["label"], bar.x + 32, bar.y + 36)
        rpg.gold_text(screen, word, f["label"], bar.right - 32, bar.y + 36, align="right", color=col)
        self.game_on.draw_bar(screen, pygame.Rect(bar.x + 32, bar.y + 66, bar.w - 64, 34))
        if self.last_result:
            rpg.ink_text(screen, self.last_result, f["caption"], bar.centerx, bar.bottom - 26, align="center", color=rpg.INK_DIM)


# ---------------------------------------------------------------------------
class PoffinCaseState(_MenuState):
    """List Poffins; pick one, then a party Pokemon to feed it to."""
    PER_PAGE = 8

    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.page = 0
        self.chosen = None
        self.pending = None

    def show_list(self):
        self.dialogue_box.set_visibility(False)
        poffins = self.story.poffins
        if not poffins:
            self.say(["Your POFFIN CASE is empty.", "Cook some at the Poffin House in Hearthome City!"], self.back)
            return
        pages = max(1, math.ceil(len(poffins) / self.PER_PAGE))
        self.page %= pages
        start = self.page * self.PER_PAGE
        specs = [(poffin_label(p), (lambda i=start + k: self.choose(i)), poffin_color(p), None)
                 for k, p in enumerate(poffins[start:start + self.PER_PAGE])]
        buttons = _button_row(self.game, specs, 140, width=260, height=60)
        controls = [("BACK", self.back, RED, None)]
        if pages > 1:
            controls.insert(0, (f"PAGE {self.page + 1}/{pages}", self.next_page, (90, 90, 140), None))
        buttons += _button_row(self.game, controls, self.box_rect.top + 45, width=220)
        self.set_buttons(buttons)

    def next_page(self):
        self.page += 1
        self.show_list()

    def choose(self, index):
        from src.states.systems import PokemonPartyMenuState
        self.chosen = index
        self.set_buttons([])
        self.game.change_state(PokemonPartyMenuState(self.game, previous_state=self, context="use_item",
                                                     on_select=self.feed))

    def feed(self, slot):
        team = self.story.player_team
        poffin = self.story.poffins[self.chosen]
        lines = ["Nothing happened."]
        if slot < len(team):
            ate, lines = feed_poffin(team[slot], poffin)
            if ate:
                self.story.poffins.pop(self.chosen)
                if self.game.assets.heal_sfx:
                    self.game.assets.heal_sfx.play()
        self.pending = lines
        self.game.change_state(self)

    def back(self):
        self.set_buttons([])
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, self.show_list)
        else:
            self.show_list()

    def draw(self):
        screen = self.game.screen
        screen.fill((45, 30, 55))
        Utils.draw_text_outline(screen, "POFFIN CASE", self.game.assets.fonts["big"], GOLD, self.game.width // 2, 60)
        font = self.game.assets.fonts["caption"]
        legend_x = self.game.width // 2 - 380
        for i, f in enumerate(FLAVORS):
            pygame.draw.circle(screen, FLAVOR_COLOR[f], (legend_x + i * 160, 108), 9)
            screen.blit(font.render(f.title(), True, WHITE), (legend_x + 16 + i * 160, 100))
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
