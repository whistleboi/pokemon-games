"""The Safari screen, one for every Safari Zone (Jordan 12-13, canon gaps, Kanto G8: "one shared Safari screen (Ball / Bait /
Rock / Run, fleeing) for Kanto, Johto and Hoenn", agreed with Johto).

FireRed's Safari battle: no Pokemon of yours fights. Each turn you pick
    BALL  throw a Safari Ball - here a sum first: a right answer throws (a quick one throws better), a wrong one misses
    BAIT  it eats: harder to catch, but it stays longer (catch and flee halved, for 2-6 turns)
    ROCK  it gets angry: easier to catch, but it may run sooner (catch and flee doubled, for 2-6 turns)
    RUN   you leave it
and after your turn it may flee. Its odds are FireRed's: catch factor = catch rate x 100 / 1275 (Bait halves it, 3 at
least; a Rock doubles it, 20 at most; back as it was when it calms down), flee = 5% x its flee factor a turn, the flee factor
from FireRed's own per-Pokemon Safari flee rate (read from the game file: FLEE below, x 100 / 1275, 2 at least), else 3
(Emerald's, for every Pokemon FireRed's table leaves out: Johto's and Hoenn's Safaris). A throw uses the game's own catch
rule (src/pokemon/catching.py window_throw), at the catch factor's rate.

Entry point (shared: Kanto's walked Safari Zone, Johto's and Hoenn's use the same):
    from src.states import battle_safari
    battle_safari.start(game, back, mon, safari, done, background=None)
back: the state you came from (drawn faint behind, and gone back to at the end); mon: the wild Pokemon; safari: the visit's
dict, "balls" = Safari Balls left (spent here); done(result, mon), called once you're back on `back`, with result
    "caught"   thrown and caught: the caller keeps it (party / PC, Pokedex: its own catch path)
    "fled"     it ran off
    "ran"      you ran
    "out"      your last Safari Ball missed (the caller ends the visit)
SafariFight is the same turn rules without the screen (checks use it)."""
import random

import pygame

from src.states.base import GameState
from src.ui import theme

# FireRed's Safari flee rates (gBaseStats' safariZoneFleeRate, read from the FireRed file 12-14: only the Kanto Safari's)
FLEE = {29: 50, 30: 75, 32: 50, 33: 75, 46: 50, 47: 75, 48: 50, 49: 75, 54: 50, 60: 50, 79: 50, 84: 50, 102: 75, 111: 75,
        113: 125, 115: 125, 118: 50, 119: 75, 123: 125, 127: 125, 128: 125, 129: 25, 147: 100, 148: 125}
OTHER_FLEE = 3          # (Emerald's flee factor for every Safari Pokemon)
MATH_SECONDS = 30       # (as the map's catch: dungeon.py)
QUICK_SECONDS = 5
BALL = "SAFARI_BALL"


def _base_id(mon):
    try:
        from src.pokemon.evolution import base_id
        return int(base_id(mon))
    except Exception:
        return int(getattr(mon, "id", 0) or 0)


class SafariFight:
    """The turn rules (no drawing). act(...) returns the lines to show; .result is set once it's over."""

    def __init__(self, game, mon, safari, rng=None):
        from src.pokemon import catching
        self.game, self.mon, self.safari = game, mon, safari
        self.rng = rng or random.Random()
        self.base_catch = max(1, catching.catch_rate(game, mon) * 100 // 1275)
        self.catch = self.base_catch
        rate = FLEE.get(int(getattr(mon, "id", 0) or 0), FLEE.get(_base_id(mon)))
        self.base_flee = max(2, rate * 100 // 1275) if rate is not None else OTHER_FLEE
        self.flee = self.base_flee
        self.angry = self.eating = 0
        self.result = None

    @property
    def name(self):
        return f"Wild {self.mon.display_name.upper()}"

    def flee_chance(self):
        return min(1.0, 5 * self.flee / 100)

    def catch_bonus(self):
        """The throw's multiplier on the species' own catch rate (the catch factor back in catch-rate terms)."""
        from src.pokemon import catching
        return (self.catch * 1275 / 100) / max(1, catching.catch_rate(self.game, self.mon))

    def bait(self):
        self.eating = min(6, self.eating + self.rng.randint(2, 6))
        self.angry = 0
        self.catch = max(3, self.catch // 2)
        self.flee = max(1, self.flee // 2)
        return [f"{self.game.player_name if hasattr(self.game, 'player_name') else 'You'} threw some BAIT.", f"{self.name} is eating!"] + self._its_turn(fresh=True)

    def rock(self):
        self.angry = min(6, self.angry + self.rng.randint(2, 6))
        self.eating = 0
        self.catch = min(20, self.catch * 2)
        self.flee = min(20, self.flee * 2)
        return [f"{self.game.player_name if hasattr(self.game, 'player_name') else 'You'} threw a ROCK.", f"{self.name} is angry!"] + self._its_turn(fresh=True)

    def run(self):
        self.result = "ran"
        return ["Got away safely!"]

    def ball(self, right, quick=False):
        """A Safari Ball: a right answer throws (quick: it's caught more easily), a wrong one misses. Returns
        (lines, caught or None if it missed)."""
        from src.pokemon import balance, catching
        self.safari["balls"] = max(0, int(self.safari.get("balls", 0)) - 1)
        mon = self.mon
        shiny = bool(getattr(mon, "is_shiny", False))
        if not (right or shiny):
            lines = ["The SAFARI BALL missed!"] + self._after_throw()
            return lines, None
        max_hp = mon.get_max_hp()
        got = catching.window_throw(self.game, mon, BALL, guaranteed=balance.is_legendary(mon.id) or (shiny and not right),
                                    hp=max(1, max_hp // 4) if quick else max_hp, max_hp=max_hp, bonus=self.catch_bonus())[0]
        if got:
            self.result = "caught"
            return [f"Gotcha! {mon.display_name.upper()} was caught!"], True
        return ["Oh no! The POKEMON broke free!"] + self._after_throw(), False

    def _after_throw(self):
        if self.result is None and int(self.safari.get("balls", 0)) <= 0:
            self.result = "out"
            return ["You're out of SAFARI BALLS!"]
        return self._its_turn()

    def _its_turn(self, fresh=False):
        """Its turn: it may run, else it calms down a little (FireRed: 'is watching carefully...')."""
        if self.result is not None:
            return []
        if self.rng.random() < self.flee_chance():
            self.result = "fled"
            return [f"{self.name} fled!"]
        if fresh:
            return []
        if self.angry:
            self.angry -= 1
            if not self.angry:
                self.catch, self.flee = self.base_catch, self.base_flee
                return [f"{self.name} is watching carefully..."]
            return [f"{self.name} is angry!"]
        if self.eating:
            self.eating -= 1
            if not self.eating:
                self.catch, self.flee = self.base_catch, self.base_flee
                return [f"{self.name} is watching carefully..."]
            return [f"{self.name} is eating!"]
        return [f"{self.name} is watching carefully..."]


def start(game, back, mon, safari, done, background=None):
    """Open the Safari screen over `back` (the entry point: see the top)."""
    st = SafariState(game, back, mon, safari, done, background=background)
    game.change_state(st)
    return st


class SafariState(GameState):
    COMMANDS = (("BALL", "Answer to throw", theme.RUN), ("BAIT", "It stays longer", theme.POKEMON),
                ("ROCK", "Easier to catch", theme.FIGHT), ("RUN", "Leave it", theme.BACK))

    def __init__(self, game, back, mon, safari, done, background=None, rng=None):
        super().__init__(game)
        self.back, self.mon, self.safari, self.done = back, mon, safari, done
        self.background = self._load_bg(game, background)
        self.fight = SafariFight(game, mon, safari, rng)
        self.mode = "TEXT"
        self.lines = [f"Wild {mon.display_name.upper()} appeared!"]
        self.choice = 0
        self.problem = None
        self.timer = self.full = 0
        self.throw_t = 0
        self.after = None
        self._shot = None
        try:
            game.data.mark_seen(mon.id)
        except Exception:
            pass
        if getattr(mon, "cry", None):
            try:
                mon.cry.play()
            except Exception:
                pass

    @staticmethod
    def _load_bg(game, bg):
        """A picture, a file's path, or a battle background's name (as the battle screen takes them); none given, the
        area's own wild-battle picture as the battle screen picks it (its region's game's: src/world/battle_bg.py)."""
        if isinstance(bg, pygame.Surface):
            return bg
        import os
        try:
            if bg is not None and os.path.isfile(str(bg)):
                return pygame.image.load(str(bg)).convert()
            if bg is not None:
                got = game.assets.get_background(bg, from_overworld=False)
                if got is not None:
                    return got
            from src.world import battle_bg as _bbg
            area = game.story_manager.current_area_key
            own = _bbg.pick(game, area, trainer=False)
            if own:
                return pygame.image.load(own).convert()
            return (game.assets.get_random_battle_background("grass", area)
                    or game.assets.get_random_battle_background("field", area))
        except Exception:
            return None

    # ---------------------------------------------------------------- turns
    def pick(self, i):
        """BALL 0, BAIT 1, ROCK 2, RUN 3."""
        if self.mode != "MENU":
            return
        if i == 0:
            self.problem = self.game.math.generate(self.game.story_manager.get_math_level(), num_options=3)
            self.timer = self.full = self.game.story_manager.timer_frames(MATH_SECONDS)
            self.mode = "MATH"
            from src.core import math_off
            if math_off.on(self.game):   # (12-17, math OFF: the ball is thrown at once, with its usual odds - a right answer, not a quick one)
                self.answer(math_off.right(self.problem[2], self.problem[1]), quick=False)
        elif i == 1:
            self._say(self.fight.bait())
        elif i == 2:
            self._say(self.fight.rock())
        else:
            self._say(self.fight.run())

    def answer(self, idx, quick=None):
        if self.mode != "MATH":
            return
        problem, correct, options = self.problem
        right = idx is not None and idx < len(options) and options[idx] == correct
        if quick is None:
            quick = (self.full - self.timer) < QUICK_SECONDS * 60
        self.game.story_manager.note_answer(problem, right, quick and right)
        lines, caught = self.fight.ball(right, quick)
        self._shot = caught
        self.throw_t = 60
        self.after = lines
        self.mode = "THROW"

    def _say(self, lines):
        self.lines = list(lines)
        self.mode = "TEXT"

    def _next_line(self):
        if self.lines:
            self.lines.pop(0)
        if not self.lines:
            if self.fight.result:
                self._end()
            else:
                self.mode = "MENU"

    def _end(self):
        self.mode = "DONE"
        result, mon, done = self.fight.result, self.mon, self.done
        self.game.change_state(self.back)
        if done:
            done(result, mon)

    # ---------------------------------------------------------------- events
    def handle_events(self, events):
        for e in events:
            ok = e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER)
            click = e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
            if self.mode == "TEXT" and (ok or click):
                self._next_line()
            elif self.mode == "MENU":
                if click:
                    for i, r in enumerate(self._cmd_rects()):
                        if r.collidepoint(e.pos):
                            self.pick(i)
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                        self.choice ^= 1
                    elif e.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                        self.choice ^= 2
                    elif e.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                        self.pick(e.key - pygame.K_1)
                    elif ok:
                        self.pick(self.choice)
            elif self.mode == "MATH":
                if click:
                    for i, r in enumerate(self._answer_rects()):
                        if r.collidepoint(e.pos):
                            self.answer(i)
                elif e.type == pygame.KEYDOWN and e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.answer(e.key - pygame.K_1)

    def update(self):
        if self.mode == "MATH":
            self.timer -= 1
            if self.timer <= 0:
                self.answer(None)
        elif self.mode == "THROW":
            self.throw_t -= 1
            if self.throw_t <= 0:
                if self._shot and getattr(self.mon, "cry", None):
                    try:
                        self.mon.cry.play()
                    except Exception:
                        pass
                self._say(self.after)

    # ---------------------------------------------------------------- drawing
    def _cmd_rects(self):
        from src.utils import Utils   # (12-20: in the battle's bar, where FIGHT / BAG / POKEMON / RUN are)
        bar = Utils.get_full_dialogue_rect(self.game)
        bw, bh = 280, (bar.h - 48) // 2
        return [pygame.Rect(bar.right - 22 - 2 * bw - 14 + (i % 2) * (bw + 14), bar.y + 18 + (i // 2) * (bh + 10), bw, bh) for i in range(4)]

    def _answer_rects(self):
        from src.utils import Utils
        bar = Utils.get_full_dialogue_rect(self.game)
        bw = (int(bar.w * 0.56) - 68) // 3
        x0 = bar.right - 20 - 3 * bw - 28
        return [pygame.Rect(x0 + i * (bw + 14), bar.y + 20, bw, bar.h - 44) for i in range(3)]

    def draw(self):
        screen = self.game.screen
        W, H = self.game.width, self.game.height
        fonts = self.game.assets.fonts
        if self.background is not None:   # (as the battle screen lays it: the picture down to the text box)
            from src.utils import Utils
            screen.fill((24, 28, 40))
            screen.blit(pygame.transform.scale(self.background, (W, Utils.get_full_dialogue_rect(self.game).top)), (0, 0))
        else:
            if self.back is not None:
                try:
                    self.back.draw()
                except Exception:
                    screen.fill((40, 90, 60))
            else:
                screen.fill((40, 90, 60))
            shade = pygame.Surface((W, H), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 120))
            screen.blit(shade, (0, 0))
        mon = self.mon
        # its spot, its picture (gone into the ball while it shakes), how it's feeling
        try:   # (where the battle screen stands a wild Pokemon: on the picture's own platform)
            from src.vfx.animations import feet_spot
            fx, fy = feet_spot(self.game, "opponent")
            spot = (int(fx), int(fy) - 80)
        except Exception:
            spot = (int(W * 0.66), int(H * 0.36))
        if self.background is None:
            pygame.draw.ellipse(screen, (60, 110, 60), pygame.Rect(0, 0, 300, 70).move(spot[0] - 150, spot[1] + 50))
        img = getattr(mon, "image", None)
        k = 1 - self.throw_t / 60 if self.mode == "THROW" else 0
        if img is not None and not (self.mode == "THROW" and k >= 0.5 and self._shot is not None):
            screen.blit(img, img.get_rect(midbottom=(spot[0], spot[1] + 80)))
        if self.mode == "THROW":
            if not hasattr(self, "_ball"):
                try:
                    _b = self.game.assets.get_item_image(BALL)
                    self._ball = pygame.transform.smoothscale(_b, (40, 40)) if _b is not None else None
                except Exception:
                    self._ball = None
            ball = self._ball
            t = min(1.0, k * 2)
            bx = int(W * 0.2 + (spot[0] - W * 0.2) * t)
            by = int(H * 0.7 + (spot[1] - H * 0.7) * t - 160 * (1 - (2 * t - 1) ** 2))
            if self._shot is None and t >= 1:   # (missed: it flies on by)
                bx += int((k - 0.5) * 600)
            if k >= 0.5 and self._shot is not None:   # (in the ball, shaking)
                bx += 8 if (self.throw_t // 6) % 2 else -8
            if ball is not None:
                screen.blit(ball, ball.get_rect(center=(bx, by)))
            else:
                pygame.draw.circle(screen, (90, 160, 60), (bx, by), 16)
        # its name plate (FireRed's top-left box), and the balls left
        from src.ui import rpg
        from src.ui.widgets import MathAnswerGrid
        from src.utils import Utils
        bar = Utils.get_full_dialogue_rect(self.game)
        plate = pygame.Rect(26, 26, 420, 92)
        rpg.pointed_box(screen, plate, "right")
        theme.draw_textbox(screen, bar, flush=True)
        theme.shadow_text(screen, f"{mon.display_name.upper()}  Lv{mon.level}", fonts["button"], plate.x + 20,
                          plate.y + 14 if self.fight.angry or self.fight.eating else plate.centery - fonts["button"].get_height() // 2)
        mood = "ANGRY" if self.fight.angry else "EATING" if self.fight.eating else ""
        if mood:
            theme.shadow_text(screen, mood, fonts["label"], plate.x + 20, plate.y + 54,
                              color=theme.FIGHT if mood == "ANGRY" else theme.POKEMON)
        if self.mode != "MATH":
            balls = pygame.Rect(26, bar.y - 62, 330, 48)
            rpg.small_box(screen, balls)
            theme.shadow_text(screen, f"SAFARI BALLS  x{int(self.safari.get('balls', 0))}", fonts["label"], balls.x + 20,
                              balls.centery - fonts["label"].get_height() // 2)
        mouse = pygame.mouse.get_pos()
        if self.mode == "MENU":
            theme.shadow_text(screen, f"What will {getattr(self.game, 'player_name', None) or 'you'} do?", fonts["dialog"], bar.x + 40,
                              bar.centery - fonts["dialog"].get_height() // 2)
            from src.core import math_off
            for i, (r, (label, sub, color)) in enumerate(zip(self._cmd_rects(), self.COMMANDS)):
                ok = i != 0 or int(self.safari.get("balls", 0)) > 0
                sub = "Throw a ball" if i == 0 and math_off.on(self.game) else sub
                theme.command_button(screen, r, label, fonts["button"], color if ok else theme.BACK,
                                     hover=r.collidepoint(mouse) or self.choice == i, small=fonts["caption"], sub=sub)
        elif self.mode == "MATH":
            problem, correct, options = self.problem
            q = pygame.Rect(bar.x + 14, bar.y + 18, int(bar.w * 0.44) - 28, bar.h - 36)
            rpg.gilded_frame(screen, q, rpg.here(), fill=(26, 19, 17), shadow=False)
            theme.math_text(screen, problem, fonts["big"] if fonts["big"].size(problem)[0] < q.w - 60 else fonts["num"], q.centerx, q.centery)
            for i, r in enumerate(self._answer_rects()):
                MathAnswerGrid._plate(screen, r, None, r.collidepoint(mouse))
                theme.answer_text(screen, options[i], fonts["num"], r.centerx, r.centery)
            kk = max(0.0, self.timer / max(1, self.full))
            rpg.meter(screen, (W // 2 - 300, bar.y - 24, 600, 12), kk, theme.POKEMON if kk > 0.33 else theme.FIGHT)
        elif self.mode == "TEXT" and self.lines:
            theme.shadow_text(screen, self.lines[0], fonts["dialog"], bar.x + 40, bar.centery - fonts["dialog"].get_height() // 2)
