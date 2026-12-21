"""Paldea's TM Machine (F9, 12-12): make TMs from League Points and Pokemon materials, or trade materials for League Points
(src/world/paldea_lp.py). A page of twelve at a time, as the Battle Points counters."""
import pygame

from src.states.game_corner import BPShopState
from src.states.base import GameState
from src.ui import arcade, rpg
from src.world import paldea_lp


class TMMachineState(BPShopState):
    ACCENT = (70, 160, 96)
    PER_PAGE = 8
    SHORT = (230, 140, 120)

    def __init__(self, game, previous_state):
        GameState.__init__(self, game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.bg, self.mode, self.page = None, "tm", 0
        self.last_on, self.list = None, []
        self.btn_back = self._back_button()
        self._page_buttons()
        self.btn_mode = rpg.RpgButton((480, 576, 300, 48), "", game.assets.fonts["label"], self._swap, accent=self.ACCENT)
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
        self.page = min(self.page, self._pages_n() - 1)
        for b in (self.btn_prev, self.btn_next):
            b.set_visibility(self._pages_n() > 1)
        self._lay_out()

    def _lay_out(self):   # (the MAKE / TRADE button is always under the cards)
        self.cards = self._grid(self.list[self.page * self.PER_PAGE:(self.page + 1) * self.PER_PAGE], bottom=566)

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

    def _wallet(self):
        return f"{paldea_lp.lp(self.story):,} LP"

    def _name(self, prize):
        return prize[1] if prize[0] == "MAT" else super()._name(prize)

    def _image(self, prize, size=80):
        return None if prize[0] == "MAT" else super()._image(("ITEM", prize[1], 0), size)

    def _about(self, prize):
        kind, what, info = prize
        if kind == "MAT":
            return ([(f"You have {info}", rpg.INK), (f"All of it: {paldea_lp.worth(what) * info:,} LP", rpg.GOLD_LIGHT)],
                    f"{paldea_lp.worth(what):,} LP each. Left behind by wild Pokemon you battle; TMs are made with it.")
        from src.pokemon import items
        return [(f"{info['lp']:,} LP", rpg.INK if paldea_lp.lp(self.story) >= info["lp"] else self.SHORT)], items.describe(what)

    def _face(self, screen, rect, prize, on):
        """A TM's card: its disc, its LP and the materials it takes (what you have of each); a material's: how many, its worth."""
        f, (kind, what, info) = self.game.assets.fonts, prize
        arcade.tile(screen, rect, self.ACCENT, on)
        x = rect.centerx
        if kind == "MAT":
            rpg.ink_text(screen, what, arcade.fit((f["label"], f["caption"]), what, rect.w - 20), x, rect.y + 44, align="center")
            rpg.gold_text(screen, f"x{info}", f["button"], x, rect.y + 92, align="center", color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, f"{paldea_lp.worth(what) * info:,} LP", f["label"], x, rect.y + 140, align="center", color=rpg.INK_DIM)
            return
        img, name = self._image(prize, 44), self._name(prize)
        screen.blit(img, img.get_rect(center=(rect.x + 36, rect.y + 36)))
        rows = name.split(" ", 1)   # (TM035 / Water Pulse)
        rpg.gold_text(screen, rows[0], f["label"], rect.x + 68, rect.y + 24)
        rpg.ink_text(screen, rows[-1], arcade.fit((f["label"], f["caption"]), rows[-1], rect.w - 78), rect.x + 68, rect.y + 50)
        enough = paldea_lp.lp(self.story) >= info["lp"]
        rpg.divider(screen, rect.x + 14, rect.y + 72, rect.w - 28)
        rpg.gold_text(screen, f"{info['lp']:,} LP", f["label"], x, rect.y + 92, align="center", color=rpg.GOLD_LIGHT if enough else self.SHORT)
        have = paldea_lp.materials(self.story)
        for i, (m, n) in enumerate(info["mats"][:3]):
            got = have.get(m, 0)
            y = rect.y + 122 + i * 26
            rpg.ink_text(screen, m, arcade.fit((f["caption"],), m, rect.w), rect.x + 14, y, color=rpg.INK if got >= n else rpg.INK_DIM)
            rpg.ink_text(screen, f"{got}/{n}", f["caption"], rect.right - 14, y, align="right", color=(150, 214, 140) if got >= n else self.SHORT)

    def draw(self):
        self._paint(self.game.screen, "TM MACHINE")
        self._page_words(self.game.screen, 1000)
