"""A Pokemon's Summary (info, stats, moves, ribbons)."""

import math

import pygame
from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.rpg import RpgButton
from src.pokemon.data import Pokemon
from src.pokemon.contest import feebas_ready, CATEGORIES, CATEGORY_COLOR, MAX_CONDITION, FEEBAS_BEAUTY
from src.ui.mon_tags import _draw_gmax_tag, _draw_shiny_tag, fit_sprite


# [REF-0022: Pokemon Detail View]
PURPLE_BTN = (120, 70, 170)
NATURE_UP, NATURE_DOWN = (255, 120, 110), (120, 170, 255)   # (a nature's raised / lowered stat)


class PokemonDetailState(GameState):
    STAT_ROWS = (("HP", "HP"), ("ATTACK", "Attack"), ("DEFENSE", "Defense"),
                 ("SPATK", "Sp. Atk"), ("SPDEF", "Sp. Def"), ("SPEED", "Speed"))
    STATUS_TEXT = {"burn": "BURNED", "paralysis": "PARALYZED", "poison": "POISONED",
                   "toxic": "BADLY POISONED", "sleep": "ASLEEP", "freeze": "FROZEN"}

    def __init__(self, game, pokemon, previous_state, roster=None, dex=False):
        super().__init__(game)
        # Opened from the Pokedex: a species page, not a Pokemon of yours, so no level, HP or STATS
        # tab (Jordan, 11-02); its forms still cycle.
        self.dex = dex
        self.pokemon = pokemon
        self.own = pokemon  # the Pokemon this summary was opened for
        self.previous_state = previous_state
        # The Pokemon either side (the party, or the Box / search on show): LEFT / RIGHT or the
        # header's arrows page through their summaries (Jordan, 11-02).
        roster = [m for m in (roster or []) if m is not None]
        self.roster = roster if any(m is pokemon for m in roster) else [pokemon]
        self.tab = "INFO"
        # Every form of this species the player has obtained (regional, Pinkan, Valencia, Shadow...).
        self.forms = self._obtained_forms(pokemon)
        self.form_idx = 0
        f = game.assets.fonts
        # The Royal RPG look (UI polish batch 7, 12-20): the Pokemon on its stage at the left, the tab's panels at the
        # right, a line of help along the bottom; BACK and the INFO / STATS / MOVES tabs along the top.
        self.bar_rect = pygame.Rect(24, game.height - 80, game.width - 48, 64)
        self.portrait = pygame.Rect(24, 84, 360, self.bar_rect.top - 12 - 84)
        self.content = pygame.Rect(self.portrait.right + 14, self.portrait.y,
                                   game.width - 24 - self.portrait.right - 14, self.portrait.h)
        fy = self.portrait.y + 316
        self.btn_form_prev = RpgButton((self.portrait.x + 22, fy, 56, 42), "<", f["button"], lambda: self.cycle_form(-1))
        self.btn_form_next = RpgButton((self.portrait.right - 78, fy, 56, 42), ">", f["button"], lambda: self.cycle_form(1))
        self.btn_back = RpgButton((24, 16, 150, 50), "BACK", f["button"], self.go_back)
        self.btn_mon_prev = RpgButton((190, 16, 56, 50), "<", f["button"], lambda: self.show_mon(-1))
        self.btn_mon_next = RpgButton((328, 16, 56, 50), ">", f["button"], lambda: self.show_mon(1))
        tab_w, gap = 140, 8
        tabs = [("INFO", "INFO")] + ([] if dex else [("STATS", "STATS")]) + [("MOVES", "MOVES")]
        if getattr(pokemon, "is_egg", False):  # an Egg: just its page (how close it is to hatching)
            tabs = [("INFO", "INFO")]
        self.tab_order = tuple(key for key, _ in tabs)
        x0 = game.width - 24 - len(tabs) * tab_w - (len(tabs) - 1) * gap
        self.tab_buttons = {
            key: RpgButton((x0 + i * (tab_w + gap), 16, tab_w, 50), label, f["label"], (lambda k=key: self.show_tab(k)))
            for i, (key, label) in enumerate(tabs)}
        # MOVES tab (Legends: Z-A style): pick the four moves it uses from its move pool.
        self.sel_slot = None
        self.pool_page = 0
        self.move_msg = "Tap one of its moves, then a move from the pool to swap it in."
        self.slot_rects, self.pool_rects = [], []
        self.page_prev = self.page_next = None
        # STATS tab: the bars judge each stat (as the games show it), or show its IVs (the games'
        # judge view); a tap on the card's button switches.
        self.stat_view = "STATS"
        self.view_rect = None
        self._color_tabs()

    def show_tab(self, tab):
        self.tab = tab
        self._color_tabs()

    def _roster_index(self):
        return next((i for i, m in enumerate(self.roster) if m is self.own), 0)

    def show_mon(self, step):
        """The next (or previous) Pokemon's summary, on the same tab."""
        if len(self.roster) < 2:
            return
        mon = self.roster[(self._roster_index() + step) % len(self.roster)]
        self.pokemon = self.own = mon
        self.forms = self._obtained_forms(mon)
        self.form_idx = 0
        self.sel_slot = None
        self.pool_page = 0
        self.move_msg = "Tap one of its moves, then a move from the pool to swap it in."
        self.start()

    def _obtained_forms(self, pokemon):
        """[pokemon] + a display Pokemon for each other obtained form of its species (Pokedex data)."""
        form_map = self.game.loader.area_data.get("FORM_MAP", {})

        def species(pid):
            pid = int(pid)
            return int((form_map.get(str(pid)) or {}).get("id", pid)) if pid >= 2000 else pid

        base = species(pokemon.id)
        seen = {pokemon.form}  # one page per form (an evolved Crystal Onix and a caught one are the same form)
        out = [pokemon]
        entries = sorted((v for v in self.game.data.data.get("pokedex", {}).values()
                          if isinstance(v, dict) and "id" in v), key=lambda v: (int(v["id"]) >= 2000, int(v["id"])))
        for v in entries:
            pid, form = int(v["id"]), v.get("form", "normal")
            if pid == 201 and form == "a":
                form = "normal"  # (older saves) the A is Unown's plain form
            if species(pid) != base or form in seen or form == "gmax" or str(form).startswith("mega"):
                continue
            seen.add(form)
            try:
                mon = Pokemon(self.game.loader.fetch_specific(pid, form=form), self.game.assets, size_mult=2.5)
            except Exception:
                continue
            mon.level = pokemon.level
            out.append(mon)
        return out

    def cycle_form(self, step):
        if len(self.forms) > 1:
            self.form_idx = (self.form_idx + step) % len(self.forms)
            self.pokemon = self.forms[self.form_idx]

    def _color_tabs(self):
        for name, btn in self.tab_buttons.items():
            btn.active = name == self.tab

    def go_back(self):
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.elements.clear()
        self.game.ui_manager.add_element(self.btn_back)
        for btn in self.tab_buttons.values():
            self.game.ui_manager.add_element(btn)
        if len(self.forms) > 1:
            self.game.ui_manager.add_element(self.btn_form_prev)
            self.game.ui_manager.add_element(self.btn_form_next)
        if len(self.roster) > 1:
            self.game.ui_manager.add_element(self.btn_mon_prev)
            self.game.ui_manager.add_element(self.btn_mon_next)

    TAB_ORDER = ("INFO", "STATS", "MOVES")

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT) and len(self.roster) > 1:
                self.show_mon(-1 if event.key == pygame.K_LEFT else 1)  # the Pokemon either side
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                step = -1 if event.key == pygame.K_LEFT or (event.mod & pygame.KMOD_SHIFT) else 1
                i = self.tab_order.index(self.tab) if self.tab in self.tab_order else 0
                self.show_tab(self.tab_order[(i + step) % len(self.tab_order)])
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_UP, pygame.K_DOWN):
                self.cycle_form(-1 if event.key == pygame.K_UP else 1)
            elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.tab == "INFO"
                  and getattr(self, "title_rect", None) and self.title_rect.collidepoint(event.pos)):
                __import__("src.world.galar_marks", fromlist=["next_title"]).next_title(self.pokemon)   # (G7: its title)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.tab == "MOVES":
                self.click_moves(event.pos)
            elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.tab == "STATS"
                  and self.view_rect and self.view_rect.collidepoint(event.pos)):
                self.toggle_stat_view()

    def toggle_stat_view(self):
        self.stat_view = "IVS" if self.stat_view == "STATS" else "STATS"

    def stat_rating(self, key, value):
        """How strong a stat is for the Pokemon's level, 0-1: against about what a strong stat of
        that kind is at that level (HP runs higher)."""
        lv = max(1, self.pokemon.level)
        strong = (2.2 * lv + 110) if key == "HP" else (2 * lv + 100)
        return max(0.0, min(1.0, value / strong))

    # --- MOVES tab: the move pool ---
    POOL_PER_PAGE = 5

    def _pool_choices(self):
        from src.pokemon import moves as movelib
        p = self.own
        movelib.ensure_moves(self.game, p)
        return [m for m in movelib.move_pool(self.game, p) if m not in p.moves]

    def click_moves(self, pos):
        from src.pokemon import moves as movelib
        p = self.own
        for i, r in enumerate(self.slot_rects):
            if r.collidepoint(pos):
                self.sel_slot = None if self.sel_slot == i else i
                self.move_msg = ("Now tap a move from the pool to put in this slot." if self.sel_slot is not None
                                 else "Tap one of its moves, then a move from the pool to swap it in.")
                return
        if self.page_prev and self.page_prev.collidepoint(pos):
            self.pool_page = max(0, self.pool_page - 1)
            return
        if self.page_next and self.page_next.collidepoint(pos):
            self.pool_page += 1
            return
        for r, name in self.pool_rects:
            if not r.collidepoint(pos):
                continue
            label = name.replace("-", " ").title()
            if self.sel_slot is None and len(p.moves) >= movelib.MAX_MOVES:
                self.move_msg = f"Tap one of its four moves first, then {label}."
                return
            old = p.moves[self.sel_slot] if self.sel_slot is not None and self.sel_slot < len(p.moves) else None
            if movelib.set_move(p, self.sel_slot, name):
                who = p.display_name.upper()
                self.move_msg = (f"{who} will use {label} instead of {old.replace('-', ' ').title()}."
                                 if old else f"{who} will use {label}.")
                self.sel_slot = None
            return

    def update(self):
        pass

    def _accent(self):
        """The page takes the Pokemon's own (first) type colour."""
        types = self.pokemon.types or []
        return theme.shade(rpg.type_color(types[0]), 0.85) if types else theme.ACCENT["summary"]

    def _type_chips(self, cx, y):
        """Its types side by side, centred on cx."""
        f = self.game.assets.fonts["caption"]
        types = self.pokemon.types or []
        x = cx - (sum(f.size(t.upper())[0] + 26 for t in types) - 6) // 2
        for t in types:
            x += theme.type_tag(self.game.screen, t.upper(), rpg.type_color(t), f, x, y, h=28) + 6

    def _bar_line(self):
        """What the text box says for the tab on show."""
        p = self.pokemon
        if getattr(p, "is_egg", False):
            from src.pokemon import breeding
            return breeding.hatch_hint(p)
        if self.tab == "MOVES":
            own = self.own
            if self.sel_slot is not None and self.sel_slot < len(own.moves):
                from src.pokemon import moves as movelib
                name = own.moves[self.sel_slot]
                effect = movelib.info(self.game, name).get("effect") or ""
                if effect:
                    return f"{name.replace('-', ' ').title()}: {effect}"
            return self.move_msg
        if self.tab == "STATS":
            what = ("the bars show how strong each stat is for its level" if self.stat_view == "STATS"
                    else "the bars show its IVs (0-31), what it was born with")
            return (f"XP {p.xp}/{p.xp_to_next} to Lv {p.level + 1}" if p.xp_to_next else "MAX LEVEL") + \
                f"   -   {what}"
        from src.pokemon import evolution
        options = evolution.evolution_options(self.game, p)
        if options:
            entry, _, rule = options[0]
            name = entry.split("_")[0].replace("-", " ").title()
            more = f" (or {len(options) - 1} more)" if len(options) > 1 else ""
            return f"Evolves into {name}{more}: {evolution.condition_hint(rule)}"
        return "It doesn't evolve any further."

    def draw(self):
        from src.ui.dialogue import wrap_text
        screen, f = self.game.screen, self.game.assets.fonts
        accent = self._accent()
        rpg.leather_background(screen, accent)
        for btn in (self.btn_form_prev, self.btn_form_next, self.btn_mon_prev, self.btn_mon_next, *self.tab_buttons.values()):
            btn.accent = accent
        left = self.btn_mon_next.rect.right if len(self.roster) > 1 else self.btn_back.rect.right
        rpg.ribbon(screen, (left + self.tab_buttons[self.tab_order[0]].rect.x) // 2, 12, "SUMMARY", f["button"], accent, min_w=260)

        # The Pokemon: hearts, its picture, the form arrows, its name, types, level and HP.
        p = self.pokemon
        r = self.portrait
        egg = getattr(p, "is_egg", False)
        rpg.gilded_frame(screen, r, accent)
        spot = pygame.Rect(r.x + 22, r.y + 22, r.w - 44, 284)
        rpg.stage(screen, spot, accent)
        if p.image:
            spr = fit_sprite(p.image, spot.w - 30, spot.h - 54)
            screen.blit(spr, spr.get_rect(center=(spot.centerx, spot.centery + 10)))
        from src.ui.hearts import draw_hearts
        if not self.dex:  # (a Pokedex page is the species, not one of yours)
            draw_hearts(screen, p, spot.centerx, spot.y + 20, size=16)
        if getattr(p, "gmax_factor", False):
            _draw_gmax_tag(screen, f["small"], spot.right - 82, spot.bottom - 34)
        if getattr(p, "is_shiny", False) and not egg:
            _draw_shiny_tag(screen, f["small"], spot.x + 8, spot.bottom - 34)
        if len(self.roster) > 1:  # which of the party / Box this is
            mid = (self.btn_mon_prev.rect.right + self.btn_mon_next.rect.left) // 2
            rpg.gold_text(screen, f"{self._roster_index() + 1}/{len(self.roster)}", f["label"], mid,
                          self.btn_mon_prev.rect.centery, align="center", color=rpg.GOLD_LIGHT)
        if len(self.forms) > 1:
            rpg.ink_text(screen, f"Form {self.form_idx + 1}/{len(self.forms)}", f["label"], r.centerx,
                         self.btn_form_prev.rect.centery, align="center", color=rpg.INK_DIM)
        else:
            rpg.divider(screen, r.x + 40, self.btn_form_prev.rect.centery, r.w - 80, gem=accent)
        y = r.y + 384
        name = p.display_name.upper()
        nr = rpg.gold_text(screen, name, f["s_med"] if f["s_med"].size(name)[0] <= r.w - 100 else f["label"], r.centerx, y,
                           align="center", color=rpg.GOLD_LIGHT)
        if not egg and not self.dex:
            from src.pokemon import breeding
            theme.draw_gender(screen, breeding.gender_of(self.game, p), nr.right + 10, y - 12, 22)
        if not egg:
            self._type_chips(r.centerx, y + 26)
        if not self.dex and not egg:  # (a species page: no level or HP)
            ly = r.bottom - 66
            rpg.gold_text(screen, f"Lv {p.level}", f["label"], r.x + 26, ly)
            if self.pokemon is self.own:
                theme.status_tag(screen, "faint" if p.current_hp <= 0 else getattr(p, "status", None), f["caption"], r.x + 100, ly - 11)
                rpg.ink_text(screen, f"HP {int(p.current_hp)}/{p.get_max_hp()}", f["label"], r.right - 26, ly, align="right")
                theme.hp_bar(screen, r.x + 26, r.bottom - 42, r.w - 52, p.current_hp, p.get_max_hp(), h=14)

        if self.tab == "STATS":
            self._draw_stats_and_moves()
        elif self.tab == "MOVES":
            self._draw_move_pool()
        else:
            self._draw_info()

        bar = self.bar_rect
        rpg.inset(screen, bar, fill=rpg.LEATHER_DARK, line=rpg.GOLD)
        rpg.corner_gem(screen, bar.x + 22, bar.centery, accent, 8)
        line = self._bar_line()
        font = f["label"] if f["label"].size(line)[0] <= bar.w - 72 else f["caption"]
        rows = wrap_text(line, font, bar.w - 72)[:2]
        lh = font.get_linesize() + 2
        for k, row in enumerate(rows):
            rpg.ink_text(screen, row, font, bar.x + 46, bar.centery + int((k - (len(rows) - 1) / 2) * lh))
        self.game.ui_manager.draw(screen)

    def _panels(self):
        """The tab's two gilded panels."""
        c = self.content
        left = pygame.Rect(c.x, c.y, c.w // 2 - 7, c.h)
        right = pygame.Rect(left.right + 14, c.y, c.right - left.right - 14, c.h)
        for r in (left, right):
            rpg.gilded_frame(self.game.screen, r, self._accent())
        return left, right

    def _bar(self, rect, share, color):
        """A gauge in a dark groove with a gold rim."""
        screen = self.game.screen
        rpg.inset(screen, rect.inflate(6, 6), fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
        w = int(rect.w * max(0.0, min(1.0, share)))
        if w:
            pygame.draw.rect(screen, color, (rect.x, rect.y, max(6, w), rect.h), border_radius=4)
            pygame.draw.line(screen, theme.mix(color, (255, 255, 255), 0.45), (rect.x + 3, rect.y + 2), (rect.x + max(6, w) - 4, rect.y + 2), 1)

    def _rows(self, rect, rows, label_w=150, foot=0):
        """Label / value rows on a panel, closer together when there are many (foot: room kept below them)."""
        screen, f = self.game.screen, self.game.assets.fonts
        step = max(28, min(38, (rect.h - 48 - foot) // max(1, len(rows))))
        y = rect.y + 38
        for label, value in rows:
            rpg.ink_text(screen, label, f["label"], rect.x + 26, y, color=rpg.INK_DIM)
            if isinstance(value, tuple) and value[:1] == ("bar",):   # (Shield's Dynamax Level: ten bars, the level's lit - G12)
                for k in range(value[2]):
                    pygame.draw.rect(screen, (220, 40, 90) if k < value[1] else (74, 58, 44),
                                     (rect.x + 26 + label_w + k * 15, y - 9, 11, 18), border_radius=2)
            else:
                font = f["label"] if f["label"].size(str(value))[0] <= rect.w - label_w - 48 else f["caption"]
                rpg.ink_text(screen, str(value), font, rect.x + 26 + label_w, y)
            y += step
        return y

    def _draw_info(self):
        """INFO: who it is (left), its contest condition (right)."""
        p = self.pokemon
        left, right = self._panels()
        if getattr(p, "is_egg", False):  # an Egg: the hint about hatching
            from src.pokemon import breeding
            f = self.game.assets.fonts
            y = self._rows(left, [("Name", "Egg"), ("Found in", str(getattr(p, "caught_region", "") or "?").title())])
            rpg.wrapped(self.game.screen, breeding.hatch_hint(p), f["label"], left.x + 26, y + 10, left.w - 52, step=34)
            rpg.poke_ball(self.game.screen, right.center, 120, rpg.GOLD, 26)
            return
        if p is self.own and not self.dex:
            rows = [("Name", p.display_name), ("Level", p.level),
                    ("XP", f"{p.xp}/{p.xp_to_next}" if p.xp_to_next else "MAX"),
                    ("HP", f"{int(p.current_hp)}/{p.get_max_hp()}"), ("Types", "/".join(t.title() for t in p.types)),
                    ("Status", self.STATUS_TEXT.get(getattr(p, "status", None) or "", "Healthy").title())]
            from src.pokemon import natures   # (12-13: its nature, and the Mint it took)
            rows.insert(5, ("Nature", natures.label(p)))
            from src.pokemon import pokerus   # (12-13)
            if pokerus.label(p):
                rows.append(("Pokerus", pokerus.label(p)))
            region = getattr(p, "caught_region", None)
            if region:
                rows.append(("Met in", str(region).title()))
            if getattr(p, "size", None) is not None:   # (Scarlet / Violet's size classes - Jordan 12-02)
                from src.pokemon.data import size_class
                rows.append(("Size", ("Totem-sized" if getattr(p, "totem", False) else size_class(p.size))
                             + (" - an alpha" if getattr(p, "alpha", False) else "")))
            if self.game.story_manager.inventory.get("TERA_ORB"):
                from src.pokemon import zpower
                rows.append(("Tera Type", zpower.tera_type(p).title()))
        else:  # another form of this species from the Pokedex
            rows = [("Name", p.display_name), ("Form", str(p.form).title()),
                    ("Types", "/".join(t.title() for t in p.types))]
        if getattr(p, "gmax_factor", False):
            rows.append(("G-Max", "Yes"))
        if p is self.own and not self.dex and self.game.story_manager.inventory.get("DYNAMAX_BAND"):
            rows.append(("Dynamax Lv", ("bar", int(getattr(p, "dynamax_level", 0) or 0), 10)))
        if getattr(p, "everstone", False):
            rows.append(("Holding", "Everstone"))
        if getattr(p, "held_item", None):
            from src.world import hms
            rows.append(("Holding", hms.item_name(p.held_item)))
        from src.world import seasons
        season_form = seasons.form_name(p.id)
        if season_form:
            rows.append(("Coat", season_form))
        y = self._rows(left, rows, foot=128 if not self.dex else 0)
        if not self.dex:
            self._draw_ability(left, y)
            self._draw_condition(right)
        else:
            self._draw_species_abilities(right)

    def _draw_ability(self, rect, y):
        """Its ability (Jordan, 11-03): the name, (Hidden) for a hidden one, and what it does."""
        from src.pokemon import abilities as ablib
        f, p, screen = self.game.assets.fonts, self.pokemon, self.game.screen
        key = ablib.ability(self.game, p)
        name = ablib.name(self.game, key) + ("  (Hidden)" if ablib.is_hidden(self.game, p) else "")
        rpg.divider(screen, rect.x + 26, y - 6, rect.w - 52, gem=self._accent())
        rpg.ink_text(screen, "Ability", f["label"], rect.x + 26, y + 18, color=rpg.INK_DIM)
        rpg.gold_text(screen, name, f["label"], rect.x + 176, y + 18)
        rpg.wrapped(screen, ablib.desc(self.game, key), f["caption"], rect.x + 26, y + 48, rect.w - 52, step=24, rows=3)

    def _draw_species_abilities(self, rect):
        """A Pokedex page: the species' abilities and hidden ability, with what each does."""
        from src.pokemon import abilities as ablib
        f, screen = self.game.assets.fonts, self.game.screen
        normal, hidden = ablib.choices(self.game, self.pokemon.id, getattr(self.pokemon, "form", None))
        rpg.gold_text(screen, "ABILITIES", f["label"], rect.x + 26, rect.y + 38)
        y = rect.y + 80
        for key, tag in [(k, "") for k in normal] + ([(hidden, "  (Hidden)")] if hidden else []):
            rpg.ink_text(screen, ablib.name(self.game, key) + tag, f["label"], rect.x + 26, y)
            y = rpg.wrapped(screen, ablib.desc(self.game, key), f["caption"], rect.x + 26, y + 30, rect.w - 52, step=24, rows=3,
                            color=rpg.INK_DIM) + 18

    def _radar(self, center, r, shares):
        """The six stats as a shape: the fuller it is, the stronger the Pokemon."""
        screen, f, n = self.game.screen, self.game.assets.fonts["caption"], len(shares)
        spots = [(math.sin(2 * math.pi * k / n), -math.cos(2 * math.pi * k / n)) for k in range(n)]
        at = lambda k, q: (center[0] + spots[k][0] * q, center[1] + spots[k][1] * q)
        for q, col in ((1, rpg.GOLD_DARK), (.66, rpg.BRONZE), (.33, rpg.BRONZE)):
            pygame.draw.polygon(screen, col, [at(k, r * q) for k in range(n)], 2 if q == 1 else 1)
        for k in range(n):
            pygame.draw.line(screen, rpg.BRONZE, center, at(k, r))
        pts = [at(k, r * max(.06, v)) for k, v in enumerate(shares)]
        col = theme.mix(self._accent(), (255, 255, 255), 0.25)
        lay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(lay, (*col, 130), pts)
        screen.blit(lay, (0, 0))
        pygame.draw.polygon(screen, col, pts, 3)
        for k, name in enumerate(("HP", "Atk", "Def", "SpA", "SpD", "Spe")):
            x, y = at(k, r + 20)
            rpg.ink_text(screen, name, f, int(x), int(y), align="center", color=rpg.INK_DIM)

    def _draw_stats_and_moves(self):
        """STATS: the stats with their bars and shape (left), the four moves (right)."""
        from src.pokemon import moves as movelib
        screen, p, f = self.game.screen, self.pokemon, self.game.assets.fonts
        left, right = self._panels()
        x, y = left.x + 26, left.y + 38
        ivs = self.stat_view == "IVS"
        rpg.gold_text(screen, "IVs" if ivs else "STATS", f["label"], x, y)
        self.view_rect = pygame.Rect(left.right - 22 - 176, left.y + 18, 176, 40)
        lit = self.view_rect.collidepoint(pygame.mouse.get_pos())
        rpg.inset(screen, self.view_rect, fill=theme.mix(self._accent(), rpg.LEATHER, 0.45) if lit else rpg.LEATHER_DARK, line=rpg.GOLD)
        rpg.ink_text(screen, "SHOW STATS" if ivs else "SHOW IVs", f["caption"], *self.view_rect.center, align="center")
        y += 48
        from src.pokemon import natures   # (12-13: the stat its nature raises in red, the one it lowers in blue, as in the games)
        lean = natures.effect(p) or (None, None)
        shares = []
        for key, label in self.STAT_ROWS:
            value = p.get_max_hp() if key == "HP" else p.stat_value(key)
            tint = NATURE_UP if key == lean[0] else NATURE_DOWN if key == lean[1] else None
            rpg.ink_text(screen, label + (" +" if tint == NATURE_UP else " -" if tint else ""), f["label"], x, y, color=tint or rpg.INK)
            rpg.ink_text(screen, str(value), f["label"], x + 190, y, align="right")
            share = p.iv(key) / 31 if ivs else self.stat_rating(key, value)
            shares.append(share)
            self._bar(pygame.Rect(x + 206, y - 6, left.right - 28 - (36 if ivs else 0) - x - 206, 12), share,
                      theme.HP_GREEN if share >= 0.6 else theme.HP_YELLOW if share >= 0.35 else (220, 130, 96))
            if ivs:
                rpg.gold_text(screen, str(p.iv(key)), f["label"], left.right - 24, y, align="right")
            y += 36
        top = y - 6
        self._radar((left.centerx, (top + left.bottom - 12) // 2 + 2), (left.bottom - 12 - top) // 2 - 34, shares)

        known = movelib.ensure_moves(self.game, p)[:4]
        h = (right.h - 40 - 3 * 10) // 4
        for i in range(4):
            r = pygame.Rect(right.x + 20, right.y + 20 + i * (h + 10), right.w - 40, h)
            if i < len(known):
                self._move_card(r, known[i])
            else:
                rpg.inset(screen, r, fill=rpg.LEATHER_DARK, line=rpg.BRONZE)

    def _move_card(self, rect, name, highlight=False):
        """A move in its type's colour (like the battle's move buttons): name, then type, category,
        power and accuracy."""
        from src.pokemon import moves as movelib
        screen, fonts = self.game.screen, self.game.assets.fonts
        d = movelib.info(self.game, name)
        color = rpg.type_color(d.get("type"))
        lit = highlight or (self.tab == "MOVES" and rect.collidepoint(pygame.mouse.get_pos()))
        rpg.inset(screen, rect, fill=theme.mix(color, rpg.LEATHER_DARK, 0.6 if lit else 0.8), line=rpg.GOLD if lit else rpg.GOLD_DARK)
        pygame.draw.rect(screen, color, (rect.x + 5, rect.y + 6, 6, rect.h - 12), border_radius=3)
        if highlight:
            pygame.draw.rect(screen, rpg.GOLD_LIGHT, rect, 3, border_radius=6)
        top_y, low_y = rect.y + rect.h * 3 // 10, rect.bottom - rect.h * 3 // 10
        label = name.replace("-", " ").upper()
        rpg.ink_text(screen, label, fonts["label"] if fonts["label"].size(label)[0] <= rect.w - 130 else fonts["caption"], rect.x + 22, top_y)
        from src.pokemon import pp as pplib  # (PP left / most for a move it knows; the most for a pool move)
        p = self.pokemon
        top = pplib.max_pp(self.game, p, name)
        have = pplib.left(self.game, p, name) if name in (p.moves or []) else top
        rpg.ink_text(screen, f"PP {have}/{top}", fonts["caption"], rect.right - 16, top_y, align="right",
                     color=(255, 110, 100) if have <= 0 else (255, 214, 90) if have * 4 <= top else rpg.INK)
        acc = f"{d['accuracy']}%" if d.get("accuracy") else "-"
        detail = f"{str(d.get('category', '')).title()}  Pow {d.get('power') or '-'}  {acc}"
        tag_h = fonts["caption"].get_height() + 6
        tw = theme.type_tag(screen, str(d.get("type", "???")).upper(), color, fonts["caption"], rect.x + 20, low_y - tag_h // 2, h=tag_h)
        rpg.ink_text(screen, detail, fonts["caption"], rect.x + 32 + tw, low_y, color=rpg.INK_DIM)

    def _draw_move_pool(self):
        """MOVES: its four moves (left), the rest of its move pool (right); tap a move, then a
        pool move to swap it in."""
        from src.pokemon import moves as movelib
        screen, fonts = self.game.screen, self.game.assets.fonts
        p = self.own
        movelib.ensure_moves(self.game, p)
        left, right = self._panels()
        x0, x1, half = left.x + 18, right.x + 18, left.w - 36
        top, bottom = left.y + 60, left.bottom - 18
        rpg.gold_text(screen, "ITS MOVES", fonts["label"], x0 + 8, left.y + 36)
        self.slot_rects = []
        h = (bottom - top - 3 * 10) // 4
        for i in range(movelib.MAX_MOVES):
            r = pygame.Rect(x0, top + i * (h + 10), half, h)
            self.slot_rects.append(r)
            if i < len(p.moves):
                self._move_card(r, p.moves[i], highlight=(self.sel_slot == i))
            else:
                rpg.inset(screen, r, fill=rpg.LEATHER_DARK, line=rpg.GOLD if self.sel_slot == i else rpg.BRONZE)
                rpg.ink_text(screen, "- empty -", fonts["label"], r.centerx, r.centery, align="center", color=rpg.INK_DIM)
        choices = self._pool_choices()
        pages = max(1, -(-len(choices) // self.POOL_PER_PAGE))
        self.pool_page = min(self.pool_page, pages - 1)
        rpg.gold_text(screen, f"MOVE POOL ({len(choices)})", fonts["label"], x1 + 8, right.y + 36)
        self.pool_rects = []
        foot = 50 if pages > 1 else 0
        ph = (bottom - top - foot - (self.POOL_PER_PAGE - 1) * 8) // self.POOL_PER_PAGE
        start = self.pool_page * self.POOL_PER_PAGE
        for i, name in enumerate(choices[start:start + self.POOL_PER_PAGE]):
            r = pygame.Rect(x1, top + i * (ph + 8), half, ph)
            self.pool_rects.append((r, name))
            self._move_card(r, name)
        if not choices:
            rpg.ink_text(screen, "No other moves learned yet.", fonts["label"], right.centerx, top + 40, align="center", color=rpg.INK_DIM)
        self.page_prev = self.page_next = None
        if pages > 1:
            y = bottom - 42
            self.page_prev = pygame.Rect(x1, y, 70, 42)
            self.page_next = pygame.Rect(x1 + half - 70, y, 70, 42)
            mouse = pygame.mouse.get_pos()
            for rr, label in ((self.page_prev, "<"), (self.page_next, ">")):
                lit = rr.collidepoint(mouse)
                rpg.inset(screen, rr, fill=theme.mix(self._accent(), rpg.LEATHER, 0.45) if lit else rpg.LEATHER_DARK, line=rpg.GOLD)
                rpg.ink_text(screen, label, fonts["button"], *rr.center, align="center")
            rpg.gold_text(screen, f"{self.pool_page + 1} / {pages}", fonts["label"], x1 + half // 2, y + 21, align="center")

    def _draw_condition(self, rect):
        """Contest condition bars, Sheen and ribbons."""
        p = self.pokemon
        screen, f = self.game.screen, self.game.assets.fonts
        cond = getattr(p, "condition", None) or {}
        x, y = rect.x + 26, rect.y + 38
        rpg.gold_text(screen, "CONDITION", f["label"], x, y)
        y += 44
        rows = [(cat.title(), cond.get(cat, 0), CATEGORY_COLOR[cat]) for cat in CATEGORIES]
        rows.append(("Sheen", getattr(p, "sheen", 0), (170, 176, 196)))
        for label, value, color in rows:
            rpg.ink_text(screen, label, f["label"], x, y)
            self._bar(pygame.Rect(x + 126, y - 6, rect.right - 32 - x - 126, 12), value / MAX_CONDITION, color)
            y += 40
        rpg.divider(screen, x, y - 6, rect.w - 52, gem=self._accent())
        y += 22
        ribbons = getattr(p, "ribbons", [])
        rpg.gold_text(screen, f"Ribbons: {len(ribbons)}", f["label"], x, y)
        y += 32
        if ribbons:   # (each ribbon by name, newest first: Alola's and the rest - Alola batch 19)
            from src.pokemon.contest import ribbon_label
            names = [ribbon_label(r) for r in reversed(list(ribbons))]
            more = len(names) - 4
            y = rpg.wrapped(screen, ", ".join(names[:4]) + (f" (+{more} more)" if more > 0 else ""), f["caption"], x, y, rect.w - 52,
                            step=26, rows=3, color=rpg.INK_DIM)
        from src.world import galar_marks as _gm   # (the title it wears in battle; a click changes it - G7 12-14)
        self.title_rect = None
        if _gm.titles_of(p):
            self.title_rect = pygame.Rect(x - 8, y - 12, rect.w - 36, 32)
            lit = self.title_rect.collidepoint(pygame.mouse.get_pos())
            rpg.inset(screen, self.title_rect, fill=rpg.LEATHER if lit else rpg.LEATHER_DARK, line=rpg.GOLD if lit else rpg.GOLD_DARK)
            rpg.gold_text(screen, f"Title: {_gm.title(p) or '(none)'}   - click to change", f["caption"], x, self.title_rect.centery)
            y += 40
        if p.name.upper() == "FEEBAS" and not feebas_ready(p):
            rpg.ink_text(screen, f"Needs Beauty {FEEBAS_BEAUTY} to evolve", f["caption"], x, y, color=rpg.INK_DIM)
