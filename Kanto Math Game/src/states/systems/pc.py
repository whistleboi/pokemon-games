"""The PC: boxes, search and filters."""

import pygame
from src.states.base import GameState
from src.ui import rpg
from src.ui import theme
from src.states.battle import TrainerBattleState
from src.states.systems.summary import PokemonDetailState
from src.ui.mon_tags import draw_shiny_star, fit_sprite


# [REF-0031: PC System]
class PCState(GameState):
    def text_input_rect(self):  # the search box (a phone's keyboard opens on a tap: src/core/android.py)
        return self.search_rect

    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        self.party = game.story_manager.player_team
        self.pc = game.story_manager.pc_pokemon
        self.selected_party_idx = None
        self.selected_pc_idx = None
        self.scroll_y = 0

        self.box_index = 0
        self.mons_per_box = 30

        self.font = game.assets.fonts["tiny"]
        f = game.assets.fonts

        # The Royal RPG frame (Jordan 12-20, src/ui/rpg.py): the party down the left, the Box (6 x 5, like the games) in the
        # middle on a lining of its own per Box, the Pokemon under the pointer large on the right, the bar along the bottom.
        RB = rpg.RpgButton
        gold = rpg.GOLD
        self.btn_back = RB((20, 16, 132, 48), "BACK", f["button"], self.go_back, gem=False)
        top = 128
        self.party_rect = pygame.Rect(16, top, 282, 0)
        self.box_rect = pygame.Rect(self.party_rect.right + 12, top, 640, 0)
        self.view_rect = pygame.Rect(self.box_rect.right + 12, top, game.width - 16 - (self.box_rect.right + 12), 0)
        self.bar_rect = pygame.Rect(16, game.height - 94, game.width - 32, 72)
        self.party_rect.height = self.box_rect.height = self.view_rect.height = self.bar_rect.top - 12 - top
        bt = self.box_rect.y + 14
        self.btn_prev_box = RB((self.box_rect.x + 16, bt, 64, 46), "<", f["button"], self.prev_box, accent=gold, gem=False)
        self.btn_next_box = RB((self.box_rect.right - 16 - 64, bt, 64, 46), ">", f["button"], self.next_box, accent=gold, gem=False)
        bh = self.bar_rect.h - 26
        self.btn_sort_id = RB((self.bar_rect.right - 18 - 330, self.bar_rect.y + 13, 150, bh), "SORT #", f["label"],
                              self.sort_by_id)
        self.btn_sort_name = RB((self.bar_rect.right - 18 - 170, self.bar_rect.y + 13, 170, bh), "SORT A-Z", f["label"],
                                self.sort_by_name)
        self.btn_release = RB((self.bar_rect.right - 18 - 180, self.bar_rect.y + 12, 180, self.bar_rect.h - 28), "RELEASE",
                              f["label"], self.release_pokemon, accent=theme.FIGHT, visible=False)
        self.cols, self.rows = 6, 5  # a Box holds 30, as in the games
        # Tap a Pokemon: a small menu beside it (MOVE, SUMMARY, and RELEASE in the Box). MOVE picks
        # it up; the next tap puts it down (or swaps), as before. Tapping elsewhere closes it.
        self.popup = None  # ("party" | "pc", index)
        self.popup_rect = pygame.Rect(0, 0, 220, 0)
        self.btn_pop_move = RB((0, 0, 196, 50), "MOVE", f["label"], self.popup_move, accent=theme.POKEMON, visible=False)
        self.btn_pop_summary = RB((0, 0, 196, 50), "SUMMARY", f["label"], self.popup_summary, accent=theme.RUN, visible=False)
        self.btn_pop_release = RB((0, 0, 196, 50), "RELEASE", f["label"], self.popup_release, accent=theme.FIGHT, visible=False)
        self.popup_buttons = [self.btn_pop_move, self.btn_pop_summary, self.btn_pop_release]
        # Search and filter (Jordan, 11-02): type a name (or a number, #25), or pick a filter (Shiny,
        # Legendary, a type); the Box then shows every match from all the Boxes, a page at a time.
        self.search = ""
        self.search_active = False
        self.filter = "ALL"
        self.result_page = 0
        self.search_rect = pygame.Rect(game.width - 16 - 160 - 12 - 300, 76, 300, 44)
        self.btn_filter = RB((game.width - 16 - 160, 74, 160, 48), "FILTER", f["label"], self.toggle_filter_menu)
        self.filter_open = False
        chips = [("ALL", "ALL", theme.BACK), ("SHINY", "SHINY", theme.BAG), ("LEGENDARY", "LEGEND", theme.MEGA)]
        from src.states.battle import TrainerBattleState
        chips += [(t, t, TrainerBattleState.TYPE_COLORS.get(t, theme.TAB_OFF)) for t in self.TYPES]
        cols, cw, ch, gap = 4, 150, 46, 8
        rows = (len(chips) + cols - 1) // cols
        self.filter_rect = pygame.Rect(0, 0, cols * cw + (cols + 1) * gap, 52 + rows * (ch + gap) + gap)
        self.filter_rect.topright = (self.btn_filter.rect.right, self.btn_filter.rect.bottom + 8)
        self.filter_buttons = []
        for k, (key, label, color) in enumerate(chips):
            r, c = divmod(k, cols)
            rect = (self.filter_rect.x + gap + c * (cw + gap), self.filter_rect.y + 52 + r * (ch + gap), cw, ch)
            self.filter_buttons.append(RB(rect, label, f["caption"], (lambda k=key: self.set_filter(k)), accent=color,
                                          visible=False))

    TYPES = ("NORMAL", "FIRE", "WATER", "GRASS", "ELECTRIC", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING",
             "PSYCHIC", "BUG", "ROCK", "GHOST", "DRAGON", "DARK", "STEEL", "FAIRY")

    def toggle_filter_menu(self):
        self.close_popup()
        self.search_active = False
        self.filter_open = not self.filter_open
        for btn in self.filter_buttons:
            btn.set_visibility(self.filter_open)

    def set_filter(self, key):
        self.filter = key
        self.result_page = 0
        self.filter_open = True
        self.toggle_filter_menu()  # (closes it)
        self.btn_filter.text = "FILTER" if key == "ALL" else ("LEGEND" if key == "LEGENDARY" else key)
        self.btn_filter.bg_color = theme.TAB_OFF if key == "ALL" else theme.BAG
        self.btn_filter.active = key != "ALL"

    def _base_id(self, p):
        if p.id >= 2000:
            mapping = self.game.loader.area_data.get("FORM_MAP", {}).get(str(p.id))
            if mapping:
                return int(mapping.get("id", p.id))
        return p.id

    def _matches(self, p):
        q = self.search.strip().lower()
        if q:
            if q.lstrip("#").isdigit():
                if self._base_id(p) != int(q.lstrip("#")):
                    return False
            elif q not in p.display_name.lower() and q not in str(p.name).lower():
                return False
        if self.filter == "SHINY":
            return bool(getattr(p, "is_shiny", False))
        if self.filter == "LEGENDARY":
            from src.pokemon.balance import is_legendary
            return is_legendary(self._base_id(p))
        if self.filter in self.TYPES:
            return self.filter in [str(t).upper() for t in (p.types or [])]
        return True

    def filtering(self):
        return bool(self.search.strip()) or self.filter != "ALL"

    def results(self):
        """PC indexes of the matches, in Box order."""
        return [i for i, p in enumerate(self.pc) if p is not None and self._matches(p)]

    def result_pages(self):
        return max(1, (len(self.results()) + self.mons_per_box - 1) // self.mons_per_box)

    def shown_index(self, local):
        """The PC index in Box slot local (0-29) on show: the Box's, or the search's page."""
        if self.filtering():
            found = self.results()
            k = self.result_page * self.mons_per_box + local
            return found[k] if k < len(found) else None
        return self.box_index * self.mons_per_box + local

    def local_of(self, index):
        for local in range(self.mons_per_box):
            if self.shown_index(local) == index:
                return local
        return 0

    def clear_search(self):
        self.search, self.search_active, self.result_page = "", False, 0

    def _popup_mon(self):
        if not self.popup:
            return None
        where, i = self.popup
        group = self.party if where == "party" else self.pc
        return group[i] if i < len(group) else None

    def open_popup(self, where, index):
        """The menu beside the tapped Pokemon, kept on the screen."""
        if where == "pc" and getattr(self.pc[index], "coop_lent", None) is not None:
            from src.coop import roster
            roster.toast(self.game, "A friend is borrowing that one.")
            return
        self.popup = (where, index)
        slot = self.party_slot(index) if where == "party" else self.box_slot(self.local_of(index))
        buttons = self.popup_buttons if where == "pc" else self.popup_buttons[:2]
        pr = self.popup_rect
        pr.h = 44 + len(buttons) * 58 + 4
        pr.x = slot.right + 8 if slot.right + 8 + pr.w <= self.game.width - 8 else slot.left - 8 - pr.w
        pr.y = min(max(theme.HEADER_H + 8, slot.centery - pr.h // 2), self.bar_rect.bottom - pr.h)
        for k, btn in enumerate(self.popup_buttons):
            btn.rect.topleft = (pr.x + 12, pr.y + 44 + k * 58)
            btn.set_visibility(btn in buttons)

    def close_popup(self):
        self.popup = None
        for btn in self.popup_buttons:
            btn.set_visibility(False)

    def popup_move(self):
        where, i = self.popup
        self.close_popup()
        if where == "party":
            self.selected_party_idx = i
        else:
            self.selected_pc_idx = i

    def popup_summary(self):
        where = self.popup[0] if self.popup else None
        mon = self._popup_mon()
        self.close_popup()
        if mon is not None:
            if where == "party":
                roster = list(self.party)
            else:  # the Box (or the search's matches) on show
                shown = (self.shown_index(k) for k in range(self.mons_per_box))
                roster = [self.pc[i] for i in shown if i is not None and i < len(self.pc) and self.pc[i] is not None]
            self.game.change_state(PokemonDetailState(self.game, mon, self, roster=roster))

    def popup_release(self):
        _, i = self.popup
        self.close_popup()
        self.selected_pc_idx = i
        self.release_pokemon()

    def go_back(self):
        if not self.party:
            self.game.show_dialogue(["You must have at least one Pokémon in your party!"])
            return
        self.game.change_state(self.previous_state)

    def prev_box(self):
        if self.filtering():  # the search's pages
            self.result_page = (self.result_page - 1) % self.result_pages()
            return
        self.box_index = (self.box_index - 1) % self.get_total_boxes()
        self.scroll_y = 0

    def next_box(self):
        if self.filtering():
            self.result_page = (self.result_page + 1) % self.result_pages()
            return
        self.box_index = (self.box_index + 1) % self.get_total_boxes()
        self.scroll_y = 0

    def sort_by_id(self):
        start = self.box_index * self.mons_per_box
        end = start + self.mons_per_box
        box_mons = [p for p in self.pc[start:end] if p is not None]

        def get_base_id(p):
            if p.id >= 2000:
                mapping = self.game.loader.area_data.get("FORM_MAP", {}).get(str(p.id))
                if mapping:
                    return mapping.get("id", p.id)
            return p.id

        box_mons.sort(key=get_base_id)
        self.pc[start:end] = box_mons + [None] * (self.mons_per_box - len(box_mons))

    def sort_by_name(self):
        start = self.box_index * self.mons_per_box
        end = start + self.mons_per_box
        box_mons = [p for p in self.pc[start:end] if p is not None]
        box_mons.sort(key=lambda x: x.display_name.upper())
        self.pc[start:end] = box_mons + [None] * (self.mons_per_box - len(box_mons))

    def release_pokemon(self):
        if self.selected_pc_idx is not None:
            p = self.pc[self.selected_pc_idx]
            self.pc[self.selected_pc_idx] = None
            msg = f"Released {p.display_name.upper()} back into the wild!"
            self.selected_pc_idx = None
            self.game.show_dialogue([msg])

    def get_total_boxes(self):
        return max(1, (len(self.pc) + self.mons_per_box - 1) // self.mons_per_box)

    def start(self):
        self.game.ui_manager.add_element(self.btn_back)
        self.game.ui_manager.add_element(self.btn_prev_box)
        self.game.ui_manager.add_element(self.btn_next_box)
        self.game.ui_manager.add_element(self.btn_sort_id)
        self.game.ui_manager.add_element(self.btn_sort_name)
        self.game.ui_manager.add_element(self.btn_release)
        self.game.ui_manager.add_element(self.btn_filter)
        for btn in self.popup_buttons + self.filter_buttons:
            self.game.ui_manager.add_element(btn)

    def party_slot(self, i):
        """Rect of party slot i (0-5)."""
        r = self.party_rect
        h = (r.h - 62 - 5 * 8) // 6
        return pygame.Rect(r.x + 14, r.y + 50 + i * (h + 8), r.w - 28, h)

    def box_slot(self, local_idx):
        """Rect of slot local_idx (0-29) of the Box on show."""
        r = self.box_rect
        gx, gy, gap = r.x + 16, r.y + 74, 8
        w = (r.w - 32 - gap * (self.cols - 1)) // self.cols
        h = (r.bottom - 16 - gy - gap * (self.rows - 1)) // self.rows
        c, row = local_idx % self.cols, local_idx // self.cols
        return pygame.Rect(gx + c * (w + gap), gy + row * (h + gap), w, h)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and self.search_active:  # typing in the search box
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.search_active = False
                elif event.key == pygame.K_ESCAPE:
                    self.clear_search()
                elif event.key == pygame.K_BACKSPACE:
                    self.search, self.result_page = self.search[:-1], 0
                elif event.unicode and event.unicode.isprintable() and len(self.search) < 16:
                    from src.utils import Utils
                    self.search, self.result_page = (self.search + Utils.typable(self.game, event.unicode))[:16], 0
                continue
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.filter_open:
                self.toggle_filter_menu()  # a tap outside the filter menu closes it
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                was = self.search_active
                self.search_active = self.search_rect.collidepoint(event.pos)
                if self.search_active:
                    self.close_popup()
                    if was and self.search:  # a second tap on the box clears it
                        self.clear_search()
                        self.search_active = True
                    return
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):   # (L / R: the Boxes)
                self.close_popup()
                self.prev_box() if event.key == pygame.K_PAGEUP else self.next_box()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):  # the wheel flips Boxes
                self.close_popup()
                self.prev_box() if event.button == 4 else self.next_box()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.popup:
                # (the menu's own buttons take their taps first) anywhere else closes it; another
                # Pokemon gets the menu instead
                old = self.popup
                self.close_popup()
                hit = self._slot_at(event.pos)
                if hit and hit != old and self._mon_at(*hit) is not None:
                    self.open_popup(*hit)
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(6):
                    if self.party_slot(i).collidepoint(event.pos):
                        self.handle_click("party", i)
                        return
                for local in range(self.mons_per_box):
                    if self.box_slot(local).collidepoint(event.pos):
                        if self.shown_index(local) is not None:
                            self.handle_click("pc", self.shown_index(local))
                        return

    def _slot_at(self, pos):
        for i in range(6):
            if self.party_slot(i).collidepoint(pos):
                return ("party", i)
        for local in range(self.mons_per_box):
            if self.box_slot(local).collidepoint(pos):
                i = self.shown_index(local)
                return ("pc", i) if i is not None else None
        return None

    def _mon_at(self, where, i):
        group = self.party if where == "party" else self.pc
        return group[i] if i < len(group) else None

    def _hovered(self):
        """The Pokemon under the pointer (party or Box), else None."""
        mouse = pygame.mouse.get_pos()
        for i, p in enumerate(self.party[:6]):
            if self.party_slot(i).collidepoint(mouse):
                return p
        for local in range(self.mons_per_box):
            i = self.shown_index(local)
            if i is not None and i < len(self.pc) and self.pc[i] is not None and self.box_slot(local).collidepoint(mouse):
                return self.pc[i]
        return None

    def _refused(self, mon):
        """Yellow's partner Pikachu won't go in a Poke Ball box (src/pokemon/rowdy.py): only Mom keeps it."""
        from src.pokemon import rowdy
        why = rowdy.refuse(mon)
        if why:
            self.selected_party_idx = self.selected_pc_idx = None
            self.game.show_dialogue([why, "Pikachu won't go in the PC. Only Mom can look after it."])
            return True
        return False

    def handle_click(self, source, index):
        if source == "pc" and index < len(self.pc) and getattr(self.pc[index], "coop_lent", None) is not None:
            from src.coop import roster
            roster.toast(self.game, "A friend is borrowing that one.")
            return
        if source == "party":
            if index >= len(self.party):
                if self.selected_pc_idx is not None and self.pc[self.selected_pc_idx] is not None:
                    self.party.append(self.pc[self.selected_pc_idx])
                    self.pc[self.selected_pc_idx] = None
                    self.selected_pc_idx = None
                return

            if self.selected_party_idx == index:
                self.selected_party_idx = None
            elif self.selected_party_idx is not None:
                old_idx = self.selected_party_idx
                self.party[index], self.party[old_idx] = self.party[old_idx], self.party[index]
                self.selected_party_idx = None
            elif self.selected_pc_idx is not None:
                if self._refused(self.party[index]):
                    return
                pc_mon = self.pc[self.selected_pc_idx]
                self.pc[self.selected_pc_idx] = self.game.story_manager.heal_for_pc(self.party[index])
                self.party[index] = pc_mon
                self.selected_pc_idx = None
            else:
                self.open_popup("party", index)

        elif source == "pc":
            if self.selected_pc_idx == index:
                self.selected_pc_idx = None
            elif self.selected_pc_idx is not None:
                self.pc[index], self.pc[self.selected_pc_idx] = self.pc[self.selected_pc_idx], self.pc[index]
                self.selected_pc_idx = None
            elif self.selected_party_idx is not None:
                if len(self.party) == 1 and self.pc[index] is None:
                    self.game.show_dialogue(["Can't store your last Pokémon!"])
                    return

                old_p_idx = self.selected_party_idx
                party_mon = self.party[old_p_idx]
                if self._refused(party_mon):
                    return

                self.game.story_manager.heal_for_pc(party_mon)
                if self.pc[index] is None:
                    self.pc[index] = party_mon
                    self.party.pop(old_p_idx)
                else:
                    self.party[old_p_idx] = self.pc[index]
                    self.pc[index] = party_mon

                self.selected_party_idx = None
            elif self.pc[index] is not None:
                self.open_popup("pc", index)

    def update(self):
        self.btn_release.set_visibility(False)  # (RELEASE is in the tap menu now)

    # A Box's lining, by its number: the games give each Box a wallpaper; ours are the kit's materials in turn.
    LININGS = (("velvet", (40, 92, 96)), ("wood", (96, 60, 34)), ("silk", (36, 64, 120)), ("canvas", (110, 76, 46)),
               ("crystal", (78, 56, 128)), ("sand", (150, 116, 70)), ("steel", (64, 70, 80)), ("carbon", (80, 30, 62)),
               ("stone", (76, 80, 70)), ("paper", (120, 100, 70)))

    def _view_mon(self):
        show = self._hovered()
        if show is None and self.selected_pc_idx is not None and self.selected_pc_idx < len(self.pc):
            show = self.pc[self.selected_pc_idx]
        if show is None and self.selected_party_idx is not None and self.selected_party_idx < len(self.party):
            show = self.party[self.selected_party_idx]
        return show

    def _slot_frame(self, screen, rect, picked, hover, accent, empty=False):
        if empty:
            lay = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(lay, (0, 0, 0, 70), lay.get_rect(), border_radius=8)
            screen.blit(lay, rect.topleft)
            pygame.draw.rect(screen, rpg.BRONZE, rect, 1, border_radius=8)
            return
        lay = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(lay, (*(theme.mix(accent, rpg.LEATHER, 0.5) if picked or hover else rpg.LEATHER_DARK), 215),
                         lay.get_rect(), border_radius=8)
        screen.blit(lay, rect.topleft)
        pygame.draw.rect(screen, rpg.GOLD_LIGHT if picked else rpg.GOLD if hover else rpg.GOLD_DARK, rect, 3 if picked else 2,
                         border_radius=8)

    def draw(self):
        """The Royal RPG PC (Jordan 12-20): the party, the Box on its lining, the Pokemon under the pointer, the bar."""
        screen = self.game.screen
        f = self.game.assets.fonts
        accent = theme.ACCENT["pc"]
        W = self.game.width
        rpg.leather_background(screen, accent)
        rpg.ribbon(screen, W // 2, 14, self.game.story_manager.pc_name().upper(), f["button"], accent, min_w=380)
        rpg.gold_text(screen, f"{sum(1 for p in self.pc if p)} stored", f["label"], W - 24, 40, align="right", color=rpg.GOLD_LIGHT)
        # the search box, in a gold rim
        sr = self.search_rect
        pygame.draw.rect(screen, rpg.LEATHER_DARK, sr, border_radius=8)
        pygame.draw.rect(screen, rpg.GOLD if self.search_active else rpg.GOLD_DARK, sr, 2, border_radius=8)
        txt = self.search or "Search name or #"
        rpg.ink_text(screen, txt + ("|" if self.search_active and (pygame.time.get_ticks() // 400) % 2 else ""), f["label"],
                     sr.x + 14, sr.centery, color=rpg.INK if self.search else rpg.INK_DIM)
        mouse = pygame.mouse.get_pos()

        # The party.
        pr = self.party_rect
        rpg.gilded_frame(screen, pr, accent, fill=rpg.LEATHER)
        rpg.gold_text(screen, "PARTY", f["s_med"], pr.centerx, pr.y + 26, align="center", color=rpg.GOLD_LIGHT)
        rpg.divider(screen, pr.x + 20, pr.y + 44, pr.w - 40, gem=accent)
        for i in range(6):
            rect = self.party_slot(i)
            if i < len(self.party):
                p = self.party[i]
                self._slot_frame(screen, rect, self.selected_party_idx == i, rect.collidepoint(mouse), accent)
                icon = fit_sprite(p.image or p.sidebar_image, rect.h - 8, rect.h - 8) if (p.image or p.sidebar_image) else None
                if icon:
                    screen.blit(icon, icon.get_rect(center=(rect.x + 6 + (rect.h - 8) // 2, rect.centery)))
                tx = rect.x + rect.h + 6
                nm = p.display_name.title()
                rpg.ink_text(screen, nm, f["label"] if f["label"].size(nm)[0] < rect.right - tx - 8 else f["caption"], tx, rect.y + 17)
                rpg.gold_text(screen, f"Lv{p.level}", f["caption"], tx, rect.bottom - 16)
                bar = pygame.Rect(tx + 52, rect.bottom - 20, rect.right - 12 - tx - 52, 8)
                ratio = max(0.0, min(1.0, p.current_hp / max(1, p.get_max_hp())))
                pygame.draw.rect(screen, (30, 24, 22), bar.inflate(4, 4), border_radius=5)
                color = theme.HP_GREEN if ratio > 0.5 else theme.HP_YELLOW if ratio > 0.2 else theme.HP_RED
                if ratio > 0:
                    pygame.draw.rect(screen, color, (bar.x, bar.y, max(3, int(bar.w * ratio)), bar.h), border_radius=4)
                pygame.draw.rect(screen, rpg.GOLD_DARK, bar.inflate(4, 4), 1, border_radius=5)
            else:
                self._slot_frame(screen, rect, False, False, accent, empty=True)

        # The Box, on its own lining.
        br = self.box_rect
        rpg.gilded_frame(screen, br, accent, fill=None)
        inner = br.inflate(-14, -14)
        kind, base = self.LININGS[(0 if self.filtering() else self.box_index) % len(self.LININGS)]
        screen.blit(rpg.material(inner.size, kind, base, seed=3 + self.box_index), inner.topleft)
        head = pygame.Rect(inner.x, inner.y, inner.w, 60)
        sh = pygame.Surface(head.size, pygame.SRCALPHA)
        sh.fill((0, 0, 0, 110))
        screen.blit(sh, head.topleft)
        pygame.draw.line(screen, rpg.GOLD_DARK, (head.x, head.bottom), (head.right, head.bottom), 2)
        title = (f"FOUND {len(self.results())}  ({self.result_page + 1}/{self.result_pages()})" if self.filtering()
                 else f"BOX {self.box_index + 1}")
        plate = pygame.Rect(0, 0, 260, 40)
        plate.center = (br.centerx, self.btn_prev_box.rect.centery)
        pygame.draw.rect(screen, rpg.LEATHER_DARK, plate, border_radius=8)
        pygame.draw.rect(screen, rpg.GOLD, plate, 2, border_radius=8)
        tf = f["s_med"] if f["s_med"].size(title)[0] <= plate.w - 20 else f["label"]
        rpg.gold_text(screen, title, tf, plate.centerx, plate.centery, align="center", color=rpg.GOLD_LIGHT)
        if not self.filtering():
            rpg.ink_text(screen, f"of {self.get_total_boxes()}", f["caption"], plate.right + 12, plate.centery, color=rpg.INK_DIM)
        for local in range(self.mons_per_box):
            i = self.shown_index(local)
            rect = self.box_slot(local)
            if i is not None and i < len(self.pc) and self.pc[i] is not None:
                p = self.pc[i]
                self._slot_frame(screen, rect, self.selected_pc_idx == i, rect.collidepoint(mouse), accent)
                sprite = p.image if p.image else p.sidebar_image
                if sprite:
                    spr = fit_sprite(sprite, rect.w - 14, rect.h - 24)
                    screen.blit(spr, spr.get_rect(center=(rect.centerx, rect.y + 3 + (rect.h - 20) // 2)))
                name = p.display_name.title()
                nf = f["caption"] if f["caption"].size(name)[0] <= rect.w - 8 else f["tiny"]
                rpg.ink_text(screen, name, nf, rect.centerx, rect.bottom - 11, align="center")
                if getattr(p, "coop_lent", None) is not None:  # (a friend has it: co-op)
                    rpg.gold_text(screen, "LENT", f["tiny"], rect.x + 8, rect.y + 10, color=rpg.GOLD_LIGHT)
                if getattr(p, "is_shiny", False) and not getattr(p, "is_egg", False):
                    draw_shiny_star(screen, rect.right - 12, rect.y + 12, 8)
            else:
                self._slot_frame(screen, rect, False, rect.collidepoint(mouse) and (
                    self.selected_pc_idx is not None or self.selected_party_idx is not None), accent, empty=True)

        # The Pokemon under the pointer (or picked), large.
        self._draw_view(screen, f, accent, self._view_mon())

        # The bar: what to do.
        if self.filtering() and not self.results():
            line = "No Pokémon in the Boxes match. Tap the search box twice to clear it, or pick ALL."
        else:
            line = ("Now tap where it goes (party or Box)." if self.selected_pc_idx is not None
                    or self.selected_party_idx is not None else "Tap a Pokémon to move it or see its summary.")
        rpg.gilded_frame(screen, self.bar_rect, accent, fill=rpg.LEATHER_DARK, radius=8)
        bf = f["s_med"] if f["s_med"].size(line)[0] < self.btn_sort_id.rect.x - self.bar_rect.x - 50 else f["label"]
        rpg.ink_text(screen, line, bf, self.bar_rect.x + 30, self.bar_rect.centery)
        rpg.hint_chips(screen, [("L/R", "Box"), ("ESC", "Back")], f["caption"], y=self.game.height - 11)

        self.game.ui_manager.draw(screen)
        mon = self._popup_mon()
        if mon is not None:
            self._popup_frame(screen, f, self.popup_rect, mon.display_name.upper(), accent)
            for btn in self.popup_buttons:
                btn.draw(screen)
        if self.filter_open:
            self._popup_frame(screen, f, self.filter_rect, "SHOW ONLY", accent)
            for btn in self.filter_buttons:
                btn.draw(screen)

    def _popup_frame(self, screen, f, rect, title, accent):
        rpg.gilded_frame(screen, rect, accent, fill=rpg.LEATHER, radius=10)
        rpg.gold_text(screen, title, f["label"], rect.centerx, rect.y + 24, align="center", color=rpg.GOLD_LIGHT)

    def _draw_view(self, screen, f, accent, p):
        vr = self.view_rect
        rpg.gilded_frame(screen, vr, accent, fill=rpg.LEATHER)
        stage = pygame.Rect(vr.x + 16, vr.y + 16, vr.w - 32, int(vr.h * 0.52))
        rpg.inset(screen, stage, fill=rpg.LEATHER_DARK)
        if p is None:
            rpg.ink_text(screen, "Point at a Pokémon", f["label"], stage.centerx, stage.centery, align="center", color=rpg.INK_DIM)
            return
        types = [str(t).upper() for t in (p.types or [])]
        col = TrainerBattleState.TYPE_COLORS.get(types[0], accent) if types else accent
        glow = pygame.Surface(stage.size, pygame.SRCALPHA)
        for r in range(stage.h // 2, 0, -10):
            pygame.draw.circle(glow, (*col, 10), (stage.w // 2, stage.h // 2), r)
        pygame.draw.ellipse(glow, (*col, 70), (stage.w * 0.2, stage.h - 36, stage.w * 0.6, 22))
        screen.blit(glow, stage.topleft)
        sprite = p.image if p.image else p.sidebar_image
        if sprite:
            spr = fit_sprite(sprite, stage.w - 30, stage.h - 30)
            screen.blit(spr, spr.get_rect(midbottom=(stage.centerx, stage.bottom - 18)))
        if getattr(p, "is_shiny", False) and not getattr(p, "is_egg", False):
            draw_shiny_star(screen, stage.right - 18, stage.y + 18, 10)
        y = stage.bottom + 22
        nm = p.display_name.upper()
        rpg.ink_text(screen, nm, f["s_med"] if f["s_med"].size(nm)[0] < vr.w - 100 else f["label"], vr.x + 20, y)
        rpg.gold_text(screen, f"Lv{p.level}", f["label"], vr.right - 20, y, align="right", color=rpg.GOLD_LIGHT)
        y += 22
        x = vr.x + 20
        for t in types:
            x += theme.type_tag(screen, t, TrainerBattleState.TYPE_COLORS.get(t, accent), f["caption"], x, y) + 6
        y += 42
        hp, mx = int(p.current_hp), p.get_max_hp()
        rpg.gold_text(screen, "HP", f["caption"], vr.x + 20, y)
        bar = pygame.Rect(vr.x + 50, y - 5, vr.w - 150, 10)
        ratio = max(0.0, min(1.0, hp / max(1, mx)))
        pygame.draw.rect(screen, (30, 24, 22), bar.inflate(4, 4), border_radius=5)
        c = theme.HP_GREEN if ratio > 0.5 else theme.HP_YELLOW if ratio > 0.2 else theme.HP_RED
        if ratio > 0:
            pygame.draw.rect(screen, c, (bar.x, bar.y, max(3, int(bar.w * ratio)), bar.h), border_radius=4)
        pygame.draw.rect(screen, rpg.GOLD_DARK, bar.inflate(4, 4), 1, border_radius=5)
        rpg.ink_text(screen, f"{hp}/{mx}", f["caption"], vr.right - 20, y, align="right")
        y += 28
        nature = getattr(p, "nature", None)
        if nature:
            rpg.divider(screen, vr.x + 20, y - 10, vr.w - 40)
            rpg.gold_text(screen, "NATURE", f["caption"], vr.x + 20, y + 4)
            rpg.ink_text(screen, str(nature).title(), f["label"], vr.right - 20, y + 4, align="right")
