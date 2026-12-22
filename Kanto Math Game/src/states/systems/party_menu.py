"""The party screen (choose a Pokemon, for items, moves and switching)."""

import pygame
from src.states.base import GameState
from src.ui.panels import PartySlotUI
from src.ui import rpg, theme
from src.ui.rpg import RpgButton
from src.ui.mon_tags import draw_shiny_star, fit_sprite
from src.ui.dialogue import ClassicDialogueBox
from src.utils import Utils
from src.states.systems.summary import PokemonDetailState


ACCENT = (52, 140, 84)
TOP = 84


class PartyCard(PartySlotUI):
    """One of your six in the Royal RPG look (UI polish batch 7, 12-20): the Pokemon on a stage in its type's colour,
    its name, level, types, status, hearts and HP, and what it holds; gold when picked. Fainted ones go grey and dim
    (Jordan 12-21: the red fainted cards looked too much like the able ones)."""

    def draw(self, surface):
        r, f = self.rect, self.game.assets.fonts
        p = self.pokemon
        if not p:
            rpg.inset(surface, r, fill=rpg.LEATHER_DARK, line=(70, 54, 36), alpha=150)
            rpg.poke_ball(surface, r.center, r.h // 2 - 22, rpg.GOLD, 16)
            return
        egg = getattr(p, "is_egg", False)
        fainted = not egg and p.current_hp <= 0
        on = getattr(self, "selected", False) or rpg.pointed([self]) is self
        color = (92, 92, 98) if fainted else rpg.type_color((p.types or ["Normal"])[0]) if not egg else ACCENT
        fill = (30, 30, 34) if fainted else theme.mix(color, rpg.LEATHER, 0.5 if on else 0.68)
        rpg.gilded_frame(surface, r, color, fill=fill, gems=on)
        if getattr(self, "selected", False):
            pygame.draw.rect(surface, rpg.GOLD_LIGHT, r, 3, border_radius=10)
        spot = pygame.Rect(r.x + 14, r.y + 14, r.h - 28, r.h - 28)
        rpg.stage(surface, spot, color)
        art = p.image or p.sidebar_image
        if art:
            spr = fit_sprite(art, spot.w - 6, spot.h - 6)
            if fainted:   # (grey and dim, as if asleep in its ball)
                if hasattr(pygame.transform, "grayscale"):   # (pygame-ce; plain pygame just dims it)
                    spr = pygame.transform.grayscale(spr)
                spr.fill((120, 120, 120, 255), special_flags=pygame.BLEND_RGBA_MULT)
            surface.blit(spr, spr.get_rect(center=spot.center))
        x = spot.right + 18
        if egg:
            rpg.gold_text(surface, "Egg", f["s_med"], x, r.centery, color=rpg.GOLD_LIGHT)
            return
        name, y = p.display_name.title(), r.y + 32
        lv = f"Lv {p.level}" + (" MAX" if p.level >= p.MAX_LEVEL else "")
        nf = f["s_med"] if f["s_med"].size(name)[0] <= r.right - x - 150 else f["label"]
        nr = rpg.ink_text(surface, name, nf, x, y, color=(150, 150, 156) if fainted else rpg.INK)
        from src.pokemon import affection, breeding
        theme.draw_gender(surface, breeding.gender_of(self.game, p), nr.right + 8, y - 10, 18)
        if getattr(p, "is_shiny", False):
            draw_shiny_star(surface, nr.right + 42, y - 1, 9)
        if fainted:
            rpg.ink_text(surface, lv, f["label"], r.right - 20, y, align="right", color=(150, 150, 156))
        else:
            rpg.gold_text(surface, lv, f["label"], r.right - 20, y, align="right")
        tx = x
        for t in (p.types or [])[:2]:
            tx += theme.type_tag(surface, t.upper(), rpg.type_color(t), f["caption"], tx, r.y + 52, h=24) + 6
        theme.status_tag(surface, "faint" if fainted else getattr(p, "status", None), f["caption"], tx + 4, r.y + 51)
        if affection.hearts(p) > 0:  # (Pokemon-Amie hearts, once it has any)
            from src.ui.hearts import draw_hearts
            draw_hearts(surface, p, r.right - 62, r.y + 64, size=12)
        icon = self.game.assets.get_item_image(p.held_item) if getattr(p, "held_item", None) else None
        if icon:   # (what it holds, in the stage's corner)
            icon = pygame.transform.scale(icon, (32, 32))
            surface.blit(icon, icon.get_rect(bottomright=(spot.right + 6, spot.bottom + 6)))
        by = r.bottom - 52
        hw = theme.hp_label(surface, x, by - 1, 18)
        theme.hp_bar(surface, x + hw + 2, by, r.right - 24 - x - hw - 2, p.current_hp, p.get_max_hp(), f["caption"], h=10)


# [REF-0020: Party Menu System]
class PokemonPartyMenuState(GameState):

    def __init__(self, game, previous_state, context="normal", on_select=None, on_cancel=None):
        super().__init__(game)
        self.previous_state = previous_state
        self.context = context
        self.on_select = on_select
        self.on_cancel = on_cancel
        if context == "forced_switch":
            self.message = "Choose a new Pokémon!"
        elif context == "battle_switch":
            self.message = "Send out which Pokémon?"
        else:
            self.message = "Choose a Pokémon."
        self.slots = []
        self.popup_active = False
        self.selected_slot_index = -1
        self.popup_buttons = []
        self.move_swap_index = None
        self.bottom_rect = Utils.get_full_dialogue_rect(game)
        self.dialogue_box = ClassicDialogueBox(self.bottom_rect, "", self.game.assets.fonts["med"], visible=False)

    def start(self):
        self.game.ui_manager.elements.clear()
        self.slots = []

        # A 2 x 3 grid of cards under the title, the message along the bottom.
        gap = 12
        start_y = TOP
        slot_w = (self.game.width - 48 - gap) // 2
        slot_h = (self.bottom_rect.top - 12 - start_y - 2 * gap) // 3
        team = getattr(self.game.story_manager, "player_team", [])[:6]

        for i in range(6):
            row = i // 2
            col = i % 2
            x = 24 + col * (slot_w + gap)
            y = start_y + row * (slot_h + gap)
            slot_rect = pygame.Rect(x, y, slot_w, slot_h)
            pokemon = team[i] if i < len(team) else None

            slot = PartyCard(slot_rect, pokemon, i, self._slot_clicked, self.game)
            self.slots.append(slot)
            self.game.ui_manager.add_element(slot)

        self.game.ui_manager.add_element(self.dialogue_box)

        f = self.game.assets.fonts
        if self.context != "forced_switch":
            w = 200
            self.cancel_btn = RpgButton((self.bottom_rect.right - w - 48, self.bottom_rect.centery - 34, w, 68),
                                        "CANCEL", f["button"], self._cancel)
            self.game.ui_manager.add_element(self.cancel_btn)

        # Tap a Pokemon: a small menu beside it (SUMMARY, MOVE / SWITCH). Tapping anywhere else
        # closes it; tapping another Pokemon opens it there.
        self.popup_rect = pygame.Rect(0, 0, 220, 176)
        self.btn_summary = RpgButton((0, 0, 196, 54), "SUMMARY", f["label"], self._show_summary, accent=theme.RUN,
                                     visible=False)
        self.btn_switch = RpgButton((0, 0, 196, 54), "MOVE" if self.context == "normal" else "SWITCH", f["label"],
                                    self._confirm_switch, accent=ACCENT, visible=False)

        # (12-13) a field move it knows - Dig, Teleport, Sweet Scent (src/world/field_moves.py) - one button each,
        # under SUMMARY / MOVE; only on the overworld's own party screen
        from src.world import field_moves
        self.field_buttons = {m: RpgButton((0, 0, 196, 54), field_moves.LABEL[m], f["label"],
                                           (lambda m=m: self._field_move(m)), accent=theme.MEGA, visible=False)
                              for m in field_moves.FIELD}
        # (12-14, Alola gap G4) Pokemon Refresh, as on Sun / Moon's lower screen - src/states/refresh.py
        self.btn_refresh = RpgButton((0, 0, 196, 54), "REFRESH", f["label"], self._refresh, accent=theme.FIGHT,
                                     visible=False)
        self.popup_buttons = [self.btn_switch, self.btn_summary, self.btn_refresh] + list(self.field_buttons.values())
        for btn in self.popup_buttons:
            self.game.ui_manager.add_element(btn)

    def _slot_clicked(self, index):
        team = getattr(self.game.story_manager, "player_team", [])
        if index >= len(team):
            return
        if self.popup_active:  # the same Pokemon closes the menu, another moves it there
            same = index == self.selected_slot_index
            self._hide_popup()
            if not same:
                self._open_popup(index)
            return

        if self.move_swap_index is not None:
            if index != self.move_swap_index:
                team[self.move_swap_index], team[index] = team[index], team[self.move_swap_index]
                self.start()
                self.dialogue_box.reset("Moved Pokémon position!")
                self.dialogue_box.callback = self._dismiss_dialogue
                self.dialogue_box.visible = True
            else:
                pass

            self.move_swap_index = None
            self.message = "Choose a Pokémon."
            return

        if self.context == "use_item":
            team = getattr(self.game.story_manager, "player_team", [])
            if index < len(team) and getattr(team[index], "is_egg", False) and hasattr(self.previous_state, "item_works"):
                self.message = "That's an Egg! It can't use items."
                return
            if self.on_select:
                self.on_select(index)
            return

        self.selected_slot_index = index

        if self.context in ["battle_switch", "normal"]:
            self._open_popup(index)
        elif self.on_select:
            self.on_select(index)
        else:
            pkmn = team[index]
            self.game.show_dialogue([f"Selected {pkmn.display_name.upper()}!"], self._return)

    def _open_popup(self, index):
        """The small menu beside slot `index`, kept on the screen."""
        self.popup_active = True
        self.selected_slot_index = index
        for slot in self.slots:
            slot.selected = slot.index == index
        slot = self.slots[index].rect
        pr = self.popup_rect
        moves = self._field_known(index)
        refresh = self._refresh_here(index)
        pr.h = 176 + 62 * (len(moves) + refresh)
        pr.y = min(max(TOP, slot.centery - pr.h // 2), self.bottom_rect.top - 8 - pr.h)
        pr.x = slot.right - pr.w - 12   # (its picture and name stay in view)
        self.btn_summary.rect.topleft = (pr.x + 12, pr.y + 50)
        self.btn_switch.rect.topleft = (pr.x + 12, pr.y + 112)
        self.btn_switch.set_visibility(True)
        self.btn_summary.set_visibility(True)
        for k, m in enumerate(moves):
            self.field_buttons[m].rect.topleft = (pr.x + 12, pr.y + 174 + k * 62)
            self.field_buttons[m].set_visibility(True)
        if refresh:
            self.btn_refresh.rect.topleft = (pr.x + 12, pr.y + 174 + len(moves) * 62)
            self.btn_refresh.set_visibility(True)

    def _refresh_here(self, index):
        """Pokemon Refresh is offered in Alola, on the overworld's own party screen, for a Pokemon (not an Egg)."""
        team = getattr(self.game.story_manager, "player_team", [])
        if self.context != "normal" or not (0 <= index < len(team)) or getattr(team[index], "is_egg", False):
            return False
        try:
            return self.game.story_manager.get_current_region() == "ALOLA"
        except Exception:
            return False

    def _refresh(self):
        from src.states.refresh import open_for
        team = getattr(self.game.story_manager, "player_team", [])
        idx = self.selected_slot_index
        self._hide_popup()
        if 0 <= idx < len(team):
            open_for(self.game, team[idx], self)

    def _field_known(self, index):
        """The field moves the Pokemon in slot `index` knows (only on the overworld's party screen)."""
        from src.world import field_moves
        team = getattr(self.game.story_manager, "player_team", [])
        if self.context != "normal" or not (0 <= index < len(team)):
            return []
        return field_moves.known(team[index])

    def _field_move(self, move):
        """Dig, Teleport or Sweet Scent from the party screen (src/world/field_moves.py)."""
        from src.world import field_moves
        team = getattr(self.game.story_manager, "player_team", [])
        idx = self.selected_slot_index
        self._hide_popup()
        if not (0 <= idx < len(team)):
            return
        ok, line = field_moves.check(self.game, team[idx], move)
        if not ok:
            self.dialogue_box.reset([line])
            self.dialogue_box.callback = self._dismiss_dialogue
            self.dialogue_box.visible = True
            return
        field_moves.use(self.game, team[idx], move, self._return)

    def _confirm_switch(self):
        idx = self.selected_slot_index
        team = getattr(self.game.story_manager, "player_team", [])

        if self.context == "battle_switch":
            if idx < len(team) and team[idx].current_hp <= 0:
                self._hide_popup()
                msg = f"{team[idx].display_name.upper()} has no energy left!"
                self.dialogue_box.reset([msg])
                self.dialogue_box.callback = self._dismiss_dialogue
                self.dialogue_box.visible = True
                return

            if idx < len(team) and team[idx] is self.previous_state.player_pokemon:
                self._hide_popup()
                self.dialogue_box.reset([f"{team[idx].display_name.upper()} is already in battle!"])
                self.dialogue_box.callback = self._dismiss_dialogue
                self.dialogue_box.visible = True
                return

        self._hide_popup()
        if self.context == "normal":
            self.move_swap_index = idx
            self.message = "Move to where?"
        else:
            if self.on_select and idx != -1:
                self.on_select(idx)

    def _show_summary(self):
        team = getattr(self.game.story_manager, "player_team", [])
        if self.selected_slot_index < len(team):
            pkmn = team[self.selected_slot_index]
            self.game.change_state(PokemonDetailState(self.game, pkmn, self, roster=list(self.game.story_manager.player_team)))
        self._hide_popup()

    def _hide_popup(self):
        self.popup_active = False
        self.selected_slot_index = -1
        for slot in self.slots:
            slot.selected = False
        self.btn_switch.set_visibility(False)
        self.btn_summary.set_visibility(False)
        if hasattr(self, "btn_refresh"):
            self.btn_refresh.set_visibility(False)
        for btn in getattr(self, "field_buttons", {}).values():
            btn.set_visibility(False)

    def _cancel(self):
        if self.popup_active:
            self._hide_popup()
        elif self.move_swap_index is not None:
            self.move_swap_index = None
            self.message = "Choose a Pokémon."
            self._hide_popup()
        else:
            if self.on_cancel:
                self.on_cancel()
            self._return()

    def _dismiss_dialogue(self):
        self.dialogue_box.visible = False

    def _draw_use_tag(self, screen, rect, ok, text=None):
        """A green ABLE or grey NO EFFECT tag at the card's right, under its level."""
        f = self.game.assets.fonts["caption"]
        text = text or ("ABLE" if ok else "NO EFFECT")
        color = (84, 190, 104) if ok else (150, 138, 122)
        tag = pygame.Rect(0, 0, f.size(text)[0] + 24, f.get_height() + 10)
        tag.topright = (rect.right - 16, rect.y + 50)
        pygame.draw.rect(screen, theme.mix(color, rpg.LEATHER_DARK, 0.6), tag, border_radius=7)
        pygame.draw.rect(screen, color, tag, 2, border_radius=7)
        rpg.ink_text(screen, text, f, tag.centerx, tag.centery, align="center", color=rpg.INK if ok else rpg.INK_DIM)

    def _return(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def handle_events(self, events):
        # Taps on the cards and buttons are theirs (the UI takes them first); any other tap
        # closes the menu.
        if self.popup_active and any(e.type == pygame.MOUSEBUTTONDOWN for e in events):
            self._hide_popup()

    def update(self):
        if self.dialogue_box.visible:
            self.dialogue_box.update()

    def draw(self):
        """Six gilded cards, the message along the bottom."""
        screen = self.game.screen
        f = self.game.assets.fonts
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, self.game.width // 2, 12, "POKéMON", f["button"], ACCENT)
        if not self.dialogue_box.visible:
            bar = self.bottom_rect.inflate(-48, -36)
            rpg.gilded_frame(screen, bar, ACCENT)
            rpg.ink_text(screen, self.message, f["dialog"], bar.x + 40, bar.centery)

        if self.move_swap_index is not None and self.move_swap_index < len(self.slots):
            for slot in self.slots:
                slot.selected = slot.index == self.move_swap_index

        self.game.ui_manager.draw(screen)
        bag = self.previous_state
        if self.context == "use_item" and hasattr(bag, "item_works") and not getattr(bag, "party_tag", None):  # ABLE / NO EFFECT on each card
            for slot in self.slots:
                if slot.pokemon is not None:
                    ok = bag.item_works(getattr(bag, "selected_item", None), slot.pokemon)
                    self._draw_use_tag(screen, slot.rect, ok)
        elif hasattr(bag, "party_tag"):  # the Day Care: COMPATIBLE / NOT COMPATIBLE
            for slot in self.slots:
                tag = bag.party_tag(slot.pokemon) if slot.pokemon is not None else None
                if tag:
                    self._draw_use_tag(screen, slot.rect, tag[1], tag[0])
        if self.popup_active:  # the menu over the cards, then its buttons on top
            team = getattr(self.game.story_manager, "player_team", [])
            name = team[self.selected_slot_index].display_name.upper() if 0 <= self.selected_slot_index < len(team) else ""
            rpg.gilded_frame(screen, self.popup_rect, ACCENT, fill=rpg.LEATHER_DARK)
            nf = f["label"] if f["label"].size(name)[0] <= self.popup_rect.w - 24 else f["caption"]
            rpg.gold_text(screen, name, nf, self.popup_rect.centerx, self.popup_rect.y + 28, align="center", color=rpg.GOLD_LIGHT)
            self.btn_summary.draw(screen)
            self.btn_switch.draw(screen)
            if self.btn_refresh.visible:
                self.btn_refresh.draw(screen)
            for btn in self.field_buttons.values():
                if btn.visible:
                    btn.draw(screen)
