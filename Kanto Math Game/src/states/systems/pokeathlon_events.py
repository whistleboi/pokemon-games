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

    def switch(self, ti=0):
        t = self.tm[ti]
        if t["faint"] <= 0 and t["hand"] <= 0:
            t["fat"][t["a"]] = 0.0
            t["a"] = (t["a"] + 1) % 3
            t["hand"] = 0.6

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


EVENTS = {"hurdle": HurdleDash, "pennant": PennantCapture, "relay": RelayRun}


# ---------------------------------------------------------------- a course
class AthlonState(GameState):
    def __init__(self, game, back, course, mons, rng=None):
        super().__init__(game)
        from src.world import pokeathlon as pa
        self.pa, self.back, self.course, self.rng = pa, back, course, rng or random
        rivals = pa.rival_teams(self.rng, course)
        self.teams = [{"name": getattr(game, "player_name", None) or "You", "mons": list(mons), "events": [], "misses": [False] * 3}] + \
                     [dict(r, events=[], misses=[False] * 3) for r in rivals]
        self.stars = [[pa.stars(m) for m in t["mons"]] for t in self.teams]
        self.order = pa.COURSES[course]
        self.k, self.ev, self.phase = 0, None, "intro"
        self.final = None
        self.last = None
        self._walk = {}
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "QUIT", f["button"], self.quit, bg_color=theme.BACK, autosize=False)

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
        self.phase = "score"

    def next(self):
        if self.phase == "intro":
            return self.begin()
        if self.phase == "score":
            self.k += 1
            if self.k < len(self.order):
                self.phase = "intro"
                return
            self.final = self.pa.finish(self.game, self.course, self.teams)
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
                    self.ev.tap(e.pos)
                else:
                    self.next()
            elif e.type == pygame.KEYDOWN:
                if self.phase == "play":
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
        theme.menu_background(screen, ACCENT, f"{self.pa.STAT_NAMES[self.course].upper()} COURSE", f["button"], title_x=176)
        W = self.game.width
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
