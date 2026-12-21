"""Pick one from a short list (Jordan 11-15: Goldenrod Dept. Store's elevator attendant - "which floor?").
PickListState(game, back, title, [(label, value), ...], done): done(value) runs after back is put back; BACK gives done(None).
(12-06, Jordan: "couldn't the move tutor menu open up like the game-style pop up?") It pops up over the map like the
games' choice boxes and the MENU: a dark panel, the title on top, one row a choice and CANCEL last; the arrows move its
cursor, ENTER / X / SPACE pick, ESC cancels, a tap off it cancels; a long list scrolls (the wheel too)."""
import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.panels import CommandButton

ROW_H = 40
PANEL_W = 380


class PickListState(GameState):
    def __init__(self, game, back, title, choices, done):
        super().__init__(game)
        self.back, self.title, self.done = back, title, done
        self.choices = list(choices)   # ((label, value) pairs, as given)
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "CANCEL", f["button"], lambda: self.pick(None), bg_color=theme.BACK, autosize=False)
        self.rows = [CommandButton((0, 0, 10, 10), label, f["button"], (lambda v=value: self.pick(v)), bg_color=theme.TAB_OFF, autosize=False)
                     for label, value in self.choices]
        # (the map as it was behind the pop-up)
        self.backdrop = getattr(back, "_menu_backdrop", None) or game.screen.copy()
        w, h = game.width, game.height
        self.title_h = 44
        self.shown = max(1, min(len(self.rows) + 1, (h - 40 - self.title_h - 28) // ROW_H))
        ph = self.title_h + self.shown * ROW_H + 28
        # (a long row widens the box to its left, never past the screen: a French dish and its price ran out of it, 12-15)
        pw = max([PANEL_W] + [f["label"].size(str(b.text))[0] + 76 for b in self.rows] + [f["label"].size(str(title))[0] + 40])
        pw = min(pw, w - 176 - 12)
        self.panel = pygame.Rect(w - 176 - pw, max(12, min(84, h - ph - 12)), pw, ph)
        self.cursor, self.top = 0, 0
        self._layout()

    def _all(self):
        return self.rows + [self.btn_back]

    def _layout(self):
        """Rows in view get their place in the panel; the rest go off screen, so they can't be tapped."""
        rows = self._all()
        self.cursor %= len(rows)
        if self.cursor < self.top:
            self.top = self.cursor
        elif self.cursor >= self.top + self.shown:
            self.top = self.cursor - self.shown + 1
        self.top = max(0, min(self.top, len(rows) - self.shown))
        y0 = self.panel.y + self.title_h + 14
        for i, b in enumerate(rows):
            k = i - self.top
            b.rect = pygame.Rect(self.panel.x + 10, y0 + k * ROW_H, self.panel.w - 20, ROW_H) if 0 <= k < self.shown                 else pygame.Rect(-9999, -9999, 1, 1)

    def pick(self, value):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        if self.done:
            self.done(value)

    def start(self):
        self.game.ui_manager.add_element(self.btn_back)
        for b in self.rows:
            self.game.ui_manager.add_element(b)

    def handle_events(self, events):
        rows = self._all()
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.pick(None)
                if e.key in (pygame.K_UP, pygame.K_w):
                    self.cursor = (self.cursor - 1) % len(rows)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    self.cursor = (self.cursor + 1) % len(rows)
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_x, pygame.K_z):
                    return rows[self.cursor].callback()
                self._layout()
            elif e.type == pygame.MOUSEWHEEL:
                self.top = max(0, min(self.top - e.y, len(rows) - self.shown))
                self.cursor = max(self.top, min(self.cursor, self.top + self.shown - 1))
                self._layout()
            elif e.type == pygame.MOUSEMOTION:
                hit = next((i for i, b in enumerate(rows) if b.rect.collidepoint(e.pos)), None)
                if hit is not None:
                    self.cursor = hit
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and not self.panel.collidepoint(e.pos):
                return self.pick(None)   # (a tap off the box cancels)

    def update(self):
        # (12-06, Jordan: a tutor's "WHICH MOVE?" came up empty - started while a talk was still ending, whatever ran after
        #  cleared the screen's buttons: they're put back whenever they're missing)
        els = self.game.ui_manager.elements
        if self.game.current_state is self and self.btn_back not in els:
            for b in [self.btn_back] + self.rows:
                if b not in els:
                    els.append(b)

    def draw(self):
        # (12-06, Jordan: "WHICH MOVE?" showed no moves - the game draws no screen's buttons for it, each screen draws its
        #  own; this one draws its rows itself, as a pop-up)
        screen, f = self.game.screen, self.game.assets.fonts
        screen.blit(self.backdrop, (0, 0))
        p = self.panel
        rpg.gilded_frame(screen, p, rpg.GOLD)
        rpg.gold_text(screen, self.title, f["label"], p.centerx, p.y + 28, align="center", color=rpg.GOLD_LIGHT)
        rpg.divider(screen, p.x + 20, p.y + self.title_h + 6, p.w - 40, gem=rpg.GOLD)
        rows = self._all()
        for i, b in enumerate(rows):
            r = b.rect
            if r.x < 0:
                continue
            col = (200, 70, 60) if b is self.btn_back else rpg.GOLD
            if i == self.cursor:
                sel = r.inflate(-8, -4)
                pygame.draw.rect(screen, theme.mix(col, rpg.LEATHER, 0.68), sel, border_radius=6)
                pygame.draw.rect(screen, rpg.GOLD, sel, 2, border_radius=6)
            rpg.corner_gem(screen, r.x + 24, r.centery, col, 7 if i == self.cursor else 5)
            rpg.ink_text(screen, b.text, f["label"], r.x + 44, r.centery, color=rpg.INK if i == self.cursor else (214, 200, 176))
        # (more above / below: small arrows at the panel's edge)
        if self.top > 0:
            cx, y = p.centerx, p.y + self.title_h + 10
            pygame.draw.polygon(screen, rpg.GOLD, [(cx - 8, y + 6), (cx + 8, y + 6), (cx, y - 2)])
        if self.top + self.shown < len(rows):
            cx, y = p.centerx, p.bottom - 10
            pygame.draw.polygon(screen, rpg.GOLD, [(cx - 8, y - 6), (cx + 8, y - 6), (cx, y + 2)])
