"""Paldea's TM Machine (F9, 12-12): make TMs from League Points and Pokemon materials, or trade materials for League Points
(src/world/paldea_lp.py). A page of twelve at a time, as the Battle Points counters."""
import pygame

from src.utils import Utils
from src.states.game_corner import BPShopState
from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.world import paldea_lp


class TMMachineState(BPShopState):
    ACCENT = (70, 160, 96)
    GREY = (130, 130, 130)

    def __init__(self, game, previous_state):
        GameState.__init__(self, game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.bg, self.mode, self.page = None, "tm", 0
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.leave, bg_color=theme.BACK, autosize=False)
        self.btn_prev = CommandButton((16, game.height - 160, 150, 56), "< PREV", f["button"], lambda: self._turn(-1),
                                      bg_color=theme.BACK, autosize=False)
        self.btn_next = CommandButton((game.width - 166, game.height - 160, 150, 56), "NEXT >", f["button"], lambda: self._turn(1),
                                      bg_color=theme.BACK, autosize=False)
        self.btn_mode = CommandButton((game.width // 2 - 200, game.height - 160, 400, 56), "", f["button"], self._swap,
                                      bg_color=self.ACCENT, autosize=False)
        self._fill()

    def _fill(self):
        if self.mode == "tm":
            rows = paldea_lp.recipes(self.game)
            rows.sort(key=lambda r: bool(paldea_lp.lacking(self.story, r[1])))   # (what you can make now comes first)
            self.list = [("TM", key, r) for key, r in rows]
            self.message = "Pick a TM to make." if rows else "No TMs to make right now."
        else:
            self.list = [("MAT", m, n) for m, n in sorted(paldea_lp.materials(self.story).items())]
            self.message = ("Pick a material to trade all of it for League Points." if self.list
                            else "No materials yet. Battle wild Pokemon to find some!")
        self.btn_mode.text = "TRADE MATERIALS" if self.mode == "tm" else "MAKE TMs"
        self._pages()

    def _pages(self):
        pages = max(1, (len(self.list) + self.PER_PAGE - 1) // self.PER_PAGE)
        self.page = min(self.page, pages - 1)
        for b in (self.btn_prev, self.btn_next):
            b.set_visibility(pages > 1)
        self._lay_out()

    def _swap(self):
        self.mode, self.page = ("mat" if self.mode == "tm" else "tm"), 0
        self._fill()

    def buy(self, prize):
        kind, what = prize[0], prize[1]
        if kind == "TM":
            said = paldea_lp.make(self.game, what)
        else:
            n = paldea_lp.materials(self.story).get(what, 0)
            said = f"You traded {what} x{n} for {paldea_lp.trade(self.story, what):,} LP!"
        self._fill()
        self.message = said

    def start(self):
        super().start()
        self.game.ui_manager.add_element(self.btn_mode)

    def draw(self):
        screen, f, w, h = self.game.screen, self.game.assets.fonts, self.game.width, self.game.height
        theme.menu_background(screen, self.ACCENT, "TM MACHINE", f["button"], title_x=176)
        Utils.draw_text_outline(screen, f"{paldea_lp.lp(self.story):,} LP", f["button"], (255, 255, 255),
                                w - 24, theme.HEADER_H // 2 - 4, align="right")
        mouse, have = pygame.mouse.get_pos(), paldea_lp.materials(self.story)
        for rect, (kind, what, info) in self.cards:
            theme.card(screen, rect, hover=rect.collidepoint(mouse), accent=self.ACCENT)
            x, y = rect.centerx, rect.y
            if kind == "MAT":
                theme.shadow_text(screen, f"{what} x{info}", f["caption"], x, y + 34, align="center")
                theme.shadow_text(screen, f"{paldea_lp.worth(what) * info:,} LP", f["caption"], x, y + 76,
                                  color=(50, 110, 70), align="center")
                continue
            theme.shadow_text(screen, self._name((kind, what)), f["caption"], x, y + 18, align="center")
            enough = paldea_lp.lp(self.story) >= info["lp"]
            theme.shadow_text(screen, f"{info['lp']:,} LP", f["caption"], x, y + 44,
                              color=(50, 110, 70) if enough else self.GREY, align="center")
            for i, (m, n) in enumerate(info["mats"][:3]):
                got = have.get(m, 0)
                theme.shadow_text(screen, f"{m} {got}/{n}", f["caption"], x, y + 68 + i * 22,
                                  color=(50, 110, 70) if got >= n else self.GREY, align="center")
        pages = max(1, (len(self.list) + self.PER_PAGE - 1) // self.PER_PAGE)
        if pages > 1:
            theme.shadow_text(screen, f"Page {self.page + 1} of {pages}", f["caption"], w // 2 + 250, h - 144)
        bar = pygame.Rect(16, h - 86, w - 32, 78)
        theme.draw_textbox(screen, bar)
        theme.shadow_text(screen, self.message, f["s_med"], bar.x + 32, bar.centery - f["s_med"].get_height() // 2)
        self.game.ui_manager.draw(screen)
