"""OPTIONS (Jordan, 11-08): tabs, one setting to a row, each change at once. 12-20 (UI polish): the Royal RPG look (src/ui/rpg.py)."""
import pygame

from src.core import settings
from src.states.base import GameState
from src.ui import rpg, theme

TABS = ("MATH", "GAMEPLAY", "TEXT & BATTLE", "SCREEN & SOUND")
ROW_H, ROW_GAP = 72, 12


class OptionsState(GameState):
    uses_keyboard = True

    def __init__(self, game, return_state, on_close):
        super().__init__(game)
        self.return_state, self.on_close, self.story = return_state, on_close, game.story_manager
        self.guest = bool(getattr(game.data, "read_only", False))  # (a co-op guest: the journey's settings are the host's)
        self.tabs = [t for t in TABS if not (self.guest and t == "GAMEPLAY")]
        self.tab, self.row, self.note = 0, 0, ""
        f = game.assets.fonts
        self.f = f
        w, h = game.width, game.height
        self.btn_back = rpg.RpgButton((20, 16, 132, 48), "BACK", f["button"], self.close, gem=False)
        H = theme.HEADER_H
        tab_w = (w - 32 - 10 * (len(self.tabs) - 1)) // len(self.tabs)
        self.tab_rects = [pygame.Rect(16 + i * (tab_w + 10), H + 10, tab_w, 54) for i in range(len(self.tabs))]
        self.bar = pygame.Rect(16, h - 86, w - 32, 78)
        self.levels = [{"key": "AUTO", "name": "AUTO", "desc": ""}] + [{"key": lv["id"], "name": lv["name"], "desc": lv["desc"]} for lv in game.math.levels]
        from src.core import math_off
        self.levels.append({"key": math_off.OFF, "name": math_off.NAME, "desc": math_off.DESC})   # (12-17: no questions at all)
        gap, top = 10, H + 76
        card_w, card_h = (w - 32 - 2 * gap) // 3, 72
        self.level_rects = [pygame.Rect(16 + (i % 3) * (card_w + gap), top + (i // 3) * (card_h + gap), card_w, card_h) for i in range(len(self.levels))]
        self.preview = ""
        self._new_preview()

    # ------------------------------------------------------------------ what's on each tab
    def _pref(self, key):
        return (lambda: settings.get(self.story, key)), (lambda v: settings.put(self.game, key, v))

    def _story(self, attr):
        return (lambda: getattr(self.story, attr)), (lambda v: setattr(self.story, attr, v))

    def rows(self):
        from src.world import levels
        name = self.tabs[self.tab]
        if name == "MATH":
            return [("Answer timer", [("OFF", "Off"), ("NORMAL", "Normal"), ("LONG", "50% more time")], *self._pref("math_timer"),
                     "How long you get to answer when a question is timed.")]
        if name == "GAMEPLAY":
            from src.world import key_mode   # (Unova's Key System modes, 12-13)
            caps = [(k, v[0].title()) for k, v in levels.LEVEL_CAP_TEXT.items()]
            hard = settings.get(self.story, "difficulty")
            return [("Difficulty", [("NORMAL", "Normal"), ("EXP", "EXP Mode")], *self._pref("difficulty"),
                     "EXP Mode: 30% more Exp. from every battle, an easier journey." if hard == "EXP" else "Exp. as the games give it."),
                    ("Unova trainers", key_mode.MODES, *self._pref("unova_key"), key_mode.TEXT[settings.get(self.story, "unova_key")]),
                    ("Battle style", [("TRADITIONAL", "Classic"), ("OVERWORLD", "Overworld")], *self._story("battle_style"), "Battles on their own screen, or right on the map."),
                    ("Game speed", [(1, "1x"), (2, "2x")], *self._story("game_speed"), "Everything moves twice as fast at 2x."),
                    ("Level cap", caps, *self._story("level_cap_mode"), levels.LEVEL_CAP_TEXT[levels.cap_mode(self.story)][1]),
                    ("Exp Share", [(True, "On"), (False, "Off")], *self._story("exp_share"), "The whole party earns XP from a win."),
                    ("Autosave", [(True, "On"), (False, "Off")], *self._story("autosave"), "Save every time you travel to a new area."),
                    ("Seamless world", [(False, "By area"), (True, "Seamless (trial)")], *self._pref("seamless_world"),
                     "Seamless: walk Paldea, Hisui, Galar and Alola as open worlds, no loading between areas.")]
        if name == "TEXT & BATTLE":
            return [("Text speed", [(2, "Slow"), (3, "Normal"), (6, "Fast")], *self._pref("text_speed"), "How fast words appear in text boxes."),
                    ("Auto-forward text", [(0, "Off"), (1, "Quick"), (2, "Normal"), (3, "Slow")], *self._pref("auto_text"), "In battles, a line that's fully shown moves on by itself."),
                    ("Move animations", [(True, "On"), (False, "Off")], *self._pref("move_anims"), "Each move's full animation in battle."),
                    ("Battle intros", [(True, "On"), (False, "Off")], *self._pref("battle_intros"), "The transition into a battle."),
                    ("Screen fade", [(True, "On"), (False, "Off")], *self._pref("screen_fade"), "The quick fade between screens.")]
        vols = [(n, str(n)) for n in range(11)]
        return [("Music volume", vols, *self._pref("music"), "0 is silent, 10 is full volume."),
                ("Sound effects", vols, *self._pref("sfx"), "Cries, button sounds and the read-aloud voice.")]

    def _top(self):
        H = theme.HEADER_H
        if self.tabs[self.tab] == "MATH":
            return self.level_rects[-1].bottom + 12
        return H + 76

    def _row_rect(self, i):
        n = max(1, len(self.rows()))   # (more rows than fit above the bottom bar: each a little shorter)
        h = max(48, min(ROW_H, (self.bar.top - 10 - self._top() + ROW_GAP) // n - ROW_GAP))
        return pygame.Rect(16, self._top() + i * (h + ROW_GAP), self.game.width - 32, h)

    def _arrows(self, r):
        size = r.h - 20
        return pygame.Rect(r.right - 450, r.y + 10, size, size), pygame.Rect(r.right - 10 - size, r.y + 10, size, size)

    # ------------------------------------------------------------------ doing things
    def close(self):
        self.on_close()

    def _new_preview(self):
        level = self.story.get_math_level()
        from src.core import math_off
        if math_off.on(self.story):
            self.preview = None
            return
        for _ in range(20):
            self.preview = self.game.math.generate(level, 3)[0]
            if self.preview.endswith("= ?") and len(self.preview.split()) > 3:   # (not "8 = ?", which needs its choices)
                break

    def _step(self, row, by):
        _name, values, get, put, _desc = row
        keys = [v for v, _l in values]
        now = get()
        i = keys.index(now) if now in keys else 0
        put(keys[(i + by) % len(keys)])

    def _pick_level(self, i):
        self.story.math_difficulty = self.levels[i]["key"]
        self._new_preview()

    def _tap(self, pos):
        for i, r in enumerate(self.tab_rects):
            if r.collidepoint(pos):
                self.tab, self.row = i, 0
                return
        if self.tabs[self.tab] == "MATH":
            for i, r in enumerate(self.level_rects):
                if r.collidepoint(pos):
                    return self._pick_level(i)
        for i, row in enumerate(self.rows()):
            r = self._row_rect(i)
            if r.collidepoint(pos):
                self.row = i
                left, right = self._arrows(r)
                if left.collidepoint(pos):
                    self._step(row, -1)
                elif right.collidepoint(pos) or pos[0] > left.right:
                    self._step(row, 1)

    def handle_events(self, events):
        for e in events:
            if self.btn_back.handle_event(e):
                return
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                self._tap(e.pos)
            elif e.type == pygame.KEYDOWN:
                rows = self.rows()
                if e.key == pygame.K_ESCAPE:
                    return self.close()
                if e.key == pygame.K_TAB:
                    self.tab, self.row = (self.tab + 1) % len(self.tabs), 0
                elif e.key == pygame.K_UP:
                    self.row = (self.row - 1) % len(rows)
                elif e.key == pygame.K_DOWN:
                    self.row = (self.row + 1) % len(rows)
                elif e.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    self._step(rows[min(self.row, len(rows) - 1)], -1 if e.key == pygame.K_LEFT else 1)

    def update(self):
        pass

    # ------------------------------------------------------------------ drawing
    def _fit(self, text, width, keys=("label", "caption", "tiny")):
        return next((self.f[k] for k in keys if self.f[k].size(text)[0] <= width), self.f[keys[-1]])

    def draw(self):
        screen, f = self.game.screen, self.f
        accent = theme.ACCENT["options"]
        rpg.leather_background(screen, accent)
        rpg.ribbon(screen, self.game.width // 2, 14, "OPTIONS", f["button"], accent, min_w=340)
        self.btn_back.draw(screen)
        mouse = pygame.mouse.get_pos()
        for i, (r, t) in enumerate(zip(self.tab_rects, self.tabs)):   # (the tabs: gold plaques, the open one lit)
            on = i == self.tab
            pygame.draw.rect(screen, (0, 0, 0), r.move(3, 4), border_radius=10)
            pygame.draw.rect(screen, theme.mix(accent, rpg.LEATHER, 0.45) if on else rpg.LEATHER_DARK, r, border_radius=10)
            pygame.draw.rect(screen, rpg.GOLD if on or r.collidepoint(mouse) else rpg.GOLD_DARK, r, 2, border_radius=10)
            if on:
                rpg.corner_gem(screen, r.centerx, r.bottom, accent, 7)
            rpg.ink_text(screen, t, self._fit(t, r.w - 16), r.centerx, r.centery, align="center", color=rpg.INK if on else rpg.INK_DIM)
        if self.tabs[self.tab] == "MATH":
            self._draw_levels(screen, accent)
        rows = self.rows()
        for i, (name, values, get, _put, _desc) in enumerate(rows):
            r = self._row_rect(i)
            sel = i == self.row
            rpg.gilded_frame(screen, r, accent, fill=theme.mix(accent, rpg.LEATHER, 0.7) if sel else rpg.LEATHER, gems=sel, radius=10,
                             shadow=False)
            rpg.ink_text(screen, name, f["label"], r.x + 28, r.centery)
            left, right = self._arrows(r)
            now = get()
            label = next((l for v, l in values if v == now), str(now))
            well = pygame.Rect(left.right + 8, left.y, right.left - left.right - 16, left.h)
            rpg.inset(screen, well, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            for rect, mark in ((left, "<"), (right, ">")):
                lit = rect.collidepoint(mouse)
                pygame.draw.rect(screen, theme.mix(accent, rpg.LEATHER, 0.4) if lit else rpg.LEATHER_DARK, rect, border_radius=8)
                pygame.draw.rect(screen, rpg.GOLD if lit else rpg.GOLD_DARK, rect, 2, border_radius=8)
                rpg.gold_text(screen, mark, f["label"], rect.centerx, rect.centery, align="center", color=rpg.GOLD_LIGHT)
            keys = [v for v, _l in values]
            dots = 1 < len(keys) <= 12 and well.h >= 36   # (a dot for each choice, the one set lit; a short row has no room)
            if dots:
                k0 = keys.index(now) if now in keys else -1
                x0 = well.centerx - (len(keys) - 1) * 7
                for k in range(len(keys)):
                    pygame.draw.circle(screen, rpg.GOLD if k == k0 else rpg.BRONZE, (x0 + k * 14, well.bottom - 7), 3)
            rpg.ink_text(screen, label, self._fit(label, well.w - 16), well.centerx, well.centery - (4 if dots else 0),
                         align="center")
        rpg.gilded_frame(screen, self.bar, accent, fill=rpg.LEATHER_DARK, radius=8)
        if self.tabs[self.tab] == "MATH":
            if self.preview is None:   # (math OFF)
                from src.core import math_off
                rpg.ink_text(screen, math_off.TEXT, self._fit(math_off.TEXT, self.bar.w - 48), self.bar.centerx, self.bar.centery,
                             align="center")
            else:
                text = f"Example:  {self.preview}"
                theme.math_text(screen, text, f["label"], self.bar.centerx, self.bar.centery, color=rpg.INK, shadow=(0, 0, 0))
        elif rows:
            desc = rows[min(self.row, len(rows) - 1)][4]
            rpg.ink_text(screen, desc, self._fit(desc, self.bar.w - 48), self.bar.x + 28, self.bar.centery)

    def _level_note(self, entry):
        if entry["key"] != "AUTO":
            return entry["desc"]
        story, math = self.story, self.game.math   # (the level AUTO really gives: all regions' badges together, as get_math_level)
        return f"Grows with you (now {math.level_by_id[math.resolve_level('AUTO', 'GLOBAL', story.get_total_badges())]['name'].title()})"

    def _draw_levels(self, screen, accent):
        for entry, r in zip(self.levels, self.level_rects):
            picked = entry["key"] == self.story.math_difficulty
            rpg.gilded_frame(screen, r, accent, fill=theme.mix(accent, rpg.LEATHER, 0.55) if picked else rpg.LEATHER, gems=picked,
                             radius=10, shadow=False)
            name = entry["name"] if entry["key"] in ("AUTO", "OFF") else f"{entry['key']}. {entry['name']}"
            rpg.ink_text(screen, name, self._fit(name, r.w - 50), r.x + 16, r.y + 22, color=rpg.GOLD_LIGHT if picked else rpg.INK)
            note = self._level_note(entry)
            rpg.ink_text(screen, note, self._fit(note, r.w - 28, ("caption", "tiny")), r.x + 16, r.bottom - 20, color=rpg.INK_DIM)
