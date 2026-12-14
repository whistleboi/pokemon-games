"""The Pokeathlon's events (HGSS; Johto gaps 12-14) - Bulbapedia's event pages, our own drawing. AthlonState plays a course:
its three events in a row, then the results (src/world/pokeathlon.py). Your Pokemon's stars of the day decide how they do.

HURDLE DASH: your three run at once, one lane each; tap a lane (or 1 / 2 / 3) to jump. Jumping just before a hurdle gives a
  boost (up to four); hitting one breaks it and slows you (a miss). Points: 11500 / the three finish times added up.
PENNANT CAPTURE (60 s): one Pokemon at a time; tap where it should run. It picks up flags (nine at most) and brings them back
  to the start, where the next Pokemon takes over. Points: 3 a flag.
RELAY RUN (90 s): one Pokemon at a time runs the track; DASH (tap it, or SPACE) speeds it up but tires it faster; a tired
  Pokemon sweats and slows, and one too tired faints for a moment (a miss). SWITCH (or S) sends the next one out, and the
  one coming in rests. Rocks on the track slow it. Points: 10 a lap.
Every event's points stop at 200. The other teams play by the same rules, by their own stars."""
import math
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
TEAM_COL = [(250, 200, 60), (90, 160, 240), (230, 90, 90), (120, 200, 110)]
CAP = 200
STEP = 1 / 30


def _txt(screen, text, font, col, x, y):
    Utils.draw_text_outline(screen, text, font, col, x, y, outline_color=INK)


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

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.r = []
        for ti in range(4):
            for mi in range(3):
                s = self.st[ti][mi]
                self.r.append({"ti": ti, "mi": mi, "x": 0.0, "boost": 0, "air": 0.0, "from": None, "stun": 0.0, "time": None,
                               "v": 2.4 + 0.3 * s["speed"], "airtime": 0.35 + 0.06 * s["jump"], "win": 0.5 + 0.15 * s["skill"],
                               "aim": self._aim(s)})

    def _aim(self, s):
        return self.rng.uniform(0.25, 0.9 + (5 - s["skill"]) * 0.45)

    def lanes(self):
        return [pygame.Rect(60, 150 + k * 110, 1160, 96) for k in range(3)]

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
                    else:   # (a broken hurdle: the boost is lost, a stumble)
                        r["boost"], r["stun"], r["x"] = 0, 1.5, h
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

    def draw(self, screen, f, sprites):
        for k, lane in enumerate(self.lanes()):
            pygame.draw.rect(screen, (150, 90, 60), lane, border_radius=10)
            pygame.draw.line(screen, WHITE, (lane.x + 10, lane.bottom - 14), (lane.right - 10, lane.bottom - 14), 2)
            for h in self.HURDLES:
                hx = lane.x + 20 + h / self.L * (lane.w - 60)
                pygame.draw.rect(screen, WHITE, (hx - 3, lane.bottom - 44, 6, 30))
                pygame.draw.rect(screen, (220, 60, 60), (hx - 10, lane.bottom - 46, 20, 6))
            pygame.draw.rect(screen, WHITE, (lane.right - 40, lane.y + 6, 6, lane.h - 12))
            r = self.mine(k)
            rx = lane.x + 20 + min(r["x"], self.L) / self.L * (lane.w - 60)
            lift = int(36 * math.sin(math.pi * max(0.0, r["air"]) / r["airtime"])) if r["air"] > 0 else 0
            img = sprites[0][k]
            if img is not None:
                screen.blit(img, (rx - img.get_width() // 2, lane.bottom - img.get_height() + 6 - lift))
            if r["boost"]:
                pygame.draw.circle(screen, (90, 170, 255) if r["boost"] < 4 else (255, 70, 70), (int(rx), lane.bottom - 42 - lift), 38, 3)
            _txt(screen, str(k + 1), f["label"], WHITE, lane.x + 14, lane.y + 16)
        # the others, as lines
        y = 490
        for ti in range(1, 4):
            for mi in range(3):
                r = self.r[ti * 3 + mi]
                pygame.draw.line(screen, (70, 70, 80), (80, y), (1200, y), 2)
                px = 80 + min(r["x"], self.L) / self.L * 1120
                pygame.draw.circle(screen, TEAM_COL[ti], (int(px), y), 5)
                y += 9


# ---------------------------------------------------------------- Pennant Capture
class PennantCapture(_Event):
    name, help = "PENNANT CAPTURE", "Tap where to run. Grab flags (nine at most) and bring them back to the start!"
    length = 60.0
    FIELD = pygame.Rect(190, 130, 900, 440)
    ZONE = pygame.Rect(560, 500, 160, 70)
    SPOTS = [(250, 180), (250, 280), (250, 380), (250, 470), (1030, 180), (1030, 280), (1030, 380), (1030, 470),
             (640, 170), (640, 260), (640, 350), (450, 220), (830, 220), (450, 400), (830, 400)]

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.flags = {i: 0.0 for i in range(len(self.SPOTS))}   # (spot: seconds till it's back; 0 = there)
        self.active, self.carry, self.got = 0, 0, 0
        self.pos = list(self.ZONE.center)
        self.target = None
        self.ai = [0.0] * 4
        self.rate = [0.0] + [0.30 + 0.07 * sum(s["speed"] + s["skill"] for s in self.st[ti]) / 6 for ti in range(1, 4)]
        self.rate = [r * self.rng.uniform(0.85, 1.15) for r in self.rate]

    def speed(self):
        s = self.st[0][self.active]
        return 60 + 15 * s["speed"]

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
        if self.target:
            dx, dy = self.target[0] - self.pos[0], self.target[1] - self.pos[1]
            d = math.hypot(dx, dy)
            go = min(d, self.speed() * dt)
            if d > 0:
                self.pos[0] += dx / d * go
                self.pos[1] += dy / d * go
        for i, (sx, sy) in enumerate(self.SPOTS):
            if self.flags[i] <= 0 and self.carry < 9 and math.hypot(sx - self.pos[0], sy - self.pos[1]) < 28:
                self.carry += 1
                self.flags[i] = 2.5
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

    def draw(self, screen, f, sprites):
        pygame.draw.rect(screen, (220, 200, 140), self.FIELD, border_radius=14)
        pygame.draw.rect(screen, (250, 250, 250), self.ZONE, border_radius=8)
        _txt(screen, "START", f["label"], (200, 80, 40), self.ZONE.centerx, self.ZONE.centery)
        for i, (sx, sy) in enumerate(self.SPOTS):
            if self.flags[i] <= 0:
                pygame.draw.line(screen, (60, 60, 60), (sx, sy + 14), (sx, sy - 14), 3)
                pygame.draw.polygon(screen, (230, 60, 60), [(sx, sy - 14), (sx + 18, sy - 8), (sx, sy - 2)])
        img = sprites[0][self.active]
        if img is not None:
            screen.blit(img, (self.pos[0] - img.get_width() // 2, self.pos[1] - img.get_height() + 20))
        _txt(screen, f"Carrying {self.carry}/9", f["label"], WHITE, self.pos[0], self.pos[1] + 24)
        for k in range(3):
            im = sprites[0][k]
            if im is not None and k != self.active:
                screen.blit(pygame.transform.scale(im, (72, 72)), (self.ZONE.x - 150 + k * 60 + (300 if k > self.active else 0), self.ZONE.bottom - 40))


# ---------------------------------------------------------------- Relay Run
class RelayRun(_Event):
    name, help = "RELAY RUN", "DASH (tap your runner, or SPACE) to speed up; SWITCH (or S) before it tires out!"
    length = 90.0
    ROCKS = [(0.28, 0.33), (0.70, 0.75)]

    def __init__(self, run, rng):
        super().__init__(run, rng)
        self.tm = [{"a": 0, "fat": [0.0, 0.0, 0.0], "laps": 0.0, "faint": 0.0, "hand": 0.0, "dash": 0.0,
                    "want": self.rng.uniform(45, 70)} for _ in range(4)]
        self.btn_dash = pygame.Rect(400, 590, 200, 60)
        self.btn_switch = pygame.Rect(680, 590, 200, 60)

    def runner_pos(self, ti):
        a = self.tm[ti]["laps"] % 1.0 * 2 * math.pi - math.pi / 2
        rx, ry = 430 - ti * 22, 180 - ti * 14
        return 640 + rx * math.cos(a), 350 + ry * math.sin(a)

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
        if self.btn_dash.collidepoint(pos) or math.hypot(pos[0] - x, pos[1] - y) < 60:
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

    def draw(self, screen, f, sprites):
        pygame.draw.ellipse(screen, (190, 110, 80), (180, 140, 920, 420))
        pygame.draw.ellipse(screen, (60, 120, 60), (300, 220, 680, 260))
        for a, b in self.ROCKS:
            for k in range(4):
                ang = (a + (b - a) * k / 3) * 2 * math.pi - math.pi / 2
                pygame.draw.circle(screen, (120, 110, 100), (int(640 + 400 * math.cos(ang)), int(350 + 170 * math.sin(ang))), 8)
        for ti in range(3, -1, -1):
            x, y = self.runner_pos(ti)
            t = self.tm[ti]
            img = sprites[ti][t["a"]]
            if img is not None:
                screen.blit(img, (x - img.get_width() / 2, y - img.get_height() + 24))
            else:
                pygame.draw.circle(screen, TEAM_COL[ti], (int(x), int(y)), 10)
            if t["faint"] > 0 and ti == 0:
                _txt(screen, "Fainted!", f["label"], (255, 120, 120), x, y - 70)
        t = self.tm[0]
        for k in range(3):
            fx = 1040
            fy = 150 + k * 50
            pygame.draw.rect(screen, (60, 60, 70), (fx, fy, 200, 16), border_radius=6)
            fat = min(100, t["fat"][k])
            pygame.draw.rect(screen, (230, 80, 60) if fat >= 60 else (240, 200, 80), (fx, fy, int(2 * fat), 16), border_radius=6)
            _txt(screen, ("> " if k == t["a"] else "") + str(k + 1), f["label"], WHITE, fx - 20, fy + 8)
        for r, label in ((self.btn_dash, "DASH"), (self.btn_switch, "SWITCH")):
            pygame.draw.rect(screen, ACCENT, r, border_radius=10)
            _txt(screen, label, f["button"], WHITE, r.centerx, r.centery)


EVENTS = {"hurdle": HurdleDash, "pennant": PennantCapture, "relay": RelayRun}


# ---------------------------------------------------------------- a course
class AthlonState(GameState):
    def __init__(self, game, back, course, mons, rng=None):
        super().__init__(game)
        from src.world import pokeathlon as pa
        self.pa, self.back, self.course, self.rng = pa, back, course, rng or random
        rivals = pa.rival_teams(self.rng)
        self.teams = [{"name": getattr(game, "player_name", None) or "You", "mons": list(mons), "events": [], "misses": [False] * 3}] + \
                     [dict(r, events=[], misses=[False] * 3) for r in rivals]
        self.stars = [[pa.stars(m) for m in t["mons"]] for t in self.teams]
        self.order = pa.COURSES[course]
        self.k, self.ev, self.phase = 0, None, "intro"
        self.final = None
        self.sprites = [[self._img(m, 128 if ti == 0 else 84) for m in t["mons"]] for ti, t in enumerate(self.teams)]   # (the pictures have room round them)
        self.last = None
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "QUIT", f["button"], self.quit, bg_color=theme.BACK, autosize=False)

    def _img(self, m, size):
        try:
            img = getattr(m, "image", None)
            if img is None:
                from src.pokemon.data import Pokemon
                img = Pokemon(self.game.loader.fetch_specific(int(m.id)), self.game.assets).image
            return pygame.transform.scale(img, (size, size)) if img is not None else None
        except Exception:
            return None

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

    def draw(self):
        screen, f = self.game.screen, self.game.assets.fonts
        theme.menu_background(screen, ACCENT, f"{self.pa.STAT_NAMES[self.course].upper()} COURSE", f["button"], title_x=176)
        W = self.game.width
        if self.phase == "intro":
            name = self.pa.EVENT_NAMES[self.order[self.k]]
            _txt(screen, f"Event {self.k + 1} of 3: {name}", f["button"], WHITE, W // 2, 220)
            _txt(screen, EVENTS[self.order[self.k]].help, f["label"], WHITE, W // 2, 290)
            for ti, t in enumerate(self.teams):
                _txt(screen, f"{t['name']}: {sum(t['events'])}", f["label"], TEAM_COL[ti], W // 2, 360 + ti * 34)
            _txt(screen, "Tap to start!", f["button"], (255, 230, 120), W // 2, 560)
        elif self.phase == "play":
            self.ev.draw(screen, f, self.sprites)
            left = max(0, getattr(self.ev, "length", 60) - self.ev.t)
            _txt(screen, f"{self.ev.name}   {left:4.1f} s", f["label"], WHITE, W // 2, 110)
        elif self.phase == "score":
            _txt(screen, f"{self.ev.name}: RESULTS", f["button"], WHITE, W // 2, 200)
            for ti, t in enumerate(self.teams):
                _txt(screen, f"{t['name']}: {self.ev.score_text(ti)}", f["label"], TEAM_COL[ti], W // 2, 270 + ti * 40)
            _txt(screen, "Tap to go on", f["button"], (255, 230, 120), W // 2, 560)
        else:
            _txt(screen, "FINAL RESULTS", f["button"], WHITE, W // 2, 160)
            for k, t in enumerate(sorted(self.teams, key=lambda t: -t["total"])):
                ti = self.teams.index(t)
                b = t["bonus"]
                _txt(screen, f"{k + 1}. {t['name']}: {t['total']}  (events {sum(t['events'])}, challenge {b['challenge']}, no-miss {b['nomiss']})",
                     f["label"], TEAM_COL[ti], W // 2, 230 + k * 40)
            _txt(screen, "You won!" if self.final[0] == 1 else f"Place {self.final[0]}", f["button"], (255, 230, 120), W // 2, 440)
            _txt(screen, "Tap to finish", f["label"], WHITE, W // 2, 560)
        self.game.ui_manager.draw(screen)
