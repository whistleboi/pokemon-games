"""Hisui's crafting screen (canon gaps G4, 12-14; the Royal RPG look 12-20) with Legends: Arceus's own item icons: the
recipes you know as slots on the left, the one picked on the right with its materials - red where you're short - and
how many to make. The arrows (or a tap) pick, - / + the count, ENTER or CRAFT
makes them, ESC goes back. The rules are src/world/hisui_craft.py's."""
import pygame

from src.states.base import GameState
from src.ui import arcade, rpg, theme
from src.world import hisui_craft

SHORT = (230, 120, 100)
COLS, ROWS, SLOT = 5, 4, 104
CASE = pygame.Rect(16, 84, 560, 540)
GRID = (CASE.x + 24, CASE.y + 66)
INFO = pygame.Rect(592, 84, 672, 540)


class CraftState(GameState):
    def __init__(self, game, previous_state, kit=False):
        super().__init__(game)
        self.previous_state = previous_state
        self.kit = kit
        self.cursor, self.top, self.count = 0, 0, 1
        self.note, self.note_t = "", 0
        f = game.assets.fonts
        self.btn_back = rpg.RpgButton((16, 14, 140, 52), "BACK", f["label"], self.go_back)
        y = INFO.bottom - 80
        self.btn_less = rpg.RpgButton((INFO.x + 28, y, 60, 56), "-", f["button"], lambda: self._more(-1))
        self.btn_more = rpg.RpgButton((INFO.x + 188, y, 60, 56), "+", f["button"], lambda: self._more(1))
        self.btn_make = rpg.RpgButton((INFO.right - 248, y, 220, 56), "CRAFT", f["button"], self.craft, accent=(60, 150, 80))
        self._icons = {}

    # ---- what's shown
    def recipes(self):
        return hisui_craft.known_recipes(self.game.story_manager)

    def item(self):
        r = self.recipes()
        return r[self.cursor] if 0 <= self.cursor < len(r) else None

    def icon(self, key, size):
        k = (key, size)
        if k not in self._icons:
            img = self.game.assets.get_item_image(hisui_craft.icon_key(key))
            self._icons[k] = pygame.transform.smoothscale(img, (size, size)) if img is not None else None
        return self._icons[k]

    def _slot(self, i):
        k = i - self.top * COLS
        return pygame.Rect(GRID[0] + (k % COLS) * SLOT, GRID[1] + (k // COLS) * SLOT, SLOT - 8, SLOT - 8)

    # ---- actions
    def _move(self, d):
        n = len(self.recipes())
        if not n:
            return
        self.cursor = max(0, min(n - 1, self.cursor + d))
        row = self.cursor // COLS
        if row < self.top:
            self.top = row
        elif row >= self.top + ROWS:
            self.top = row - ROWS + 1
        self.count = 1

    def _more(self, d):
        item = self.item()
        most = max(1, hisui_craft.can_make(self.game.story_manager, item)) if item else 1
        self.count = max(1, min(most, self.count + d))

    def craft(self):
        item = self.item()
        if not item:
            return
        made = hisui_craft.make(self.game.story_manager, item, self.count)
        self.note = ("Made %d %s!" % (made, hisui_craft.label(item)) if made
                     else "Not enough materials for a %s." % hisui_craft.label(item))
        self.note_t = 150
        self.count = 1

    def go_back(self):
        if hasattr(self.previous_state, "is_resuming"):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)
        if hasattr(self.previous_state, "refresh_buttons"):
            self.previous_state.refresh_buttons()

    # ---- the state
    def start(self):
        for b in (self.btn_back, self.btn_less, self.btn_more, self.btn_make):
            self.game.ui_manager.add_element(b)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.go_back()
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    self._move(-1)
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self._move(1)
                elif e.key in (pygame.K_UP, pygame.K_w):
                    self._move(-COLS)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    self._move(COLS)
                elif e.key in (pygame.K_MINUS, pygame.K_q, pygame.K_KP_MINUS):
                    self._more(-1)
                elif e.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_e, pygame.K_KP_PLUS):
                    self._more(1)
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self.craft()
            elif e.type == pygame.MOUSEWHEEL:
                self._move(-COLS * e.y)
            elif e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                for i in range(len(self.recipes())):
                    r = self._slot(i)
                    if r.y >= GRID[1] and r.bottom <= GRID[1] + ROWS * SLOT and r.collidepoint(e.pos):
                        self.cursor, self.count = i, 1

    def update(self):
        if self.note_t:
            self.note_t -= 1

    def draw(self):
        screen, f, accent = self.game.screen, self.game.assets.fonts, rpg.here()
        story = self.game.story_manager
        arcade.page(screen, "CRAFTING KIT" if self.kit else "CRAFTING", f, accent)
        recipes = self.recipes()
        rpg.gilded_frame(screen, CASE, accent)
        rpg.gold_text(screen, "RECIPES", f["s_med"], CASE.x + 28, CASE.y + 38, color=rpg.GOLD_LIGHT)
        if recipes:
            rpg.ink_text(screen, "%d / %d" % (self.cursor + 1, len(recipes)), f["label"], CASE.right - 28, CASE.y + 39, align="right", color=rpg.INK_DIM)
        else:
            rpg.ink_text(screen, "No recipes yet.", f["s_med"], *CASE.center, align="center", color=rpg.INK_DIM)
        for i in range(self.top * COLS, (self.top + ROWS) * COLS):
            r = self._slot(i)
            if i >= len(recipes):   # (an empty slot)
                pygame.draw.rect(screen, rpg.LEATHER_DARK, r, border_radius=6)
                pygame.draw.rect(screen, rpg.BRONZE, r, 1, border_radius=6)
                continue
            on, can = i == self.cursor, hisui_craft.can_make(story, recipes[i])
            rpg.inset(screen, r, fill=theme.mix(accent, rpg.LEATHER, 0.4) if on else rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            if can:
                rpg.poke_ball(screen, r.center, 38, rpg.GOLD, 40)
            ic = self.icon(recipes[i], 64)
            if ic is not None:
                ic.set_alpha(255 if can else 110)
                screen.blit(ic, ic.get_rect(center=r.center))
            if on:
                pygame.draw.rect(screen, rpg.GOLD_LIGHT, r, 3, border_radius=6)
            if can:   # (you have what it takes: a gem)
                rpg.corner_gem(screen, r.right - 14, r.y + 14, (90, 190, 100), 7)
        rpg.gilded_frame(screen, INFO, accent)
        item = self.item()
        if item:
            self._draw_item(screen, f, story, item)
        arcade.message(screen, self.note if self.note_t else "Arrows or a tap pick, - and + set how many, ENTER crafts.", f, accent)
        self.game.ui_manager.draw(screen)

    def _draw_item(self, screen, f, story, item):
        from src.pokemon import items
        accent = rpg.here()
        spot = pygame.Rect(INFO.x + 24, INFO.y + 24, 124, 124)
        rpg.inset(screen, spot, fill=theme.mix(accent, rpg.LEATHER_DARK, 0.6), line=rpg.GOLD_DARK)
        rpg.poke_ball(screen, spot.center, 54, rpg.GOLD, 34)
        ic = self.icon(item, 96)
        if ic is not None:
            screen.blit(ic, ic.get_rect(center=spot.center))
        x, room = spot.right + 24, INFO.right - spot.right - 52
        name = hisui_craft.label(item)
        rpg.gold_text(screen, name, arcade.fit((f["button"], f["s_med"]), name, room), x, INFO.y + 44, color=rpg.GOLD_LIGHT)
        rpg.ink_text(screen, "In the Bag: %d" % hisui_craft.have(story, item), f["label"], x, INFO.y + 78, color=rpg.INK_DIM)
        rpg.wrapped(screen, items.describe(item) or "", f["caption"], x, INFO.y + 108, room, step=22, rows=2)
        rpg.divider(screen, INFO.x + 30, INFO.y + 170, INFO.w - 60, gem=accent)
        needs = list(hisui_craft.BY_ITEM[item][1].items())
        step = min(68, (INFO.bottom - 100 - (INFO.y + 188)) // max(1, len(needs)))
        for i, (k, need) in enumerate(needs):
            got, need = hisui_craft.have(story, k), need * self.count
            short = got < need
            bar = pygame.Rect(INFO.x + 24, INFO.y + 188 + i * step, INFO.w - 48, step - 8)
            rpg.inset(screen, bar, fill=theme.mix((150, 40, 34), rpg.LEATHER_DARK, 0.72) if short else rpg.LEATHER_DARK,
                      line=SHORT if short else rpg.GOLD_DARK)
            size = min(48, bar.h - 6)
            mi = self.icon(k, size)
            if mi is not None:
                mi.set_alpha(255)
                screen.blit(mi, mi.get_rect(center=(bar.x + 36, bar.centery)))
            rpg.ink_text(screen, hisui_craft.label(k), f["label"], bar.x + 72, bar.centery)
            rpg.ink_text(screen, "%d / %d" % (got, need), f["s_med"], bar.right - 20, bar.centery, align="right",
                         color=SHORT if short else (150, 214, 140))
        rpg.ink_text(screen, "x%d" % self.count, f["button"], (self.btn_less.rect.right + self.btn_more.rect.x) // 2,
                     self.btn_less.rect.centery, align="center")
        self.btn_make.active = hisui_craft.can_make(story, item) >= self.count
