"""Berry Crush, single player with sums (Jordan 12-13, canon gaps, Kanto G10: "Single-player Berry Crush with a sum in it +
the powder exchange"). FireRed's Berry Crush is a link game at the Pokemon Center 2F's Direct Corner: two to five players
drop in a Berry each and press A together to drive the crusher down, and the Berries become Berry Powder for the
Powder Jar. Here you crush on your own, and each press is a sum: answer right and the crusher comes down; answer fast and
it comes down harder. When the Berry's crushed (or the time runs out), you get your powder: more for a quicker job and a
stronger Berry. Cerulean's Berry Powder man swaps it (src/world/berry_powder.py).

    BerryCrushState(game, back, berry, done)   done(powder) once back on `back`
    powder_for(berry, presses) -> the powder for a crush (checks use it)"""
import math
import random

import pygame

from src.states.base import GameState
from src.ui import rpg, theme

PRESSES = 8           # (sums to crush a Berry)
SUM_SECONDS = 6       # (each sum's time)
FAST_SECONDS = 2.5    # (answered this quick: a hard press)
ROUND_SECONDS = 45    # (FireRed's Berry Crush has a time limit too)


def strength(berry):
    """How much powder a Berry gives: its flavours' strength (Gen 3 / 4 flavours, src/pokemon/poffin.py), 3 at least."""
    try:
        from src.pokemon.poffin import BERRIES
        return max(3, sum((BERRIES.get(berry) or {}).values()) // 10)
    except Exception:
        return 3


def powder_for(berry, presses):
    """presses: one entry per right answer, True if it was quick. A finished crush is worth more."""
    s = strength(berry)
    got = sum(s + (2 if quick else 0) for quick in presses)
    if len(presses) >= PRESSES:
        got += s * 2   # (crushed all the way: FireRed's "silky-smooth")
    return got


class BerryCrushState(GameState):
    def __init__(self, game, back, berry, done, rng=None):
        super().__init__(game)
        self.back, self.berry, self.done = back, berry, done
        self.rng = rng or random.Random()
        self.presses = []          # (right answers, quick or not)
        self.misses = 0
        self.mode = "READY"
        self.t = 0                 # (frames in this mode)
        self.round_left = ROUND_SECONDS * 60
        self.problem = None
        self.sum_left = self.sum_full = 0
        self.bump = 0              # (the crusher's last push, for its animation)
        self.powder = 0
        self.behind = game.screen.copy()   # (the Pokemon Center, behind the machine)
        self.img = None
        try:
            img = game.assets.get_item_image(berry)
            self.img = pygame.transform.scale(img, (96, 96)) if img is not None else None
        except Exception:
            self.img = None

    # ---------------------------------------------------------------- play
    def _next_sum(self):
        self.problem = self.game.math.generate(self.game.story_manager.get_math_level(), num_options=3)
        self.sum_left = self.sum_full = self.game.story_manager.timer_frames(SUM_SECONDS)
        self.mode = "SUM"

    def answer(self, idx):
        if self.mode != "SUM":
            return
        problem, correct, options = self.problem
        right = idx is not None and idx < len(options) and options[idx] == correct
        quick = (self.sum_full - self.sum_left) < FAST_SECONDS * 60
        self.game.story_manager.note_answer(problem, right, quick and right)
        if right:
            self.presses.append(quick)
            self.bump = 24 if quick else 14
        else:
            self.misses += 1
        if len(self.presses) >= PRESSES:
            self._finish()
        else:
            self._next_sum()

    def _finish(self):
        self.powder = powder_for(self.berry, self.presses)
        self.mode, self.t = "RESULT", 0

    def close(self):
        powder, done = self.powder, self.done
        self.mode = "DONE"
        self.game.change_state(self.back)
        if done:
            done(powder)

    # ---------------------------------------------------------------- events
    def _off(self):
        from src.core import math_off   # (math OFF, 12-17: no sums - each press is a tap of PRESS, as FireRed's A button: quick ones crush harder)
        return math_off.on(self.game)

    def _press(self):
        problem, correct, options = self.problem
        from src.core import math_off
        self.answer(math_off.right(options, correct))

    def _answer_rects(self):
        W, H = self.game.width, self.game.height
        if self._off():
            return [pygame.Rect(W // 2 - 200, int(H * 0.68), 400, 110)]
        bw = 230
        x0 = W // 2 - (3 * bw + 2 * 30) // 2
        return [pygame.Rect(x0 + i * (bw + 30), int(H * 0.72), bw, 100) for i in range(3)]

    def handle_events(self, events):
        for e in events:
            ok = e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER)
            click = e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
            if self.mode == "READY" and (ok or click):
                self._next_sum()
            elif self.mode == "SUM" and self._off():
                if (ok or click) and (not click or self._answer_rects()[0].collidepoint(e.pos)):
                    self._press()
            elif self.mode == "SUM":
                if click:
                    for i, r in enumerate(self._answer_rects()):
                        if r.collidepoint(e.pos):
                            self.answer(i)
                elif e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.answer(e.key - pygame.K_1)
            elif self.mode == "RESULT" and (ok or click) and self.t > 20:
                self.close()

    def update(self):
        self.t += 1
        if self.bump:
            self.bump -= 1
        if self.mode == "SUM":
            self.sum_left -= 1
            self.round_left -= 1
            if self.round_left <= 0:
                self._finish()
            elif self.sum_left <= 0:
                self.answer(None)

    # ---------------------------------------------------------------- drawing
    def draw(self):
        screen = self.game.screen
        W, H = self.game.width, self.game.height
        fonts = self.game.assets.fonts
        accent = (206, 84, 70)
        screen.blit(self.behind, (0, 0))
        veil = pygame.Surface((W, H), pygame.SRCALPHA)
        veil.fill((16, 10, 10, 168))
        screen.blit(veil, (0, 0))
        name = self.berry.replace("_", " ").title()
        rpg.ribbon(screen, W // 2, 12, f"BERRY CRUSH - {name.upper()}", fonts["button"], accent, min_w=460)
        self._machine(screen, pygame.Rect(W // 2 - 330, 84, 660, 316), accent)
        for x, word, n, share, col in ((40, "PRESSES", f"{len(self.presses)} / {PRESSES}", len(self.presses) / PRESSES, (236, 196, 90)),
                                       (W - 250, "TIME", f"{max(0, math.ceil(self.round_left / 60))}", self.round_left / (ROUND_SECONDS * 60), (110, 190, 226))):
            r = pygame.Rect(x, 180, 210, 124)
            rpg.gilded_frame(screen, r, accent)
            rpg.gold_text(screen, word, fonts["caption"], r.centerx, r.y + 28, align="center", color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, n, fonts["button"], r.centerx, r.y + 62, align="center")
            rpg.meter(screen, (r.x + 24, r.bottom - 32, r.w - 48, 12), share, col)
        mouse = pygame.mouse.get_pos()
        off = self._off()
        if self.mode == "READY":
            box = pygame.Rect(0, 0, 860, 130)
            box.center = (W // 2, int(H * 0.74))
            rpg.text_box(screen, box, accent)
            rpg.ink_text(screen, "Press to drive the crusher down!" if off else "Answer the sums to drive the crusher down!", fonts["button"],
                         box.centerx, box.y + 46, align="center")
            rpg.ink_text(screen, ("Quick presses" if off else "Quick answers") + " crush harder. Tap to start.", fonts["label"], box.centerx,
                         box.y + 88, align="center", color=rpg.INK_DIM)
        elif self.mode == "SUM":
            if off:
                r = self._answer_rects()[0]
                rpg.plate(screen, r, "PRESS!", fonts["big"], accent, active=r.collidepoint(mouse))
            else:
                problem, correct, options = self.problem
                q = pygame.Rect(0, 0, max(380, fonts["big"].size(problem)[0] + 120), 84)
                q.center = (W // 2, int(H * 0.62))
                rpg.text_box(screen, q, accent)
                theme.math_text(screen, problem, fonts["big"], q.centerx, q.centery)
                for i, r in enumerate(self._answer_rects()):
                    rpg.plate(screen, r, "", fonts["num"], accent, active=r.collidepoint(mouse))
                    theme.answer_text(screen, options[i], fonts["num"], r.centerx, r.centery)
            k = max(0.0, self.sum_left / max(1, self.sum_full))
            rpg.meter(screen, (W // 2 - 300, int(H * 0.72) + 122, 600, 14), k,
                      (110, 200, 120) if k > 0.5 else (240, 196, 70) if k > 0.2 else (226, 80, 66))
        elif self.mode == "RESULT":
            box = pygame.Rect(0, 0, 940, 156)
            box.center = (W // 2, int(H * 0.76))
            rpg.text_box(screen, box, accent)
            if self.powder:
                smooth = "silky-smooth" if len(self.presses) >= PRESSES and all(self.presses) else "smooth" if len(self.presses) >= PRESSES else "coarse"
                line = f"You made {self.powder} units of {smooth} BERRY POWDER!"
            else:
                line = "Time's up. No good BERRY POWDER could be made..."
            rpg.gold_text(screen, line, fonts["s_med"], box.centerx, box.y + 54, align="center", color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, f"Right answers {len(self.presses)}, quick ones {sum(self.presses)}, misses {self.misses}", fonts["label"],
                         box.centerx, box.y + 104, align="center", color=rpg.INK_DIM)

    def _machine(self, screen, r, accent):
        """The crusher in its frame: a steel press, the Berry in the dish under it turning to powder."""
        rpg.gilded_frame(screen, r, accent)
        inner = r.inflate(-24, -24)
        clip = screen.get_clip()
        screen.set_clip(inner)
        screen.blit(rpg.material(inner.size, "steel", (74, 78, 92)), inner)
        cx, done_k = inner.centerx, min(1.0, len(self.presses) / PRESSES)
        dish = pygame.Rect(0, 0, 360, 96)
        dish.midbottom = (cx, inner.bottom - 18)
        pygame.draw.ellipse(screen, (20, 18, 26), dish.move(0, 12))
        pygame.draw.ellipse(screen, (146, 152, 172), dish)
        pygame.draw.ellipse(screen, (206, 212, 226), dish, 3)
        pygame.draw.ellipse(screen, (70, 74, 92), dish.inflate(-34, -20))
        floor = dish.centery + 10
        pile = int(118 * done_k)
        if pile:
            h = 14 + pile // 3
            pygame.draw.ellipse(screen, (196, 166, 108), pygame.Rect(cx - pile, floor - h // 2 + 3, pile * 2, h))
            pygame.draw.ellipse(screen, (240, 220, 168), pygame.Rect(cx - pile, floor - h // 2, pile * 2, h - 4))
        hit = self.bump / 24
        press_y = floor - 14
        if self.img is not None and done_k < 1:   # (squashed as it's crushed)
            w, h = int(104 * (1 + 0.3 * hit)), int(104 * (1 - done_k * 0.65) * (1 - 0.35 * hit))
            b = pygame.transform.scale(self.img, (w, max(10, h)))
            at = b.get_rect(midbottom=(cx, floor + 10))
            screen.blit(b, at)
            press_y = at.y - (0 if hit or self.mode == "READY" else 12) + 6
        if self.mode == "READY":
            press_y = inner.y + 110
        for x in (inner.x + 70, inner.right - 90):   # (the frame's posts)
            _steel(screen, pygame.Rect(x, inner.y - 10, 20, inner.h + 20), (112, 118, 138), 4)
        _steel(screen, pygame.Rect(inner.x + 60, inner.y + 6, inner.w - 120, 26), (150, 70, 60), 6)
        _steel(screen, pygame.Rect(cx - 15, inner.y + 30, 30, max(4, press_y - 40 - inner.y - 30)), (176, 182, 200), 4)
        _steel(screen, pygame.Rect(cx - 118, press_y - 44, 236, 40), accent, 12)
        _steel(screen, pygame.Rect(cx - 104, press_y - 6, 208, 8), (150, 156, 176), 4)
        if hit > 0:
            rnd = random.Random(len(self.presses))
            for _ in range(14):   # (juice and powder flying)
                a, d = rnd.uniform(math.pi, 2 * math.pi), rnd.uniform(60, 190) * (1 - hit)
                pygame.draw.circle(screen, (244, 226, 176), (int(cx + math.cos(a) * (60 + d)), int(floor + math.sin(a) * d * 0.7)), rnd.randint(2, 5))
        screen.set_clip(clip)
        pygame.draw.rect(screen, rpg.GOLD_DARK, inner, 2)


def _steel(screen, rect, base, radius=8):
    """A rounded steel bar, lit on its left."""
    pygame.draw.rect(screen, theme.shade(base, 0.35), rect.inflate(6, 6), border_radius=radius + 3)
    for x in range(rect.w):
        k = 0.6 + 0.62 * max(0.0, 1 - abs(x / rect.w - 0.28) / 0.55)
        inset = max(0, radius - min(x, rect.w - 1 - x)) // 2
        pygame.draw.line(screen, tuple(min(255, int(c * k)) for c in base), (rect.x + x, rect.y + inset), (rect.x + x, rect.bottom - 1 - inset))
