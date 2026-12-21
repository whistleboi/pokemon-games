"""Mauville Game Corner as Emerald has it (Hoenn G13b, 12-14): its slot machines and its two roulette tables, with
Emerald's own pictures (assets/graphics/sprites/game_corner/em_slots, em_roulette; Bulbapedia's rips of the game's art).

Slots (Bulbapedia, "Mauville Game Corner"): three reels of 21 symbols each, in Emerald's order. Bet 1 coin: the middle
row pays; 2: all three rows; 3: the rows and both diagonals. The table: three Red 7s or three Blue 7s 300; Red-Red-Blue or
Blue-Blue-Red 90; three Azurill 12; three Lotad 6; a Cherry on the left reel 2 (two from the left: 4); three Replays: a
free spin; three Lightning Bolts: 3 coins and a bolt into the power meter (up to 16). Each round the machine may pick a
"bias" (a symbol it steers to), and stopping a reel lets it slide up to four more symbols, toward the bias or away from
any match. Three Blue 7s make the game "lucky", three Red 7s normal again. Reel Time: Pikachu charges the machine from
the power meter for free-stopping spins (the reels stop where you press), unless it blows up; straight 7s end it.

Roulette: twelve slots, each one of Wynaut, Azurill, Skitty or Makuhita in yellow, green or purple. Bet on a slot (x12),
a Pokemon or a colour; the payout is 12 divided by how many of that bet's slots are still empty (a Pokemon x4, a colour
x3 on a clear wheel). Balls stay where they land; after six the wheel is cleared. The left table bets 1 coin, the right
3. A Taillow or Shroomish in your party sometimes knocks a ball into another slot.

Where the numbers are Emerald's own (the reels, the table, the bet lines, the bias chances Bulbapedia gives) they are
used as they are; the split between the ordinary biases and Reel Time's spin counts are ours (Bulbapedia gives only
averages)."""
import random

import pygame

from src.states.game_corner import _Machine, pic, coins, add_coins
from src.ui import arcade, rpg, theme
from src.config import FPS

R7, B7, AZ, LO, CH, RP, BO = "RED_7", "BLUE_7", "AZURILL", "LOTAD", "CHERRY", "REPLAY", "LIGHTNING_BOLT"
# Emerald's reels, top to bottom (they slide downward: the symbol above comes into view next)
REELS = [
    [R7, CH, AZ, RP, BO, LO, B7, LO, CH, BO, RP, AZ, R7, BO, LO, RP, AZ, B7, BO, LO, RP],
    [R7, CH, RP, LO, AZ, CH, RP, BO, BO, LO, B7, LO, RP, CH, AZ, LO, RP, CH, LO, RP, CH],
    [R7, BO, B7, RP, LO, AZ, RP, LO, BO, AZ, RP, LO, AZ, BO, RP, LO, AZ, BO, RP, LO, CH],
]
N = 21
# the pay lines by coins bet: the row (-1 top, 0 middle, 1 bottom) on each reel
LINES = {1: [(0, 0, 0)], 2: [(0, 0, 0), (-1, -1, -1), (1, 1, 1)],
         3: [(0, 0, 0), (-1, -1, -1), (1, 1, 1), (-1, 0, 1), (1, 0, -1)]}
SLIP = 4   # (stopping a reel: up to four more symbols)
POWER_MAX = 16
# Bulbapedia's chances: of a roll for the special biases, by coins bet; then a special bias; then an ordinary one
SPECIAL_ROLL = {1: 0.0072, 2: 0.0078, 3: 0.056}
SPECIAL = 0.3581
ORDINARY = 0.4987
ORDINARY_WEIGHTS = {CH: 35, RP: 30, BO: 15, LO: 12, AZ: 8}   # (ours: Bulbapedia gives no split)
LUCKY_SHIFT = 10 / 256   # (a lucky game: the bolt's bias that much likelier, the replay's that much less)
EXPLODE = 0.2347


def line_pay(a, b, c):
    """What one line pays: coins, "REPLAY", or ("BOLT", 3)."""
    if a == b == c:
        if a in (R7, B7):
            return 300
        if a == AZ:
            return 12
        if a == LO:
            return 6
        if a == RP:
            return "REPLAY"
        if a == BO:
            return ("BOLT", 3)
    if (a, b, c) in ((R7, R7, B7), (B7, B7, R7)):
        return 90
    if a == b == CH:
        return 4
    if a == CH:
        return 2
    return 0


class EmReels:
    """Emerald's slot machine, without the screen. luck 0-5: the machine's own (luckier machines roll the special biases
    a little more often)."""

    def __init__(self, rng=None, luck=2):
        self.rng = rng or random.Random()
        self.luck = luck
        self.lucky = self.rng.random() < 0.5
        self.at = [0, 0, 0] if not self.lucky else [6, 10, 2]   # (a normal game starts on straight Red 7s, a lucky one Blue)
        self.bias = None
        self.power = 0
        self.reel_time = 0   # (Reel Time spins left after this one)
        self.rt_round = False   # (this round is one of Reel Time's: the reels stop where you press)
        self.bet = 0
        self.stopped = [True, True, True]

    def sym(self, reel, row=0):
        return REELS[reel][(self.at[reel] + row) % N]

    def _special_chance(self):
        return SPECIAL_ROLL.get(self.bet, 0) * (0.7 + 0.12 * self.luck)

    def start(self, bet):
        """A new round: the bias for it (and maybe Reel Time). Returns events: "reel_time", "boom", "no_spins"."""
        self.bet = bet
        self.stopped = [False, False, False]
        out = []
        self.rt_round = False
        if self.reel_time:
            self.reel_time -= 1
            self.rt_round = True
            return out
        if self.bias in ("MIXED7", "STRAIGHT7"):
            return out
        special = None
        if self.rng.random() < self._special_chance() and self.rng.random() < SPECIAL:
            special = self.rng.choice(["MIXED7", "STRAIGHT7", "REELTIME"])
        if special in ("MIXED7", "STRAIGHT7"):
            self.bias = special
            return out
        if special == "REELTIME":
            out += self.charge()
        self.bias = None
        if self.rng.random() < ORDINARY:
            w = dict(ORDINARY_WEIGHTS)
            if self.lucky:
                w[BO] += round(100 * LUCKY_SHIFT)
                w[RP] -= round(100 * LUCKY_SHIFT)
            self.bias = self.rng.choices(list(w), weights=list(w.values()))[0]
        return out

    def charge(self):
        """Reel Time: Pikachu charges the machine from the power meter. Returns its events."""
        power, self.power = self.power, 0
        if self.rng.random() < EXPLODE:
            return ["reel_time", "boom"]
        spins = min(5, 1 + power // 4) if self.rng.random() >= 0.31 else 0
        if not spins:
            return ["reel_time", "no_spins"]
        self.reel_time, self.rt_round = spins - 1, True
        return ["reel_time"]

    # ---- stopping
    def _lines(self):
        return LINES.get(self.bet, LINES[1])

    def _risk(self, reel, at):
        """How near a win the lines come if this reel stops at `at` (the reels before it as they are): the left reel
        counts its Cherries, the middle one its pairs (and two Cherries), the right one what would pay."""
        old = self.at[reel]
        self.at[reel] = at
        try:
            n = 0
            for ln in self._lines():
                syms = [self.sym(r, ln[r]) for r in range(reel + 1)]
                if reel == 0:
                    n += syms[0] == CH
                elif reel == 1:
                    n += 2 * (syms[0] == CH) + (syms[0] == syms[1] or {syms[0], syms[1]} <= {R7, B7})
                else:
                    n += 10 if line_pay(*syms) else 0
            return n
        finally:
            self.at[reel] = old

    def _hits_bias(self, reel, at):
        """Does stopping here keep the bias's line possible (or make it, on the last reel)?"""
        old = self.at[reel]
        self.at[reel] = at
        try:
            for ln in self._lines():
                syms = [self.sym(r, ln[r]) for r in range(reel + 1)]
                if self.bias == CH:
                    if syms[0] == CH:
                        return True
                    continue
                if self.bias == "STRAIGHT7":
                    if len(set(syms)) == 1 and syms[0] in (R7, B7):
                        return True
                    continue
                if self.bias == "MIXED7":
                    if any(tuple(syms) == pat[:reel + 1] for pat in ((R7, R7, B7), (B7, B7, R7))):
                        return True
                    continue
                if all(s == self.bias for s in syms):
                    return True
            return False
        finally:
            self.at[reel] = old

    def stop(self, reel):
        """Stop a reel where it is now; the machine may slide it up to four more (none in Reel Time)."""
        if self.stopped[reel]:
            return
        here = self.at[reel]
        ats = [(here - k) % N for k in range(0 if self.reel_time_on() else SLIP, -1, -1)][::-1]
        if not self.reel_time_on():
            pick = None
            if self.bias is not None:
                pick = next((a for a in ats if self._hits_bias(reel, a)), None)
            if pick is None:   # (no bias it can reach: it slides away from any match, the least slide that does)
                pick = min(ats, key=lambda a: (self._risk(reel, a), ats.index(a)))
            self.at[reel] = pick
        self.stopped[reel] = True

    def reel_time_on(self):
        return self.rt_round

    def settle(self):
        """All three stopped: what the round pays. Returns {"pay", "replay", "bolts", "lines", "events"}."""
        out = {"pay": 0, "replay": False, "bolts": 0, "lines": [], "events": []}
        for i, ln in enumerate(self._lines()):
            got = line_pay(*[self.sym(r, ln[r]) for r in range(3)])
            if not got:
                continue
            out["lines"].append(i)
            if got == "REPLAY":
                out["replay"] = True
            elif isinstance(got, tuple):
                out["pay"] += got[1]
                out["bolts"] += 1
            else:
                out["pay"] += got
                trio = tuple(self.sym(r, ln[r]) for r in range(3))
                if trio == (B7, B7, B7):
                    self.lucky = True
                    out["events"].append("lucky")
                elif trio == (R7, R7, R7):
                    self.lucky = False
                    out["events"].append("normal")
                if got >= 90:
                    out["events"].append("sevens")
        self.power = min(POWER_MAX, self.power + out["bolts"])
        if "sevens" in out["events"]:
            self.bias = None
            if self.reel_time:
                self.reel_time = 0
                out["events"].append("reel_time_over")
        elif self.bias in (CH, RP, BO, LO, AZ) and out["lines"]:
            self.bias = None
        self.rt_round = False
        return out


class EmeraldSlotsState(_Machine):
    """One of the Game Corner's slot machines: Emerald's reels and symbols, our frame around them."""
    CELL = 116

    def __init__(self, game, previous_state, background=None, rng=None, luck=2):
        super().__init__(game, previous_state, background)
        self.r = EmReels(rng, luck)
        self.sym = {}
        for s in (R7, B7, AZ, LO, CH, RP, BO):
            img = pic(game, "em_slots", f"{s}.png")
            if img is not None:
                self.sym[s] = pygame.transform.scale(img, (96, 96))   # (Emerald's 32 x 32, three times)
        self.off = [0.0, 0.0, 0.0]   # (how far into the next symbol each reel has slid, 0-1)
        self.spinning = [False, False, False]
        self.speed = 0.35
        self.bet = 0
        self.free = False
        self.last = None
        self.message = "Bet 1-3 coins, then START."
        self.paying = 0
        self.spin_time = 0
        self.led_time = 0
        self.btn_bet = [self.margin_button(122 + i * 64, 54, f"BET {i + 1}", (lambda n=i + 1: self.place_bet(n))) for i in range(3)]
        self.btn_start = self.margin_button(326, 84, "START", self.spin, accent=(60, 150, 80))
        self.buttons += self.btn_bet + [self.btn_start]
        self.reel_rects = [pygame.Rect(self.ox + 78 + i * (self.CELL + 28), 156, self.CELL + 12, self.CELL * 3) for i in range(3)]
        self.stop_at = [(rr.centerx, rr.bottom + 62) for rr in self.reel_rects]

    def nav_rects(self):
        """The STOP buttons, for the keyboard's and a controller's highlight."""
        return [pygame.Rect(x - 34, y - 34, 68, 68) for i, (x, y) in enumerate(self.stop_at) if self.spinning[i]]

    def place_bet(self, n):
        if any(self.spinning) or self.paying or self.free:
            return
        if coins(self.story) + self.bet < n:
            self.message = "Not enough coins."
            return
        add_coins(self.story, self.bet - n)
        self.bet = n

    def spin(self):
        if any(self.spinning) or self.paying:
            return
        if not self.bet and not self.free:
            if coins(self.story) < 1:
                self.message = "You have no coins."
                return
            self.place_bet(min(3, coins(self.story)))
        ev = self.r.start(self.bet)
        rt = self.r.rt_round
        if "boom" in ev:
            self.message = "Reel Time! Pikachu charged the machine... BOOM! It blew up!"
        elif "no_spins" in ev:
            self.message = "Reel Time! ...but no spins came out."
        elif "reel_time" in ev:
            self.message = f"Reel Time! {self.r.reel_time + 1} spins where the reels stop as you press!"
        elif rt:
            self.message = f"Reel Time! {self.r.reel_time + 1} left."
        else:
            self.message = "STOP each reel!"
        self.speed = 0.18 if rt else 0.35
        self.rt_shown = rt
        self.spinning = [True, True, True]
        self.spin_time = 0
        self.last = None

    def stop_reel(self, i):
        if not (0 <= i < 3 and self.spinning[i]):
            return
        self.spinning[i] = False
        self.off[i] = 0.0
        self.r.stop(i)
        if not any(self.spinning):
            out = self.r.settle()
            self.last = out
            self.free = out["replay"]
            self.paying = out["pay"]
            if not self.free:
                self.bet = 0
            bits = []
            if out["pay"]:
                bits.append(f"You won {out['pay']} coins!")
            if out["replay"]:
                bits.append("Replay! A free spin.")
            if out["bolts"]:
                bits.append(f"Power {self.r.power}/{POWER_MAX}.")
            if "lucky" in out["events"]:
                bits.append("Blue 7s: a lucky game!")
            self.message = " ".join(bits) or "No luck this time."

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    n = e.key - pygame.K_1
                    if any(self.spinning):
                        self.stop_reel(n)
                    else:
                        self.place_bet(n + 1)
                elif e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if any(self.spinning):
                        self.stop_reel(self.spinning.index(True))
                    else:
                        self.spin()
                elif e.key == pygame.K_ESCAPE:
                    self.leave()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i, (x, y) in enumerate(self.stop_at):
                    if (e.pos[0] - x) ** 2 + (e.pos[1] - y) ** 2 < 36 ** 2:
                        self.stop_reel(i)

    def update(self):
        self.led_time += 1
        if any(self.spinning):
            self.spin_time += 1
            for i in range(3):
                if self.spinning[i]:
                    self.off[i] += self.speed
                    while self.off[i] >= 1:
                        self.off[i] -= 1
                        self.r.at[i] = (self.r.at[i] - 1) % N
            if self.spin_time > FPS * 8:
                self.stop_reel(self.spinning.index(True))
        elif self.paying:
            n = min(max(1, self.paying // 20), self.paying)
            add_coins(self.story, n)
            self.paying -= n

    def draw(self):
        screen = self.game.screen
        self.draw_frame(screen)
        f = self.game.assets.fonts
        box = pygame.Rect(self.ox + 4, 6, self.game.width - 2 * self.ox - 8, self.game.height - 12)
        arcade.cabinet(screen, box, (104, 44, 132))
        rpg.ribbon(screen, box.centerx, 22, "MAUVILLE SLOTS", f["button"], rpg.here(), min_w=420, h=50)
        left = self.reel_rects[0].x - 14
        rpg.gold_text(screen, "POWER", f["label"], left, 112, color=rpg.GOLD_LIGHT)
        for k in range(POWER_MAX):   # (the power meter: a bolt per three bolts lined up)
            x, on = left + 92 + k * 21, k < self.r.power
            pts = [(x + 9, 98), (x, 114), (x + 6, 114), (x + 3, 126), (x + 14, 109), (x + 8, 109)]
            pygame.draw.polygon(screen, (255, 214, 60) if on else (58, 26, 72), pts)
            pygame.draw.polygon(screen, rpg.GOLD_LIGHT if on else (120, 80, 140), pts, 1)
        arcade.reel_bed(screen, self.reel_rects)
        for i, rr in enumerate(self.reel_rects):
            pygame.draw.rect(screen, arcade.CREAM, rr)
            screen.set_clip(rr)
            for row in (-2, -1, 0, 1):
                y = rr.y + (row + 1) * self.CELL + int(self.off[i] * self.CELL)
                img = self.sym.get(self.r.sym(i, row))
                if img is not None:
                    screen.blit(img, img.get_rect(center=(rr.centerx, y + self.CELL // 2)))
            screen.set_clip(None)
            arcade.reel_glass(screen, rr)
        if self.last and self.last["lines"] and (self.led_time // 8) % 2 == 0:
            for idx in self.last["lines"]:
                ln = LINES[max(1, self.bet or 3)][idx] if idx < len(LINES[max(1, self.bet or 3)]) else (0, 0, 0)
                pts = [(self.reel_rects[j].centerx, self.reel_rects[j].y + (ln[j] + 1) * self.CELL + self.CELL // 2) for j in range(3)]
                arcade.win_line(screen, [(self.reel_rects[0].x - 10, pts[0][1])] + pts + [(self.reel_rects[2].right + 10, pts[2][1])])
        for i, c in enumerate(self.stop_at):
            arcade.stop_button(screen, c, self.spinning[i], f)
        if not hasattr(self, "_table"):
            p = {s: arcade.small_pic(img, 36) for s, img in self.sym.items()}
            p = {s: p.get(s) for s in (R7, B7, AZ, LO, CH, RP, BO)}
            self._table = [([p[R7]] * 3, "300"), ([p[B7]] * 3, "300"), ([p[R7], p[R7], p[B7]], "90"), ([p[B7], p[B7], p[R7]], "90"),
                           ([p[AZ]] * 3, "12"), ([p[LO]] * 3, "6"), ([p[CH], p[CH], None], "4"), ([p[CH], None, None], "2"),
                           ([p[BO]] * 3, "3 + power"), ([p[RP]] * 3, "Free spin")]
        x = self.reel_rects[2].right + 44
        arcade.pay_table(screen, pygame.Rect(x, 92, box.right - 34 - x, 510), self._table, f, rpg.here())
        rt = any(self.spinning) and getattr(self, "rt_shown", False)
        rpg.message_bar(screen, pygame.Rect(box.x + 30, 624, box.w - 60, 66), self.message, f["label"], (255, 214, 60) if rt else rpg.here())
        self.btn_start.text = "FREE SPIN" if self.free else "START"
        for i, b in enumerate(self.btn_bet):
            b.active = self.bet == i + 1
        self.btn_start.active = bool(self.bet or self.free) and not any(self.spinning) and not self.paying
        arcade.side_bar(screen, pygame.Rect(self.game.width - self.ox + 10, 14, self.ox - 20, 92), "BET", str(self.bet), f)
        self.draw_coins(screen, [("1 2 3", "bet / stop"), ("SPACE", "start / stop")])
        self.game.ui_manager.draw(screen)


# ------------------------------------------------------------------------------------------------- roulette
MONS = ("wynaut", "azurill", "skitty", "makuhita")
COLOURS = ("yellow", "green", "purple")
# the wheel's twelve slots clockwise from the top (as Emerald's wheel picture has them)
WHEEL = [("makuhita", "purple"), ("wynaut", "yellow"), ("azurill", "green"), ("skitty", "purple"),
         ("makuhita", "yellow"), ("wynaut", "green"), ("azurill", "purple"), ("skitty", "yellow"),
         ("makuhita", "green"), ("wynaut", "purple"), ("azurill", "yellow"), ("skitty", "green")]
BALLS = 6
HELPERS = {276: "Taillow", 285: "Shroomish"}   # (in your party: they sometimes knock a ball into another slot)


class Wheel:
    """A roulette wheel, without the screen. wager: coins a ball."""

    def __init__(self, wager=1, rng=None):
        self.wager = wager
        self.rng = rng or random.Random()
        self.taken = set()
        self.balls = 0

    def slots(self, bet):
        """The wheel's slots a bet covers: ("slot", i), ("mon", name) or ("colour", name)."""
        kind, v = bet
        if kind == "slot":
            return [v]
        return [i for i, (m, c) in enumerate(WHEEL) if (m if kind == "mon" else c) == v]

    def odds(self, bet):
        """What a win pays for each coin bet: 12 / the bet's empty slots (0: nothing left to win)."""
        free = [i for i in self.slots(bet) if i not in self.taken]
        return 12 // len(free) if free else 0

    def spin(self, bet, party_ids=()):
        """One ball for `bet`. Returns {"slot", "won", "pay", "helper", "cleared"}."""
        mult = self.odds(bet)
        empty = [i for i in range(12) if i not in self.taken]
        land = self.rng.choice(empty)
        helper = None
        mine = set(self.slots(bet))
        for pid, name in HELPERS.items():
            if land not in mine and pid in party_ids and len(self.taken) >= 2 and self.rng.random() < 0.15:
                land = self.rng.choice([i for i in empty if i in mine] or empty)
                helper = name
                break
        self.taken.add(land)
        self.balls += 1
        won = land in mine and mult > 0
        out = {"slot": land, "won": won, "pay": self.wager * mult if won else 0, "helper": helper, "cleared": False}
        if self.balls >= BALLS:
            self.taken, self.balls = set(), 0
            out["cleared"] = True
        return out


class RouletteState(_Machine):
    """One of the two roulette tables: Emerald's wheel and Pokemon, our board beside it."""

    def __init__(self, game, previous_state, background=None, wager=1, rng=None):
        super().__init__(game, previous_state, background)
        self.wheel = Wheel(wager, rng)
        self.bet = None
        self.message = f"This table bets {wager} coin{'s' if wager != 1 else ''} a ball. Pick a slot, a Pokémon or a colour."
        self.spin_t = 0
        self.landing = None
        self.angle = 0.0
        self.last = None
        self.paying = 0
        w = pic(game, "em_roulette", "wheel.png")
        self.wheel_img = None if w is None else pygame.transform.scale(w, (459, 459))   # (Emerald's 153 x 153, three times)
        def cut(name, size):   # (Emerald's own picture, its empty margin off, a whole number of times larger)
            img = pic(game, "em_roulette", name)
            if img is None:
                return None
            img = img.subsurface(img.get_bounding_rect())
            k = max(1, size // max(img.get_size()))
            return pygame.transform.scale(img, (img.get_width() * k, img.get_height() * k))
        self.ball = cut("ball.png", 26)
        self.heads = {m: cut(f"{m}_head.png", 56) for m in MONS}
        self.btn_spin = self.margin_button(122, 86, "SPIN", self.spin, accent=(60, 150, 80))
        self.buttons += [self.btn_spin]
        self.wheel_c = (self.ox + 272, 344)
        gx, gy, cw, ch = self.ox + 540, 122, 92, 86
        self.grid = {}
        for r, m in enumerate(MONS):
            self.grid[("mon", m)] = pygame.Rect(gx, gy + (r + 1) * ch, cw, ch)
            for c, col in enumerate(COLOURS):
                i = WHEEL.index((m, col))
                self.grid[("slot", i)] = pygame.Rect(gx + (c + 1) * cw, gy + (r + 1) * ch, cw, ch)
        for c, col in enumerate(COLOURS):
            self.grid[("colour", col)] = pygame.Rect(gx + (c + 1) * cw, gy, cw, ch)

    def nav_rects(self):
        """The board's squares, for the keyboard's and a controller's highlight."""
        return list(self.grid.values())

    def choose(self, bet):
        if self.spin_t or self.paying:
            return
        if self.wheel.odds(bet) == 0:
            self.message = "That's already taken on this wheel."
            return
        self.bet = bet
        self.message = f"Bet {self._name(bet)}: pays x{self.wheel.odds(bet)}. SPIN!"

    @staticmethod
    def _name(bet):
        kind, v = bet
        if kind == "slot":
            m, c = WHEEL[v]
            return f"{c.title()} {m.title()}"
        return v.title()

    def spin(self):
        if self.spin_t or self.paying:
            return
        if self.bet is None:
            self.message = "Pick a bet first."
            return
        if coins(self.story) < self.wheel.wager:
            self.message = "Not enough coins."
            return
        add_coins(self.story, -self.wheel.wager)
        ids = [int(getattr(p, "id", 0) or 0) for p in self.story.player_team if p]
        self.landing = self.wheel.spin(self.bet, ids)
        self.spin_t = FPS * 2

    def _land(self):
        out, self.landing = self.landing, None
        self.last = out
        m, c = WHEEL[out["slot"]]
        bits = []
        if out["helper"]:
            bits.append(f"The ball got stuck... {out['helper']} knocked it loose!")
        bits.append(f"It landed on {c.title()} {m.title()}.")
        bits.append(f"You won {out['pay']} coins!" if out["won"] else "No luck.")
        if out["cleared"]:
            bits.append("Six balls: the wheel is cleared.")
        self.message = " ".join(bits)
        self.paying = out["pay"]
        if self.bet and self.wheel.odds(self.bet) == 0:
            self.bet = None

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self.spin()
                elif e.key == pygame.K_ESCAPE:
                    self.leave()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for bet, rect in self.grid.items():
                    if rect.collidepoint(e.pos):
                        self.choose(bet)

    def update(self):
        if self.spin_t:
            self.spin_t -= 1
            self.angle = (self.angle + 9 * (self.spin_t / (FPS * 2) + 0.1)) % 360
            if not self.spin_t:
                self._land()
        elif self.paying:
            n = min(max(1, self.paying // 20), self.paying)
            add_coins(self.story, n)
            self.paying -= n

    def _slot_point(self, i, r):
        import math
        a = math.radians(-90 + 15 + 30 * i)
        return int(self.wheel_c[0] + r * math.cos(a)), int(self.wheel_c[1] + r * math.sin(a))

    def draw(self):
        import math
        screen = self.game.screen
        self.draw_frame(screen)
        f = self.game.assets.fonts
        accent, wager = rpg.here(), self.wheel.wager
        box = pygame.Rect(self.ox + 4, 6, self.game.width - 2 * self.ox - 8, self.game.height - 20)
        arcade.felt(screen, box)
        rpg.ribbon(screen, box.centerx, 34, f"ROULETTE: {wager} COIN{'S' if wager != 1 else ''} A BALL", f["button"], accent, min_w=420, h=50)
        pygame.draw.circle(screen, (0, 0, 0), (self.wheel_c[0] + 3, self.wheel_c[1] + 6), 236)
        pygame.draw.circle(screen, rpg.GOLD_DARK, self.wheel_c, 236)
        pygame.draw.circle(screen, rpg.GOLD, self.wheel_c, 235, 3)
        if self.wheel_img is not None:
            screen.blit(self.wheel_img, self.wheel_img.get_rect(center=self.wheel_c))
        ball = self.ball
        for i in self.wheel.taken:
            if ball is not None and not (self.landing and self.landing["slot"] == i and self.spin_t):
                screen.blit(ball, ball.get_rect(center=self._slot_point(i, 128)))
        if self.spin_t and ball is not None:
            a = math.radians(self.angle)
            screen.blit(ball, ball.get_rect(center=(int(self.wheel_c[0] + 190 * math.cos(a)), int(self.wheel_c[1] + 190 * math.sin(a)))))
        tint = {"yellow": (214, 168, 44), "green": (60, 156, 108), "purple": (142, 88, 164)}
        rects = list(self.grid.values())
        board = rects[0].unionall(rects[1:]).inflate(18, 18)
        rpg.gilded_frame(screen, board, accent)
        for bet, rect in self.grid.items():
            kind, v = bet
            col = tint[WHEEL[v][1]] if kind == "slot" else tint[v] if kind == "colour" else rpg.PARCHMENT
            free = self.wheel.odds(bet) > 0
            cell = rect.inflate(-6, -6)
            rpg.inset(screen, cell, fill=col if free else theme.mix(col, rpg.LEATHER_DARK, 0.7), line=rpg.GOLD_DARK)
            if kind != "colour":
                head = self.heads.get(WHEEL[v][0] if kind == "slot" else v)
                if head is not None:
                    head.set_alpha(255 if free else 110)
                    screen.blit(head, head.get_rect(center=(cell.centerx, cell.centery - (10 if kind == "mon" else 0))))
            else:
                rpg.ink_text(screen, v.upper(), f["caption"], cell.centerx, cell.y + 26, align="center")
            if kind != "slot":
                rpg.gold_text(screen, f"x{self.wheel.odds(bet)}", f["label"], cell.centerx, cell.bottom - 16, align="center", color=rpg.GOLD_LIGHT)
            if kind == "slot" and not free and ball is not None:
                screen.blit(ball, ball.get_rect(center=cell.center))
            if bet == self.bet:
                pygame.draw.rect(screen, (255, 255, 255), cell, 4, border_radius=6)
        for k in range(BALLS):   # (this wheel's six balls, the ones still to play bright)
            if ball is not None:
                b = ball.copy()
                b.set_alpha(255 if k >= self.wheel.balls else 60)
                screen.blit(b, b.get_rect(center=(board.centerx - 80 + k * 32, board.bottom + 22)))
        rpg.message_bar(screen, pygame.Rect(box.x + 40, 612, box.w - 80, 62), self.message, f["label"], accent)
        self.btn_spin.active = self.bet is not None and not self.spin_t and not self.paying
        arcade.side_bar(screen, pygame.Rect(self.game.width - self.ox + 10, 14, self.ox - 20, 92), "BET", self._name(self.bet) if self.bet else "-", f)
        self.draw_coins(screen, [("TAP", "pick a square"), ("SPACE", "spin")])
        self.game.ui_manager.draw(screen)


def machine(game, previous_state, background=None, tile=None):
    """Mauville's machines by where you walked up: the two roulette tables on the right (the left one 1 coin, the right
    3), the slot machines on the left (each its own luck by its place)."""
    if tile is not None and tile[0] >= 13:
        return RouletteState(game, previous_state, background, wager=1 if tile[0] < 17 else 3)
    luck = ((tile[0] * 7 + tile[1] * 3) % 6) if tile is not None else 2
    return EmeraldSlotsState(game, previous_state, background, luck=luck)
