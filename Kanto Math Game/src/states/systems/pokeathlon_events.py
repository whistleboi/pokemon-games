"""The Pokeathlon's events (HGSS; Johto gaps 12-14) - SoulSilver's own event art (assets/graphics/minigames/pokeathlon, from
kanto_handoff/johto_map_tools/j_athlon_rom.py), Bulbapedia's rules. AthlonState plays a course: its three events in a row,
then the results (src/world/pokeathlon.py). Your Pokemon's stars of the day decide how they do; they run as their walking
sprites (assets/graphics/dungeon/followers), as the DS draws its athletes.

HURDLE DASH (the DS's three lanes, seen from above, running up): your three run at once, one lane each; tap a lane (or
  1 / 2 / 3) to jump. Jumping just before a hurdle gives a boost (up to four); hitting one knocks it down and stops you a
  moment (a miss). Points: 11500 / the three finish times added up.
PENNANT CAPTURE (60 s, the DS's beach): one Pokemon at a time; tap where it should run. It picks up flags (nine at most) and
  brings them back to the start lane, where the next Pokemon takes over. Points: 3 a flag.
RELAY RUN (90 s, the DS's track): one Pokemon at a time runs; DASH (tap it, or SPACE) speeds it up but tires it faster; a
  tired Pokemon sweats and slows, and one too tired faints for a moment (a miss). SWITCH (or S) sends the next one out, and
  the one coming in rests. Rocks on the track slow it. Points: 10 a lap.
BLOCK SMASH (30 s, the DS's dojo): one Pokemon at a time smashes a stack of blocks: tap it (or SPACE); Power decides the hits
  a block takes. The crack (tap it, or C - Skill makes it bigger) breaks three at once and builds Tension: at three cracks the
  team's blue aura (a hit less a block), at six High Tension (red: two blocks a hit, no tiring, for 5 s). Hitting tires it
  (by Stamina); SWITCH (or S) to rest it. Points: a block each.
CIRCLE PUSH (six rounds, each shorter, the DS's stage): all twelve on the stage; tap one of yours (or 1 / 2 / 3), then where it
  goes. At a round's end each Pokemon in a circle scores its points (1; 2 and 3; 2, 3, 5; 3, 5, 5); Power pushes, pushing tires;
  pushed off the stage, it's back next round. Points: 3 a point.
GOAL ROLL (90 s, the DS's field): four goals, one in each corner; tap one of yours, then where it goes; tap the ball to dash at
  it (a Power Shot, by Skill and Power - it tires whoever it hits). A goal scores for the last to touch the ball (gold: 2) and
  costs the goal's team one; with 30 s left, Second wind: a second ball. Points: 60, 5 a goal, +10 / 20 / 40 for beating one /
  two / all three others.
SNOW THROW (60 s, the DS's snowfield): all twelve stand still; tap one of yours (or 1 / 2 / 3) to pack a snowball (tap again,
  bigger - three at most), then tap where it throws. Skill: quicker, straighter throws; Power: a hit tires more (and a bigger
  ball more again), Stamina holds out; too tired, it's knocked out a moment (a miss). Snowballs that meet break. Points: 3 a hit.
RING DROP (60 s, the DS's arena): one Pokemon a team on the ring at once; tap where to tackle (or the arrows), tap it (or SPACE)
  to jump on whoever's near. A tackle that lands: 1 point, a jump 2, and 10 more if it sends them off the ring; off the ring by
  itself: 10 off. Power pushes, a tired one flies further; Stamina holds out, Jump jumps harder. SWITCH (or S) only at your
  corner. Off the ring or switched, the next comes in at the corner, untouchable a moment. Points: 1.5 a point.
LAMP JUMP (60 s, the DS's forest): your three jump up into 29 lamps; tap one (or 1 / 2 / 3) to launch it, tap where it should
  go (Skill: how far it moves about in the air). Each lamp touched puts it out and scores 1 more than the last in that jump (5
  at most); every 8 s, 25 are lit again. Two of yours bumping: both stunned (a miss; Stamina: back sooner). Each team plays its
  own field. Points: a point each 3.5.
DISC CATCH (60 s, the DS's pier): all twelve on the pier; tap one of yours (or 1 / 2 / 3) to jump, tap where it goes. Discs fly
  in from the far end, faster and more of them later on; one caught in a jump scores the band it's caught over: 1, 2, 3 or 5 the nearer the
  front. Power shoves, off the pier into the water (a miss), back in 3 s. Points: 30 + 120 x score / (12.5 + score).
Every event's points stop at 200. The other teams play by the same rules, by their own stars. Team colours as the DS: you
red, then blue, green, yellow."""
import math
import os
import random
import time

import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils
from src.config import WHITE

ACCENT = (230, 120, 40)
INK = (40, 24, 10)
TEAM_COL = [(235, 80, 80), (90, 130, 240), (90, 200, 100), (240, 210, 70)]
CAP = 200
STEP = 1 / 30
ART_DIR = os.path.join("assets", "graphics", "minigames", "pokeathlon")
_ART = {}
DOWN, LEFT, RIGHT, UP = 0, 1, 2, 3   # (the follower sheets' rows)


def art(name, k=1.0):
    """One of the game's own Pokeathlon pictures, scaled k times (pixels kept sharp); None if it's missing."""
    key = (name, k)
    if key not in _ART:
        path = os.path.join(ART_DIR, name + ".png")
        img = None
        if os.path.isfile(path):
            img = pygame.image.load(path)
            img = img.convert_alpha() if pygame.display.get_surface() else img
            if k != 1.0:
                img = pygame.transform.scale(img, (max(1, round(img.get_width() * k)), max(1, round(img.get_height() * k))))
        _ART[key] = img
    return _ART[key]


def _blit_c(screen, img, x, y):
    """Draws img centred on x, its bottom at y."""
    if img is not None:
        screen.blit(img, (int(x - img.get_width() / 2), int(y - img.get_height())))


def _txt(screen, text, font, col, x, y):
    Utils.draw_text_outline(screen, text, font, col, x, y, outline_color=INK)


def _row(dx, dy):
    if abs(dx) > abs(dy):
        return RIGHT if dx > 0 else LEFT
    return DOWN if dy > 0 else UP


class _Event:
    """One event for four teams. teams[0] is yours. Fills points[team] and misses[team][mon] when done."""
    name = ""
    length = 60.0

    def __init__(self, run, rng):
        self.run, self.rng = run, rng
        self.st = run.stars   # [[{stat: stars} a Pokemon] a team]
        self.t, self.done = 0.0, False
        self.points = [0, 0, 0, 0]
        self.misses = [[False] * 3 for _ in range(4)]

    def step(self, dt):
        self.t += dt

    def autoplay(self):
        pass

    def tap(self, pos):
        pass

    def key(self, k):
        pass

    def score_text(self, ti):
        return str(self.points[ti])

    def raw(self, ti=0):
        """The event's own score (its record: seconds for the Hurdle Dash, else flags, blocks, points...)."""
        return float(self.score_text(ti).split()[0])

    def count(self, key, ti=0, n=1):
        """(the Data Cards) Something your team did: a dash, a jump, a tackle, a switch, a fall..."""
        if ti == 0:
            tally = self.run.__dict__.setdefault("tally", {})
            tally[key] = tally.get(key, 0) + n


# ---------------------------------------------------------------- Hurdle Dash
class HurdleDash(_Event):
    name, help = "HURDLE DASH", "Tap a lane (or 1, 2, 3) to jump. Jump just before a hurdle for a boost!"
    L, HURDLES = 100.0, [10.0 * k for k in range(1, 10)]
    S = 1.25                         # (the lane pictures' scale)
    PX = 34.0                        # (screen pixels a unit of the course)
    RUN_Y = 610                      # (where your runners stay on screen; the lanes scroll under them)
    TOP = 96

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.r = []
        for ti in range(4):
            for mi in range(3):
                s = self.st[ti][mi]
                self.r.append({"ti": ti, "mi": mi, "x": 0.0, "boost": 0, "air": 0.0, "from": None, "stun": 0.0, "time": None,
                               "v": 2.4 + 0.3 * s["speed"], "airtime": 0.35 + 0.06 * s["jump"], "win": 0.5 + 0.15 * s["skill"],
                               "aim": self._aim(s), "down": set()})

    def _aim(self, s):
        return self.rng.uniform(0.25, 0.9 + (5 - s["skill"]) * 0.45)

    def lanes(self):
        w = round(88 * self.S)
        return [pygame.Rect(170 + k * 150, self.TOP, w, 720 - self.TOP) for k in range(3)]

    def jump(self, r):
        if r["air"] <= 0 and r["stun"] <= 0 and r["time"] is None:
            r["air"], r["from"] = r["airtime"], r["x"]
            self.count("jump", r["ti"])

    def mine(self, k):
        return self.r[k]

    def tap(self, pos):
        for k, lane in enumerate(self.lanes()):
            if lane.collidepoint(pos):
                self.jump(self.mine(k))

    def key(self, k):
        if pygame.K_1 <= k <= pygame.K_3:
            self.jump(self.mine(k - pygame.K_1))

    def _next_h(self, x):
        return next((h for h in self.HURDLES if h > x), None)

    def autoplay(self):
        for k in range(3):
            r = self.mine(k)
            h = self._next_h(r["x"])
            if h is not None and 0.3 < h - r["x"] < 0.6:
                self.jump(r)

    def step(self, dt):
        super().step(dt)
        for r in self.r:
            if r["time"] is not None:
                continue
            if r["ti"] > 0:   # (the other teams jump by their Skill)
                h = self._next_h(r["x"])
                if h is not None and h - r["x"] < r["aim"]:
                    self.jump(r)
                    r["aim"] = self._aim(self.st[r["ti"]][r["mi"]])
            if r["stun"] > 0:
                r["stun"] -= dt
                continue
            x0 = r["x"]
            r["x"] += (r["v"] + 0.3 * r["boost"]) * dt
            if r["air"] > 0:
                r["air"] -= dt
            for h in self.HURDLES:
                if x0 < h <= r["x"]:
                    if r["air"] > 0:
                        if h - r["from"] <= r["win"]:
                            r["boost"] = min(4, r["boost"] + 1)
                    else:   # (a knocked-down hurdle: the boost is lost, a stumble)
                        r["boost"], r["stun"], r["x"] = 0, 1.5, h
                        r["down"].add(h)
                        self.misses[r["ti"]][r["mi"]] = True
            if r["x"] >= self.L:
                r["time"] = self.t
        if all(r["time"] is not None for r in self.r) or self.t >= 60:
            for r in self.r:
                if r["time"] is None:
                    r["time"] = 60 + (self.L - r["x"]) / r["v"]
            for ti in range(4):
                tot = sum(r["time"] for r in self.r if r["ti"] == ti)
                self.points[ti] = min(CAP, int(11500 / max(1.0, tot)))
            self.done = True

    def score_text(self, ti):
        tot = sum((r["time"] or 0) for r in self.r if r["ti"] == ti)
        return f"{tot:.1f} s  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        S = self.S
        tile = art("hurdle_lane1", S)
        clip = screen.get_clip()
        for k, lane in enumerate(self.lanes()):
            r = self.mine(k)
            pic = art(f"hurdle_lane{k + 1}", S)
            if pic is None:
                pygame.draw.rect(screen, (240, 140, 80), lane)
            else:
                screen.set_clip(lane)
                plain = pic.subsurface((0, 0, pic.get_width(), round(400 * S)))   # (the lane above its start line)
                start_y = self.RUN_Y + r["x"] * self.PX                         # (where the start line is now)
                ph = plain.get_height()
                y = start_y - round(410 * S)
                screen.blit(pic, (lane.x, y))                                    # (the start, its number)
                y -= ph
                while y + ph > self.TOP:
                    screen.blit(plain, (lane.x, y))
                    y -= ph
                screen.set_clip(clip)
            cx = lane.x + round(48 * S)
            gy = self.RUN_Y - (self.L - r["x"]) * self.PX                       # (the goal)
            if self.TOP < gy < 720:
                strip = art("hurdle_start", S)
                if strip is not None:
                    screen.blit(strip, (lane.x + round(20 * S), gy - strip.get_height() // 2),
                                (0, 0, round(56 * S), strip.get_height()))
                _txt(screen, "GOAL", f["label"], WHITE, cx, gy - 26)
            for h in self.HURDLES:
                hy = self.RUN_Y - (h - r["x"]) * self.PX
                if self.TOP - 20 < hy < 740:
                    _blit_c(screen, art("hurdle_hurdle_down" if h in r["down"] else "hurdle_hurdle", S), cx, hy + 8)
            # your runner: running up, bigger in the air, a shadow under it
            lift = math.sin(math.pi * max(0.0, r["air"]) / r["airtime"]) if r["air"] > 0 else 0.0
            if r["boost"]:
                _blit_c(screen, art(f"hurdle_boost{r['boost']}", S), cx, self.RUN_Y + 34)
            pygame.draw.ellipse(screen, (120, 60, 30), (cx - 18, self.RUN_Y - 6, 36, 12))
            img = run.walker(0, k, UP, 64 * (1 + 0.35 * lift), moving=r["stun"] <= 0 and r["time"] is None)
            _blit_c(screen, img, cx, self.RUN_Y - 22 * lift)
            if r["stun"] > 0:
                _blit_c(screen, art("hurdle_crash", S), cx, self.RUN_Y - 40)
            if r["time"] is not None:
                _txt(screen, f"{r['time']:.1f} s", f["label"], WHITE, cx, self.RUN_Y + 40)
        # the other teams: how far along each runner is
        x0, x1 = 720, 1230
        _txt(screen, "THE RACE", f["label"], WHITE, (x0 + x1) // 2, 130)
        for ti in range(4):
            y = 180 + ti * 120
            _blit_c(screen, art(f"hurdle_ring{ti + 1}", 2.0), x0 + 20, y + 10)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], x0 + 130, y - 22)
            for mi in range(3):
                rr = self.r[ti * 3 + mi]
                ly = y + 8 + mi * 26
                pygame.draw.line(screen, (90, 90, 110), (x0 + 50, ly), (x1, ly), 2)
                px = x0 + 50 + min(rr["x"], self.L) / self.L * (x1 - x0 - 70)
                _blit_c(screen, run.walker(ti, mi, RIGHT, 30, moving=rr["time"] is None), px, ly + 6)


# ---------------------------------------------------------------- Pennant Capture
class PennantCapture(_Event):
    name, help = "PENNANT CAPTURE", "Tap where to run. Grab flags (nine at most) and bring them back to the start lane!"
    length = 60.0
    S, OX, OY = 1.2, 333, 100                     # (the beach picture's scale and place)

    @classmethod
    def at(cls, x, y):
        """A point of the beach picture, on the screen."""
        return cls.OX + x * cls.S, cls.OY + y * cls.S

    def __init__(self, run, rng):
        super().__init__(run, rng)
        a, b = self.at(144, 112), self.at(382, 410)
        self.FIELD = pygame.Rect(round(a[0]), round(a[1]), round(b[0] - a[0]), round(b[1] - a[1]) + round(100 * self.S))
        z0, z1 = self.at(196, 440), self.at(316, 510)
        self.ZONE = pygame.Rect(round(z0[0]), round(z0[1]), round(z1[0] - z0[0]), round(z1[1] - z0[1]))
        self.SPOTS = [self.at(x, y) for y in (140, 205, 270, 335, 395) for x in (172, 263, 354)]
        self.flags = {i: 0.0 for i in range(len(self.SPOTS))}   # (spot: seconds till it's back; 0 = there)
        self.active, self.carry, self.got = 0, 0, 0
        self.pos = list(self.ZONE.center)
        self.target = None
        self.face = UP
        self.pops = []
        self.ai = [0.0] * 4
        self.rate = [0.0] + [0.30 + 0.07 * sum(s["speed"] + s["skill"] for s in self.st[ti]) / 6 for ti in range(1, 4)]
        self.rate = [r * self.rng.uniform(0.85, 1.15) for r in self.rate]

    def speed(self):
        s = self.st[0][self.active]
        return 26 + 6.5 * s["speed"]

    def tap(self, pos):
        if self.FIELD.collidepoint(pos):
            self.target = list(pos)

    def autoplay(self):
        here = [self.SPOTS[i] for i, w in self.flags.items() if w <= 0]
        if self.carry < 9 and here and not (self.carry >= 4 and self.length - self.t < 12):
            self.target = list(min(here, key=lambda p: (p[0] - self.pos[0]) ** 2 + (p[1] - self.pos[1]) ** 2))
        else:
            self.target = list(self.ZONE.center)

    def step(self, dt):
        super().step(dt)
        for i in self.flags:
            if self.flags[i] > 0:
                self.flags[i] = max(0.0, self.flags[i] - dt)
        self.pops = [(x, y, w - dt) for x, y, w in self.pops if w > dt]
        if self.target:
            dx, dy = self.target[0] - self.pos[0], self.target[1] - self.pos[1]
            d = math.hypot(dx, dy)
            go = min(d, self.speed() * dt)
            if d > 0.5:
                self.face = _row(dx, dy)
            if d > 0:
                self.pos[0] += dx / d * go
                self.pos[1] += dy / d * go
        for i, (sx, sy) in enumerate(self.SPOTS):
            if self.flags[i] <= 0 and self.carry < 9 and math.hypot(sx - self.pos[0], sy - self.pos[1]) < 16:
                self.carry += 1
                self.flags[i] = 2.5
                self.pops.append((sx, sy, 0.6))
        if self.carry and self.ZONE.collidepoint(self.pos):   # (flags in; the next Pokemon takes over)
            self.got += self.carry
            self.carry = 0
            self.active = (self.active + 1) % 3
            self.target = None
        for ti in range(1, 4):
            self.ai[ti] += self.rate[ti] * dt
        if self.t >= self.length:
            self.got += self.carry if self.ZONE.collidepoint(self.pos) else 0
            self.ai[0] = self.got
            self.points = [min(CAP, int(self.ai[ti]) * 3) for ti in range(4)]
            self.done = True

    def score_text(self, ti):
        return f"{int(self.ai[ti] if ti else self.got)} flags  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        field = art("pennant_field", self.S)
        if field is not None:
            screen.blit(field, (self.OX, self.OY))
        else:
            pygame.draw.rect(screen, (230, 200, 140), self.FIELD)
        _blit_c(screen, art("pennant_zone1", 3.0), self.ZONE.centerx, self.ZONE.centery + 14)
        flag = art("pennant_flag", 2.5)
        for i, (sx, sy) in enumerate(self.SPOTS):
            if self.flags[i] <= 0:
                _blit_c(screen, flag, sx + 6, sy + 6)
        for x, y, _w in self.pops:
            _blit_c(screen, art("pennant_flag_pop", 2.0), x, y - 10)
        moving = self.target is not None and math.hypot(self.target[0] - self.pos[0], self.target[1] - self.pos[1]) > 1
        _blit_c(screen, run.walker(0, self.active, self.face, 56, moving=moving), self.pos[0], self.pos[1] + 10)
        _txt(screen, f"{self.carry}/9", f["label"], WHITE, self.pos[0], self.pos[1] + 26)
        # waiting their turn, beside the start lane
        bench = [k for k in range(3) if k != self.active]
        for j, k in enumerate(bench):
            _blit_c(screen, run.walker(0, k, UP, 44, moving=False), self.ZONE.x - 60 - j * 50 if j == 0 else self.ZONE.right + 60,
                    self.ZONE.bottom)
        # the other teams' flags
        x0 = 990
        _txt(screen, "FLAGS", f["label"], WHITE, x0 + 110, 130)
        for ti in range(4):
            y = 190 + ti * 90
            _blit_c(screen, art(f"pennant_zone{ti + 1}", 2.0), x0 + 20, y + 10)
            n = int(self.ai[ti]) if ti else self.got
            _txt(screen, f"{run.teams[ti]['name']}", f["label"], TEAM_COL[ti], x0 + 130, y - 14)
            _txt(screen, f"{n}", f["button"], WHITE, x0 + 130, y + 20)


# ---------------------------------------------------------------- Relay Run
class RelayRun(_Event):
    name, help = "RELAY RUN", "DASH (tap your runner, or SPACE) to speed up; SWITCH (or S) before it tires out!"
    length = 90.0
    ROCKS = [(0.28, 0.33), (0.70, 0.75)]
    S, TY, ME_X = 1.25, 150, 470                 # (the track picture's scale, its top, where your runner stays)

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.tm = [{"a": 0, "fat": [0.0, 0.0, 0.0], "laps": 0.0, "faint": 0.0, "hand": 0.0, "dash": 0.0,
                    "want": self.rng.uniform(45, 70)} for _ in range(4)]
        self.btn_dash = pygame.Rect(430, 600, 200, 64)
        self.btn_switch = pygame.Rect(680, 600, 200, 64)

    def lap_px(self):
        return 512 * self.S

    def lane_y(self, ti):
        return self.TY + round((52 + ti * 36) * self.S)

    def runner_pos(self, ti):
        return self.ME_X + (self.tm[ti]["laps"] - self.tm[0]["laps"]) * self.lap_px(), self.lane_y(ti)

    def dash(self, ti=0):
        t = self.tm[ti]
        if t["faint"] <= 0 and t["hand"] <= 0:
            t["dash"] = 1.0
            self.count("dash", ti)

    def switch(self, ti=0):
        t = self.tm[ti]
        if t["faint"] <= 0 and t["hand"] <= 0:
            t["fat"][t["a"]] = 0.0
            t["a"] = (t["a"] + 1) % 3
            t["hand"] = 0.6
            self.count("switch", ti)

    def tap(self, pos):
        if self.btn_switch.collidepoint(pos):
            return self.switch()
        x, y = self.runner_pos(0)
        if self.btn_dash.collidepoint(pos) or math.hypot(pos[0] - x, pos[1] - y + 30) < 60:
            self.dash()

    def key(self, k):
        if k == pygame.K_SPACE:
            self.dash()
        elif k == pygame.K_s:
            self.switch()

    def autoplay(self):
        t = self.tm[0]
        if t["fat"][t["a"]] >= 58:
            self.switch()
        elif t["fat"][t["a"]] < 40:
            self.dash()

    def step(self, dt):
        super().step(dt)
        for ti, t in enumerate(self.tm):
            if ti > 0:   # (the others: dash while fresh, switch when tired - by Skill)
                if t["fat"][t["a"]] >= t["want"]:
                    self.switch(ti)
                    t["want"] = self.rng.uniform(40 + 5 * self.st[ti][t["a"]]["skill"], 75)
                elif t["fat"][t["a"]] < 35 and self.rng.random() < 0.05:
                    self.dash(ti)
            if t["hand"] > 0:
                t["hand"] -= dt
                continue
            if t["faint"] > 0:
                t["faint"] -= dt
                continue
            s = self.st[ti][t["a"]]
            rate = 0.1 + 0.02 * s["speed"]
            if t["dash"] > 0:
                rate *= 1.25 + 0.04 * s["skill"]
                t["dash"] -= dt
            f = t["fat"][t["a"]]
            if f >= 60:
                rate *= 0.6
            frac = t["laps"] % 1.0
            if any(a <= frac < b for a, b in self.ROCKS):
                rate *= 0.6
            t["laps"] += rate * dt
            t["fat"][t["a"]] = f + (6 + (10 if t["dash"] > 0 else 0)) * (1.3 - 0.1 * s["stamina"]) * dt
            if t["fat"][t["a"]] >= 100:   # (too tired: it faints for a moment - a miss)
                t["faint"], t["fat"][t["a"]] = 3.0, 70.0
                self.misses[ti][t["a"]] = True
        if self.t >= self.length:
            self.points = [min(CAP, int(t["laps"] * 10)) for t in self.tm]
            self.done = True

    def score_text(self, ti):
        return f"{self.tm[ti]['laps']:.1f} laps  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        W = screen.get_width()
        track = art("relay_track", self.S)
        lp = self.lap_px()
        me = self.tm[0]["laps"]
        if track is not None:   # (one lap a picture, its checkered line the start; it scrolls with your runner)
            x = self.ME_X - (me % 1.0) * lp - round(92 * self.S)
            while x > 0:
                x -= track.get_width()
            while x < W:
                screen.blit(track, (round(x), self.TY))
                x += track.get_width()
        else:
            pygame.draw.rect(screen, (220, 110, 80), (0, self.TY, W, 240))
        rock = art("relay_rock", 1.25)
        for a, b in self.ROCKS:   # (one rough patch a lane, where the rocks slow every runner)
            for n in range(int(me) - 1, int(me) + 3):
                rx = self.ME_X + (n + (a + b) / 2 - me) * lp
                if -40 < rx < W + 40:
                    for ti in range(4):
                        _blit_c(screen, rock, rx, self.lane_y(ti) + 12)
        for ti in range(3, -1, -1):
            x, y = self.runner_pos(ti)
            t = self.tm[ti]
            edge = None
            if x < 30:
                x, edge = 30, "<"
            elif x > W - 30:
                x, edge = W - 30, ">"
            _blit_c(screen, art(f"relay_oval{ti + 1}", 1.5), x, y + 6)
            if t["dash"] > 0 and t["faint"] <= 0:
                _blit_c(screen, art(f"relay_dash{1 + int(self.t * 10) % 3}", 1.5), x - 44, y)
            _blit_c(screen, run.walker(ti, t["a"], RIGHT, 52 if ti == 0 else 40, moving=t["faint"] <= 0 and t["hand"] <= 0), x, y)
            if t["faint"] > 0:
                _blit_c(screen, art("relay_dizzy", 2.0), x, y - 46)
            elif t["fat"][t["a"]] >= 60:
                _blit_c(screen, art(f"relay_sweat{1 + int(self.t * 6) % 3}", 2.0), x, y - 44)
            if edge:
                _txt(screen, edge, f["button"], TEAM_COL[ti], x, y - 50)
        # your three: who's out, how tired
        t = self.tm[0]
        for k in range(3):
            fx, fy = 120 + k * 280, 470
            _blit_c(screen, run.walker(0, k, DOWN, 48, moving=False), fx - 40, fy + 30)
            pygame.draw.rect(screen, (60, 60, 70), (fx, fy, 180, 16), border_radius=6)
            fat = min(100, t["fat"][k])
            pygame.draw.rect(screen, (230, 80, 60) if fat >= 60 else (240, 200, 80), (fx, fy, int(1.8 * fat), 16), border_radius=6)
            if k == t["a"]:
                pygame.draw.rect(screen, WHITE, (fx - 70, fy - 20, 260, 66), 2, border_radius=8)
        laps = art("relay_laps", 1.5)
        if laps is not None:
            screen.blit(laps, (W - 300, 110))
        _txt(screen, f"{me:.1f}", f["button"], WHITE, W - 110, 128)
        pygame.draw.rect(screen, ACCENT, self.btn_dash, border_radius=10)
        _txt(screen, "DASH", f["button"], WHITE, self.btn_dash.centerx, self.btn_dash.centery)
        ok = t["faint"] <= 0 and t["hand"] <= 0
        sw = art("relay_switch" if ok else "relay_switch_off", 3.2)
        if sw is not None:
            screen.blit(sw, sw.get_rect(center=self.btn_switch.center))
        else:
            pygame.draw.rect(screen, ACCENT, self.btn_switch, border_radius=10)
            _txt(screen, "SWITCH", f["button"], WHITE, self.btn_switch.centerx, self.btn_switch.centery)


# ---------------------------------------------------------------- Block Smash
class BlockSmash(_Event):
    name, help = "BLOCK SMASH", "Tap the blocks (or SPACE) to smash! Hit the crack (or C) for more; SWITCH (or S) when tired."
    length = 30.0
    S, OX, OY = 2.2, 120, 110                     # (the dojo picture's scale and place)

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.tm = [{"a": 0, "fat": [0.0, 0.0, 0.0], "faint": 0.0, "hand": 0.0, "blocks": 0, "hits": 0, "tension": 0,
                    "high": 0.0, "cd": 0.0, "want": self.rng.uniform(55, 80)} for _ in range(4)]
        self.crack = self._new_crack()
        self.fx = []                                  # (what flies off a hit: (sprite, x, y, seconds))
        self.stack = pygame.Rect(self.OX + round(78 * self.S), self.OY + round(70 * self.S), round(100 * self.S), round(90 * self.S))
        self.btn_switch = pygame.Rect(700, 610, 200, 64)

    def _new_crack(self):
        return self.rng.uniform(0.2, 0.8), self.rng.uniform(0.3, 0.7)

    def top_block(self):
        """The top block's rect on the screen (the stack goes up from the dojo floor)."""
        blk = art("block_block", self.S)
        w, h = (blk.get_width(), blk.get_height()) if blk is not None else (140, 70)
        left = 10 - self.tm[0]["blocks"] % 10
        bottom = self.stack.bottom - (left - 1) * round(9 * self.S)
        return pygame.Rect(self.stack.centerx - w // 2, bottom - h, w, h)

    def crack_pos(self):
        r = self.top_block()
        return r.x + r.w * (0.2 + 0.6 * self.crack[0]), r.y + r.h * (0.25 + 0.4 * self.crack[1])

    def need(self, ti):
        """Hits a block takes: by Power (six at one star, two at five), one less with the team's Tension."""
        t = self.tm[ti]
        return max(1, 7 - self.st[ti][t["a"]]["power"] - (1 if t["tension"] >= 3 else 0))

    def ready(self, ti):
        t = self.tm[ti]
        return t["faint"] <= 0 and t["hand"] <= 0

    def hit(self, ti, crack=False):
        t = self.tm[ti]
        if not self.ready(ti):
            return
        s = self.st[ti][t["a"]]
        n = 0
        if t["high"] > 0:                             # (High Tension: blocks go two at a time)
            n = 2
        elif crack:
            n, t["tension"] = 3, t["tension"] + 1
            t["hits"] = 0
            if t["tension"] >= 6:
                t["high"] = 5.0
        else:
            t["hits"] += 1
            if t["hits"] >= self.need(ti):
                n, t["hits"] = 1, 0
        t["blocks"] += n
        if t["high"] <= 0:
            t["fat"][t["a"]] += 3.0 * (1.3 - 0.1 * s["stamina"])
        if t["fat"][t["a"]] >= 100:                   # (too tired: it faints a moment - a miss)
            t["faint"], t["fat"][t["a"]], t["tension"] = 3.0, 70.0, 0
            self.misses[ti][t["a"]] = True
        if ti == 0:
            x, y = self.crack_pos() if crack else (self.stack.centerx + self.rng.uniform(-40, 40), self.stack.y + 30)
            self.fx.append(("block_fist" if crack else "block_hit", x, y, 0.25))
            if n:
                self.fx.append(("block_puff", self.stack.centerx, self.stack.y + 40, 0.35))
                self.fx.append(("block_bits1", self.stack.x - 10, self.stack.y + 50, 0.4))
                self.fx.append(("block_bits2", self.stack.right + 10, self.stack.y + 60, 0.4))
            if crack or n:
                self.crack = self._new_crack()

    def crack_r(self):
        return 14 + 5 * self.st[0][self.tm[0]["a"]]["skill"]   # (Skill: a bigger crack to hit)

    def switch(self, ti=0):
        t = self.tm[ti]
        if self.ready(ti):
            t["a"], t["hand"], t["hits"] = (t["a"] + 1) % 3, 0.5, 0
            self.count("switch", ti)
            if t["high"] > 0:
                t["high"] = 0.0
                t["tension"] = 0

    def tap(self, pos):
        if self.btn_switch.collidepoint(pos):
            return self.switch()
        cx, cy = self.crack_pos()
        if math.hypot(pos[0] - cx, pos[1] - cy) < self.crack_r():
            return self.hit(0, crack=True)
        if self.top_block().union(self.stack).inflate(40, 40).collidepoint(pos):
            self.hit(0)

    def key(self, k):
        if k == pygame.K_SPACE:
            self.hit(0)
        elif k == pygame.K_c:   # (aiming for the crack: Skill decides if it lands)
            self.hit(0, crack=self.rng.random() < 0.3 + 0.1 * self.st[0][self.tm[0]["a"]]["skill"])
        elif k == pygame.K_s:
            self.switch()

    def autoplay(self):
        self.auto = True
        t = self.tm[0]
        if t["fat"][t["a"]] >= 75 and t["high"] <= 0:
            self.switch()

    def step(self, dt):
        super().step(dt)
        self.fx = [(n, x, y, w - dt) for n, x, y, w in self.fx if w > dt]
        for ti, t in enumerate(self.tm):
            for k in range(3):
                if k != t["a"]:
                    t["fat"][k] = max(0.0, t["fat"][k] - 18 * dt)   # (the ones waiting rest)
            if t["hand"] > 0:
                t["hand"] -= dt
            if t["faint"] > 0:
                t["faint"] -= dt
            if t["high"] > 0:
                t["high"] -= dt
                if t["high"] <= 0:                    # (High Tension wears off: worn out)
                    t["tension"], t["fat"][t["a"]] = 0, 90.0
            # (the others - and yours on autoplay - hit about five times a second, the crack by Skill)
            auto = ti > 0 or getattr(self, "auto", False)
            if auto and self.ready(ti):
                t["cd"] -= dt
                if t["cd"] <= 0:
                    t["cd"] = self.rng.uniform(0.16, 0.24)
                    sk = self.st[ti][t["a"]]["skill"]
                    self.hit(ti, crack=self.rng.random() < 0.02 + 0.012 * sk)
                if ti > 0 and t["fat"][t["a"]] >= t["want"] and t["high"] <= 0:
                    self.switch(ti)
                    t["want"] = self.rng.uniform(55, 85)
        if self.t >= self.length:
            self.points = [min(CAP, t["blocks"]) for t in self.tm]
            self.done = True

    def score_text(self, ti):
        return f"{self.tm[ti]['blocks']} blocks  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        S = self.S
        dojo = art("block_dojo", S)
        if dojo is not None:
            screen.blit(dojo, (self.OX, self.OY))
        t = self.tm[0]
        # the stack: ten blocks, the top one cracking as it's hit
        blk = art("block_block", S)
        left = 10 - t["blocks"] % 10
        top = self.stack.bottom
        for k in range(left):
            img = blk
            if k == left - 1:
                stage = t["hits"] / max(1, self.need(0))
                img = art("block_crack2", S) if stage >= 0.66 else art("block_crack1", S) if stage >= 0.33 else blk
            _blit_c(screen, img, self.stack.centerx, top - k * round(9 * S))
        cx, cy = self.crack_pos()
        _blit_c(screen, art("block_crack", S * 1.6), cx, cy + 8)
        pygame.draw.circle(screen, (90, 170, 255), (int(cx), int(cy)), self.crack_r(), 2)
        # who's smashing: the aura of Tension behind it
        px, py = self.stack.centerx, self.stack.bottom + 150
        if t["high"] > 0 or t["tension"] >= 3:
            c = "red" if t["high"] > 0 else "blue"
            _blit_c(screen, art(f"block_aura_{c}{1 + int(self.t * 8) % 2}", S), px, py + 10)
        _blit_c(screen, run.walker(0, t["a"], UP, 84, moving=self.ready(0)), px, py)
        if t["faint"] > 0:
            _blit_c(screen, art("block_dizzy", 2.5), px, py - 80)
        elif t["fat"][t["a"]] >= 60 and t["high"] <= 0:
            _blit_c(screen, art(f"block_sweat{1 + int(self.t * 6) % 3}", 2.5), px, py - 76)
        for n, x, y, _w in self.fx:
            _blit_c(screen, art(n, 2.5), x, y)
        # your three, how tired
        for k in range(3):
            fx, fy = 760, 440 + k * 52
            _blit_c(screen, run.walker(0, k, DOWN, 40, moving=False), fx - 30, fy + 24)
            pygame.draw.rect(screen, (60, 60, 70), (fx, fy, 160, 14), border_radius=6)
            fat = min(100, t["fat"][k])
            pygame.draw.rect(screen, (230, 80, 60) if fat >= 60 else (240, 200, 80), (fx, fy, int(1.6 * fat), 14), border_radius=6)
            if k == t["a"]:
                pygame.draw.rect(screen, WHITE, (fx - 60, fy - 14, 236, 46), 2, border_radius=8)
        sw = art("block_switch_on" if t["fat"][t["a"]] >= 75 and int(self.t * 4) % 2 else
                 "block_switch" if self.ready(0) else "block_switch_off", 3.2)
        if sw is not None:
            screen.blit(sw, sw.get_rect(center=self.btn_switch.center))
        # the teams' blocks
        x0 = 980
        _txt(screen, "BLOCKS", f["label"], WHITE, x0 + 110, 130)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"block_team{ti + 1}", 2.0), x0 + 10, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], x0 + 130, y - 12)
            _txt(screen, str(self.tm[ti]["blocks"]), f["button"], WHITE, x0 + 130, y + 20)


# ---------------------------------------------------------------- Circle Push
class _Field:
    """(Circle Push, Goal Roll) twelve Pokemon on one field at once: yours are steered by tapping one, then where to go."""
    R = 20                                          # (a Pokemon's size on the field, for pushing)

    def bodies_init(self, spots):
        self.b = []
        for ti in range(4):
            for mi in range(3):
                x, y = spots[ti][mi]
                self.b.append({"ti": ti, "mi": mi, "x": x, "y": y, "tx": x, "ty": y, "fat": 0.0, "faint": 0.0, "face": DOWN,
                               "home": (x, y), "out": False, "dash": 0.0, "cd": 0.0})
        self.sel = 0

    def mine(self, mi):
        return self.b[mi]

    def pick_or_send(self, pos):
        for k in range(3):
            m = self.mine(k)
            if not m["out"] and math.hypot(pos[0] - m["x"], pos[1] - m["y"] + 20) < 30:
                self.sel = k
                return None
        m = self.mine(self.sel)
        m["tx"], m["ty"] = pos
        return m

    def key(self, k):
        if pygame.K_1 <= k <= pygame.K_3:
            self.sel = k - pygame.K_1

    def move(self, dt, speed_of):
        for m in self.b:
            if m["faint"] > 0:
                m["faint"] -= dt
                continue
            if m["out"]:
                continue
            dx, dy = m["tx"] - m["x"], m["ty"] - m["y"]
            d = math.hypot(dx, dy)
            v = speed_of(m) * dt
            if d > 1:
                m["face"] = _row(dx, dy)
                go = min(d, v)
                m["x"] += dx / d * go
                m["y"] += dy / d * go
            else:
                m["fat"] = max(0.0, m["fat"] - 12 * dt)   # (standing still: it gets its breath back)

    def push(self, dt, k_fat):
        """Two Pokemon too close push apart: the stronger (Power) moves the other more; pushing tires (once a moment, however
        many it's pushing)."""
        bs = [m for m in self.b if not m["out"]]
        touched = []
        for i in range(len(bs)):
            for j in range(i + 1, len(bs)):
                a, c = bs[i], bs[j]
                dx, dy = c["x"] - a["x"], c["y"] - a["y"]
                d = math.hypot(dx, dy) or 0.01
                lap = 2 * self.R - d
                if lap <= 0:
                    continue
                pa_, pc = self.st[a["ti"]][a["mi"]]["power"], self.st[c["ti"]][c["mi"]]["power"]
                if a["faint"] > 0:
                    pa_ = 0.5
                if c["faint"] > 0:
                    pc = 0.5
                wa, wc = pc / (pa_ + pc), pa_ / (pa_ + pc)   # (each moves by the other's share)
                a["x"] -= dx / d * lap * wa
                a["y"] -= dy / d * lap * wa
                c["x"] += dx / d * lap * wc
                c["y"] += dy / d * lap * wc
                for m in (a, c):
                    if all(m is not t for t in touched):
                        touched.append(m)
        for m in touched:
            s = self.st[m["ti"]][m["mi"]]
            m["fat"] += k_fat * (1.3 - 0.1 * s["stamina"]) * dt
            if m["fat"] >= 100 and m["faint"] <= 0:
                m["faint"], m["fat"] = 2.0, 60.0
                self.misses[m["ti"]][m["mi"]] = True

    def draw_bodies(self, screen, run, size, extra=None):
        for m in sorted(self.b, key=lambda m: m["y"]):
            if m["out"]:
                continue
            x, y = m["x"], m["y"]
            pygame.draw.ellipse(screen, TEAM_COL[m["ti"]], (x - 22, y - 7, 44, 14), 3)
            if m["ti"] == 0 and m["mi"] == self.sel:
                pygame.draw.ellipse(screen, WHITE, (x - 26, y - 9, 52, 18), 2)
            moving = m["faint"] <= 0 and math.hypot(m["tx"] - x, m["ty"] - y) > 1
            _blit_c(screen, run.walker(m["ti"], m["mi"], m["face"], size, moving=moving), x, y + 4)
            if extra:
                extra(m, x, y)


class CirclePush(_Field, _Event):
    name, help = "CIRCLE PUSH", "Tap one of yours (or 1, 2, 3), then where it should go. Stay in the circles, push the others out!"
    S, OX, OY = 2.6, 307, 96                        # (the stage picture's scale and place)
    ROUNDS = [(12.0, [1]), (11.0, [2, 3]), (10.0, [2, 3]), (9.0, [2, 3, 5]), (8.0, [3, 5, 5]), (7.0, [3, 5, 5])]
    SIZE = {1: 146, 2: 83, 3: 62, 5: 42}           # (a circle's radius, by its points: its own picture's, scaled)
    length = sum(r[0] for r in ROUNDS)

    def at(self, x, y):
        return self.OX + x * self.S, self.OY + y * self.S

    def __init__(self, run, rng):
        super().__init__(run, rng)
        a, b = self.at(30, 26), self.at(226, 166)
        self.STAGE = pygame.Rect(round(a[0]), round(a[1]), round(b[0] - a[0]), round(b[1] - a[1]))   # (off this, you fall)
        c = self.STAGE
        corners = [(c.x + 60, c.y + 60), (c.right - 60, c.y + 60), (c.x + 60, c.bottom - 60), (c.right - 60, c.bottom - 60)]
        self.bodies_init([[(cx + dx, cy + dy) for dx, dy in ((-24, 0), (24, 0), (0, 30))] for cx, cy in corners])
        self.rnd, self.rt = 0, 0.0
        self.got = [0, 0, 0, 0]
        self.flash = []                              # (who scored at the round's end: (x, y, points, seconds))
        self.new_round()

    def new_round(self):
        _len, pts = self.ROUNDS[self.rnd]
        self.circles = []
        for p in pts:
            r = self.SIZE[p]
            for _try in range(40):
                x = self.rng.uniform(self.STAGE.x + r + 10, self.STAGE.right - r - 10)
                y = self.rng.uniform(self.STAGE.y + r + 10, self.STAGE.bottom - r - 10)
                if all(math.hypot(x - cx, y - cy) > r + cr + 8 for cx, cy, cr, _p in self.circles):
                    break
            self.circles.append((x, y, r, p))
        for m in self.b:
            if m["out"]:                              # (back on the stage at its corner)
                m["out"] = False
                m["x"], m["y"] = m["home"]
                m["tx"], m["ty"] = m["home"]
            if m["ti"] > 0:
                self._ai_target(m)

    def _ai_target(self, m):
        """The others head for a circle: the best ones most, by Skill."""
        sk = self.st[m["ti"]][m["mi"]]["skill"]
        ws = [p * (1 + 0.3 * sk) if p == max(c[3] for c in self.circles) else p for *_xy, p in self.circles]
        x, y, r, _p = self.rng.choices(self.circles, weights=ws)[0]
        a = self.rng.uniform(0, 2 * math.pi)
        d = self.rng.uniform(0, r * 0.5)
        m["tx"], m["ty"] = x + math.cos(a) * d, y + math.sin(a) * d

    def speed_of(self, m):
        s = self.st[m["ti"]][m["mi"]]
        v = 70 + 14 * s["speed"]
        return v * (0.6 if m["fat"] >= 60 else 1.0)

    def tap(self, pos):
        self.pick_or_send(pos)

    def autoplay(self):
        best = sorted(self.circles, key=lambda c: -c[3])
        for k in range(3):
            x, y, r, _p = best[k % len(best)]
            m = self.mine(k)
            if math.hypot(m["tx"] - x, m["ty"] - y) > r * 0.6:
                m["tx"], m["ty"] = x + (k - 1) * r * 0.35, y

    def score_round(self):
        for m in self.b:
            if m["out"]:
                continue
            inside = [p for x, y, r, p in self.circles if math.hypot(m["x"] - x, m["y"] - y) <= r]
            if inside:
                self.got[m["ti"]] += max(inside)
                self.flash.append((m["x"], m["y"] - 60, max(inside), 1.0))

    def step(self, dt):
        super().step(dt)
        self.rt += dt
        self.flash = [(x, y, p, w - dt) for x, y, p, w in self.flash if w > dt]
        self.move(dt, self.speed_of)
        self.push(dt, 12)
        for m in self.b:
            if not m["out"] and not self.STAGE.collidepoint(m["x"], m["y"]):   # (pushed off: back next round - a miss)
                m["out"] = True
                self.misses[m["ti"]][m["mi"]] = True
                self.count("fall", m["ti"])
            if m["ti"] > 0 and not m["out"] and self.rng.random() < 0.01:
                self._ai_target(m)
        if self.rt >= self.ROUNDS[self.rnd][0]:
            self.score_round()
            self.rnd, self.rt = self.rnd + 1, 0.0
            if self.rnd < len(self.ROUNDS):
                self.new_round()
            else:
                self.points = [min(CAP, g * 3) for g in self.got]
                self.done = True

    def score_text(self, ti):
        return f"{self.got[ti]} points  -  {self.points[ti]}"

    def _circle(self, p):
        """The game's own circle for p points, see-through as the DS shows it (made once)."""
        key = ("circle", p)
        if key not in _ART:
            img = art(f"circle_c{p}", self.S)
            if img is not None:
                img = img.copy()
                img.set_alpha(150)
            _ART[key] = img
        return _ART[key]

    def draw(self, screen, f, run):
        for name in ("circle_stage", "circle_rim"):   # (the stage, its red rim on top)
            img = art(name, self.S)
            if img is not None:
                screen.blit(img, (self.OX, self.OY))
        for x, y, r, p in self.circles:
            img = self._circle(p)
            if img is not None:
                screen.blit(img, img.get_rect(center=(int(x), int(y))))
            else:
                pygame.draw.circle(screen, (250, 120, 160), (int(x), int(y)), r, 3)
            _blit_c(screen, art(f"circle_pt{p}", 2.4), x, y - r + 10)

        def extra(m, x, y):
            if m["faint"] > 0:
                _blit_c(screen, art("ring_dizzy", 2.2), x, y - 50)
            elif m["fat"] >= 60:
                _blit_c(screen, art(f"circle_sweat{1 + int(self.t * 6) % 3}", 2.0), x, y - 48)
        self.draw_bodies(screen, run, 52, extra)
        for x, y, p, _w in self.flash:
            _blit_c(screen, art("circle_sparkle", 2.0), x, y)
            _txt(screen, f"+{p}", f["button"], WHITE, x, y - 10)
        rd = art("circle_round", 3.0)
        if rd is not None:
            screen.blit(rd, (60, 116))
        _blit_c(screen, art(f"circle_round{min(self.rnd + 1, 6)}", 3.0), 280, 164)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"circle_flag{ti + 1}", 3.0), 70, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], 170, y - 4)
            _txt(screen, str(self.got[ti]), f["button"], WHITE, 170, y + 26)


# ---------------------------------------------------------------- Goal Roll
class GoalRoll(_Field, _Event):
    name, help = "GOAL ROLL", "Tap one of yours (or 1, 2, 3), then where to go; tap the ball to shoot. Score in the others' goals!"
    length = 90.0
    S, OX, OY = 3.0, 256, 104                       # (the field picture's scale and place)
    MOUTH = 84                                      # (a corner is a goal where x + y, from it, is under this - field pixels)

    def at(self, x, y):
        return self.OX + x * self.S, self.OY + y * self.S

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.FIELD = pygame.Rect(self.OX, self.OY, round(256 * self.S), round(176 * self.S))
        homes = [[(60, 52), (88, 30), (32, 84)], [(196, 52), (168, 30), (224, 84)],
                 [(60, 124), (88, 146), (32, 92)], [(196, 124), (168, 146), (224, 92)]]
        self.bodies_init([[self.at(x, y) for x, y in t] for t in homes])
        self.balls = [self._ball()]
        self.got = [0, 0, 0, 0]
        self.second = False
        self.flash = []
        self.tgt = [[0, 0.0] for _ in range(4)]

    def _ball(self):
        gold = self.rng.random() < 0.08 + 0.002 * self.t
        x, y = self.at(128 + self.rng.uniform(-6, 6), 88 + self.rng.uniform(-6, 6))
        return {"x": x, "y": y, "vx": 0.0, "vy": 0.0, "gold": gold, "last": None}

    def speed_of(self, m):
        s = self.st[m["ti"]][m["mi"]]
        v = 80 + 16 * s["speed"]
        if m["dash"] > 0:
            v *= 2.0
        return v * (0.6 if m["fat"] >= 60 else 1.0)

    def shoot(self, m, ball):
        """A dash at the ball: the Power Shot."""
        if m["cd"] <= 0 and m["fat"] < 60 and m["faint"] <= 0:
            m["tx"], m["ty"] = ball["x"], ball["y"]
            m["dash"], m["cd"] = 0.5, 1.2
            m["fat"] += 8

    def tap(self, pos):
        for ball in self.balls:
            if math.hypot(pos[0] - ball["x"], pos[1] - ball["y"]) < 34:
                return self.shoot(self.mine(self.sel), ball)
        self.pick_or_send(pos)

    def goal_of(self, x, y):
        """The team whose goal (field corner) the point is in, or None."""
        fx, fy = (x - self.OX) / self.S, (y - self.OY) / self.S
        for ti, (cx, cy) in enumerate(((0, 0), (256, 0), (0, 176), (256, 176))):
            if abs(fx - cx) + abs(fy - cy) < self.MOUTH:
                return ti
        return None

    def ai(self, ti, dt):
        mine = [m for m in self.b if m["ti"] == ti and m["faint"] <= 0]
        if not mine:
            return
        ball = min(self.balls, key=lambda b: min(math.hypot(b["x"] - m["x"], b["y"] - m["y"]) for m in mine))
        chaser = min(mine, key=lambda m: math.hypot(ball["x"] - m["x"], ball["y"] - m["y"]))
        for m in mine:
            if m is chaser:
                # get behind the ball, away from the target goal, then shoot through it
                if self.tgt[ti][1] <= 0 or self.tgt[ti][0] == ti:   # (a goal to aim at, the nearer ones more, kept a while)
                    ks = [k for k in range(4) if k != ti]
                    ws = [1 / max(40.0, math.hypot(*self._corner(k, ball))) ** 2 for k in ks]
                    self.tgt[ti] = [self.rng.choices(ks, weights=ws)[0], self.rng.uniform(2.0, 4.0)]
                self.tgt[ti][1] -= dt
                gx, gy = self._corner_xy(self.tgt[ti][0])
                dx, dy = gx - ball["x"], gy - ball["y"]
                d = math.hypot(dx, dy) or 1
                bx, by = ball["x"] - dx / d * 26, ball["y"] - dy / d * 26
                m["tx"], m["ty"] = bx, by
                sk = self.st[ti][m["mi"]]["skill"]
                if math.hypot(m["x"] - bx, m["y"] - by) < 14 and self.rng.random() < (0.02 + 0.012 * sk) * 30 * dt:
                    self.shoot(m, ball)
                    m["tx"], m["ty"] = ball["x"] + dx / d * 40, ball["y"] + dy / d * 40
            else:
                hx, hy = m["home"]
                m["tx"], m["ty"] = hx + (ball["x"] - hx) * 0.25, hy + (ball["y"] - hy) * 0.25

    def _corner_xy(self, k):
        return self.at(*((14, 14), (242, 14), (14, 162), (242, 162))[k])

    def _corner(self, k, ball):
        x, y = self._corner_xy(k)
        return x - ball["x"], y - ball["y"]

    def autoplay(self):
        self.auto = True

    def step(self, dt):
        super().step(dt)
        self.flash = [(x, y, s, w - dt) for x, y, s, w in self.flash if w > dt]
        for ti in range(0 if getattr(self, "auto", False) else 1, 4):   # (the others; yours too on autoplay)
            self.ai(ti, dt)
        for m in self.b:
            m["dash"] = max(0.0, m["dash"] - dt)
            m["cd"] = max(0.0, m["cd"] - dt)
        self.move(dt, self.speed_of)
        self.push(dt, 0)
        F = self.FIELD
        for m in self.b:   # (the field's edge holds the Pokemon in)
            m["x"] = min(max(m["x"], F.x + 10), F.right - 10)
            m["y"] = min(max(m["y"], F.y + 10), F.bottom - 4)
        order = self.b[:]
        self.rng.shuffle(order)                      # (two at the ball at once: either may get it)
        for ball in self.balls:
            for m in order:
                if m["faint"] > 0:
                    continue
                dx, dy = ball["x"] - m["x"], ball["y"] - (m["y"] - 6)
                d = math.hypot(dx, dy) or 0.01
                if d < self.R + 8:
                    s = self.st[m["ti"]][m["mi"]]
                    v = (320 + 50 * s["skill"]) if m["dash"] > 0 else (110 + 15 * s["skill"])
                    ball["vx"], ball["vy"] = dx / d * v, dy / d * v
                    ball["x"], ball["y"] = m["x"] + dx / d * (self.R + 9), m["y"] - 6 + dy / d * (self.R + 9)
                    ball["last"] = (m["ti"], m["mi"])
                    m["dash"] = 0.0
            # a Power Shot that hits someone else tires them (by the shooter's Power, their Stamina)
            sp = math.hypot(ball["vx"], ball["vy"])
            if sp > 300 and ball["last"]:
                for m in self.b:
                    if m["ti"] != ball["last"][0] and m["faint"] <= 0 and math.hypot(ball["x"] - m["x"], ball["y"] - m["y"] + 6) < self.R + 6:
                        p = self.st[ball["last"][0]][ball["last"][1]]["power"]
                        m["fat"] += 14 * p * (1.3 - 0.1 * self.st[m["ti"]][m["mi"]]["stamina"])
                        ball["vx"], ball["vy"] = -ball["vx"] * 0.5, -ball["vy"] * 0.5
                        if m["fat"] >= 100:
                            m["faint"], m["fat"] = 2.5, 60.0
                            self.misses[m["ti"]][m["mi"]] = True
            ball["x"] += ball["vx"] * dt
            ball["y"] += ball["vy"] * dt
            k = 0.35 ** dt
            ball["vx"] *= k
            ball["vy"] *= k
            g = self.goal_of(ball["x"], ball["y"])
            if g is not None:
                pts = 2 if ball["gold"] else 1
                who = ball["last"][0] if ball["last"] else None
                if who is not None and who != g:
                    self.got[who] += pts
                if self.got[g] > 0:
                    self.got[g] -= 1
                self.flash.append((*self._corner_xy(g), who, 1.2))
                ball.update(self._ball())
                continue
            if ball["x"] < F.x + 6 or ball["x"] > F.right - 6:
                ball["vx"] = -ball["vx"] * 0.8
                ball["x"] = min(max(ball["x"], F.x + 6), F.right - 6)
            if ball["y"] < F.y + 6 or ball["y"] > F.bottom - 6:
                ball["vy"] = -ball["vy"] * 0.8
                ball["y"] = min(max(ball["y"], F.y + 6), F.bottom - 6)
        if not self.second and self.t >= self.length - 30:   # (Second wind: a second ball)
            self.second = True
            self.balls.append(self._ball())
        if self.t >= self.length:
            for ti in range(4):
                beat = sum(1 for k in range(4) if k != ti and self.got[ti] > self.got[k])
                self.points[ti] = min(CAP, 60 + 5 * self.got[ti] + (0, 10, 20, 40)[beat])
            self.done = True

    def score_text(self, ti):
        return f"{self.got[ti]} goals  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        field = art("goal_field", self.S)
        if field is not None:
            screen.blit(field, (self.OX, self.OY))
        net = art("goal_net", 2.4)
        for k in range(4):
            x, y = self._corner_xy(k)
            img = pygame.transform.flip(net, k in (1, 3), k in (2, 3)) if net is not None else None
            if img is not None:
                screen.blit(img, img.get_rect(center=(int(x), int(y))))
        for ball in self.balls:
            _blit_c(screen, art("goal_ball_gold" if ball["gold"] else "goal_ball", 2.4), ball["x"], ball["y"] + 12)

        def extra(m, x, y):
            if m["faint"] > 0:
                _blit_c(screen, art("goal_dizzy", 2.5), x, y - 50)
            elif m["fat"] >= 60:
                _blit_c(screen, art(f"goal_sweat{1 + int(self.t * 6) % 3}", 2.5), x, y - 48)
            if m["dash"] > 0:
                _blit_c(screen, art("goal_puff", 2.5), x - 14, y + 6)
        self.draw_bodies(screen, run, 46, extra)
        for x, y, who, _w in self.flash:
            _blit_c(screen, art("goal_burst", 2.4), x, y + 40)
        if any(w > 0.6 for *_a, w in self.flash):
            _blit_c(screen, art("goal_goal", 4.0), self.FIELD.centerx, self.FIELD.y + 120)
        if self.second:
            _txt(screen, "SECOND WIND!", f["label"], (255, 230, 120), 128, 600)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"goal_flag{ti + 1}", 3.0), 50, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], 140, y - 4)
            _txt(screen, str(self.got[ti]), f["button"], WHITE, 140, y + 26)


# ---------------------------------------------------------------- Snow Throw
class SnowThrow(_Event):
    name, help = "SNOW THROW", "Tap one of yours (or 1, 2, 3) to make a snowball - again for a bigger one - then tap where to throw!"
    length = 60.0
    S, OX, OY = 3.2, 231, 100                       # (the snowfield picture's scale and place)
    SPOTS = [[(84, 176), (128, 182), (172, 176)],   # (where each team stands, field pixels: you at the front,
             [(84, 84), (128, 78), (172, 84)],      #  one across, one each side)
             [(22, 104), (16, 132), (22, 160)],
             [(234, 104), (240, 132), (234, 160)]]
    R = 22                                          # (how near a snowball must pass to hit)

    def at(self, x, y):
        return self.OX + x * self.S, self.OY + y * self.S

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.p = []
        for ti in range(4):
            for mi in range(3):
                x, y = self.at(*self.SPOTS[ti][mi])
                self.p.append({"ti": ti, "mi": mi, "x": x, "y": y, "ball": 0, "make": 0.0, "fat": 0.0, "faint": 0.0,
                               "cd": self.rng.uniform(0.3, 1.5)})
        self.balls = []                             # (in the air: x, y, vx, vy, size, thrower)
        self.hits = [0, 0, 0, 0]
        self.fx = []
        self.sel = 0

    def mine(self, mi):
        return self.p[mi]

    def make(self, m):
        """A tap on a Pokemon: it packs a snowball (bigger with each tap, three at most)."""
        if m["faint"] <= 0 and m["make"] <= 0 and m["ball"] < 3:
            m["make"] = max(0.15, 0.5 - 0.06 * self.st[m["ti"]][m["mi"]]["skill"])

    def throw(self, m, x, y):
        """Throws its snowball at (x, y): Skill makes it straighter and faster."""
        if m["ball"] <= 0 or m["faint"] > 0 or m["make"] > 0:
            return
        sk = self.st[m["ti"]][m["mi"]]["skill"]
        a = math.atan2(y - m["y"], x - m["x"]) + self.rng.gauss(0, 0.16 - 0.025 * sk)
        v = 330 + 45 * sk
        self.balls.append({"x": m["x"], "y": m["y"] - 24, "vx": math.cos(a) * v, "vy": math.sin(a) * v, "size": m["ball"],
                           "by": (m["ti"], m["mi"])})
        m["ball"] = 0

    def tap(self, pos):
        for k in range(3):
            m = self.mine(k)
            if math.hypot(pos[0] - m["x"], pos[1] - m["y"] + 24) < 36:
                self.sel = k
                return self.make(m)
        self.throw(self.mine(self.sel), *pos)

    def key(self, k):
        if pygame.K_1 <= k <= pygame.K_3:
            self.sel = k - pygame.K_1
            self.make(self.mine(self.sel))

    def autoplay(self):
        self.auto = True

    def _ai(self, m, dt):
        """The others (and yours on autoplay): a ball, now and then a bigger one, thrown at someone on another team."""
        m["cd"] -= dt
        if m["cd"] > 0 or m["faint"] > 0 or m["make"] > 0:
            return
        if m["ball"] < 1 or (m["ball"] < 2 and self.rng.random() < 0.3):
            return self.make(m)
        foes = [o for o in self.p if o["ti"] != m["ti"] and o["faint"] <= 0]
        if foes:
            o = self.rng.choice(foes)
            self.throw(m, o["x"], o["y"] - 24)
            m["cd"] = self.rng.uniform(0.6, 1.4)

    def step(self, dt):
        super().step(dt)
        self.fx = [(n, x, y, w - dt) for n, x, y, w in self.fx if w > dt]
        for m in self.p:
            if m["faint"] > 0:
                m["faint"] -= dt
                continue
            m["fat"] = max(0.0, m["fat"] - 4 * dt)
            if m["make"] > 0:
                m["make"] -= dt
                if m["make"] <= 0:
                    m["ball"] += 1
            if m["ti"] > 0 or getattr(self, "auto", False):
                self._ai(m, dt)
        F = pygame.Rect(self.OX - 40, self.OY - 40, round(256 * self.S) + 80, round(192 * self.S) + 80)
        for b in self.balls:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
        gone = set()
        for i, b in enumerate(self.balls):   # (two snowballs that meet break each other, whatever their size)
            for j in range(i + 1, len(self.balls)):
                c = self.balls[j]
                if b["by"][0] != c["by"][0] and math.hypot(b["x"] - c["x"], b["y"] - c["y"]) < 10 + 4 * (b["size"] + c["size"]):
                    gone |= {i, j}
                    self.fx.append(("snow_burst2", (b["x"] + c["x"]) / 2, (b["y"] + c["y"]) / 2 + 10, 0.3))
        for i, b in enumerate(self.balls):
            if i in gone:
                continue
            if not F.collidepoint(b["x"], b["y"]):
                gone.add(i)
                continue
            for m in self.p:
                if m["ti"] == b["by"][0] or m["faint"] > 0:
                    continue
                if math.hypot(b["x"] - m["x"], b["y"] - (m["y"] - 24)) < self.R + 3 * b["size"]:
                    gone.add(i)
                    self.hits[b["by"][0]] += 1
                    pw = self.st[b["by"][0]][b["by"][1]]["power"]
                    m["fat"] += (10 + 4 * pw) * b["size"] * (1.3 - 0.1 * self.st[m["ti"]][m["mi"]]["stamina"])
                    self.fx.append(("snow_burst4" if b["size"] > 1 else "snow_burst3", m["x"], m["y"] - 10, 0.35))
                    self.fx.append(("snow_hit", m["x"], m["y"] - 70, 0.5))
                    if m["fat"] >= 100:   # (knocked out a moment - a miss)
                        m["faint"], m["fat"], m["ball"], m["make"] = 3.0, 40.0, 0, 0.0
                        self.misses[m["ti"]][m["mi"]] = True
                    break
        self.balls = [b for i, b in enumerate(self.balls) if i not in gone]
        if self.t >= self.length:
            self.points = [min(CAP, h * 3) for h in self.hits]
            self.done = True

    def score_text(self, ti):
        return f"{self.hits[ti]} hits  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        field = art("snow_field", self.S)
        if field is not None:
            screen.blit(field, (self.OX, self.OY))
        rows = [UP, DOWN, RIGHT, LEFT]
        for m in sorted(self.p, key=lambda m: m["y"]):
            x, y = m["x"], m["y"]
            pygame.draw.ellipse(screen, TEAM_COL[m["ti"]], (x - 24, y - 8, 48, 16), 3)
            if m["ti"] == 0 and m["mi"] == self.sel:
                pygame.draw.ellipse(screen, WHITE, (x - 28, y - 10, 56, 20), 2)
            _blit_c(screen, run.walker(m["ti"], m["mi"], rows[m["ti"]], 56 if m["ti"] == 0 else 48, moving=m["make"] > 0), x, y + 4)
            if m["ball"]:
                _blit_c(screen, art("snow_ball", 0.6 + 0.35 * m["ball"]), x + 22, y - 4)
            if m["faint"] > 0:
                _blit_c(screen, art("snow_dizzy", 2.4), x, y - 56)
            elif m["fat"] >= 60:
                _blit_c(screen, art(f"snow_sweat{1 + int(self.t * 6) % 3}", 2.0), x, y - 54)
        for b in self.balls:
            _blit_c(screen, art("snow_shadow", 0.6 + 0.3 * b["size"]), b["x"], b["y"] + 30)
            _blit_c(screen, art("snow_ball", 0.6 + 0.35 * b["size"]), b["x"], b["y"] + 10)
        for n, x, y, _w in self.fx:
            _blit_c(screen, art(n, 2.2), x, y)
        _txt(screen, "HITS", f["label"], WHITE, 110, 130)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"snow_flag{ti + 1}", 3.0), 40, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], 130, y - 4)
            _txt(screen, str(self.hits[ti]), f["button"], WHITE, 130, y + 26)


# ---------------------------------------------------------------- Ring Drop
class RingDrop(_Event):
    name, help = "RING DROP", "Tap where to tackle (or the arrows); tap your Pokemon (or SPACE) to jump. SWITCH (or S) at your corner."
    length = 60.0
    S, OX, OY = 2.4, 333, 96                        # (the arena picture's scale and place)
    TOP, BOT = (64, 48, 207), (162, 30, 226)        # (the ring in the picture: its back and front edges, y and x from - to)
    R = 0.075                                       # (a Pokemon's size on the ring, the ring being 1 across)
    CORNER = [(0.1, 0.1), (0.9, 0.1), (0.1, 0.9), (0.9, 0.9)]

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.tm = []
        for ti in range(4):
            t = {"ti": ti, "a": 0, "fat": [0.0, 0.0, 0.0], "score": 0, "cd": self.rng.uniform(0.3, 1.0)}
            self._spawn(t)
            self.tm.append(t)
        self.fx = []
        self.btn_switch = pygame.Rect(1040, 600, 200, 64)

    def _spawn(self, t):
        t["u"], t["v"] = self.CORNER[t["ti"]]
        t.update(vu=0.0, vv=0.0, air=0.0, faint=0.0, safe=2.0, by=None, by_t=0.0, face=DOWN if t["ti"] < 2 else UP)

    def at(self, u, v):
        """A point of the ring (0-1 each way) on the screen."""
        (ty, tx0, tx1), (by, bx0, bx1) = self.TOP, self.BOT
        y = ty + v * (by - ty)
        x0, x1 = tx0 + v * (bx0 - tx0), tx1 + v * (bx1 - tx1)
        return self.OX + (x0 + u * (x1 - x0)) * self.S, self.OY + y * self.S

    def to_ring(self, x, y):
        (ty, tx0, tx1), (by, bx0, bx1) = self.TOP, self.BOT
        v = ((y - self.OY) / self.S - ty) / (by - ty)
        x0, x1 = tx0 + v * (bx0 - tx0), tx1 + v * (bx1 - tx1)
        return ((x - self.OX) / self.S - x0) / (x1 - x0), v

    def st_of(self, t):
        return self.st[t["ti"]][t["a"]]

    def able(self, t):
        return t["faint"] <= 0 and t["air"] <= 0

    def tackle(self, t, du, dv):
        """A tackle that way: Speed decides how fast."""
        d = math.hypot(du, dv)
        if not self.able(t) or d < 1e-6:
            return
        v = 0.9 + 0.14 * self.st_of(t)["speed"]
        t["vu"], t["vv"] = du / d * v, dv / d * v
        self.count("tackle", t["ti"])
        t["safe"] = 0.0
        t["face"] = _row(du, dv)

    def jump(self, t):
        if self.able(t):
            t["air"], t["safe"] = 0.55, 0.0
            self.count("jump", t["ti"])

    def near_corner(self, t):
        cu, cv = self.CORNER[t["ti"]]
        return math.hypot(t["u"] - cu, t["v"] - cv) < 0.2

    def switch(self, t):
        if self.able(t) and self.near_corner(t):
            t["a"] = (t["a"] + 1) % 3
            self._spawn(t)
            self.count("switch", t["ti"])

    def tap(self, pos):
        me = self.tm[0]
        if self.btn_switch.collidepoint(pos):
            return self.switch(me)
        x, y = self.at(me["u"], me["v"])
        if math.hypot(pos[0] - x, pos[1] - y + 20) < 34:
            return self.jump(me)
        u, v = self.to_ring(*pos)
        self.tackle(me, u - me["u"], v - me["v"])

    def key(self, k):
        me = self.tm[0]
        dirs = {pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1)}
        if k in dirs:
            self.tackle(me, *dirs[k])
        elif k == pygame.K_SPACE:
            self.jump(me)
        elif k == pygame.K_s:
            self.switch(me)

    def autoplay(self):
        self.auto = True

    def _ai(self, t, dt):
        """The others (and yours on autoplay): rest at the corner when tired, else go for the nearest one - away from the edge."""
        t["cd"] -= dt
        if t["cd"] > 0 or not self.able(t) or math.hypot(t["vu"], t["vv"]) > 0.3:
            return
        t["cd"] = self.rng.uniform(0.5, 1.1)
        if t["fat"][t["a"]] >= 70:
            if self.near_corner(t):
                return self.switch(t)
            cu, cv = self.CORNER[t["ti"]]
            return self.tackle(t, (cu - t["u"]) * 0.5, (cv - t["v"]) * 0.5)
        if min(t["u"], t["v"], 1 - t["u"], 1 - t["v"]) < 0.15:   # (too near the edge: back towards the middle)
            return self.tackle(t, 0.5 - t["u"], 0.5 - t["v"])
        foes = [o for o in self.tm if o is not t and o["safe"] <= 0]
        if not foes:
            return
        o = min(foes, key=lambda o: math.hypot(o["u"] - t["u"], o["v"] - t["v"]))
        d = math.hypot(o["u"] - t["u"], o["v"] - t["v"])
        if d < 2 * self.R and self.rng.random() < 0.15 + 0.05 * self.st_of(t)["jump"]:
            return self.jump(t)
        self.tackle(t, o["u"] - t["u"], o["v"] - t["v"])

    def _hit(self, t, o, push, pts, du, dv):
        """t's tackle (or jump) lands on o: a point or two, o's tired, pushed away (more when it's tired)."""
        so = self.st_of(o)
        o["fat"][o["a"]] += (9 + 3 * self.st_of(t)["power"]) * (1.3 - 0.1 * so["stamina"]) * (pts / 1.5)
        k = push * (1 + o["fat"][o["a"]] / 120) * (2.0 if o["faint"] > 0 else 1.0) / (0.8 + 0.1 * so["stamina"])
        d = math.hypot(du, dv) or 1
        o["vu"], o["vv"] = du / d * k, dv / d * k
        o["by"], o["by_t"] = t["ti"], 1.5
        t["score"] += pts
        if o["fat"][o["a"]] >= 100 and o["faint"] <= 0:
            o["faint"], o["fat"][o["a"]] = 2.5, 70.0
            self.misses[o["ti"]][o["a"]] = True
        x, y = self.at(o["u"], o["v"])
        wave = "ring_wave_r" if abs(du) > abs(dv) and du > 0 else "ring_wave_l" if abs(du) > abs(dv) else \
            "ring_wave_d" if dv > 0 else "ring_wave_u"
        self.fx.append((wave if pts == 1 else "ring_burst", x, y - 10, 0.3))

    def step(self, dt):
        super().step(dt)
        self.fx = [(n, x, y, w - dt) for n, x, y, w in self.fx if w > dt]
        for t in self.tm:
            for k in range(3):
                if k != t["a"]:
                    t["fat"][k] = max(0.0, t["fat"][k] - 10 * dt)   # (the ones waiting rest)
            t["fat"][t["a"]] = max(0.0, t["fat"][t["a"]] - 1.5 * dt)
            t["safe"] = max(0.0, t["safe"] - dt)
            t["by_t"] = max(0.0, t["by_t"] - dt)
            if t["faint"] > 0:
                t["faint"] -= dt
            if t["ti"] > 0 or getattr(self, "auto", False):
                self._ai(t, dt)
            if t["air"] > 0:
                t["air"] -= dt
                if t["air"] <= 0:   # (landing: whoever's under it is sent flying)
                    for o in self.tm:
                        if o is not t and o["safe"] <= 0 and math.hypot(o["u"] - t["u"], o["v"] - t["v"]) < 2.4 * self.R:
                            self._hit(t, o, 0.45 + 0.1 * self.st_of(t)["jump"], 2, o["u"] - t["u"] + 1e-3, o["v"] - t["v"])
                            self.fx.append(("ring_star3", *self.at(t["u"], t["v"]), 0.4))
            t["u"] += t["vu"] * dt
            t["v"] += t["vv"] * dt
            f = 0.08 ** dt
            t["vu"] *= f
            t["vv"] *= f
        for i, t in enumerate(self.tm):   # (a tackle meeting someone)
            for o in self.tm[i + 1:]:
                if t["air"] > 0 or o["air"] > 0 or t["safe"] > 0 or o["safe"] > 0:
                    continue
                du, dv = o["u"] - t["u"], o["v"] - t["v"]
                if math.hypot(du, dv) >= 2 * self.R:
                    continue
                st_, so = math.hypot(t["vu"], t["vv"]), math.hypot(o["vu"], o["vv"])
                a, b = (t, o) if st_ >= so else (o, t)
                if max(st_, so) < 0.35:
                    continue
                sgn = 1 if a is t else -1
                self._hit(a, b, 0.22 + 0.06 * self.st_of(a)["power"], 1, du * sgn, dv * sgn)
                a["vu"], a["vv"] = -a["vu"] * 0.2, -a["vv"] * 0.2
        for t in self.tm:   # (off the ring: 10 to whoever sent it - or 10 off its own team if nobody did)
            if not (-0.02 <= t["u"] <= 1.02 and -0.02 <= t["v"] <= 1.02):
                if t["by"] is not None and t["by_t"] > 0:
                    self.tm[t["by"]]["score"] += 10
                else:
                    t["score"] = max(0, t["score"] - 10)
                self.misses[t["ti"]][t["a"]] = True
                self.count("fall", t["ti"])
                self.fx.append(("ring_puff", *self.at(min(1, max(0, t["u"])), min(1, max(0, t["v"]))), 0.5))
                t["a"] = (t["a"] + 1) % 3
                self._spawn(t)
        if self.t >= self.length:
            self.points = [min(CAP, int(t["score"] * 1.5)) for t in self.tm]
            self.done = True

    def score_text(self, ti):
        return f"{self.tm[ti]['score']} points  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        arena = art("ring_arena", self.S)
        if arena is not None:
            screen.blit(arena, (self.OX, self.OY))
        for t in sorted(self.tm, key=lambda t: t["v"]):
            x, y = self.at(t["u"], t["v"])
            size = (40 + 22 * t["v"]) * (1.2 if t["ti"] == 0 else 1.0)
            lift = math.sin(math.pi * max(0.0, t["air"]) / 0.55) * 46 if t["air"] > 0 else 0
            pygame.draw.ellipse(screen, TEAM_COL[t["ti"]], (x - size * 0.45, y - 7, size * 0.9, 14), 3)
            moving = math.hypot(t["vu"], t["vv"]) > 0.2 and t["faint"] <= 0
            img = run.walker(t["ti"], t["a"], t["face"], size, moving=moving)
            if img is not None and t["safe"] > 0 and int(self.t * 10) % 2:
                img = None   # (just in: it blinks, nothing can touch it)
            _blit_c(screen, img, x, y + 4 - lift)
            if t["faint"] > 0:
                _blit_c(screen, art("ring_dizzy", 2.2), x, y - size - 4)
            elif t["fat"][t["a"]] >= 60:
                _blit_c(screen, art(f"ring_sweat{1 + int(self.t * 6) % 3}", 2.0), x, y - size)
        for n, x, y, _w in self.fx:
            _blit_c(screen, art(n, 2.2), x, y)
        lead = max(range(4), key=lambda k: self.tm[k]["score"])
        _txt(screen, "POINTS", f["label"], WHITE, 140, 130)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"ring_flag{ti + 1}", 3.0), 40, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], 150, y - 4)
            _txt(screen, str(self.tm[ti]["score"]), f["button"], WHITE, 150, y + 26)
            if ti == lead and self.tm[ti]["score"]:
                _blit_c(screen, art("ring_crown", 2.0), 250, y + 34)
        # your three, how tired; SWITCH lights up at your corner
        me = self.tm[0]
        for k in range(3):
            fx, fy = 1060, 300 + k * 60
            _blit_c(screen, run.walker(0, k, DOWN, 40, moving=False), fx - 30, fy + 26)
            pygame.draw.rect(screen, (60, 60, 70), (fx, fy, 150, 14), border_radius=6)
            fat = min(100, me["fat"][k])
            pygame.draw.rect(screen, (230, 80, 60) if fat >= 60 else (240, 200, 80), (fx, fy, int(1.5 * fat), 14), border_radius=6)
            if k == me["a"]:
                pygame.draw.rect(screen, WHITE, (fx - 60, fy - 14, 220, 50), 2, border_radius=8)
        ok = self.able(me) and self.near_corner(me)
        sw = art("ring_switch_on" if ok and me["fat"][me["a"]] >= 60 else "ring_switch" if ok else "ring_switch_off", 3.2)
        if sw is not None:
            screen.blit(sw, sw.get_rect(center=self.btn_switch.center))


# ---------------------------------------------------------------- Lamp Jump
class LampJump(_Event):
    name, help = "LAMP JUMP", "Tap one of yours (or 1, 2, 3) to launch it; tap where it should go. Don't let two bump!"
    length = 60.0
    S, OX, OY = 1.6, 435, 100                      # (the forest pictures' scale and place: the statue's on top of the forest)
    GROUND, G = 362.0, 600.0                       # (field pixels: where they stand; how fast they fall)
    ROWS = [(40, [128])] + [(70 + 40 * k, [28 + 40 * j for j in range(6)] if k % 2 == 0 else [48 + 40 * j for j in range(5)])
                            for k in range(5)]   # (29 lamps)

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.LAMPS = [(x, y) for y, xs in self.ROWS for x in xs]
        self.f = []                                # (every team its own field, as on the DS; yours is drawn)
        for ti in range(4):
            lit = set(self.rng.sample(range(len(self.LAMPS)), 25))
            col = {k: self.rng.choice(("blue", "yellow")) for k in range(len(self.LAMPS))}
            ms = [{"x": 64.0 + 64 * mi, "y": self.GROUND, "vy": 0.0, "tx": 64.0 + 64 * mi, "air": False, "chain": 0,
                   "stun": 0.0, "cd": self.rng.uniform(0.2, 1.2)} for mi in range(3)]
            self.f.append({"lit": lit, "col": col, "m": ms, "score": 0})
        self.relit = 8.0
        self.fx = []
        self.sel = 0

    def at(self, x, y):
        return self.OX + x * self.S, self.OY + y * self.S

    def launch(self, ti, mi):
        m = self.f[ti]["m"][mi]
        if m["air"] or m["stun"] > 0:
            return
        h = 140 + 45 * self.st[ti][mi]["jump"]       # (Jump: how high)
        m["vy"], m["air"], m["chain"] = -math.sqrt(2 * self.G * h), True, 0
        self.count("jump", ti)

    def tap(self, pos):
        for mi, m in enumerate(self.f[0]["m"]):
            x, y = self.at(m["x"], m["y"])
            if math.hypot(pos[0] - x, pos[1] - y + 20) < 30:
                self.sel = mi
                return self.launch(0, mi)
        fx = (pos[0] - self.OX) / self.S
        if 0 <= fx <= 256:
            self.f[0]["m"][self.sel]["tx"] = fx

    def key(self, k):
        if pygame.K_1 <= k <= pygame.K_3:
            self.sel = k - pygame.K_1
            self.launch(0, self.sel)

    def autoplay(self):
        self.auto = True

    def _ai(self, ti, dt):
        """Each to a column of lamps still lit, well apart from the other two; up when there and clear."""
        fl = self.f[ti]
        for mi, m in enumerate(fl["m"]):
            if m["stun"] > 0:
                continue
            lit_x = [self.LAMPS[k][0] for k in fl["lit"]]
            if m["air"]:
                above = [x for x in lit_x if abs(x - m["x"]) < 60]
                if above:
                    m["tx"] = min(above, key=lambda x: abs(x - m["x"]))
                continue
            m["cd"] -= dt
            others = [o["tx"] for j, o in enumerate(fl["m"]) if j != mi]
            if m["cd"] <= 0:
                cols = sorted(set(lit_x), key=lambda x: -sum(1 for y in lit_x if abs(y - x) < 30))
                good = [x for x in cols if all(abs(x - o) > 50 for o in others)] or cols or [m["x"]]
                m["tx"] = good[0] if self.rng.random() < 0.7 else self.rng.choice(good[:3])
                m["cd"] = 99.0
            near = any(abs(o["x"] - m["x"]) < 34 for j, o in enumerate(fl["m"]) if j != mi)
            if abs(m["tx"] - m["x"]) < 6 and not near:
                self.launch(ti, mi)
                m["cd"] = self.rng.uniform(0.3, 1.0)

    def step(self, dt):
        super().step(dt)
        self.fx = [(n, x, y, w - dt) for n, x, y, w in self.fx if w > dt]
        self.relit -= dt
        if self.relit <= 0:                       # (every 8 s: 25 of the 29 lit again)
            self.relit = 8.0
            for fl in self.f:
                out = [k for k in range(len(self.LAMPS)) if k not in fl["lit"]]
                self.rng.shuffle(out)
                fl["lit"] |= set(out[:max(0, 25 - len(fl["lit"]))])
        for ti, fl in enumerate(self.f):
            if ti > 0 or getattr(self, "auto", False):
                self._ai(ti, dt)
            for mi, m in enumerate(fl["m"]):
                if m["stun"] > 0:
                    m["stun"] -= dt
                sk = self.st[ti][mi]["skill"]
                go = (30 + 14 * sk if m["air"] else 80) * dt   # (Skill: how far it can move about in the air)
                if m["stun"] <= 0 or m["air"]:
                    d = m["tx"] - m["x"]
                    m["x"] += max(-go, min(go, d))
                m["x"] = max(10.0, min(246.0, m["x"]))
                if m["air"]:
                    m["vy"] += self.G * dt
                    m["y"] += m["vy"] * dt
                    for k in list(fl["lit"]):
                        lx, ly = self.LAMPS[k]
                        if math.hypot(lx - m["x"], ly - (m["y"] - 14)) < 15:
                            fl["lit"].discard(k)
                            m["chain"] += 1
                            fl["score"] += min(5, m["chain"])   # (1 + those already touched this jump, 5 at most)
                            if ti == 0:
                                self.fx.append((f"lamp_star{min(4, m['chain'])}", *self.at(lx, ly + 10), 0.4))
                    if m["y"] >= self.GROUND:
                        m["y"], m["vy"], m["air"] = self.GROUND, 0.0, False
            ms = fl["m"]
            for i in range(3):                        # (two of yours bumping: both stunned - a miss)
                for j in range(i + 1, 3):
                    a, b = ms[i], ms[j]
                    if a["stun"] > 0 or b["stun"] > 0:
                        continue
                    if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) < 26 and (a["air"] or b["air"]):
                        for k, m in ((i, a), (j, b)):
                            m["stun"] = 3.2 - 0.4 * self.st[ti][k]["stamina"]   # (Stamina: back sooner)
                            m["vy"] = max(m["vy"], 0.0)
                            self.misses[ti][k] = True
                            self.count("impede", ti)
        if self.t >= self.length:
            self.points = [min(CAP, int(fl["score"] / 3.5)) for fl in self.f]
            self.done = True

    def score_text(self, ti):
        return f"{self.f[ti]['score']} points  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        top, forest = art("lamp_top", self.S), art("lamp_forest", self.S)
        if top is not None:
            screen.blit(top, self.at(0, 0))
        if forest is not None:
            screen.blit(forest, self.at(0, 192))
        # the launch bars along the ground (drawn in code: the file has no screen of them)
        bars = [(240, 80, 80), (240, 150, 60), (240, 220, 80), (110, 210, 90), (80, 170, 240), (170, 110, 230)]
        x0, y0 = self.at(0, self.GROUND + 4)
        w = 256 * self.S / 12
        for k in range(12):
            pygame.draw.rect(screen, bars[k % 6], (round(x0 + k * w), round(y0), math.ceil(w), round(14 * self.S)))
        fl = self.f[0]
        for k, (lx, ly) in enumerate(self.LAMPS):
            img = art(f"lamp_lamp_{fl['col'][k]}" if k in fl["lit"] else "lamp_lamp_out", self.S * 1.3)
            _blit_c(screen, img, *self.at(lx, ly + 6))
        for mi, m in enumerate(fl["m"]):
            x, y = self.at(m["x"], m["y"])
            if not m["air"]:
                pygame.draw.ellipse(screen, TEAM_COL[0], (x - 20, y - 6, 40, 12), 3)
            if mi == self.sel:
                pygame.draw.ellipse(screen, WHITE, (x - 24, y - 8, 48, 16), 2)
            row = UP if m["air"] and m["vy"] < 0 else DOWN
            _blit_c(screen, run.walker(0, mi, row, 46, moving=m["air"]), x, y + 4)
            if m["stun"] > 0:
                _blit_c(screen, art("lamp_dizzy", 2.0), x, y - 46)
        for n, x, y, _w in self.fx:
            _blit_c(screen, art(n, 2.0), x, y)
        _txt(screen, "POINTS", f["label"], WHITE, 200, 130)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"lamp_flag{ti + 1}", 3.0), 60, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], 220, y - 4)
            _txt(screen, str(self.f[ti]["score"]), f["button"], WHITE, 220, y + 26)
        _txt(screen, "LAMPS LIT AGAIN", f["label"], WHITE, 1070, 200)
        _txt(screen, f"{self.relit:.0f} s", f["button"], WHITE, 1070, 240)


# ---------------------------------------------------------------- Disc Catch
class DiscCatch(_Field, _Event):
    name, help = "DISC CATCH", "Tap one of yours (or 1, 2, 3) to jump; tap where it goes. Catch discs late for more points!"
    length = 60.0
    S, OX, OY = 3.3, 240, 104                       # (the pier picture's scale and place)
    R = 16

    def at(self, x, y):
        return self.OX + x * self.S, self.OY + y * self.S

    def __init__(self, run, rng):
        super().__init__(run, rng)
        a, b = self.at(8, 6), self.at(234, 166)
        self.PIER = pygame.Rect(round(a[0]), round(a[1]), round(b[0] - a[0]), round(b[1] - a[1]))   # (off this: the water)
        spots = [[self.at(30 + 56 * ti + 18 * (mi % 2), 40 + 44 * mi) for mi in range(3)] for ti in range(4)]
        self.bodies_init(spots)
        for m in self.b:
            m.update(air=0.0, jcd=0.0, back=0.0)
        self.discs = []
        self.next_disc = 1.0
        self.got = [0, 0, 0, 0]
        self.fx = []

    def zone(self, x, y):
        """Points for a catch here: the pier's stepped bands, 1 at the far end to 5 at the front."""
        fx, fy = (x - self.OX) / self.S, (y - self.OY) / self.S
        edge = 20 if abs(fx - 121) > 70 else 0      # (the bands step up at the sides)
        if fy < 63 - edge:
            return 1
        if fy < 112 - edge:
            return 2
        if fy < 150 - edge / 2:
            return 3
        return 5

    def _throw(self):
        """A disc from the far end, over the pier towards the water at the front: slow at first, quicker and more later."""
        k = self.t / self.length
        x0 = self.rng.uniform(20, 222)
        x1 = min(230.0, max(12.0, x0 + self.rng.uniform(-80, 80)))
        sx, sy = self.at(x0, -10)
        ex, ey = self.at(x1, 200)
        v = (60 + 70 * k * self.rng.uniform(0.6, 1.2)) * self.S
        d = math.hypot(ex - sx, ey - sy)
        self.discs.append({"x": sx, "y": sy, "vx": (ex - sx) / d * v, "vy": (ey - sy) / d * v})

    def jump(self, m):
        if m["air"] <= 0 and m["jcd"] <= 0 and m["faint"] <= 0 and not m["out"]:
            m["air"] = 0.3 + 0.06 * self.st[m["ti"]][m["mi"]]["jump"]   # (Jump: how long it's up)
            m["jcd"] = m["air"] + 0.25
            self.count("jump", m["ti"])

    def tap(self, pos):
        for k in range(3):
            m = self.mine(k)
            if not m["out"] and math.hypot(pos[0] - m["x"], pos[1] - m["y"] + 20) < 30:
                self.sel = k
                return self.jump(m)
        self.pick_or_send(pos)

    def key(self, k):
        if pygame.K_1 <= k <= pygame.K_3:
            self.sel = k - pygame.K_1
            self.jump(self.mine(self.sel))

    def speed_of(self, m):
        v = 90 + 18 * self.st[m["ti"]][m["mi"]]["speed"]
        return v * (0.4 if m["air"] > 0 else 1.0)

    def autoplay(self):
        self.auto = True

    def _ai(self, m):
        """Get under a disc's path - the nearest one it can reach, a little further along - and jump as it comes."""
        best = None
        for dk in self.discs:
            for ahead in (0.5, 0.9, 1.3):
                px, py = dk["x"] + dk["vx"] * ahead, dk["y"] + dk["vy"] * ahead
                if not self.PIER.inflate(-30, -30).collidepoint(px, py):
                    continue
                need = math.hypot(px - m["x"], py - m["y"]) / self.speed_of(m)
                if need < ahead:
                    score = self.zone(px, py) - need
                    if best is None or score > best[0]:
                        best = (score, px, py)
        if best:
            m["tx"], m["ty"] = best[1], best[2]
        for dk in self.discs:
            if math.hypot(dk["x"] - m["x"], dk["y"] - (m["y"] - 20)) < 40 and self.rng.random() < 0.6:
                self.jump(m)

    def step(self, dt):
        super().step(dt)
        self.fx = [(n, x, y, w - dt) for n, x, y, w in self.fx if w > dt]
        self.next_disc -= dt
        if self.next_disc <= 0:                    # (later on, more at once)
            for _ in range(1 + (self.rng.random() < self.t / self.length * 0.8)):
                self._throw()
            self.next_disc = self.rng.uniform(1.6, 2.6) - self.t / self.length
        for m in self.b:
            m["air"] = max(0.0, m["air"] - dt)
            m["jcd"] = max(0.0, m["jcd"] - dt)
            if m["out"]:
                m["back"] -= dt
                if m["back"] <= 0:                 # (back on the pier, at its own spot)
                    m["out"] = False
                    m["x"], m["y"] = m["home"]
                    m["tx"], m["ty"] = m["home"]
            elif m["ti"] > 0 or getattr(self, "auto", False):
                self._ai(m)
        self.move(dt, self.speed_of)
        self.push(dt, 0)
        for m in self.b:
            if not m["out"] and not self.PIER.collidepoint(m["x"], m["y"]):   # (in the water: back in a moment - a miss)
                m["out"], m["back"] = True, 3.0
                self.misses[m["ti"]][m["mi"]] = True
                self.count("fall", m["ti"])
                self.fx.append(("disc_splash", m["x"], m["y"], 0.5))
        keep = []
        for dk in self.discs:
            dk["x"] += dk["vx"] * dt
            dk["y"] += dk["vy"] * dt
            caught = None
            for m in self.b:
                if m["air"] > 0 and not m["out"] and math.hypot(dk["x"] - m["x"], dk["y"] - (m["y"] - 20)) < 30:
                    caught = m
                    break
            if caught:
                p = self.zone(caught["x"], caught["y"])   # (the band it's standing in)
                self.got[caught["ti"]] += p
                self.fx.append(("disc_stars", dk["x"], dk["y"], 0.4))
                self.fx.append((f"+{p}", dk["x"], dk["y"] - 40, 0.6))
            elif dk["y"] < self.PIER.bottom + 80:
                keep.append(dk)
        self.discs = keep
        if self.t >= self.length:
            self.points = [min(CAP, int(30 + 120 * g / (12.5 + g))) for g in self.got]
            self.done = True

    def score_text(self, ti):
        return f"{self.got[ti]} points  -  {self.points[ti]}"

    def draw(self, screen, f, run):
        W = screen.get_width()
        water = art("disc_water", 1.6)
        if water is not None:
            for x in range(0, W, water.get_width()):
                for y in range(90, 720, water.get_height()):
                    screen.blit(water, (x, y))
        pier = art("disc_pier", self.S)
        if pier is not None:
            screen.blit(pier, (self.OX, self.OY))
        for dk in self.discs:   # (its shadow on the pier, the disc above)
            _blit_c(screen, art("disc_small_shadow", 2.0), dk["x"], dk["y"] + 56)
        def extra(m, x, y):
            if m["faint"] > 0:
                _blit_c(screen, art("disc_dizzy", 2.5), x, y - 50)
        lifted = []
        for m in self.b:   # (up in the air while it jumps)
            if m["air"] > 0:
                lifted.append((m, m["y"]))
                m["y"] -= 18
        self.draw_bodies(screen, run, 48, extra)
        for m, y in lifted:
            m["y"] = y
        for dk in self.discs:
            _blit_c(screen, art("disc_disc", 2.2), dk["x"], dk["y"] + 10)
        for n, x, y, _w in self.fx:
            if n.startswith("+"):
                _txt(screen, n, f["button"], WHITE, x, y)
            else:
                _blit_c(screen, art(n, 2.0), x, y)
        for ti in range(4):
            y = 190 + ti * 80
            _blit_c(screen, art(f"disc_flag{ti + 1}", 3.0), 40, y + 24)
            _txt(screen, run.teams[ti]["name"], f["label"], TEAM_COL[ti], 130, y - 4)
            _txt(screen, str(self.got[ti]), f["button"], WHITE, 130, y + 26)


EVENTS = {"hurdle": HurdleDash, "pennant": PennantCapture, "relay": RelayRun, "block": BlockSmash, "circle": CirclePush,
          "goal": GoalRoll, "snow": SnowThrow, "ring": RingDrop,
          "lamp": LampJump, "disc": DiscCatch}


# ---------------------------------------------------------------- a course
class AthlonState(GameState):
    def __init__(self, game, back, course, mons, rng=None, supreme=False):
        super().__init__(game)
        from src.world import pokeathlon as pa
        self.pa, self.back, self.course, self.rng, self.supreme = pa, back, course, rng or random, supreme
        self.tally = {}                 # (the Data Cards' counts this course: dashes, jumps, switches, taps...)
        self.event_raw = {}             # (your own score in each event: the event records)
        rivals = pa.rival_teams(self.rng, course, supreme=supreme)
        self.teams = [{"name": getattr(game, "player_name", None) or "You", "mons": list(mons), "events": [], "misses": [False] * 3}] + \
                     [dict(r, events=[], misses=[False] * 3) for r in rivals]
        self.stars = [[pa.stars(m) for m in t["mons"]] for t in self.teams]
        self.order = pa.COURSES[course]
        self.k, self.ev, self.phase = 0, None, "intro"
        self.final = None
        self.last = None
        self._walk = {}
        f = game.assets.fonts
        from src.ui import rpg
        self.btn_back = rpg.RpgButton((16, 14, 140, 56), "QUIT", f["label"], self.quit, accent=ACCENT)
        self.backdrop = game.screen.copy()   # (the Dome you stand in, behind the start, score and final pages - batch 15)

    def walker(self, ti, mi, row, size, moving=True):
        """A team's Pokemon as it walks (its follower sheet: row 0 down, 1 left, 2 right, 3 up), this tall."""
        from src.states.overworld.soaring3d import follower
        m = self.teams[ti]["mons"][mi]
        frame = (pygame.time.get_ticks() // 110) % 4 if moving else 0
        key = (int(m.id), row, frame, int(size))
        if key not in self._walk:
            try:
                self._walk[key] = follower(self.game, int(m.id), size, row, frame)
            except Exception:
                self._walk[key] = None
        return self._walk[key]

    # ---- flow
    def begin(self):
        self.ev = EVENTS[self.order[self.k]](self, self.rng)
        self.phase, self.last = "play", None

    def end_event(self):
        for ti, t in enumerate(self.teams):
            t["events"].append(self.ev.points[ti])
            t["misses"] = [a or b for a, b in zip(t["misses"], self.ev.misses[ti])]
        key = self.order[self.k]
        self.event_raw[key] = self.ev.raw(0)
        first = all(self.ev.points[0] > p for p in self.ev.points[1:])
        self.tally["event_won" if first else "event_lost"] = self.tally.get("event_won" if first else "event_lost", 0) + 1
        if first:
            self.tally["won_" + key] = self.tally.get("won_" + key, 0) + 1
        self.tally["fail"] = self.tally.get("fail", 0) + sum(self.ev.misses[0])
        self.tally["time"] = self.tally.get("time", 0) + int(self.ev.t)
        self.phase = "score"

    def next(self):
        if self.phase == "intro":
            return self.begin()
        if self.phase == "score":
            self.k += 1
            if self.k < len(self.order):
                self.phase = "intro"
                return
            self.final = self.pa.finish(self.game, self.course, self.teams, supreme=self.supreme, tally=self.tally,
                                        event_raw=self.event_raw)
            self.phase = "final"
            return
        if self.phase == "final":
            self.leave(self.final[1])

    def quit(self):
        self.leave(["You left the Pokeathlon. Come back any time!"])

    def leave(self, lines):
        self.game.data.save()
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        if lines:
            self.game.show_dialogue(lines)

    def play_all(self, auto=True, dt=STEP):
        """(checks) Plays the whole course, the player's side by autoplay."""
        while self.phase != "final":
            if self.phase == "play":
                if auto:
                    self.ev.autoplay()
                self.ev.step(dt)
                if self.ev.done:
                    self.end_event()
            else:
                self.next()
        return self.final

    # ---- the state
    def start(self):
        self.game.ui_manager.add_element(self.btn_back)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                if self.btn_back.rect.collidepoint(e.pos):
                    continue
                if self.phase == "play":
                    self.ev.count("order")
                    self.ev.tap(e.pos)
                else:
                    self.next()
            elif e.type == pygame.KEYDOWN:
                if self.phase == "play":
                    if pygame.K_1 <= e.key <= pygame.K_3:
                        self.ev.count("order")
                    self.ev.key(e.key)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                    self.next()

    def update(self):
        if self.phase != "play":
            return
        now = time.time()
        dt = min(0.1, now - self.last) if self.last else STEP
        self.last = now
        while dt > 0 and not self.ev.done:
            self.ev.step(min(STEP, dt))
            dt -= STEP
        if self.ev.done:
            self.end_event()

    def _teams_list(self, screen, f, y0, show_line=False):
        W = self.game.width
        for ti, t in enumerate(self.teams):
            y = y0 + ti * 70
            _blit_c(screen, art(f"hurdle_ring{ti + 1}", 2.0), 130, y + 14)
            for mi in range(3):
                _blit_c(screen, self.walker(ti, mi, DOWN, 46, moving=False), 200 + mi * 52, y + 26)
            _txt(screen, f"{t['name']}: {sum(t['events'])}", f["label"], TEAM_COL[ti], 520, y)
            if show_line and t.get("line"):
                line = t["line"] if len(t["line"]) <= 58 else t["line"][:56].rsplit(" ", 1)[0] + "..."
                _txt(screen, f'"{line}"', f["label"], (225, 225, 225), 760, y + 30)
        return W

    def draw(self):
        screen, f = self.game.screen, self.game.assets.fonts
        title = f"{self.pa.STAT_NAMES[self.course].upper()} COURSE" + (" - SUPREME CUP" if self.supreme else "")
        W = self.game.width
        if self.phase == "play":   # (the events' own field under the bar)
            theme.menu_background(screen, ACCENT, title, f["button"], title_x=176)
        else:   # (the Dome behind, a gilded page over it - batch 15)
            from src.ui import rpg
            screen.blit(self.backdrop, (0, 0))
            dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            dim.fill((10, 6, 4, 175))
            screen.blit(dim, (0, 0))
            rpg.gilded_frame(screen, pygame.Rect(36, 90, W - 72, self.game.height - 110), ACCENT, fill=rpg.LEATHER, radius=16, alpha=228)
            rpg.ribbon(screen, W // 2, 14, title, f["button"], ACCENT, min_w=460)
        if self.phase == "intro":
            name = self.pa.EVENT_NAMES[self.order[self.k]]
            ready = art("ready", 1.6)
            if ready is not None:
                screen.blit(ready, ready.get_rect(center=(W // 2, 150)))
            _txt(screen, f"Event {self.k + 1} of 3: {name}", f["button"], WHITE, W // 2, 232)
            _txt(screen, EVENTS[self.order[self.k]].help, f["label"], WHITE, W // 2, 282)
            self._teams_list(screen, f, 326, show_line=self.k == 0)
            _txt(screen, "Tap to start!", f["button"], (255, 230, 120), W // 2, 640)
        elif self.phase == "play":
            self.ev.draw(screen, f, self)
            left = max(0, getattr(self.ev, "length", 60) - self.ev.t)
            _txt(screen, f"{self.ev.name}   {left:4.1f} s", f["label"], WHITE, W // 2 + 120, 50)
        elif self.phase == "score":
            _txt(screen, f"{self.ev.name}: RESULTS", f["button"], WHITE, W // 2, 160)
            for k, ti in enumerate(sorted(range(4), key=lambda i: -self.ev.points[i])):
                y = 230 + k * 80
                _blit_c(screen, art(f"hurdle_place{k + 1}", 1.2), 300, y + 30)
                for mi in range(3):
                    _blit_c(screen, self.walker(ti, mi, DOWN, 46, moving=False), 420 + mi * 52, y + 30)
                _txt(screen, f"{self.teams[ti]['name']}: {self.ev.score_text(ti)}", f["label"], TEAM_COL[ti], 800, y + 10)
            _txt(screen, "Tap to go on", f["button"], (255, 230, 120), W // 2, 640)
        else:
            _txt(screen, "FINAL RESULTS", f["button"], WHITE, W // 2, 130)
            for k, t in enumerate(sorted(self.teams, key=lambda t: -t["total"])):
                ti = self.teams.index(t)
                b = t["bonus"]
                y = 190 + k * 80
                _blit_c(screen, art(f"hurdle_place{k + 1}", 1.2), 170, y + 30)
                for mi in range(3):
                    _blit_c(screen, self.walker(ti, mi, DOWN, 46, moving=False), 270 + mi * 52, y + 30)
                _txt(screen, f"{t['name']}: {t['total']}", f["button"], TEAM_COL[ti], 620, y + 4)
                _txt(screen, f"events {sum(t['events'])}, challenge {b['challenge']}, no-miss {b['nomiss']}", f["label"],
                     (230, 230, 230), 620, y + 38)
            _txt(screen, "You won!" if self.final[0] == 1 else f"Place {self.final[0]}", f["button"], (255, 230, 120), 1080, 300)
            _txt(screen, "Tap to finish", f["label"], WHITE, W // 2, 660)
        self.game.ui_manager.draw(screen)
