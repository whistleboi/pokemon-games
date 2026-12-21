"""A guest picks up to 6 of the host's Pokemon to borrow (Jordan, 11-08)."""
import pygame

from src.minigames.base import icon
from src.states.base import GameState
from src.ui import rpg, theme

PER_PAGE, COLS = 12, 4
MAX = 6


class CoopBorrowState(GameState):
    uses_keyboard = True

    def __init__(self, game, map_state, rows, swapping=False):
        super().__init__(game)
        self.map_state, self.rows, self.swapping = map_state, rows, swapping
        self.page, self.chosen = 0, [r["uid"] for r in rows if r.get("mine")]
        self.heading = "Borrow up to"
        f = game.assets.fonts
        self.font, self.small = f["label"], f["caption"]
        W, H = game.width, game.height
        self.btn_done = rpg.RpgButton((W - 236, H - 76, 220, 62), "DONE", f["label"], self.done, accent=theme.POKEMON)
        self.btn_prev = rpg.RpgButton((16, H - 76, 160, 62), "PREV", f["label"], lambda: self.turn(-1), accent=theme.RUN)
        self.btn_next = rpg.RpgButton((190, H - 76, 160, 62), "NEXT", f["label"], lambda: self.turn(1), accent=theme.RUN)

    def pages(self):
        return max(1, (len(self.rows) + PER_PAGE - 1) // PER_PAGE)

    def turn(self, by):
        self.page = (self.page + by) % self.pages()

    def done(self):
        if self.swapping:
            self.map_state.swap(self.chosen)
        else:
            self.map_state.borrow(self.chosen)
        self.game.change_state(self.map_state)

    def cards(self):
        W = self.game.width
        w, h, gap = (W - 32 - (COLS - 1) * 10) // COLS, 150, 10
        shown = self.rows[self.page * PER_PAGE:(self.page + 1) * PER_PAGE]
        return [(pygame.Rect(16 + (i % COLS) * (w + gap), 82 + (i // COLS) * (h + gap), w, h), row) for i, row in enumerate(shown)]

    def handle_events(self, events):
        for e in events:
            if self.btn_done.handle_event(e):
                return
            if self.pages() > 1 and (self.btn_prev.handle_event(e) or self.btn_next.handle_event(e)):
                continue
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for r, row in self.cards():
                    if r.collidepoint(e.pos):
                        if row["uid"] in self.chosen:
                            self.chosen.remove(row["uid"])
                        elif len(self.chosen) < MAX:
                            self.chosen.append(row["uid"])

    def update(self):
        self.map_state.pump()

    def draw(self):
        screen = self.game.screen
        accent = rpg.here()
        rpg.page(screen, accent, f"{self.heading} {MAX} Pokemon: {len(self.chosen)} picked", self.font)
        mouse = pygame.mouse.get_pos()
        for r, row in self.cards():
            picked = row["uid"] in self.chosen
            lit = picked or r.collidepoint(mouse)
            rpg.gilded_frame(screen, r, rpg.GOLD if picked else accent, fill=theme.mix((92, 170, 104), rpg.LEATHER, 0.55) if picked else rpg.LEATHER, gems=lit)
            img = icon(self.game, row["id"], 96)
            if img is not None:
                screen.blit(img, img.get_rect(center=(r.x + 62, r.centery)))
            x = r.x + 122
            rpg.ink_text(screen, str(row["name"]).upper()[:12], self.small, x, r.y + 38)
            rpg.gold_text(screen, f"Lv {row['level']}", self.small, x, r.y + 68, color=rpg.GOLD_LIGHT)
            share = row["hp"] / max(1, row["max"])
            rpg.meter(screen, (x, r.y + 90, r.right - x - 24, 10), share, (96, 214, 120) if share > 0.5 else (240, 196, 70) if share > 0.2 else (226, 80, 66))
            rpg.ink_text(screen, f"HP {row['hp']}/{row['max']}", self.small, x, r.y + 120, color=rpg.INK_DIM)
        self.btn_done.draw(screen)
        if self.pages() > 1:
            self.btn_prev.draw(screen)
            self.btn_next.draw(screen)
            rpg.ink_text(screen, f"{self.page + 1}/{self.pages()}", self.font, 400, self.game.height - 46)


class CoopTakeBackState(CoopBorrowState):
    """The host, taking back Pokemon a guest is holding: the ones left picked stay with the guest."""

    def __init__(self, game, back, pid, rows):
        super().__init__(game, None, rows)
        self.back, self.pid, self.heading = back, pid, "Their team, up to"

    def done(self):
        from src.coop import roster
        host = self.game.coop_host
        if self.chosen and sorted(self.chosen) != sorted(r["uid"] for r in self.rows if r.get("mine")):
            roster.exchange(self.game, host, self.pid, list(self.chosen))
        elif not self.chosen:
            roster.toast(self.game, "They need at least one Pokemon.")
            return
        self.game.change_state(self.back)

    def update(self):
        pass
