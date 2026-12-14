"""The BALL CAPSULES screen (HGSS / DP; Johto gaps 12-14): from the Seal Case in the Bag. Pick a Pokemon on the left, a Seal
on the right, then tap the capsule to stick it there (up to 8); tap a Seal on the capsule to peel it off (back into the Case).
TEST plays the burst your Pokemon will come out with. src/world/seals.py keeps the Seals; src/vfx/seal_burst.py draws them."""
import math
import time

import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils
from src.config import WHITE

ACCENT = (200, 80, 140)
CAP_C = (640, 390)
CAP_R = 190
PER_PAGE = 12


class BallCapsuleState(GameState):
    def __init__(self, game, previous_state):
        super().__init__(game)
        self.previous_state = previous_state
        story = game.story_manager
        self.mons = [p for p in story.player_team if p is not None and not getattr(p, "is_egg", False)]
        self.sel = 0
        self.kind = None
        self.page = 0
        self.test_t0 = None
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.go_back, bg_color=theme.BACK, autosize=False)
        self.mon_btns = []
        for i, p in enumerate(self.mons[:6]):
            r = (24, theme.HEADER_H + 20 + i * 92, 300, 80)
            self.mon_btns.append(CommandButton(r, p.display_name.upper(), f["med"], (lambda k=i: self._pick_mon(k)),
                                               bg_color=theme.TAB_OFF, autosize=False))
        self.btn_clear = CommandButton((450, 640, 160, 60), "CLEAR", f["button"], self._clear, bg_color=theme.TAB_OFF, autosize=False)
        self.btn_test = CommandButton((670, 640, 160, 60), "TEST", f["button"], self._test, bg_color=ACCENT, autosize=False)
        self.btn_prev = CommandButton((960, 640, 120, 60), "<", f["button"], lambda: self._turn(-1), bg_color=theme.TAB_OFF, autosize=False)
        self.btn_next = CommandButton((1120, 640, 120, 60), ">", f["button"], lambda: self._turn(1), bg_color=theme.TAB_OFF, autosize=False)

    # ---- actions
    def _mon(self):
        return self.mons[self.sel] if 0 <= self.sel < len(self.mons) else None

    def _pick_mon(self, k):
        self.sel = k
        self.test_t0 = None

    def _kinds(self):
        from src.world import seals
        c = seals.case(self.game.story_manager)
        return [k for k in seals.KINDS if c.get(k)]

    def _turn(self, d):
        n = max(1, math.ceil(len(self._kinds()) / PER_PAGE))
        self.page = (self.page + d) % n

    def _clear(self):
        from src.world import seals
        mon = self._mon()
        while mon is not None and getattr(mon, "capsule", None):
            seals.peel(self.game.story_manager, mon, 0)

    def _test(self):
        self.test_t0 = time.time()

    def _seal_rects(self):
        out = []
        for i, k in enumerate(self._kinds()[self.page * PER_PAGE:(self.page + 1) * PER_PAGE]):
            out.append((pygame.Rect(900 + (i % 3) * 120, theme.HEADER_H + 20 + (i // 3) * 128, 108, 116), k))
        return out

    def tap(self, pos):
        """A tap on the capsule or the Seal list (the buttons look after themselves)."""
        from src.world import seals
        for r, k in self._seal_rects():
            if r.collidepoint(pos):
                self.kind = k
                return
        mon = self._mon()
        dx, dy = pos[0] - CAP_C[0], pos[1] - CAP_C[1]
        if mon is None or dx * dx + dy * dy > CAP_R * CAP_R:
            return
        cap = getattr(mon, "capsule", None) or []
        for i, s in enumerate(cap):
            sx, sy = CAP_C[0] + s["x"] * CAP_R * 0.85, CAP_C[1] + s["y"] * CAP_R * 0.85
            if (pos[0] - sx) ** 2 + (pos[1] - sy) ** 2 <= 26 * 26:
                seals.peel(self.game.story_manager, mon, i)
                return
        if self.kind:
            seals.stick(self.game.story_manager, mon, self.kind, dx / (CAP_R * 0.85), dy / (CAP_R * 0.85))
            if not seals.case(self.game.story_manager).get(self.kind):
                self.kind = None

    def go_back(self):
        if hasattr(self.previous_state, "refresh_buttons"):
            self.game.change_state(self.previous_state)
            self.previous_state.refresh_buttons()
        else:
            self.game.change_state(self.previous_state)

    # ---- the state
    def start(self):
        for b in [self.btn_back, self.btn_clear, self.btn_test, self.btn_prev, self.btn_next] + self.mon_btns:
            self.game.ui_manager.add_element(b)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                self.tap(e.pos)

    def update(self):
        pass

    def draw(self):
        from src.world import seals
        screen = self.game.screen
        f = self.game.assets.fonts
        theme.menu_background(screen, ACCENT, "BALL CAPSULES", f["button"], title_x=176)
        for i, b in enumerate(self.mon_btns):
            b.bg_color = ACCENT if i == self.sel else theme.TAB_OFF
        mon = self._mon()
        pygame.draw.circle(screen, (236, 236, 244), CAP_C, CAP_R)
        pygame.draw.circle(screen, (60, 60, 80), CAP_C, CAP_R, 6)
        pygame.draw.line(screen, (60, 60, 80), (CAP_C[0] - CAP_R, CAP_C[1]), (CAP_C[0] + CAP_R, CAP_C[1]), 4)
        if mon is None:
            Utils.draw_text_outline(screen, "No Pokemon to dress up.", f["med"], WHITE, CAP_C[0], CAP_C[1], outline_color=(40, 40, 60))
        else:
            Utils.draw_text_outline(screen, mon.display_name.upper(), f["med"], WHITE, CAP_C[0], CAP_C[1] - CAP_R - 30, outline_color=(40, 40, 60))
            cap = getattr(mon, "capsule", None) or []
            if self.test_t0 is not None and time.time() - self.test_t0 < 1.2:
                from src.vfx import seal_burst
                seal_burst._last["mon"], seal_burst._last["t0"] = mon, self.test_t0
                seal_burst.draw(screen, mon, pygame.Rect(CAP_C[0] - 90, CAP_C[1] - 90, 180, 180))
            else:
                for s in cap:
                    seals.draw_seal(screen, s["s"], (CAP_C[0] + s["x"] * CAP_R * 0.85, CAP_C[1] + s["y"] * CAP_R * 0.85), 40)
            Utils.draw_text_outline(screen, f"{len(cap)} / {seals.MAX_ON_CAPSULE} Seals", f["med"], WHITE, CAP_C[0], CAP_C[1] + CAP_R + 26,
                                    outline_color=(40, 40, 60))
        c = seals.case(self.game.story_manager)
        rects = self._seal_rects()
        if not rects:
            Utils.draw_text_outline(screen, "The Seal Case is empty.", f["med"], WHITE, 1080, 300, outline_color=(40, 40, 60))
        for r, k in rects:
            pygame.draw.rect(screen, ACCENT if k == self.kind else theme.TAB_OFF, r, border_radius=10)
            seals.draw_seal(screen, k, (r.centerx, r.y + 44), 48)
            Utils.draw_text_outline(screen, f"x{c.get(k, 0)}", f["med"], WHITE, r.centerx, r.bottom - 22, outline_color=(40, 40, 60))
        self.game.ui_manager.draw(screen)



def open_capsules(game, back):
    game.change_state(BallCapsuleState(game, back))
