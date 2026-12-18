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
from src.ui import theme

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
        self.img = None
        try:
            img = game.assets.get_item_image(berry)
            self.img = pygame.transform.smoothscale(img, (96, 96)) if img is not None else None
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
        screen.fill((34, 40, 58))
        for i in range(0, W, 40):   # (the machine's floor)
            pygame.draw.line(screen, (44, 52, 74), (i, 0), (i - 200, H), 2)
        done_k = min(1.0, len(self.presses) / PRESSES)
        cx, cy = W // 2, int(H * 0.36)
        # the bowl, and the powder piling up in it
        bowl = pygame.Rect(0, 0, 360, 150)
        bowl.midtop = (cx, cy + 30)
        pygame.draw.ellipse(screen, (90, 96, 120), bowl)
        pygame.draw.ellipse(screen, (60, 64, 84), bowl.inflate(-30, -30))
        pile = int(110 * done_k)
        if pile:
            pygame.draw.ellipse(screen, (236, 214, 160), pygame.Rect(cx - pile, bowl.centery - pile // 4, pile * 2, pile // 2 + 8))
        # the Berry, getting smaller as it's crushed
        if self.img is not None and done_k < 1:
            s = max(8, int(96 * (1 - done_k * 0.85)))
            b = pygame.transform.smoothscale(self.img, (s, s))
            screen.blit(b, b.get_rect(midbottom=(cx, bowl.centery + 6)))
        # the crusher coming down
        drop = int(40 * done_k) + self.bump
        arm = pygame.Rect(0, 0, 220, 50)
        arm.midbottom = (cx, cy + drop - 10)
        pygame.draw.rect(screen, (180, 70, 60), arm, border_radius=12)
        pygame.draw.rect(screen, (120, 40, 36), arm, 4, border_radius=12)
        pygame.draw.rect(screen, (150, 150, 170), pygame.Rect(cx - 14, 0, 28, arm.top))
        # the head: Berry, presses, time
        head = pygame.Rect(40, 30, W - 80, 70)
        theme.draw_textbox(screen, head)
        name = self.berry.replace("_", " ").title()
        theme.shadow_text(screen, f"BERRY CRUSH  -  {name.upper()}", fonts["button"], head.x + 24, head.y + 18)
        if self.mode != "READY":
            info = f"PRESSES {len(self.presses)}/{PRESSES}   TIME {max(0, math.ceil(self.round_left / 60))}"
            theme.shadow_text(screen, info, fonts["label"], head.right - 24 - fonts["label"].size(info)[0], head.y + 24)
        mouse = pygame.mouse.get_pos()
        if self.mode == "READY":
            box = pygame.Rect(0, 0, 820, 120)
            box.center = (W // 2, int(H * 0.8))
            theme.draw_textbox(screen, box)
            off = self._off()
            theme.shadow_text(screen, "Press to drive the crusher down!" if off else "Answer the sums to drive the crusher down!",
                              fonts["button"], box.centerx, box.y + 26, align="center")
            theme.shadow_text(screen, ("Quick presses" if off else "Quick answers") + " crush harder. Tap to start.", fonts["label"],
                              box.centerx, box.y + 70, align="center")
        elif self.mode == "SUM" and self._off():
            r = self._answer_rects()[0]
            theme.card(screen, r, hover=r.collidepoint(mouse), accent=theme.BAG)
            theme.shadow_text(screen, "PRESS!", fonts["big"], r.centerx, r.centery - fonts["big"].get_height() // 2, align="center")
            k = max(0.0, self.sum_left / max(1, self.sum_full))
            track = pygame.Rect(W // 2 - 300, int(H * 0.72) + 112, 600, 12)
            pygame.draw.rect(screen, (60, 64, 80), track, border_radius=6)
            pygame.draw.rect(screen, theme.POKEMON if k > 0.5 else theme.BAG if k > 0.2 else theme.FIGHT,
                             (track.x, track.y, max(6, int(track.w * k)), track.h), border_radius=6)
        elif self.mode == "SUM":
            problem, correct, options = self.problem
            q = pygame.Rect(0, 0, max(380, fonts["big"].size(problem)[0] + 120), 84)
            q.center = (W // 2, int(H * 0.62))
            theme.draw_textbox(screen, q)
            theme.math_text(screen, problem, fonts["big"], q.centerx, q.centery)
            for i, r in enumerate(self._answer_rects()):
                theme.card(screen, r, hover=r.collidepoint(mouse), accent=theme.BAG)
                theme.answer_text(screen, options[i], fonts["num"], r.centerx, r.centery)
            k = max(0.0, self.sum_left / max(1, self.sum_full))
            track = pygame.Rect(W // 2 - 300, int(H * 0.72) + 112, 600, 12)
            pygame.draw.rect(screen, (60, 64, 80), track, border_radius=6)
            pygame.draw.rect(screen, theme.POKEMON if k > 0.5 else theme.BAG if k > 0.2 else theme.FIGHT,
                             (track.x, track.y, max(6, int(track.w * k)), track.h), border_radius=6)
        elif self.mode == "RESULT":
            box = pygame.Rect(0, 0, 860, 150)
            box.center = (W // 2, int(H * 0.78))
            theme.draw_textbox(screen, box)
            if self.powder:
                smooth = "silky-smooth" if len(self.presses) >= PRESSES and all(self.presses) else "smooth" if len(self.presses) >= PRESSES else "coarse"
                theme.shadow_text(screen, f"You made {self.powder} units of {smooth} BERRY POWDER!", fonts["button"], box.centerx, box.y + 30, align="center")
            else:
                theme.shadow_text(screen, "Time's up. No good BERRY POWDER could be made...", fonts["button"], box.centerx, box.y + 30, align="center")
            theme.shadow_text(screen, f"Right answers {len(self.presses)}, quick ones {sum(self.presses)}, misses {self.misses}",
                              fonts["label"], box.centerx, box.y + 84, align="center")
