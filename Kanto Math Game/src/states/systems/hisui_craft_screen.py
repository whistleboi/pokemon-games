"""Hisui's crafting screen (canon gaps G4, 12-14), drawn with Legends: Arceus's own crafting-screen pieces
(assets/graphics/hisui_craft/, from the game's making.arc by dev/builders/hisui_craft_ui.py) and its item icons: the
recipes you know as round slots on the left, the one picked on the right with its materials - each row the game's
material bar, red where you're short - and how many to make. The arrows (or a tap) pick, - / + the count, ENTER or CRAFT
makes them, ESC goes back. The rules are src/world/hisui_craft.py's."""
import os

import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils
from src.world import hisui_craft

ART = os.path.join(os.path.dirname(__file__), "..", "..", "..", "assets", "graphics", "hisui_craft")
GOLD = (214, 186, 120)
SHORT = (214, 70, 60)
INK = (240, 236, 222)
COLS, ROWS, SLOT = 5, 4, 108
GRID = (40, 120)
INFO = pygame.Rect(610, 112, 600, 470)


def _art(name):
    try:
        return pygame.image.load(os.path.join(ART, name + ".png")).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None


def _tint(img, rgb):
    if img is None:
        return None
    out = img.copy()
    out.fill(rgb + (255,), special_flags=pygame.BLEND_RGBA_MULT)
    return out


class CraftState(GameState):
    def __init__(self, game, previous_state, kit=False):
        super().__init__(game)
        self.previous_state = previous_state
        self.kit = kit
        self.backdrop = getattr(previous_state, "_menu_backdrop", None) or game.screen.copy()
        self.cursor, self.top, self.count = 0, 0, 1
        self.note, self.note_t = "", 0
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.go_back, bg_color=theme.BACK, autosize=False)
        self.btn_less = CommandButton((INFO.x + 20, INFO.bottom + 30, 64, 60), "-", f["button"], lambda: self._more(-1),
                                      bg_color=theme.TAB_OFF, autosize=False)
        self.btn_more = CommandButton((INFO.x + 180, INFO.bottom + 30, 64, 60), "+", f["button"], lambda: self._more(1),
                                      bg_color=theme.TAB_OFF, autosize=False)
        self.btn_make = CommandButton((INFO.right - 220, INFO.bottom + 30, 200, 60), "CRAFT", f["button"], self.craft,
                                      bg_color=(150, 120, 60), autosize=False)
        self.pics = {k: _art(k) for k in ("inventory_base_select", "inventory_base_unselect", "making_base_material_00",
                                          "making_base_material_shortage_00", "inventory_base_tab_00", "cursor_00")}
        self.sel_ring = _tint(self.pics["inventory_base_select"], GOLD)
        self.short_bar = _tint(self.pics["making_base_material_shortage_00"], SHORT)
        self.head = _tint(self.pics["inventory_base_tab_00"], GOLD)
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
        screen, f = self.game.screen, self.game.assets.fonts
        story = self.game.story_manager
        screen.blit(self.backdrop, (0, 0))
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((10, 14, 12, 236))
        screen.blit(shade, (0, 0))
        if self.head is not None:
            hd = pygame.transform.smoothscale(self.head, (750, 58))
            screen.blit(hd, hd.get_rect(midtop=(screen.get_width() // 2, 18)))
        Utils.draw_text_outline(screen, "CRAFTING KIT" if self.kit else "CRAFTING", f["button"], INK,
                                screen.get_width() // 2, 47, outline_color=(20, 20, 16))
        recipes = self.recipes()
        if not recipes:
            Utils.draw_text_outline(screen, "No recipes yet.", f["med"], INK, 320, 300, outline_color=(20, 20, 16))
        for i, key in enumerate(recipes):
            r = self._slot(i)
            if r.y < GRID[1] or r.bottom > GRID[1] + ROWS * SLOT:
                continue
            base = self.sel_ring if i == self.cursor else self.pics["inventory_base_unselect"]
            if base is not None:
                screen.blit(pygame.transform.smoothscale(base, r.size), r.topleft)
            ic = self.icon(key, 64)
            if ic is not None:
                screen.blit(ic, ic.get_rect(center=r.center))
            if not hisui_craft.can_make(story, key):
                dim = pygame.Surface(r.size, pygame.SRCALPHA)
                pygame.draw.ellipse(dim, (0, 0, 0, 110), dim.get_rect())
                screen.blit(dim, r.topleft)
        n = len(recipes)
        if n > COLS * ROWS:
            Utils.draw_text_outline(screen, "%d / %d" % (self.cursor + 1, n), f["small"], INK, GRID[0] + COLS * SLOT // 2,
                                    GRID[1] + ROWS * SLOT + 14, outline_color=(20, 20, 16))
        item = self.item()
        if item:
            self._draw_item(screen, f, story, item)
        if self.note_t:
            Utils.draw_text_outline(screen, self.note, f["med"], GOLD, screen.get_width() // 2, screen.get_height() - 30,
                                    outline_color=(20, 20, 16))
        self.game.ui_manager.draw(screen)

    def _draw_item(self, screen, f, story, item):
        from src.pokemon import items
        x, y = INFO.x, INFO.y
        ic = self.icon(item, 96)
        if ic is not None:
            screen.blit(ic, (x, y))
        Utils.draw_text_outline(screen, hisui_craft.label(item), f["button"], INK, x + 110, y + 26, align="left",
                                outline_color=(20, 20, 16))
        Utils.draw_text_outline(screen, "In the Bag: %d" % hisui_craft.have(story, item), f["small"], GOLD, x + 110, y + 66,
                                align="left", outline_color=(20, 20, 16))
        text = (items.describe(item) if hasattr(items, "describe") else "") or ""
        Utils.draw_text_outline(screen, str(text)[:70], f["small"], INK, x, y + 112, align="left", outline_color=(20, 20, 16))
        ry = y + 150
        for k, need in hisui_craft.BY_ITEM[item][1].items():
            got = hisui_craft.have(story, k)
            bar = pygame.Rect(x, ry, INFO.w, 62)
            if self.pics["making_base_material_00"] is not None:
                screen.blit(pygame.transform.smoothscale(self.pics["making_base_material_00"], bar.size), bar.topleft)
            short = got < need * self.count
            if short and self.short_bar is not None:
                sb = pygame.transform.smoothscale(self.short_bar, (190, 40))
                screen.blit(sb, sb.get_rect(midright=(bar.right - 6, bar.centery)))
            mi = self.icon(k, 48)
            if mi is not None:
                screen.blit(mi, (x + 8, ry + 7))
            Utils.draw_text_outline(screen, hisui_craft.label(k), f["small"], INK, x + 66, bar.centery, align="left",
                                    outline_color=(20, 20, 16))
            Utils.draw_text_outline(screen, "%d / %d" % (got, need * self.count), f["small"], INK if not short else (255, 230, 220),
                                    bar.right - 70, bar.centery, outline_color=(20, 20, 16))
            ry += 70
        Utils.draw_text_outline(screen, "x%d" % self.count, f["button"], INK, INFO.x + 132, INFO.bottom + 60,
                                outline_color=(20, 20, 16))
