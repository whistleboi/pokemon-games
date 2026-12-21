"""The Bag: pockets, using and giving items, and choosing how many."""

import pygame
import os
from src.states.base import GameState
from src.ui.widgets import Button, ItemCard
from src.ui import rpg, theme
from src.ui.rpg import RpgButton
from src.config import GREEN, RED
from src.pokemon.contest import feed_pokeblock, POKEBLOCKS, ALL_POKEBLOCKS, MAX_CONDITION
from src.pokemon import items as itemlib
from src.pokemon import pp as pplib
from src.pokemon import forms
from src.pokemon import cases
from src.states.systems.evolution_scene import EvolutionState
from src.states.systems.party_menu import PokemonPartyMenuState
from src.states.systems.town_services import UnownReportState
from src.ui.mon_tags import fit_sprite


ACCENT = (206, 116, 40)


class BagCard(ItemCard):
    """An item in the open pocket: a gilded row with its picture, name and count; dimmed if it can't be used now."""

    def draw(self, surface):
        if not self.visible:
            return
        r, on = self.rect, rpg.pointed([self]) is self
        rpg.inset(surface, r, fill=theme.mix(ACCENT, rpg.LEATHER, 0.55) if on else rpg.LEATHER, line=rpg.GOLD if on else rpg.GOLD_DARK)
        if on:
            pygame.draw.rect(surface, rpg.GOLD, r, 2, border_radius=6)
        x = r.x + 12
        if self._icon:
            surface.blit(self._icon, (x, r.centery - 20))
        x += 52
        color = rpg.INK if self.usable else (150, 138, 122)
        count = f"x{self.qty}"
        font = self.font
        if font.size(self.name)[0] > r.right - x - 34 - font.size(count)[0]:
            font = theme.FONTS.get("caption", font)
        rpg.ink_text(surface, self.name, font, x, r.centery, color=color)
        rpg.gold_text(surface, count, self.font, r.right - 14, r.centery, align="right", color=rpg.GOLD if self.usable else color)


# [REF-0032: Bag System]
class BagState(GameState):
    def __init__(self, game, previous_state, context="normal"):
        super().__init__(game)
        self.previous_state = previous_state
        self.context = context
        from src.world import orange_items   # (Orange 5.7's story items follow their flags into the Bag, 12-13)
        orange_items.sync(game.story_manager)
        self.evo_items_map = self.game.loader.evolution_map.get("EVOLUTION_ITEMS", {})
        self.evo_keys = sorted(set(self.evo_items_map) | itemlib.APPLES)   # (Applin's apples: pokemon_levels.json, Paldea 12-07)

        # Pockets, as in the games (Jordan). In battle only the ones you can use there.
        self.pages = list(self.BATTLE_POCKETS if context == "battle" else self.POCKETS)
        self.current_page = 0
        self.pocket_tabs = []
        f = game.assets.fonts
        gap = 8
        tab_w = (game.width - 48 - gap * (len(self.pages) - 1)) // len(self.pages)
        tf = f["label"] if max(f["label"].size(n)[0] for n in self.pages) <= tab_w - 72 else f["caption"]
        for i, name in enumerate(self.pages):
            self.pocket_tabs.append(RpgButton((24 + i * (tab_w + gap), 84, tab_w, 50), name, tf,
                                              (lambda i=i: self.open_pocket(i)), accent=ACCENT,
                                              icon=game.assets.get_item_image(self.POCKET_ICON[name])))

        self.btn_back = RpgButton((24, 16, 150, 50), "BACK", f["button"], self.go_back)

        # (The tabs pick the pocket; these stay for anything that turns pockets in order.)
        cy = game.height // 2
        self.btn_prev = Button((20, cy - 30, 60, 60), "<", f["med"], self.prev_page, visible=False)
        self.btn_next = Button((game.width - 80, cy - 30, 60, 60), ">", f["med"], self.next_page, visible=False)
        # The item you're on at the left, large, with what it does; the pocket's items beside it. A full pocket is
        # split into pages.
        self.info_rect = pygame.Rect(24, 148, 372, game.height - 172)
        self.panel_rect = pygame.Rect(410, 148, game.width - 434, game.height - 172)
        self.list_rect = pygame.Rect(self.panel_rect.x + 20, self.panel_rect.y + 20, self.panel_rect.w - 40, self.panel_rect.h - 92)
        self.last_on = None
        self.item_page = 0
        self.item_page_count = 1
        y = self.panel_rect.bottom - 62
        self.btn_items_up = RpgButton((self.panel_rect.centerx - 220, y, 130, 44), "UP", f["label"],
                                      lambda: self.turn_item_page(-1), accent=ACCENT)
        self.btn_items_down = RpgButton((self.panel_rect.centerx + 90, y, 130, 44), "DOWN", f["label"],
                                        lambda: self.turn_item_page(1), accent=ACCENT)

        self.item_buttons = []
        self.case_open = None   # (a collection case opened: its contents instead of the pocket's; src/pokemon/cases.py)
        self.refresh_buttons()

    # (TMs and HMs are kept in the TM Case, as in FireRed: Jordan 11-18, collection cases; 12-06, Jordan: "could all item
    #  cases be in their own tab?" - every case sits in CASES, and every pocket is in name order)
    POCKETS = ("ITEMS", "MEDICINE", "POKE BALLS", "BERRIES", "KEY ITEMS", "CASES")
    BATTLE_POCKETS = ("MEDICINE", "POKE BALLS", "BERRIES", "BATTLE ITEMS")
    POCKET_ICON = {"ITEMS": "ESCAPE_ROPE", "MEDICINE": "POTION", "POKE BALLS": "POKE_BALL", "BERRIES": "ORAN_BERRY",
                   "KEY ITEMS": "TOWN_MAP", "CASES": "COIN_CASE", "BATTLE ITEMS": "X_ATTACK"}
    MEDICINE = tuple(itemlib.MEDICINE) + tuple(k for k in pplib.PP_ITEMS if not k.endswith("_BERRY"))
    BATTLE_ITEMS = ("DAMP_ROCK", "HEAT_ROCK", "SMOOTH_ROCK", "ICY_ROCK") + tuple(itemlib.BATTLE)
    # Usable from the Bag (anything else says there's no use for it right now).
    USABLE_KEYS = ("TOWN_MAP", "JOHTO_MAP", "UNOWN_REPORT", "POFFIN_CASE", "BERRY_POUCH", "WEATHER_DIAL", "POKEBLOCK_KIT", "WAILMER_PAIL", "EON_FLUTE", "DOWSING_MACHINE", "BERRY_POTS", "SEAL_CASE", "POKEWALKER", "CRAFTING_KIT")
    USABLE_MEDICINE = ("POTION", "FULL_HEAL", "REVIVE", "RARE_CANDY")
    # Key items the games keep in the Items pocket (held / stones / fossils).
    ITEM_POCKET_KEYS = ("ITE", "_FOSSIL", "OLD_AMBER", "_ORB", "_DRIVE", "ROCKY_HELMET", "SOOTHE_BELL", "AMULET_COIN")

    def pocket_of(self, key):
        from src.pokemon.poffin import BERRIES
        from src.pokemon import zpower
        if key in zpower.KEY_ITEMS:
            return "KEY ITEMS"
        if key.endswith("_BERRY"):  # (a healing berry too: berries keep their own pocket)
            return "BERRIES"
        if key in self.MEDICINE:
            return "MEDICINE"
        if key in self.BATTLE_ITEMS:
            return "BATTLE ITEMS" if self.context == "battle" else "ITEMS"
        if key.endswith("_BALL") and key != "GS_BALL":
            return "POKE BALLS"
        if key in BERRIES or key.endswith("_BERRY"):
            return "BERRIES"
        if key.startswith(("HM_", "TM_", "TM")) and key[2:3] in ("_", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9"):
            return "TMs & HMs"
        keys = self.game.loader.area_data.get("GAME_CONFIG", {}).get("KEY_ITEMS", [])
        if key in keys and not (key.endswith(self.ITEM_POCKET_KEYS) and key not in self.USABLE_KEYS):
            return "KEY ITEMS"
        return "ITEMS"

    def pocket_items(self, pocket):
        """(item, qty) in a pocket, by name. Out of battle, the CASES pocket holds each collection case with anything in
        it as one card (qty: how many kinds), and the other pockets leave out what's in a case; an open case lists
        what's inside."""
        inv = self.game.story_manager.inventory
        if self.case_open:
            return sorted(cases.contents(self.case_open, inv), key=lambda kq: self.sort_name(kq[0]))
        if pocket == "CASES":
            return sorted(((c, len(cases.contents(c, inv))) for c in cases.owned(inv)), key=lambda kq: cases.name(kq[0]).lower())
        out = self._pocket_items(pocket)
        if self.context == "battle":
            return out
        return [(k, q) for k, q in out if not cases.case_of(k)]

    @staticmethod
    def sort_name(key):
        from src.world import hms
        return (hms.item_name(key) or key).lower()

    def _pocket_items(self, pocket):
        inv = self.game.story_manager.inventory
        out = []
        if pocket == "POKE BALLS":
            out.append(("POKE_BALLS", self.game.story_manager.balls_left))
        if pocket == "ITEMS":
            held = any(getattr(p, "everstone", False) for p in self.game.story_manager.player_team)
            if held and not inv.get("EVERSTONE"):
                out.append(("EVERSTONE", 0))  # (to take it back)
        keys = [k for k, q in inv.items() if q and q > 0 and k != "POKE_BALLS"]
        out += [(k, inv[k]) for k in keys if self.pocket_of(k) == pocket]
        return sorted(((k, q) for k, q in out if q > 0 or k == "EVERSTONE"), key=lambda kq: self.sort_name(kq[0]))

    def usable(self, key):
        from src.pokemon import catching
        if self.context == "battle":
            if key in catching.BALLS:  # throw a ball any time in a wild battle, as in the games
                return getattr(self.previous_state, "trainer_class", "") == "WILD"
            return ((key in itemlib.MEDICINE and key != "RARE_CANDY") or key in self.BATTLE_ITEMS
                    or (key in pplib.PP_ITEMS and "ups" not in pplib.PP_ITEMS[key]))
        from src.pokemon import tms, zpower
        return (key in itemlib.MEDICINE or key in itemlib.FIELD or key in self.USABLE_KEYS or key in pplib.PP_ITEMS
                or key in itemlib.EV_BERRIES or itemlib.holdable(key) or key in itemlib.VITAMINS or key in itemlib.GRIT or key in itemlib.ABILITY_ITEMS or key == "MAX_MUSHROOMS" or key in ("GRACIDEA", "REVEAL_GLASS") or key in self.NECTARS
                or key in itemlib.EXP_CANDY or key in itemlib.ORIGIN_ITEMS or (key in itemlib.MORE_ITEMS and key not in itemlib.CAPS)
                or key in ("N_SOLARIZER", "N_LUNARIZER") or key in self.SCROLLS
                or key == "EVERSTONE" or key in self.evo_keys or key in ALL_POKEBLOCKS or tms.is_tm(key)
                or bool(zpower.shard_type(key)) or zpower.is_crystal(key) or key in itemlib.HELD)

    def open_case(self, case):
        self.case_open = case
        self.item_page = 0
        self.refresh_buttons()

    def open_pocket(self, i):
        self.case_open = None
        self.current_page = i
        self.item_page = 0
        self.refresh_buttons()

    def prev_page(self):
        self.case_open = None
        self.current_page = (self.current_page - 1) % len(self.pages)
        self.item_page = 0
        self.refresh_buttons()

    def next_page(self):
        self.case_open = None
        self.current_page = (self.current_page + 1) % len(self.pages)
        self.item_page = 0
        self.refresh_buttons()

    def turn_item_page(self, step):
        self.item_page = max(0, min(self.item_page_count - 1, self.item_page + step))
        self.refresh_buttons()

    def go_back(self):
        if self.case_open:   # (BACK closes an open case first)
            self.case_open = None
            self.item_page = 0
            self.refresh_buttons()
            return
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.elements.clear()
        self.game.ui_manager.add_element(self.btn_back)
        self.game.ui_manager.add_element(self.btn_prev)
        self.game.ui_manager.add_element(self.btn_next)
        self.game.ui_manager.add_element(self.btn_items_up)
        self.game.ui_manager.add_element(self.btn_items_down)
        for btn in self.pocket_tabs:
            self.game.ui_manager.add_element(btn)
        for btn in self.item_buttons:
            self.game.ui_manager.add_element(btn)
        if self.context != "battle":   # (a case you've just started filling: told once)
            new = cases.new_cases(self.game.story_manager)
            if new:
                self.game.show_dialogue([f"New in your Bag: the {cases.name(c)}! Your {cases.WHAT.get(c, 'items')} are kept in it."
                                         for c in new])

    def refresh_buttons(self):
        for btn in self.item_buttons:
            if btn in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(btn)

        self.item_buttons = []

        for i, tab in enumerate(self.pocket_tabs):  # the open pocket stands out
            tab.active = i == self.current_page
        if self.case_open and not cases.contents(self.case_open, self.game.story_manager.inventory):
            self.case_open = None   # (its last item used up)
        items_to_show = self.pocket_items(self.pages[self.current_page])

        cols, gap, btn_h = 2, 8, 54
        col_w = (self.list_rect.w - gap * (cols - 1)) // cols
        rows = max(1, (self.list_rect.h + gap) // (btn_h + gap))
        per_page = rows * cols
        self.item_page_count = max(1, (len(items_to_show) + per_page - 1) // per_page)
        self.item_page = min(self.item_page, self.item_page_count - 1)
        self.btn_items_up.set_visibility(self.item_page > 0)
        self.btn_items_down.set_visibility(self.item_page < self.item_page_count - 1)
        items_to_show = items_to_show[self.item_page * per_page:(self.item_page + 1) * per_page]

        if not items_to_show:
            self.last_on = None
            return

        from src.world import hms
        for i, (item_key, qty) in enumerate(items_to_show):
            row, col = i // cols, i % cols
            x = self.list_rect.x + col * (col_w + gap)
            y = self.list_rect.y + row * (btn_h + gap)

            if cases.is_case(item_key):   # (a collection case: opens to its contents)
                inside = cases.contents(item_key, self.game.story_manager.inventory)
                icon = self.game.assets.get_item_image(item_key)
                for k, _q in inside:   # (no picture of its own: the first thing inside that has one)
                    if icon is not None:
                        break
                    icon = self.game.assets.get_item_image(k)
                self.item_buttons.append(BagCard((x, y, col_w, btn_h), cases.name(item_key), qty,
                                                 self.game.assets.fonts["label"], (lambda c=item_key: self.open_case(c)),
                                                 icon=icon, usable=True, key=item_key))
                continue
            can_use = (qty > 0 or item_key == "EVERSTONE") and self.usable(item_key)
            callback = ((lambda k=item_key: self.use_item(k)) if can_use
                        else (lambda k=item_key: self.no_use(k)))

            icon = self.game.assets.get_item_image(item_key)
            if item_key == "MYSTERY_EGG":
                egg_path = os.path.join(self.game.assets.pokemon_sprites_dir, "egg.png")
                if os.path.exists(egg_path):
                    icon = pygame.image.load(egg_path).convert_alpha()

            self.item_buttons.append(BagCard((x, y, col_w, btn_h), hms.item_name(item_key), qty,
                                             self.game.assets.fonts["label"], callback, icon=icon,
                                             usable=can_use, key=item_key))

        for btn in self.item_buttons:
            self.game.ui_manager.add_element(btn)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):  # the wheel turns the page
                self.turn_item_page(-1 if event.button == 4 else 1)

    def update(self):
        pass

    def no_use(self, item_key):
        from src.world import hms
        name = hms.item_name(item_key)
        if item_key == "POKE_BALLS":
            line = "Poke Balls are thrown in battle: weaken a wild Pokemon, then catch it!"
        elif item_key.startswith("HM_"):
            line = f"{name} works on its own: it opens the way wherever it's needed."
        elif self.pocket_of(item_key) == "KEY ITEMS":
            line = f"The {name} is used automatically when you need it."
        else:
            line = f"There's no use for the {name} right now."
        self.game.show_dialogue([line])

    def _use_or_give(self, item_key):
        """An item that can be used and also given to hold (a Berry, a King's Rock): ask which."""
        from src.states.systems.pick_list import PickListState
        from src.world import hms

        def done(choice):
            if choice == "give":
                self.game.change_state(PokemonPartyMenuState(
                    self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_hold))
            elif choice == "use":
                self.use_item(item_key, asked=True)
        self.game.change_state(PickListState(self.game, self, f"{hms.item_name(item_key)}: use it, or give it to hold?",
                                             [("USE", "use"), ("GIVE TO HOLD", "give")], done))

    def use_item(self, item_key, asked=False):
        self.selected_item = item_key
        usable_too = (item_key in itemlib.MEDICINE or item_key in pplib.PP_ITEMS or item_key in self.evo_keys)
        if self.context != "battle" and not asked and itemlib.holdable(item_key) and usable_too:
            self._use_or_give(item_key)
            return
        if item_key in pplib.PP_ITEMS:  # Ether, Elixir, PP Up, PP Max, Leppa Berry
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_pp))
            return
        if item_key == "MIROR_RADAR" and self.context != "battle":   # (where Miror B. is today: src/world/miror_radar.py)
            from src.world import miror_radar
            self.game.show_dialogue(miror_radar.radar_lines(self.game))
            return
        if item_key in ("JOY_SCENT", "EXCITE_SCENT", "VIVID_SCENT") and self.context != "battle":   # (Orre's colognes: a Shadow Pokemon's heart opens a little)
            def _scent(slot_index, item=item_key):
                story = self.game.story_manager
                party = story.player_team
                mon = party[slot_index] if slot_index < len(party) else None
                from src.world import shadow
                if mon is None or not getattr(mon, "shadow", None) or story.chamber_only(mon):
                    self._back_to_bag(["It won't have any effect."])
                    return
                story.inventory[item] = story.inventory.get(item, 0) - 1
                if story.inventory[item] <= 0:
                    story.inventory.pop(item, None)
                self._back_to_bag(shadow.cologne(self.game, mon, item))
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=_scent))
            return
        if item_key == "TIME_FLUTE" and self.context != "battle":  # (Orre: Vander's flute purifies one Shadow Pokemon at once, a single use)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_time_flute))
            return
        if item_key in ("N_SOLARIZER", "N_LUNARIZER", "REINS_OF_UNITY") and self.context != "battle":   # (USUM: Necrozma + Solgaleo / Lunala; SwSh: the Reins, Calyrex + its steed)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_fusion))
            return
        if item_key in self.SCROLLS and self.context != "battle":   # (Scarlet's: Kubfu evolves into the scroll's style; Paldea 12-15)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=lambda i, k=item_key: self.on_pokemon_select_scroll(i, k)))
            return
        if item_key == "REVEAL_GLASS":  # (ORAS / B2W2: the Forces of Nature, Incarnate <-> Therian)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_reveal_glass))
            return
        if item_key in self.NECTARS:  # (Oricorio's style: the nectar of its meadow's flowers - Alola batch 17)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_nectar))
            return
        if item_key == "DYNAMAX_CANDY":  # (its Dynamax Level up one: Galar G12, src/pokemon/dynamax.py)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_dynamax_candy))
            return
        if item_key in itemlib.EXP_CANDY:  # (Exp. Candy: that much experience - Hisui, Jordan 12-02)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=lambda i, k=item_key: self.on_pokemon_select_exp_candy(i, k)))
            return
        if item_key in itemlib.ORIGIN_ITEMS:  # (Dialga / Palkia / Giratina to its Origin Forme and back - Jordan 12-02)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=lambda i, k=item_key: self.on_pokemon_select_origin(i, k)))
            return
        if item_key == "GRACIDEA":  # Shaymin's Sky Forme (in the daytime), and back
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_gracidea))
            return
        if item_key in itemlib.EV_BERRIES:  # Pomeg, Kelpsy...: friendlier, fewer effort points
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_ev_berry))
            return

        from src.pokemon import catching
        if self.context == "battle" and item_key in catching.BALLS:
            story = self.game.story_manager
            if not story.catch_unlocked():  # battling is fine before the Pokedex, catching waits (canon)
                prof = story.get_region_start().get("professor") or "The Professor"
                self.game.show_dialogue(["You can't catch Pokemon yet!", f"{prof} will give you a Pokedex first."])
                return
            battle = self.previous_state
            self.game.story_manager.selected_ball = item_key
            self.game.change_state(battle)
            battle.throw_from_bag()
            return
        if item_key in itemlib.MEDICINE and item_key != "RARE_CANDY":
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_medicine))
            return
        if item_key in itemlib.BATTLE and self.context == "battle":
            self._use_battle_item(item_key)
            return
        if item_key in itemlib.FIELD:
            self._use_field_item(item_key)
            return

        from src.pokemon import tms, zpower
        if self.context != "battle" and itemlib.holdable(item_key) and item_key not in self.evo_keys:  # Mystic Water: give it to a Pokemon to hold (or take it back)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_hold))
            return
        if zpower.is_crystal(item_key):  # a Z-Crystal: give it to a Pokemon to hold (or take it back)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_crystal))
            return
        if zpower.shard_type(item_key):  # Tera Shards: Medali's chef cooks 50 into a new Tera Type (G3 12-14, Scarlet's)
            self._back_to_bag([f"The chef at Medali's Treasure Eatery can cook {zpower.SHARDS_TO_CHANGE} of these into a meal "
                               "that changes a Pokemon's Tera Type."])
            return
        if tms.is_tm(item_key):  # teach its move (the TM is kept)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=self.on_pokemon_select_tm))
            return

        if item_key in itemlib.MORE_ITEMS and item_key not in itemlib.APPLES and item_key not in itemlib.CAPS:   # (a Mint - Paldea 12-07; caps: Hyper Training only, 12-14)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=lambda i, k=item_key: self.on_pokemon_select_more(i, k)))
            return

        if item_key == "MAX_MUSHROOMS":  # (Honey cooks Max Soup at the Master Dojo: Galar G12, src/world/galar_dynamax.py)
            self._back_to_bag(["Mushrooms full of Dynamax energy. Honey at the Master Dojo can cook three into Max Soup."])
            return

        if item_key in itemlib.ABILITY_ITEMS:  # (the Ability Capsule / Patch: another Ability - Galar's Max Lair, 12-07)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=lambda i, k=item_key: self.on_pokemon_select_ability(i, k)))
            return

        if item_key in itemlib.GRIT:  # (Hisui's Grit: a stat's effort level up one - you pick the stat; canon gaps G3, 12-14)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=lambda i, k=item_key: self.on_pokemon_select_grit(i, k)))
            return

        if item_key in itemlib.VITAMINS:  # (Protein, Calcium...: a stat a little higher, for good)
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item", on_select=lambda i, k=item_key: self.on_pokemon_select_vitamin(i, k)))
            return

        if item_key == "RARE_CANDY":
            self.game.change_state(PokemonPartyMenuState(
                self.game,
                previous_state=self,
                context="use_item",
                on_select=self.on_pokemon_select_rare_candy
            ))
            return

        if item_key == "POTION":
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=self.on_pokemon_select_potion
            ))
            return

        if item_key == "EVERSTONE":
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=self.on_pokemon_select_everstone
            ))
            return

        if item_key == "FULL_HEAL":
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=self.on_pokemon_select_full_heal
            ))
            return

        if item_key == "REVIVE":
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=self.on_pokemon_select_revive
            ))
            return

        if item_key.endswith("_ROCK") and self.context == "battle":
            battle = self.previous_state
            self.game.change_state(battle)
            if battle.weather_summoned:
                battle.show_message(["The rock has already been used this battle!"],
                                    callback=battle.return_to_menu)
            else:
                battle.show_message([battle.summon_weather(item_key)], callback=battle.on_item_used)
            return

        if item_key in ALL_POKEBLOCKS:
            self.game.change_state(PokemonPartyMenuState(
                self.game, previous_state=self, context="use_item",
                on_select=self.on_pokemon_select_pokeblock
            ))
            return

        if item_key == "POFFIN_CASE":
            from src.states.poffin import PoffinCaseState
            self.game.change_state(PoffinCaseState(self.game, self))
            return

        if item_key == "POKEBLOCK_KIT":  # Berries into Pokeblocks (src/states/berry_patch.py)
            from src.pokemon.poffin import BERRIES
            if not any(self.game.story_manager.inventory.get(b, 0) > 0 for b in BERRIES):
                self._back_to_bag(["You don't have any Berries to put in the Kit.", "Pick them from Berry trees in soft soil!"])
                return
            from src.states.berry_patch import PokeblockKitState
            self.game.change_state(PokeblockKitState(self.game, self))
            return

        if item_key == "ROTOM_PHONE":   # (Paldea G11, 12-15: the camera and the League Card - src/world/paldea_phone.py)
            from src.world import paldea_phone
            paldea_phone.use(self)
            return

        if item_key == "SYNCHRO_MACHINE":   # (Paldea G11, 12-15: you as your lead in the Terarium - src/world/paldea_synchro.py)
            from src.world import paldea_synchro
            _on = getattr(self.previous_state, "_on_surf", None)   # (the map you came from: not while out on the water)
            self._back_to_bag([paldea_synchro.toggle(self.game.story_manager, bool(hasattr(self.previous_state, "run") and _on and _on()))])
            return

        if item_key == "CELESTICA_FLUTE":   # (Hisui's rides: pick one, or get down - src/world/hisui_rides.py, 12-02)
            from src.world import hisui_rides
            from src.states.systems.pick_list import PickListState
            story = self.game.story_manager
            rides = hisui_rides.owned(story)
            if not rides or str(story.get_current_region()).upper() != hisui_rides.REGION:
                self._back_to_bag(["You play the Celestica Flute... but nothing comes. It only works out in Hisui's wilds."])
                return
            opts = [(label.upper(), n) for n, _pid, label in rides] + [("ON FOOT", "")]
            self.game.change_state(PickListState(self.game, self, "Which ride will you call?", opts,
                                                 lambda pick: self._back_to_bag([hisui_rides.set_mount(story, pick)])))
            return

        if item_key == "DOWSING_MACHINE":   # (its screen on the map, on or off: src/world/itemfinder.py, 11-21)
            flags = self.game.story_manager.story_flags
            flags["dowsing_on"] = not flags.get("dowsing_on")
            self._back_to_bag(["The Dowsing MCHN is on! Its rods swing toward buried items nearby."] if flags["dowsing_on"]
                              else ["The Dowsing MCHN is off."])
            return

        if item_key == "SEAL_CASE" and self.context != "battle":   # (HGSS / DP: Seals on Ball Capsules - src/states/systems/ball_capsules.py, 12-14)
            from src.states.systems.ball_capsules import open_capsules
            open_capsules(self.game, self)
            return

        if item_key == "CRAFTING_KIT" and self.context != "battle":   # (Hisui: craft anywhere - src/world/hisui_craft.py, G4 12-14)
            from src.world import hisui_craft
            hisui_craft.open_bench(self.game, self, kit=True)
            return

        if item_key == "POKEWALKER" and self.context != "battle":   # (HGSS: a Pokemon on a Stroll, your steps - src/world/pokewalker.py, 12-14)
            from src.world import pokewalker
            pokewalker.open_walker(self.game, self)
            return

        if item_key == "BERRY_POTS" and self.context != "battle":   # (HGSS: four pots to grow Berries anywhere, 12-13)
            from src.world import berry_pots
            berry_pots.open_pots(self.game, self)
            return

        if item_key == "WAILMER_PAIL":
            self._back_to_bag(["Walk up to a growing Berry plant to water it with the Wailmer Pail.",
                               "Water it once in each stage for a bigger harvest!"])
            return

        if item_key == "EON_FLUTE":  # Soaring in the Sky (src/states/overworld/soaring3d.py)
            from src.world import soaring3d
            why = soaring3d.flute_block(self.game.story_manager)
            if why:
                self._back_to_bag(["You played the Eon Flute...", why])
                return
            from src.states.overworld.soaring3d import mount
            _pid, eon = mount(self.game)
            from src.states.overworld.area_transition import AreaTransitionState
            self.game.change_state(AreaTransitionState(
                self.game, soaring3d.AREA, initial_message=f"You played the Eon Flute! {eon} swooped down to carry you up!"))
            return

        if item_key == "WEATHER_DIAL":
            from src.states.weather import WeatherDialState
            self.game.change_state(WeatherDialState(self.game, self))
            return

        if item_key == "BERRY_POUCH":
            from src.pokemon.poffin import BERRIES, berry_name, berry_label
            inv = self.game.story_manager.inventory
            lines = [f"{berry_name(b)} x{inv[b]} ({berry_label(b)})" for b in BERRIES if inv.get(b, 0) > 0]
            self.game.change_state(self)
            self.refresh_buttons()
            self.game.show_dialogue(lines or ["Your BERRY POUCH is empty."])
            return

        if item_key == "UNOWN_REPORT":
            self.game.change_state(UnownReportState(self.game, self))
            return

        if item_key in ["TOWN_MAP", "JOHTO_MAP"]:
            from src.states.region_map import RegionMapState
            self.game.change_state(RegionMapState(self.game, self))
            return

        self.game.change_state(PokemonPartyMenuState(
            self.game,
            previous_state=self,
            context="use_item",
            on_select=self.on_pokemon_select
        ))

    def on_pokemon_select(self, slot_index):
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return

        pokemon = party[slot_index]
        from src.world import galar_sweets as _sweets   # (a Sweet on Milcery: spin to evolve it - Galar G8, 12-15)
        if self.selected_item in _sweets.SWEETS:
            if not _sweets.is_milcery(pokemon) or getattr(pokemon, "everstone", False):
                self._back_to_bag(["It won't have any effect."])
                return
            self.game.change_state(_sweets.spin_state(self.game, pokemon, slot_index, self.selected_item, self.previous_state))
            return
        from src.pokemon import evolution
        hit = evolution.item_evolution(self.game, pokemon, self.selected_item)
        if hit:
            entry, target_id = hit
            target_form = entry.split("_", 1)[1].lower() if "_" in entry else "normal"
            self.game.story_manager.inventory[self.selected_item] = max(
                0, self.game.story_manager.inventory.get(self.selected_item, 0) - 1)
            from src.world import feats as _feats
            _feats.note(self.game.story_manager, "evo_items")   # (a Feat: evolution items used)
            self.game.change_state(EvolutionState(
                self.game, pokemon, target_id, slot_index, next_form=target_form,
                return_state=self.previous_state))
            return
        timed = [r for _, _, r in evolution.evolution_options(self.game, pokemon)
                 if r.get("item") == self.selected_item and r.get("time")]
        if timed:
            self._back_to_bag([f"Nothing happened... try it during the {timed[0]['time']}."])
            return
        evolution_data = self.evo_items_map.get(self.selected_item, {})

        p_key = pokemon.name.upper()
        if pokemon.form and pokemon.form != "normal":
            alt_key = f"{p_key}_{pokemon.form.upper()}"
            if alt_key in evolution_data:
                p_key = alt_key

        if p_key in evolution_data:
            target_name = evolution_data[p_key]
            target_id = self.game.name_to_id.get(target_name.split("_")[0])

            target_form = "normal"
            if "_" in target_name:
                target_form = target_name.split("_", 1)[1].lower()

            if target_id:
                from src.world import feats as _feats
                _feats.note(self.game.story_manager, "evo_items")   # (a Feat: evolution items used)
                self.game.story_manager.inventory[self.selected_item] -= 1
                if self.game.story_manager.inventory[self.selected_item] < 0:
                    self.game.story_manager.inventory[self.selected_item] = 0
                self.game.change_state(EvolutionState(
                    self.game, pokemon, target_id, slot_index, next_form=target_form,
                    return_state=self.previous_state
                ))
            else:
                self._back_to_bag(["Error: Evolution data missing."])
        else:
            self._back_to_bag(["It won't have any effect."])

    def on_pokemon_select_hold(self, slot_index):
        """A held item (Mystic Water): the Pokemon holds it (the Bag keeps it); again takes it back."""
        from src.world import hms
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p, item = party[slot_index], self.selected_item
        name = hms.item_name(item)
        if getattr(p, "held_item", None) == item:
            p.held_item = None
            self._back_to_bag([f"You took the {name} back from {p.display_name}."])
            return
        old = getattr(p, "held_item", None)
        holders = [o for o in party if o is not p and getattr(o, "held_item", None) == item]
        have = self.game.story_manager.inventory.get(item, 0)
        if holders and (not itemlib.consumed(item) or len(holders) >= have):
            holders[0].held_item = None  # (one each: it moves to this Pokemon)
        p.held_item = item
        lines = [f"{p.display_name} is now holding the {name}."]
        if old:
            lines.append(f"(It let go of the {hms.item_name(old)}.)")
        if item in itemlib.HELD_BOOSTS:
            lines.append(f"Its {itemlib.HELD_BOOSTS[item].title()}-type moves hit harder now.")
        elif item in itemlib.FEWER_WILD:
            lines.append("Leading your team, it keeps wild Pokemon away.")
        elif item in itemlib.DEFENCE_HELD:
            lines.append("If it can still evolve, it takes less damage now.")
        elif itemlib.consumed(item):
            lines.append("It's used up when its moment comes in battle.")
        self._back_to_bag(lines)

    def on_pokemon_select_pp(self, slot_index):
        """An Ether / Max Ether / Leppa Berry / PP Up / PP Max (pick the move), or an Elixir (every move)."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None or getattr(party[slot_index], "is_egg", False):
            return
        p, item = party[slot_index], self.selected_item
        data = pplib.PP_ITEMS[item]
        if data.get("all"):
            self._finish_pp(p, item, None)
            return
        from src.pokemon import moves as movelib
        from src.states.systems.pick_list import PickListState
        known = list(movelib.ensure_moves(self.game, p))
        rows = [(f"{m.replace('-', ' ')}  {pplib.left(self.game, p, m)}/{pplib.max_pp(self.game, p, m)}", m) for m in known]
        title = "Raise which move's PP?" if "ups" in data else "Restore which move's PP?"
        self.game.change_state(PickListState(self.game, self, title, rows,
                                             lambda m: self._finish_pp(p, item, m) if m else self._back_to_bag()))

    def _finish_pp(self, p, item, move):
        used, lines = pplib.use_item(self.game, p, item, move)
        if not used:
            self._back_to_bag(lines)
            return
        self._take(item)
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        label = forms.item_label(item).upper()
        if self.context == "battle":
            battle = self.previous_state
            self.game.change_state(battle)
            battle.show_message([f"{self.game.player_name} used a {label}!"] + lines, callback=battle.on_item_used)
            return
        self._back_to_bag([f"You used a {label}."] + lines)

    def on_pokemon_select_origin(self, slot_index, item):
        """Adamant Crystal / Lustrous Globe / Griseous Core: its Pokemon to its Origin Forme, used again back (kept)."""
        story = self.game.story_manager
        party = story.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p = party[slot_index]
        if int(getattr(p, "id", 0) or 0) != itemlib.ORIGIN_ITEMS[item]:
            self._back_to_bag(["It won't have any effect."])
            return
        origin = str(getattr(p, "form", "normal")) != "origin"
        rec = story._pokemon_record(p)
        rec["form"] = "origin" if origin else "normal"
        party[slot_index] = story._load_pokemon(rec, self.game.loader)
        self._back_to_bag([f"{p.display_name} changed its form!",
                           "It's in its Origin Forme now!" if origin else "It's back in its usual form."])

    def on_pokemon_select_dynamax_candy(self, slot_index):
        from src.pokemon import dynamax
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p = party[slot_index]
        if not dynamax.can_raise(p):
            self._back_to_bag(["It won't have any effect."])
            return
        n = dynamax.raise_level(p)
        self._take("DYNAMAX_CANDY")
        self._back_to_bag([f"{p.display_name}'s Dynamax Level rose to {n}!"])

    def on_pokemon_select_exp_candy(self, slot_index, item):
        """An Exp. Candy: its experience, up to the level cap; new moves and an evolution as a level-up gives them."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        pokemon = party[slot_index]
        cap, full = self.candy_limit(pokemon)
        if full:
            self._back_to_bag([full.replace("The Rare Candy", "The Exp. Candy")])
            return
        from src.pokemon import evolution
        from src.pokemon import moves as movelib
        old_level = pokemon.level
        pokemon.gain_xp(itemlib.EXP_CANDY[item], cap=cap)
        self._take(item)
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        lines = [f"{pokemon.display_name} gained {itemlib.EXP_CANDY[item]:,} Exp. Points!"]
        if pokemon.level > old_level:
            lines.append(f"{pokemon.display_name} grew to Lv {pokemon.level}!")
            lines += movelib.learn_new_moves(self.game, pokemon, old_level)
            ready = evolution.ready_evolutions(self.game, pokemon)
            if ready:
                entry = self.game.story_manager.pick_evolution_branch(ready)
                base_name, next_form = (entry.rsplit("_", 1) + ["normal"])[:2] if "_" in entry else (entry, "normal")
                next_id = self.game.name_to_id.get(base_name.upper())
                if next_id:
                    self.game.change_state(self)
                    self.refresh_buttons()
                    self.game.show_dialogue(lines + [f"What? {pokemon.display_name} is evolving!"], callback=(
                        lambda: self.game.change_state(EvolutionState(
                            self.game, pokemon, next_id, slot_index, next_form=next_form.lower(), context="party",
                            return_state=self.previous_state, choices=ready if len(ready) > 1 else None))))
                    return
        self._back_to_bag(lines)

    def on_pokemon_select_gracidea(self, slot_index):
        """Gracidea: Shaymin turns into its Sky Forme (only in the daytime, as in the games); used again, back to Land."""
        import datetime
        story = self.game.story_manager
        party = story.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p = party[slot_index]
        if int(getattr(p, "id", 0) or 0) != 492:
            self._back_to_bag(["It won't have any effect."])
            return
        sky = str(getattr(p, "form", "normal")) != "sky"
        if sky and __import__("src.world.game_clock", fromlist=["is_night"]).is_night():
            self._back_to_bag(["Nothing happened... Shaymin changes in the daytime."])
            return
        rec = story._pokemon_record(p)
        rec["form"] = "sky" if sky else "normal"
        party[slot_index] = story._load_pokemon(rec, self.game.loader)
        self._back_to_bag([f"{p.display_name} changed its form!", "It's in its Sky Forme now!" if sky else "It's back in its Land Forme."])

    FORCES_OF_NATURE = (641, 642, 645)   # Tornadus, Thundurus, Landorus
    NECTARS = {"RED_NECTAR": 741, "YELLOW_NECTAR": 7041, "PINK_NECTAR": 7042, "PURPLE_NECTAR": 7043}   # (Oricorio's styles)

    def on_pokemon_select_nectar(self, slot_index):
        """A nectar: Oricorio drinks it and dances in that flower's style (USUM); the nectar is used up."""
        story = self.game.story_manager
        party = story.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p, item = party[slot_index], self.selected_item
        to = self.NECTARS.get(item)
        if int(getattr(p, "id", 0) or 0) not in self.NECTARS.values() or int(p.id) == to:
            self._back_to_bag(["It won't have any effect."])
            return
        rec = story._pokemon_record(p)
        rec["id"] = to
        rec["form"] = ((self.game.loader.area_data.get("FORM_MAP") or {}).get(str(to)) or {}).get("form", "normal")
        party[slot_index] = story._load_pokemon(rec, self.game.loader)
        self._take(item)
        style = {741: "Baile", 7041: "Pom-Pom", 7042: "Pa'u", 7043: "Sensu"}[to]
        self._back_to_bag([f"{p.display_name} drank the {item.replace('_', ' ').title()}!", f"It changed to the {style} Style!"])

    def on_pokemon_select_fusion(self, slot_index):
        """The N-Solarizer / N-Lunarizer: Necrozma fuses with Solgaleo / Lunala in the party, or splits from it
        (src/pokemon/fusion.py)."""
        from src.pokemon import fusion
        self._back_to_bag(fusion.use(self.game, self.selected_item, slot_index))

    SCROLLS = {"SCROLL_OF_DARKNESS": 8004, "SCROLL_OF_WATERS": 8005}   # (Single Strike and Rapid Strike Urshifu)

    def on_pokemon_select_scroll(self, slot_index, item_key):
        """A Scroll of Darkness or Waters: Kubfu evolves; the scroll is used up."""
        story = self.game.story_manager
        party = story.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p = party[slot_index]
        if int(getattr(p, "id", 0) or 0) != 891 or story.inventory.get(item_key, 0) <= 0:
            self._back_to_bag(["It won't have any effect."])
            return
        old = p.display_name
        story.inventory[item_key] -= 1
        party[slot_index] = story.change_species(p, self.SCROLLS[item_key])
        self._back_to_bag([f"{old} read the scroll closely...", f"{old} evolved into {party[slot_index].species_name}!"])

    def on_pokemon_select_reveal_glass(self, slot_index):
        """The Reveal Glass: Tornadus, Thundurus or Landorus switches between Incarnate and Therian Forme (any time)."""
        story = self.game.story_manager
        party = story.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p = party[slot_index]
        if int(getattr(p, "id", 0) or 0) not in self.FORCES_OF_NATURE:
            self._back_to_bag(["It won't have any effect."])
            return
        therian = str(getattr(p, "form", "normal")) != "therian"
        rec = story._pokemon_record(p)
        rec["form"] = "therian" if therian else "normal"
        party[slot_index] = story._load_pokemon(rec, self.game.loader)
        self._back_to_bag([f"{p.display_name} changed its form!", "It's in its Therian Forme now!" if therian else "It's back in its Incarnate Forme."])

    def on_pokemon_select_time_flute(self, slot_index):
        """The Time Flute (Colosseum): a Shadow Pokemon is purified on the spot, however closed its heart; the flute is used up."""
        story = self.game.story_manager
        party = story.player_team
        if slot_index >= len(party) or party[slot_index] is None or not story.is_shadow(party[slot_index]):
            self._back_to_bag(["It won't have any effect."])
            return
        if story.chamber_only(party[slot_index]):   # (XD001: not even Celebi's song; the Purify Chamber only)
            self._back_to_bag(["The Time Flute's song rang out... but XD001's heart stayed shut.", "Only a Purify Chamber could reach it."])
            return
        from src.states.overworld.common import _evolve_due
        story.inventory.pop("TIME_FLUTE", None)
        name = story.purify_slot(slot_index)
        self._back_to_bag(["The Time Flute's song rang out...", "A Pokemon of time drifted down and touched it.",
                           f"{name}'s heart opened! It's no longer a Shadow Pokemon.", "The flute crumbled away."] + _evolve_due(self.game, [name]))

    def on_pokemon_select_ev_berry(self, slot_index):
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None or getattr(party[slot_index], "is_egg", False):
            return
        ok, line = itemlib.use_ev_berry(party[slot_index], self.selected_item)
        if ok:
            self._take(self.selected_item)
        self._back_to_bag([line])

    def on_pokemon_select_crystal(self, slot_index):
        """A Z-Crystal: the Pokemon holds it (the Bag keeps it, as in Sun / Moon); again takes it back."""
        from src.world import hms
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p, item = party[slot_index], self.selected_item
        name = hms.item_name(item)
        if getattr(p, "held_item", None) == item:
            p.held_item = None
            self._back_to_bag([f"You took the {name} back from {p.display_name}."])
            return
        old = getattr(p, "held_item", None)
        p.held_item = item
        lines = [f"{p.display_name} is now holding the {name}."]
        if old:
            lines.append(f"(It let go of the {hms.item_name(old)}.)")
        from src.pokemon import zpower
        own = zpower.SPECIES_Z.get(item)
        if own and not zpower.species_z(p):   # (a species' own crystal: only that species can use it)
            lines.append("(Only its own species can draw out this crystal's power.)")
        elif own:
            lines.append(f"With the Z-Ring, its {own[1].replace('-', ' ').title()} can become {own[2]} once a battle.")
        else:
            lines.append("With the Z-Ring, it can use a Z-Move of that type once a battle.")
        self._back_to_bag(lines)

    def on_pokemon_select_shards(self, slot_index):
        from src.pokemon import zpower
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p, item = party[slot_index], self.selected_item
        t = zpower.shard_type(item)
        inv = self.game.story_manager.inventory
        if zpower.tera_type(p) == t:
            self._back_to_bag([f"{p.display_name}'s Tera Type is already {t.title()}."])
        elif inv.get(item, 0) < zpower.SHARDS_TO_CHANGE:
            self._back_to_bag([f"It takes {zpower.SHARDS_TO_CHANGE} {t.title()} Tera Shards to change a Tera Type. "
                               f"You have {inv.get(item, 0)}."])
        else:
            inv[item] -= zpower.SHARDS_TO_CHANGE
            if inv[item] <= 0:
                inv.pop(item)
            p.tera_type = t
            self._back_to_bag([f"{p.display_name}'s Tera Type became {t.title()}!"])

    def on_pokemon_select_tm(self, slot_index):
        from src.pokemon import tms
        party = self.game.story_manager.player_team
        if slot_index < len(party):
            self._back_to_bag(tms.teach(self.game, party[slot_index], self.selected_item))

    def item_works(self, item, p):
        if getattr(p, "is_egg", False):
            return False  # (an Egg can't use items)
        return self._item_works(item, p)

    def _item_works(self, item, p):
        """Would using `item` on p do something? (the party's ABLE / NO EFFECT tags, Jordan 11-02;
        the same tests the item's own use makes, tried on a copy where it changes the Pokemon)."""
        import copy
        if p is None or not item:
            return False
        from src.pokemon import tms, zpower
        if tms.is_tm(item):
            return tms.works_on(self.game, p, item)
        if item in pplib.PP_ITEMS:
            from src.pokemon import moves as movelib
            known = list(movelib.ensure_moves(self.game, p))
            if "ups" in pplib.PP_ITEMS[item]:
                return any(pplib.can_raise(self.game, p, m) for m in known)
            return any(pplib.can_restore(self.game, p, m) for m in known) or (self.context != "battle" and itemlib.holdable(item))
        if item in itemlib.EV_BERRIES:
            return itemlib.use_ev_berry(copy.deepcopy(p), item)[0]
        if item == "GRACIDEA":
            return int(getattr(p, "id", 0) or 0) == 492
        if item in self.SCROLLS:
            return int(getattr(p, "id", 0) or 0) == 891
        if item == "REVEAL_GLASS":
            return int(getattr(p, "id", 0) or 0) in self.FORCES_OF_NATURE
        if item in ("N_SOLARIZER", "N_LUNARIZER", "REINS_OF_UNITY"):
            from src.pokemon import fusion
            return fusion.works(item, p, self.game.story_manager.player_team)
        if item in self.NECTARS:
            return int(getattr(p, "id", 0) or 0) in self.NECTARS.values() and int(p.id) != self.NECTARS[item]
        if zpower.is_crystal(item) or (itemlib.holdable(item) and item not in itemlib.MEDICINE and item not in self.evo_keys):
            return True  # (give it, or take it back)
        if zpower.shard_type(item):
            return (zpower.tera_type(p) != zpower.shard_type(item)
                    and self.game.story_manager.inventory.get(item, 0) >= zpower.SHARDS_TO_CHANGE)
        if item in itemlib.VITAMINS:
            return itemlib.use_vitamin(copy.deepcopy(p), item)[0]
        if item in itemlib.GRIT:
            return any(itemlib.use_grit(copy.deepcopy(p), item, st)[0] for st in itemlib.STAT_ORDER)
        if item in itemlib.MORE_ITEMS and item not in itemlib.APPLES and item not in itemlib.CAPS:
            return itemlib.use_more(self.game, copy.deepcopy(p), item)[0]
        if item in itemlib.ABILITY_ITEMS:
            return itemlib.use_ability_item(self.game, copy.copy(p), item)[0]
        if item == "MAX_MUSHROOMS":
            return itemlib.use_max_soup(self.game, copy.copy(p))[0]
        if item == "RARE_CANDY" or item in itemlib.EXP_CANDY:
            return self.candy_limit(p)[1] is None
        if item in itemlib.ORIGIN_ITEMS:
            return int(getattr(p, "id", 0) or 0) == itemlib.ORIGIN_ITEMS[item]
        if item in itemlib.MEDICINE:
            return itemlib.medicine_effect(item, copy.copy(p))[0]
        if item == "POTION":
            return 0 < p.current_hp < p.get_max_hp()
        if item == "FULL_HEAL":
            return p.current_hp > 0 and bool(getattr(p, "status", None))
        if item == "REVIVE":
            return p.current_hp <= 0
        if item == "EVERSTONE":
            return True  # (given, or taken back)
        if item in ALL_POKEBLOCKS:   # (Hoenn: Omega Ruby / Alpha Sapphire's rules, no sheen - G9 part 4)
            from src.pokemon.contest import can_eat
            return can_eat(p, item, self.game.story_manager.get_current_region() == "HOENN")
        from src.pokemon import evolution
        if evolution.item_evolution(self.game, p, item):
            return True
        key = p.name.upper()
        data = self.evo_items_map.get(item, {})
        return key in data or f"{key}_{str(p.form).upper()}" in data

    def on_pokemon_select_more(self, slot_index, item):
        """A Mint, Bottle Cap or Ability Capsule on the chosen Pokemon (used up only if it works)."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        story = self.game.story_manager
        ok, line = itemlib.use_more(self.game, party[slot_index], item)
        if ok:
            story.inventory[item] = story.inventory.get(item, 0) - 1
            if story.inventory[item] <= 0:
                story.inventory.pop(item, None)
        self.game.change_state(self)
        self.game.show_dialogue([line])

    def on_pokemon_select_grit(self, slot_index, item):
        """A Grit on the chosen Pokemon: pick the stat (each shown at its effort level); used up only if it works."""
        from src.states.systems.pick_list import PickListState
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        p = party[slot_index]
        story = self.game.story_manager

        def chose(stat):
            self.game.change_state(self)
            if stat is None:
                return
            ok, line = itemlib.use_grit(p, item, stat)
            if ok:
                story.inventory[item] = story.inventory.get(item, 0) - 1
                if story.inventory[item] <= 0:
                    story.inventory.pop(item, None)
            self.game.show_dialogue([line])
        opts = [("%s (effort level %d)" % (itemlib._STAT_LABEL[st], itemlib.effort_level(p, st)), st) for st in itemlib.STAT_ORDER]
        self.game.change_state(PickListState(self.game, self, "WHICH STAT?", opts, chose))

    def on_pokemon_select_vitamin(self, slot_index, item):
        """A vitamin on the chosen Pokemon (used up only if it works)."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        story = self.game.story_manager
        ok, line = itemlib.use_vitamin(party[slot_index], item)
        if ok:
            story.inventory[item] = story.inventory.get(item, 0) - 1
            if story.inventory[item] <= 0:
                story.inventory.pop(item, None)
        self.game.change_state(self)
        self.game.show_dialogue([line])

    def on_pokemon_select_max_soup(self, slot_index):
        """Max Soup for the chosen Pokemon (three Max Mushrooms, used only if it works)."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        story = self.game.story_manager
        ok, line = itemlib.use_max_soup(self.game, party[slot_index])
        if ok:
            story.inventory["MAX_MUSHROOMS"] = story.inventory.get("MAX_MUSHROOMS", 0) - itemlib.MAX_SOUP_MUSHROOMS
            if story.inventory["MAX_MUSHROOMS"] <= 0:
                story.inventory.pop("MAX_MUSHROOMS", None)
        self.game.change_state(self)
        self.game.show_dialogue([line])

    def on_pokemon_select_ability(self, slot_index, item):
        """The Ability Capsule or Patch on the chosen Pokemon (used up only if it works)."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party) or party[slot_index] is None:
            return
        story = self.game.story_manager
        ok, line = itemlib.use_ability_item(self.game, party[slot_index], item)
        if ok:
            story.inventory[item] = story.inventory.get(item, 0) - 1
            if story.inventory[item] <= 0:
                story.inventory.pop(item, None)
        self.game.change_state(self)
        self.game.show_dialogue([line])

    def candy_limit(self, pokemon):
        """(highest level Rare Candies can reach now, the cap message if it's already there)."""
        from src.world import levels
        cap = min(levels.xp_cap(self.game.story_manager), pokemon.MAX_LEVEL)
        if pokemon.level >= pokemon.MAX_LEVEL:
            return cap, f"{pokemon.display_name} is already Lv 100! The Rare Candy had no effect."
        if pokemon.level >= cap:
            return cap, (f"{pokemon.display_name} is at the level cap (Lv {cap})! The Rare Candy had no effect. "
                         "Beat the next Gym Leader to raise the cap.")
        return cap, None

    def on_pokemon_select_rare_candy(self, slot_index):
        """Pick how many Rare Candies to use (up to the level cap), then use them."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        pokemon = party[slot_index]
        cap, full = self.candy_limit(pokemon)
        if full:
            self._back_to_bag([full])
            return
        most = min(self.game.story_manager.inventory.get("RARE_CANDY", 0), cap - pokemon.level)
        if most <= 1:
            self.use_rare_candies(slot_index, 1)
            return
        self.game.change_state(ItemCountState(
            self.game, self, pokemon, "RARE_CANDY", most,
            lambda n: n and f"Lv {pokemon.level} -> Lv {pokemon.level + n}",
            lambda n: self.use_rare_candies(slot_index, n)))

    def use_rare_candies(self, slot_index, count):
        party = self.game.story_manager.player_team
        pokemon = party[slot_index]
        if count <= 0:
            self._back_to_bag()
            return
        from src.pokemon import evolution
        from src.pokemon import moves as movelib
        cap, _ = self.candy_limit(pokemon)
        inv = self.game.story_manager.inventory
        count = min(count, inv.get("RARE_CANDY", 0), cap - pokemon.level)
        old_level = pokemon.level
        pokemon.level_up(count)
        inv["RARE_CANDY"] -= count
        if inv["RARE_CANDY"] <= 0:
            del inv["RARE_CANDY"]
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        used = "a Rare Candy" if count == 1 else f"{count} Rare Candies"
        lines = [f"You used {used} on {pokemon.display_name}.",
                 f"{pokemon.display_name} grew to Lv {pokemon.level}!"]
        if pokemon.level >= cap and cap < pokemon.MAX_LEVEL:
            lines.append(f"{pokemon.display_name} reached the level cap (Lv {cap}). Beat the next Gym Leader to go higher!")
        lines += movelib.learn_new_moves(self.game, pokemon, old_level)  # before any evolution
        ready = evolution.ready_evolutions(self.game, pokemon)
        if ready:
            entry = self.game.story_manager.pick_evolution_branch(ready)
            base_name, next_form = (entry.rsplit("_", 1) + ["normal"])[:2] if "_" in entry else (entry, "normal")
            next_id = self.game.name_to_id.get(base_name.upper())
            if next_id:  # the messages first, then it evolves
                self.game.change_state(self)
                self.refresh_buttons()
                self.game.show_dialogue(lines + [f"What? {pokemon.display_name} is evolving!"], callback=(
                    lambda: self.game.change_state(EvolutionState(
                        self.game, pokemon, next_id, slot_index, next_form=next_form.lower(), context="party",
                        return_state=self.previous_state, choices=ready if len(ready) > 1 else None))))
                return
        self._back_to_bag(lines)

    def _take(self, item):
        inv = self.game.story_manager.inventory
        inv[item] = inv.get(item, 0) - 1
        if inv[item] <= 0:
            inv.pop(item, None)

    def on_pokemon_select_medicine(self, slot_index):
        """Potions, status heals, Revives (src/pokemon/items.py), in or out of battle."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p, item = party[slot_index], self.selected_item
        if self.context == "battle":   # (Orre G6: a Shadow Pokemon in Hyper / Reverse Mode takes no item but a Scent)
            from src.world import shadow
            no = shadow.item_blocked(self.game, p, item)
            if no:
                self._back_to_bag([no])
                return
        vol_cure = itemlib.MEDICINE.get(item, {}).get("cure_vol")
        battle = self.previous_state if self.context == "battle" else None
        if vol_cure and battle is not None and p is battle.player_pokemon and battle.vol(p).get(vol_cure):
            battle.vol(p).pop(vol_cure, None)  # (a Persim Berry: out of its confusion)
            used, lines = True, [f"{p.display_name} snapped out of its confusion!"]
        else:
            used, lines = itemlib.medicine_effect(item, p)
        if not used:
            self._back_to_bag(lines)
            return
        if not itemlib.info(item).get("keep"):  # (a flute is played, not used up)
            self._take(item)
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        label = forms.item_label(item).upper()
        if self.context == "battle":
            battle = self.previous_state
            if p is battle.player_pokemon:
                battle.player_hp = p.current_hp
            self.game.change_state(battle)
            battle.show_message([f"{self.game.player_name} used a {label}!"] + lines, callback=battle.on_item_used)
            return
        self._back_to_bag([f"You used a {label}."] + lines)

    def _use_battle_item(self, item):
        """X items, Dire Hit, Guard Spec.: on the Pokemon in battle, then the foe's turn."""
        battle = self.previous_state
        data, mon = itemlib.BATTLE[item], battle.player_pokemon
        label = forms.item_label(item).upper()
        if "stat" in data or "stats" in data:   # (Hisui's Aux items: several stats a stage each)
            lines = battle.change_stages(mon, data.get("stats") or [[data["stat"], 2]])
            if "won't go any higher" in lines[-1]:
                self.game.change_state(battle)
                battle.show_message(lines, callback=battle.return_to_menu)
                return
        elif "cure_vol" in data:  # a flute: snaps your Pokemon out of confusion / infatuation
            if not battle.vol(mon).get(data["cure_vol"]):
                self.game.change_state(battle)
                battle.show_message([f"It won't have any effect on {mon.display_name.upper()}."], callback=battle.return_to_menu)
                return
            battle.vol(mon).pop(data["cure_vol"], None)
            lines = [f"{mon.display_name.upper()} snapped out of {'its confusion' if data['cure_vol'] == 'confused' else 'its infatuation'}!"]
        elif "flee" in data:  # (a Poke Toy / Poke Doll: away from a wild Pokemon for sure)
            if battle.trainer_class != "WILD":
                self.game.change_state(battle)
                battle.show_message(["You can't use that in a battle with a Trainer!"], callback=battle.return_to_menu)
                return
            self._take(item)
            self.game.change_state(battle)
            battle.show_message([f"{self.game.player_name} used the {label}!", "Got away safely!"],
                                callback=battle.on_flee_complete)
            return
        elif "focus" in data:
            if battle.vol(mon).get("focus"):
                self.game.change_state(battle)
                battle.show_message([f"{mon.display_name.upper()} is already getting pumped!"],
                                    callback=battle.return_to_menu)
                return
            battle.vol(mon)["focus"] = data["focus"]
            lines = [f"{mon.display_name.upper()} is getting pumped!"]
        else:
            battle.side(mon)["mist"] = data["mist"]
            lines = ["Your team became shrouded in mist!"]
        if not data.get("keep"):
            self._take(item)
        self.game.change_state(battle)
        battle.show_message([f"{self.game.player_name} used the {label}!"] + lines, callback=battle.on_item_used)

    def _use_field_item(self, item):
        """Repels (wild Pokemon stay away: routes can be left without battling) and Escape Rope."""
        story = self.game.story_manager
        data = itemlib.FIELD[item]
        if "attract" in data:  # Honey: on a route's map, back to it to draw in three wild Pokemon
            walk = getattr(self.game, "dungeon_state", None)
            if walk is None or getattr(walk, "area_key", None) != story.current_area_key:
                self._back_to_bag(["Use HONEY out on a route, to draw in wild Pokemon."])
                return
            self.game.change_state(walk)
            walk.use_scent("HONEY" if item == "HONEY" else item)  # (the White Flute: played, not used up)
            return
        if "explorer" in data:  # the Explorer Kit (Platinum): down into the Underground below you, or back up (src/world/underground.py)
            from src.world import underground
            lines = underground.use_kit(self.game, self.previous_state)
            if lines:
                self._back_to_bag(lines)
            return
        if "radar" in data:  # the Poke Radar (Platinum): on a route's map, in tall grass, the grass nearby shakes
            walk = getattr(self.game, "dungeon_state", None)
            if walk is None or getattr(walk, "area_key", None) != story.current_area_key or not hasattr(walk, "run"):
                self._back_to_bag(["Use the POKE RADAR out on a route, in tall grass."])
                return
            self.game.change_state(walk)
            walk.use_radar()
            return
        if "cgear" in data:  # the C-Gear (Black 2): the Entralink, Pass Powers, a Funfest Mission (src/world/funfest.py)
            from src.world import funfest
            funfest.cgear(self, self._back_to_bag)
            return
        if "world_item" in data:  # a key item that is a region's own menu: src/world/<module>.use_item(bag, back) (X's O-Powers, 12-14)
            import importlib
            self._world_item_key = item   # (which one: the Dynamax Crystals share one module - galar_dynamax, G12)
            importlib.import_module("src.world." + str(data["world_item"])).use_item(self, self._back_to_bag)
            return
        if "holo" in data:  # the Holo Caster (X): the Holo Clips you've been sent, to watch again (src/world/kalos_story.py)
            from src.world import kalos_story
            kalos_story.holo_caster(self, self._back_to_bag)
            return
        if "medals" in data:  # the Medal Box (B2W2's Medal Rally): the Medals you have
            from src.world import medals
            self._back_to_bag(medals.summary(story))
            return
        if "seeker" in data:  # the VS Seeker: on a route's map, back to it; beaten trainers nearby may want a rematch
            town = self.previous_state
            if hasattr(town, "_people") and hasattr(town, "player") and not hasattr(town, "run"):   # (in a walked town: Dario, Rodette)
                from src.world import vs_seeker
                self.game.change_state(town)
                town.show_message(vs_seeker.use_town(town))
                return
            walk = getattr(self.game, "dungeon_state", None)
            if (walk is None or getattr(walk, "area_key", None) != story.current_area_key or not hasattr(walk, "run")) \
                    and hasattr(town, "trigger_trainer_battle") and not hasattr(town, "run"):   # (a route played from its menu)
                from src.world import vs_seeker
                self.game.change_state(town)
                town.show_message(vs_seeker.use_menu(town)) if hasattr(town, "show_message") else self._back_to_bag(vs_seeker.use_menu(town))
                return
            if walk is None or getattr(walk, "area_key", None) != story.current_area_key or not hasattr(walk, "run"):
                self._back_to_bag(["Use the VS SEEKER out on a route."])
                return
            self.game.change_state(walk)
            walk.use_vs_seeker()
            return
        if "repel" in data:
            if getattr(story, "repel_routes", 0) > 0:
                self._back_to_bag([f"A Repel is already working ({story.repel_routes} more routes)."])
                return
            story.repel_routes = data["repel"]
            if not data.get("keep"):
                self._take(item)
            n = data["repel"]
            self._back_to_bag([f"You {'played' if data.get('keep') else 'used'} the {forms.item_label(item).upper()}!",
                               f"Wild Pokemon will stay away for the next {n} route{'s' if n != 1 else ''}:",
                               "you can leave them without battling."])
            return
        area = story.get_current_area_data()
        inside = area.get("area_type") == "dungeon" or area.get("battle_type") in ("cave", "indoor", "mountain")
        if not inside:
            self._back_to_bag(["You can only use an Escape Rope in caves and buildings."])
            return
        dest, _ = story.whiteout_destination()
        from src.states.overworld import AreaTransitionState
        from src.coop import travel

        def rope():
            self._take(item)
            from src.vfx import area_changes   # (the Escape Rope's fade, as this region's game: Jordan 11-24)
            area_changes.note_leave(self.game, story.current_area_key, kind="escape")
            self.game.change_state(AreaTransitionState(self.game, dest, initial_message="You used the ESCAPE ROPE!"))
        if not travel.held(self.game, travel.area_name(self.game, dest), rope):
            rope()

    def on_pokemon_select_pokeblock(self, slot_index):
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p = party[slot_index]
        block = self.selected_item
        ate, lines = feed_pokeblock(p, block, self.game.story_manager.get_current_region() == "HOENN")
        if ate:
            inv = self.game.story_manager.inventory
            inv[block] -= 1
            if inv[block] <= 0:
                del inv[block]
            if self.game.assets.heal_sfx:
                self.game.assets.heal_sfx.play()
            # A Feebas that has grown enough only needed Beauty: it evolves right away.
            from src.pokemon import evolution
            if p.name.upper() == "FEEBAS" and evolution.ready_evolutions(self.game, p, any_time=True):
                milotic = self.game.name_to_id.get("MILOTIC")
                if milotic:
                    self.game.change_state(EvolutionState(
                        self.game, p, milotic, slot_index, context="party", return_state=self))
                    return
        self._back_to_bag(lines)

    def on_pokemon_select_everstone(self, slot_index):
        """Give the Everstone to a Pokemon (it won't evolve), or take it back."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p = party[slot_index]
        inv = self.game.story_manager.inventory
        if getattr(p, "everstone", False):
            p.everstone = False
            self.game.story_manager.add_item("EVERSTONE")
            lines = [f"You took the Everstone back from {p.display_name}.", f"{p.display_name} can evolve again."]
        else:
            p.everstone = True
            inv["EVERSTONE"] = inv.get("EVERSTONE", 0) - 1
            lines = [f"{p.display_name} is now holding the Everstone.", "It won't evolve while it holds it."]
        self.refresh_buttons()
        self._back_to_bag(lines)

    def _back_to_bag(self, lines=None):
        """Return to the Bag, then show the message (showing it first got wiped by the
        screen change, so the player never saw it)."""
        self.game.change_state(self)
        self.refresh_buttons()
        if lines:
            self.game.show_dialogue(lines)

    def on_pokemon_select_potion(self, slot_index):
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p = party[slot_index]

        msg = None
        if p.current_hp <= 0:
            msg = f"Potion has no effect on a fainted {p.display_name}!"
        elif p.current_hp >= p.get_max_hp():
            msg = f"{p.display_name} is already at full health!"
        else:
            heal = p.get_max_hp() // 2
            msg = f"{p.display_name} recovered {min(heal, p.get_max_hp() - p.current_hp)} HP!"
            p.current_hp = min(p.get_max_hp(), p.current_hp + heal)
            self.game.story_manager.inventory["POTION"] -= 1
            if self.game.story_manager.inventory["POTION"] <= 0:
                del self.game.story_manager.inventory["POTION"]
            if self.game.assets.heal_sfx:
                self.game.assets.heal_sfx.play()

            if self.context == "battle":
                if p == self.previous_state.player_pokemon:
                    self.previous_state.player_hp = p.current_hp
                self.game.change_state(self.previous_state)
                self.previous_state.show_message([f"{self.game.player_name} used a POTION!", msg],
                                                 callback=self.previous_state.on_item_used)
                return

        self._back_to_bag([msg])

    def on_pokemon_select_full_heal(self, slot_index):
        """Full Heal: cures burn, paralysis, poison, sleep and freeze."""
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p = party[slot_index]
        if p.current_hp <= 0:
            msg = f"Full Heal has no effect on a fainted {p.display_name}!"
        elif not getattr(p, "status", None):
            msg = f"{p.display_name} has no status problem!"
        else:
            msg = f"{p.display_name} was cured!"
            p.cure_status()
            inv = self.game.story_manager.inventory
            inv["FULL_HEAL"] -= 1
            if inv["FULL_HEAL"] <= 0:
                del inv["FULL_HEAL"]
            if self.game.assets.heal_sfx:
                self.game.assets.heal_sfx.play()
            if self.context == "battle":
                self.game.change_state(self.previous_state)
                self.previous_state.show_message([f"{self.game.player_name} used a FULL HEAL!", msg],
                                                 callback=self.previous_state.on_item_used)
                return
        self._back_to_bag([msg])

    def on_pokemon_select_revive(self, slot_index):
        party = self.game.story_manager.player_team
        if slot_index >= len(party):
            return
        p = party[slot_index]

        if p.current_hp > 0:
            msg = f"{p.display_name} is not fainted!"
        else:
            msg = f"{p.display_name} was revived!"
            p.current_hp = max(1, p.get_max_hp() // 2)
            self.game.story_manager.inventory["REVIVE"] -= 1
            if self.game.story_manager.inventory["REVIVE"] <= 0:
                del self.game.story_manager.inventory["REVIVE"]
            if self.game.assets.heal_sfx:
                self.game.assets.heal_sfx.play()

            if self.context == "battle":
                if p == self.previous_state.player_pokemon:
                    self.previous_state.player_hp = p.current_hp
                self.game.change_state(self.previous_state)
                self.previous_state.show_message([f"{self.game.player_name} used a REVIVE!", msg,
                                                  f"{p.display_name} has {p.current_hp} HP."],
                                                 callback=self.previous_state.on_item_used)
                return

        self._back_to_bag([msg])

    def draw(self):
        """The Royal RPG look (UI polish batch 6, 12-20): the pockets along the top, the item you're on at the left with
        what it does, the pocket's items beside it."""
        screen, f = self.game.screen, self.game.assets.fonts
        W = self.game.width
        rpg.leather_background(screen, ACCENT)
        title = cases.name(self.case_open).upper() if self.case_open else "BAG"
        rpg.ribbon(screen, W // 2, 12, title, f["button"], ACCENT)
        money = f"${self.game.story_manager.money}"
        purse = pygame.Rect(0, 18, f["button"].size(money)[0] + 64, 46)
        purse.right = W - 24
        rpg.inset(screen, purse, fill=rpg.LEATHER_DARK, line=rpg.GOLD)
        pygame.draw.circle(screen, rpg.GOLD_DARK, (purse.x + 26, purse.centery), 13)
        pygame.draw.circle(screen, rpg.GOLD, (purse.x + 26, purse.centery), 10)
        pygame.draw.circle(screen, rpg.GOLD_LIGHT, (purse.x + 26, purse.centery), 6, 2)
        rpg.gold_text(screen, money, f["button"], purse.right - 16, purse.centery, align="right", color=rpg.GOLD_LIGHT)
        rpg.gilded_frame(screen, self.panel_rect, ACCENT)
        self._draw_info(screen, f)
        if not self.item_buttons:
            rpg.ink_text(screen, "Nothing in this pocket yet.", f["s_med"], self.panel_rect.centerx, self.panel_rect.centery,
                         align="center", color=rpg.INK_DIM)
        if self.item_page_count > 1:
            rpg.gold_text(screen, f"{self.item_page + 1} / {self.item_page_count}", f["s_med"], self.panel_rect.centerx,
                          self.btn_items_up.rect.centery, align="center")
        self.game.ui_manager.draw(screen)

    def _shown(self):
        """The item the left side is about: the one you're on, else the last one, else the first."""
        on = rpg.pointed(self.item_buttons)
        if on is not None:
            self.last_on = on.key
        return next((b for b in self.item_buttons if b.key == self.last_on), self.item_buttons[0] if self.item_buttons else None)

    def _draw_info(self, screen, f):
        r = self.info_rect
        rpg.gilded_frame(screen, r, ACCENT)
        stage = pygame.Rect(r.x + 24, r.y + 24, r.w - 48, 200)
        rpg.inset(screen, stage, fill=theme.mix(ACCENT, rpg.LEATHER_DARK, 0.82), line=rpg.GOLD_DARK)
        rpg.poke_ball(screen, stage.center, 84, rpg.GOLD, 34)
        card = self._shown()
        if card is None:
            return
        if card.icon:
            rpg.shine(screen, stage.center, 74, ACCENT)
            big = pygame.transform.scale(card.icon, (120, 120))
            screen.blit(big, big.get_rect(center=stage.center))
        font = theme.readable_font(f["s_med"], card.name, pygame.Rect(0, 0, r.w - 48, 60))
        rpg.gold_text(screen, card.name, font, r.centerx, stage.bottom + 34, align="center", color=rpg.GOLD_LIGHT)
        case = cases.is_case(card.key)
        rpg.ink_text(screen, f"{card.qty} kind{'s' * (card.qty != 1)} inside" if case else f"You have {card.qty}", f["label"], r.centerx,
                     stage.bottom + 68, align="center", color=rpg.INK_DIM)
        rpg.divider(screen, r.x + 40, stage.bottom + 92, r.w - 80, gem=ACCENT)
        text = (cases.describe(card.key, self.game.story_manager.inventory) if case else itemlib.describe(card.key)
                or ("An item for your journey." if card.usable else "Tap it to see when it's used."))
        rpg.wrapped(screen, text, f["label"], r.x + 28, stage.bottom + 122, r.w - 56, step=30, rows=6)
        rpg.ink_text(screen, "Tap to open" if case else "Tap to use" if card.usable else "No use right now", f["caption"],
                     r.centerx, r.bottom - 32, align="center", color=rpg.GOLD if card.usable else rpg.INK_DIM)


class ItemCountState(GameState):
    """How many of an item to use at once (Rare Candies): -10 / -1 / +1 / +10 / MAX, then USE."""

    def __init__(self, game, previous_state, pokemon, item, most, preview, on_use):
        super().__init__(game)
        self.previous_state = previous_state
        self.pokemon, self.item, self.most = pokemon, item, most
        self.preview, self.on_use = preview, on_use
        self.count = 1
        fonts = game.assets.fonts
        cx, y = game.width // 2, game.height - 206
        self.buttons = [RpgButton((cx - 330 + i * 135, y, 120, 60), label, fonts["small"],
                                  (lambda d=d: self.change(d)), accent=ACCENT, gem=False)
                        for i, (label, d) in enumerate((("-10", -10), ("-1", -1), ("+1", 1), ("+10", 10),
                                                        ("MAX", most)))]
        self.buttons.append(RpgButton((cx - 270, y + 86, 250, 66), "USE", fonts["small"],
                                      lambda: self.on_use(self.count), accent=GREEN))
        self.buttons.append(RpgButton((cx + 20, y + 86, 250, 66), "CANCEL", fonts["small"],
                                      lambda: self.on_use(0), accent=RED))
        img = pokemon.image or pokemon.sidebar_image
        self.sprite = pygame.transform.scale(img, (220, 220)) if img else None

    def change(self, d):
        self.count = max(1, min(self.most, self.count + d))

    def start(self):
        for btn in self.buttons:
            self.game.ui_manager.add_element(btn)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_UP, pygame.K_RIGHT):
                self.change(1)
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_DOWN, pygame.K_LEFT):
                self.change(-1)

    def update(self):
        pass

    def draw(self):
        screen = self.game.screen
        fonts = self.game.assets.fonts
        cx = self.game.width // 2
        from src.world import hms
        name = hms.item_name(self.item).upper()
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, cx, 12, "USE HOW MANY?", fonts["button"], ACCENT)
        rpg.gold_text(screen, f"{name}: {self.game.story_manager.inventory.get(self.item, 0)} in the Bag", fonts["label"],
                      cx, 96, align="center")
        card = pygame.Rect(cx - 360, 122, 720, 366)
        rpg.gilded_frame(screen, card, ACCENT)
        stage = pygame.Rect(card.x + 24, card.y + 24, 300, card.h - 48)
        rpg.inset(screen, stage, fill=theme.mix(ACCENT, rpg.LEATHER_DARK, 0.82), line=rpg.GOLD_DARK)
        rpg.poke_ball(screen, stage.center, 120, rpg.GOLD, 34)
        if self.sprite:
            spr = fit_sprite(self.sprite, 260, 260)
            screen.blit(spr, spr.get_rect(center=stage.center))
        mid = (stage.right + card.right) // 2
        rpg.gold_text(screen, self.pokemon.display_name.upper(), fonts["s_med"], mid, card.y + 62, align="center", color=rpg.GOLD_LIGHT)
        img = self.game.assets.get_item_image(self.item)
        if img:
            img = pygame.transform.scale(img, (80, 80))
            screen.blit(img, img.get_rect(center=(mid - 70, card.y + 166)))
        rpg.ink_text(screen, f"x{self.count}", fonts["big"], mid + 40, card.y + 166, align="center")
        rpg.divider(screen, stage.right + 40, card.y + 234, card.right - stage.right - 80, gem=ACCENT)
        rpg.ink_text(screen, str(self.preview(self.count)), fonts["label"], mid, card.y + 268, align="center")
        rpg.ink_text(screen, f"(up to {self.most})", fonts["label"], mid, card.y + 302, align="center", color=rpg.INK_DIM)
        self.game.ui_manager.draw(screen)
