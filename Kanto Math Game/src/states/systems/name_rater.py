"""The Name Rater (Jordan, 11-18: the only way to give a nickname; only Pokemon you caught). A town person whose event
has "name_rater": true says its lines, you pick a Pokemon, and type its new name: empty gives it back its species' name.
A Pokemon you got in a trade keeps the name its first owner gave it; an Egg has no name yet. The nickname is kept through
evolution (Pokemon.display_name) and saved (story._pokemon_record)."""
import pygame

from src.states.base import GameState
from src.ui import rpg
from src.ui.mon_tags import fit_sprite
from src.ui.rpg import RpgButton
from src.utils import Utils

MAX_LEN = 12
ACCENT = (52, 140, 84)


def start(state, intro_lines, show, own=None):
    """From a town's event: its lines, then the party list; a pick opens the name box. own: the event's "rater" - a
    region's own words for him (HGSS's Goldenrod Name Rater, 12-13): "pick" (after you choose, before the box), "egg",
    "traded", "cancel", "done", "same" (lists; {name} the Pokemon's name now, {old} its name before)."""
    game = state.game
    own = own or {}

    def say(key, fallback, **names):
        return [line.replace("{name}", names.get("name", "")).replace("{old}", names.get("old", "")) for line in own[key]] if own.get(key) else fallback
    from src.states.systems import PokemonPartyMenuState

    def chosen(idx):
        team = game.story_manager.player_team
        p = team[idx] if 0 <= idx < len(team) else None
        if p is None:
            return
        game.change_state(state)
        if getattr(p, "is_egg", False):
            return show(say("egg", ["Name Rater: An Egg? Let's wait until it hatches before we give it a name!"]))
        if getattr(p, "traded", False):
            return show(say("traded", [f"Name Rater: {p.display_name.upper()}... a fine name its first Trainer gave it.",
                                       "Name Rater: It came to you in a trade, so I'd better not change it. That's only polite!"],
                            name=p.display_name.upper()))
        box = NameRaterState(game, state, p, show, own=own)
        if own.get("pick") and hasattr(state, "show_message"):
            state.show_message(say("pick", [], name=p.display_name.upper()), callback=lambda: game.change_state(box))
        else:
            game.change_state(box)

    def cancel():
        game.change_state(state)
        show(say("cancel", ["Name Rater: Come back any time. A good name is worth the wait!"]))

    def pick():
        menu = PokemonPartyMenuState(game, previous_state=state, context="rename", on_select=chosen, on_cancel=cancel)
        menu.message = "Rename which Pokemon?"
        game.change_state(menu)

    lines = intro_lines or ["Name Rater: Hello, hello! I'm the Name Rater. Shall I rate a Pokemon's nickname?"]
    if hasattr(state, "show_message"):
        state.show_message(lines, callback=pick)
    else:
        show(lines)
        pick()


class NameRaterState(GameState):
    """The name box: the Pokemon, what it's called now, the new name as you type; OK / CANCEL."""
    uses_keyboard = True

    def text_input_rect(self):   # (a phone's keyboard opens on a tap: src/core/android.py)
        return self.box

    def __init__(self, game, previous_state, pokemon, show, own=None):
        super().__init__(game)
        self.previous_state, self.pokemon, self.show = previous_state, pokemon, show
        self.own = own or {}
        self.text = pokemon.nickname or ""
        w = game.width
        self.box = pygame.Rect(w // 2 - 260, 450, 520, 70)
        fonts = game.assets.fonts
        self.btn_ok = RpgButton((w // 2 - 260, 576, 250, 66), "OK", fonts["button"], self.confirm, accent=(60, 150, 70))
        self.btn_cancel = RpgButton((w // 2 + 10, 576, 250, 66), "CANCEL", fonts["button"], self.cancel, accent=(176, 60, 50))

    def start(self):
        for b in (self.btn_ok, self.btn_cancel):
            self.game.ui_manager.add_element(b)

    def stop(self):
        for b in (self.btn_ok, self.btn_cancel):
            if b in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(b)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_RETURN:
                    self.confirm()
                elif event.key == pygame.K_ESCAPE:
                    self.cancel()
                elif len(self.text) < MAX_LEN and event.unicode and event.unicode.isprintable():
                    self.text = (self.text + Utils.typable(self.game, event.unicode))[:MAX_LEN]

    def confirm(self):
        p = self.pokemon
        name = self.text.strip()
        old = p.display_name
        p.nickname = name if name and name.upper() != p.species_name.upper() else None
        self._close()
        new = p.display_name
        if p.nickname:
            from src.world import feats as _feats
            _feats.note(self.game.story_manager, "nicknames")   # (Black 2's Naming Champ Medal, 12-13)
        own = self.own.get("same" if new.upper() == old.upper() else "done")
        if own:   # (the region's own words: HGSS's)
            self.show([line.replace("{name}", new.upper()).replace("{old}", old.upper()) for line in own])
        elif p.nickname:
            self.show([f"Name Rater: {p.nickname.upper()}! What a name! Far better than {old.upper()}, if you ask me.",
                       f"{p.species_name.upper()} is now called {p.nickname.upper()}."])
        else:
            self.show([f"Name Rater: Back to plain {p.species_name.upper()}? Classic. Nothing wrong with that!"])

    def cancel(self):
        self._close()
        self.show(list(self.own.get("cancel") or ["Name Rater: Hmm, keeping its name? That's fine too. It suits it!"]))

    def _close(self):
        self.stop()
        self.game.change_state(self.previous_state)

    def update(self):
        pass

    def draw(self):
        screen, fonts = self.game.screen, self.game.assets.fonts
        cx, p = self.game.width // 2, self.pokemon
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, cx, 14, "NAME RATER", fonts["button"], ACCENT)
        rpg.gilded_frame(screen, pygame.Rect(cx - 400, 88, 800, 590), ACCENT)
        spot = pygame.Rect(cx - 160, 112, 320, 260)
        rpg.stage(screen, spot, rpg.type_color((p.types or ["Normal"])[0]))
        if getattr(p, "image", None) is not None:
            pic = fit_sprite(p.image, spot.w - 40, spot.h - 30)
            screen.blit(pic, pic.get_rect(center=spot.center))
        now, kind = p.display_name.upper(), p.species_name.upper()
        rpg.gold_text(screen, f"Now: {now}" + (f"  ({kind})" if kind != now else ""), fonts["s_med"], cx, 410, align="center", color=rpg.GOLD_LIGHT)
        rpg.entry_box(screen, self.box, self.text, fonts["button"])
        rpg.ink_text(screen, "Type a new name. Leave it empty for its species' name.", fonts["label"], cx, self.box.bottom + 28,
                     align="center", color=rpg.INK_DIM)
        self.game.ui_manager.draw(screen)
