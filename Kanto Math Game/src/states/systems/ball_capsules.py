"""The BALL CAPSULES screen (HGSS / DP; Johto gaps 12-14): from the Seal Case in the Bag. Pick a Pokemon on the left, a Seal
on the right, then tap the capsule to stick it there (up to 8); tap a Seal on the capsule to peel it off (back into the Case).
TEST plays the burst your Pokemon will come out with. src/world/seals.py keeps the Seals; src/vfx/seal_burst.py draws them."""
import math
import time

import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.change_show import trimmed

ACCENT = (200, 80, 140)
CAP_C = (610, 372)
CAP_R = 196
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
        self.btn_back = rpg.back_button(game, self.go_back)
        self.mon_btns = []
        for i, p in enumerate(self.mons[:6]):
            b = rpg.RpgButton((32, 92 + i * 84, 284, 74), p.display_name.upper(), f["label"], (lambda k=i: self._pick_mon(k)), accent=ACCENT)
            img = trimmed(p.image) if getattr(p, "image", None) is not None else None
            if img is not None:
                k = 58 / max(img.get_size())
                pic = pygame.Surface((62, 62), pygame.SRCALPHA)
                img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
                pic.blit(img, img.get_rect(midbottom=(31, 60)))
                b.icon = pic
            self.mon_btns.append(b)
        self.btn_clear = rpg.RpgButton((420, 640, 180, 60), "CLEAR", f["button"], self._clear, accent=(150, 120, 110))
        self.btn_test = rpg.RpgButton((620, 640, 180, 60), "TEST", f["button"], self._test, accent=ACCENT)
        self.btn_prev = rpg.RpgButton((904, 640, 80, 60), "<", f["button"], lambda: self._turn(-1), accent=ACCENT)
        self.btn_next = rpg.RpgButton((1168, 640, 80, 60), ">", f["button"], lambda: self._turn(1), accent=ACCENT)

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
            out.append((pygame.Rect(914 + (i % 3) * 110, 146 + (i // 3) * 118, 102, 110), k))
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
        rpg.page(screen, ACCENT, "BALL CAPSULES", f["button"])
        for i, b in enumerate(self.mon_btns):
            b.active = i == self.sel
        mon = self._mon()
        table = pygame.Rect(336, 92, 548, 536)
        rpg.gilded_frame(screen, table, ACCENT)
        inner = table.inflate(-24, -24)
        screen.blit(rpg.material(inner.size, "velvet", (110, 40, 78)), inner)
        pygame.draw.rect(screen, rpg.GOLD_DARK, inner, 2)
        screen.blit(_capsule(CAP_R), (CAP_C[0] - CAP_R - 12, CAP_C[1] - CAP_R - 12))
        if mon is None:
            rpg.ink_text(screen, "No Pokemon to dress up.", f["label"], CAP_C[0], CAP_C[1], align="center", color=(60, 44, 60))
        else:
            cap = getattr(mon, "capsule", None) or []
            rpg.gold_text(screen, mon.display_name.upper(), f["s_med"], inner.x + 20, inner.y + 26, color=rpg.GOLD_LIGHT)
            if self.test_t0 is not None and time.time() - self.test_t0 < 1.2:
                from src.vfx import seal_burst
                seal_burst._last["mon"], seal_burst._last["t0"] = mon, self.test_t0
                seal_burst.draw(screen, mon, pygame.Rect(CAP_C[0] - 90, CAP_C[1] - 90, 180, 180))
            else:
                for s in cap:
                    seals.draw_seal(screen, s["s"], (CAP_C[0] + s["x"] * CAP_R * 0.85, CAP_C[1] + s["y"] * CAP_R * 0.85), 40)
            rpg.ink_text(screen, f"{len(cap)} / {seals.MAX_ON_CAPSULE} Seals", f["label"], CAP_C[0], inner.bottom - 26, align="center")
        case = pygame.Rect(900, 92, 352, 536)
        rpg.gilded_frame(screen, case, ACCENT)
        rpg.gold_text(screen, "SEAL CASE", f["label"], case.centerx, case.y + 32, align="center", color=rpg.GOLD_LIGHT)
        c = seals.case(self.game.story_manager)
        rects = self._seal_rects()
        if not rects:
            rpg.ink_text(screen, "The Seal Case is empty.", f["label"], case.centerx, case.centery, align="center", color=rpg.INK_DIM)
        mouse = pygame.mouse.get_pos()
        for r, k in rects:
            on = k == self.kind
            rpg.inset(screen, r, fill=theme.mix(ACCENT, rpg.LEATHER_DARK, 0.5) if on else rpg.LEATHER_DARK, line=rpg.GOLD if on or r.collidepoint(mouse) else rpg.BRONZE)
            if on:
                pygame.draw.rect(screen, rpg.GOLD_LIGHT, r, 2, border_radius=6)
            seals.draw_seal(screen, k, (r.centerx, r.y + 44), 48)
            rpg.ink_text(screen, f"x{c.get(k, 0)}", f["label"], r.centerx, r.bottom - 20, align="center", color=rpg.INK if on else rpg.INK_DIM)
        pages = max(1, math.ceil(len(self._kinds()) / PER_PAGE))
        rpg.ink_text(screen, f"{self.page + 1} / {pages}", f["label"], (self.btn_prev.rect.right + self.btn_next.rect.x) // 2, self.btn_prev.rect.centery, align="center")
        self.game.ui_manager.draw(screen)


_CAPSULES = {}


def _capsule(r):
    """The clear capsule a Ball goes in: a glass shell, its seam and button in gold (made once)."""
    if r not in _CAPSULES:
        big = 2   # (drawn double, made smooth)
        R, m = r * big, 12 * big
        s = pygame.Surface((2 * (R + m), 2 * (R + m)), pygame.SRCALPHA)
        c = R + m
        pygame.draw.circle(s, (0, 0, 0, 70), (c + 8, c + 12), R)
        pygame.draw.circle(s, rpg.GOLD_DARK, (c, c), R)
        for i in range(60):   # (the shell, lit from the top left)
            k = i / 59
            col = theme.mix((172, 176, 206), (250, 250, 255), k ** 0.7)
            pygame.draw.circle(s, col, (int(c - R * 0.16 * k), int(c - R * 0.2 * k)), int((R - 10) * (1 - k * 0.72)))
        pygame.draw.rect(s, (150, 150, 180), (c - R + 10, c - 7, 2 * R - 20, 14))
        pygame.draw.rect(s, rpg.GOLD, (c - R + 10, c - 3, 2 * R - 20, 6))
        pygame.draw.circle(s, rpg.GOLD_LIGHT, (c, c), R, 8)
        pygame.draw.circle(s, rpg.GOLD_DARK, (c, c), R, 2)
        pygame.draw.circle(s, rpg.GOLD_DARK, (c, c), 34)
        pygame.draw.circle(s, (240, 240, 250), (c, c), 26)
        shine = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        pygame.draw.ellipse(shine, (255, 255, 255, 110), (int(c - R * 0.66), int(c - R * 0.78), int(R * 0.66), int(R * 0.36)))
        s.blit(pygame.transform.rotate(shine, 0), (0, 0))
        _CAPSULES[r] = pygame.transform.smoothscale(s, (s.get_width() // big, s.get_height() // big))
    return _CAPSULES[r]


def open_capsules(game, back):
    game.change_state(BallCapsuleState(game, back))
