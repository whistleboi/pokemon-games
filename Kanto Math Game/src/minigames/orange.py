"""The Orange Crew's own Gym challenges (Jordan, 11-17: the anime's tests, before 5.7's battle).

CissyChallenge (Mikan Island): the anime's two tests in one game, as Cissy sets them.
  Round 1, the Water Gun target test: targets pop up from the pool and sink again; tap one (or move the sight with the
  arrow keys and press Space) while it's up to hit it with your Water Gun. Hit enough before too many get away.
  Round 2, the Lapras race: Lapras against Cissy's Seadra across the bay. Tap (or press Space) to swim on; switch lane
  (tap above or below Lapras, or the arrow keys) to dodge the rocks, which slow you down. Reach the buoy first.
Both rounds won: the challenge is done and Cissy's battle is next."""
import math

import pygame

from src.minigames.base import Minigame, icon, species_name
from src.ui import theme
from src.config import FPS


class CissyChallenge(Minigame):
    key = "cissy"
    title = "Cissy's Challenge"
    how = ("Round 1: hit the targets with Water Gun as they pop up from the pool. "
           "Round 2: race Lapras against Cissy's Seadra across the bay!")
    controls = (("Tap a target / tap to swim", "Fire / swim on"), ("Arrows + Space", "Aim and fire / switch lane and swim"))
    accent = (40, 150, 230)
    in_pool = False
    win_line = "You passed both of Cissy's tests! Now for the battle."
    HITS = 8           # targets to hit in round 1
    MISSES = 6         # targets you may let sink
    LANES = 3

    def target(self):
        return self.HITS if self.round == 1 else 100

    def goal_text(self):
        return (f"Round 1: hit {self.HITS} targets (missed {self.missed}/{self.MISSES})" if self.round == 1
                else "Round 2: reach the buoy before Seadra")

    def progress(self):
        if self.round == 1:
            return self.hits, self.HITS
        return int(min(100, self.me)), 100

    def setup(self):
        self.round = 1
        self.hits = self.missed = 0
        self.targets = []          # [x, y, frames left]
        self.sight = [self.area.centerx, self.area.centery]
        self.splash = []           # [x, y, frames]
        self.next_pop = FPS // 2
        self.lane, self.me, self.foe, self.boost = 1, 0.0, 0.0, 0.0
        self.rocks = []            # [lane, distance]
        self.slow = 0

    # ---------------------------------------------------------------- round 1
    def _fire(self, pos):
        self.splash.append([pos[0], pos[1], 14])
        for t in list(self.targets):
            if math.hypot(t[0] - pos[0], t[1] - pos[1]) < 46:
                self.targets.remove(t)
                self.hits += 1
                if self.hits >= self.HITS:
                    self._round2()
                return

    def _round2(self):
        self.round = 2
        self.targets = []
        self.rocks = [[self.rng.randrange(self.LANES), 12 + i * 9 + self.rng.randint(0, 4)] for i in range(10)]

    # ---------------------------------------------------------------- round 2
    def _lane_y(self, lane):
        top = self.area.top + 120
        return top + lane * (self.area.h - 200) // (self.LANES - 1)

    def _swim(self):
        self.boost = min(3.0, self.boost + 0.9)

    def on_tap(self, pos):
        if self.round == 1:
            self._fire(pos)
            return
        ly = self._lane_y(self.lane)
        if pos[1] < ly - 60 and self.lane > 0:
            self.lane -= 1
        elif pos[1] > ly + 60 and self.lane < self.LANES - 1:
            self.lane += 1
        else:
            self._swim()

    def on_key(self, key):
        if self.round == 1:
            step = 60
            if key in (pygame.K_LEFT, pygame.K_a): self.sight[0] -= step
            elif key in (pygame.K_RIGHT, pygame.K_d): self.sight[0] += step
            elif key in (pygame.K_UP, pygame.K_w): self.sight[1] -= step
            elif key in (pygame.K_DOWN, pygame.K_s): self.sight[1] += step
            elif key in (pygame.K_SPACE, pygame.K_RETURN): self._fire(tuple(self.sight))
            self.sight[0] = max(self.area.x + 40, min(self.area.right - 40, self.sight[0]))
            self.sight[1] = max(self.area.top + 40, min(self.area.bottom - 40, self.sight[1]))
            return
        if key in (pygame.K_UP, pygame.K_w) and self.lane > 0:
            self.lane -= 1
        elif key in (pygame.K_DOWN, pygame.K_s) and self.lane < self.LANES - 1:
            self.lane += 1
        elif key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT, pygame.K_d):
            self._swim()

    def step(self):
        for s in list(self.splash):
            s[2] -= 1
            if s[2] <= 0:
                self.splash.remove(s)
        if self.round == 1:
            self.next_pop -= 1
            if self.next_pop <= 0:
                self.next_pop = max(FPS // 3, FPS - self.level * 3) + self.rng.randint(0, FPS // 2)
                self.targets.append([self.rng.randint(self.area.x + 80, self.area.right - 80),
                                     self.rng.randint(self.area.top + 80, self.area.bottom - 80), int(FPS * (1.8 - self.level * 0.08))])
            for t in list(self.targets):
                t[2] -= 1
                if t[2] <= 0:
                    self.targets.remove(t)
                    self.missed += 1
                    if self.missed >= self.MISSES:
                        self.lose("Too many targets got away. Cissy wants a sharper aim!")
            return
        # round 2: you swim on your taps; Seadra keeps a steady pace
        speed = 0.12 + self.boost * 0.16
        if self.slow:
            self.slow -= 1
            speed *= 0.3
        self.boost = max(0.0, self.boost - 0.035)
        self.me += speed
        self.foe += 0.30 + self.level * 0.012
        for r in self.rocks:
            if r[0] == self.lane and abs(r[1] - self.me) < 0.6 and not self.slow:
                self.slow = FPS
        if self.me >= 100:
            self.score = 1
            self.win()
        elif self.foe >= 100:
            self.lose("Seadra reached the buoy first! Tap faster and dodge the rocks.")

    def render(self, screen):
        pool = pygame.Surface(self.area.size, pygame.SRCALPHA)
        pool.fill((40, 130, 210, 150))
        screen.blit(pool, self.area)
        t = pygame.time.get_ticks()
        for y in range(self.area.top + 30, self.area.bottom, 70):   # ripples
            for x in range(0, self.W, 120):
                dx = int(20 * math.sin(t / 500 + y))
                pygame.draw.arc(screen, (170, 215, 250), (x + dx, y, 60, 18), 0, math.pi, 2)
        if self.round == 1:
            for x, y, left in self.targets:
                r = 34 if left > 10 else 34 * left // 10
                pygame.draw.circle(screen, (240, 240, 240), (x, y), r)
                pygame.draw.circle(screen, (220, 40, 40), (x, y), max(1, r * 2 // 3))
                pygame.draw.circle(screen, (240, 240, 240), (x, y), max(1, r // 3))
            for x, y, k in self.splash:
                pygame.draw.circle(screen, (220, 240, 255), (x, y), 50 - k * 2, 3)
            pygame.draw.circle(screen, (255, 220, 40), self.sight, 30, 3)
            return
        span = self.W - 260
        fx = lambda d: 120 + int(span * d / 100)
        pygame.draw.line(screen, (255, 120, 40), (fx(100), self.area.top + 20), (fx(100), self.area.bottom - 20), 6)
        for lane, d in self.rocks:
            if d < 100:
                pygame.draw.circle(screen, (110, 100, 90), (fx(d), self._lane_y(lane)), 24)
        foe = icon(self.game, 117, 96)
        screen.blit(foe, foe.get_rect(center=(fx(self.foe), self.area.bottom - 40)))
        me = icon(self.game, 131, 112)
        screen.blit(me, me.get_rect(center=(fx(self.me), self._lane_y(self.lane))))


class RudyBoatTest(Minigame):
    """Rudy's speedboat target test (Trovita Island; the anime's "Misty Meets Her Match", Jordan 12-13): before his
    battle, Rudy's boat carries you along the coast while targets bob up on the buoys ahead. Tap one (or move the sight
    with the arrow keys and press Space) to knock it down before the boat passes it. Knock down nearly every one."""
    key = "rudy"
    title = "Rudy's Target Test"
    how = ("Rudy's speedboat races along the coast. Knock down the targets on the buoys before the boat leaves them "
           "behind!")
    controls = (("Tap a target", "Knock it down"), ("Arrows + Space", "Aim and fire"))
    accent = (230, 170, 40)
    in_pool = False
    win_line = "Every target down! Rudy's impressed. Now for the battle on the cliff."
    TARGETS = 14       # targets on the course
    MISSES = 2         # ones you may let pass

    def target(self):
        return self.TARGETS - self.MISSES

    def goal_text(self):
        return f"Knock down the targets (passed {self.passed}/{self.MISSES})"

    def progress(self):
        return self.hits, self.target()

    def setup(self):
        self.hits = self.passed = self.sent = 0
        self.targets = []          # [x, y, down frames (0 = up)]
        self.sight = [self.area.centerx, self.area.centery]
        self.splash = []
        self.next_target = FPS // 2

    def _fire(self, pos):
        self.splash.append([pos[0], pos[1], 14])
        for t in self.targets:
            if not t[2] and math.hypot(t[0] - pos[0], t[1] - pos[1]) < 44:
                t[2] = 1
                self.hits += 1
                if self.hits >= self.target():
                    self.score = 1
                    self.win()
                return

    def on_tap(self, pos):
        self._fire(pos)

    def on_key(self, key):
        step = 60
        if key in (pygame.K_LEFT, pygame.K_a): self.sight[0] -= step
        elif key in (pygame.K_RIGHT, pygame.K_d): self.sight[0] += step
        elif key in (pygame.K_UP, pygame.K_w): self.sight[1] -= step
        elif key in (pygame.K_DOWN, pygame.K_s): self.sight[1] += step
        elif key in (pygame.K_SPACE, pygame.K_RETURN): self._fire(tuple(self.sight))
        self.sight[0] = max(self.area.x + 40, min(self.area.right - 40, self.sight[0]))
        self.sight[1] = max(self.area.top + 40, min(self.area.bottom - 140, self.sight[1]))

    def step(self):
        for s in list(self.splash):
            s[2] -= 1
            if s[2] <= 0:
                self.splash.remove(s)
        self.next_target -= 1
        if self.next_target <= 0 and self.sent < self.TARGETS:
            self.next_target = int(FPS * 0.9) + self.rng.randint(0, FPS // 2)
            self.sent += 1
            self.targets.append([self.area.right + 40, self.rng.randint(self.area.top + 70, self.area.bottom - 170), 0])
        speed = 5 + self.level * 0.4   # (the boat's speed: the targets slide past)
        for t in list(self.targets):
            t[0] -= speed
            if t[2]:
                t[2] += 1
            if t[0] < self.area.x - 40:
                self.targets.remove(t)
                if not t[2]:
                    self.passed += 1
                    if self.passed > self.MISSES:
                        self.lose("Too many targets got past the boat. Rudy wants every one down!")
                        return
        if self.sent >= self.TARGETS and not self.targets and self.phase == "PLAY":
            self.lose("The course is over, but not enough targets went down. Try again!")

    def render(self, screen):
        sea = pygame.Surface(self.area.size, pygame.SRCALPHA)
        sea.fill((30, 120, 200, 160))
        screen.blit(sea, self.area)
        t = pygame.time.get_ticks()
        for y in range(self.area.top + 30, self.area.bottom, 70):   # the wake: the sea slides past
            for x in range(-120, self.W + 120, 120):
                dx = int((x - t / 4) % (self.W + 240)) - 120
                pygame.draw.arc(screen, (170, 215, 250), (dx, y, 60, 18), 0, math.pi, 2)
        for x, y, down in self.targets:
            pygame.draw.rect(screen, (230, 90, 40), (x - 10, y + 20, 20, 30))   # the buoy
            if not down:
                pygame.draw.circle(screen, (240, 240, 240), (int(x), y), 32)
                pygame.draw.circle(screen, (220, 40, 40), (int(x), y), 21)
                pygame.draw.circle(screen, (240, 240, 240), (int(x), y), 10)
            elif down < 12:
                pygame.draw.ellipse(screen, (240, 240, 240), (int(x) - 32, y + 10, 64, 14 - down))
        for x, y, k in self.splash:
            pygame.draw.circle(screen, (220, 240, 255), (x, y), 50 - k * 2, 3)
        boat = pygame.Rect(60, self.area.bottom - 120, 200, 56)   # Rudy's speedboat
        pygame.draw.polygon(screen, (245, 245, 250), [boat.topleft, boat.topright, (boat.right + 40, boat.centery), boat.bottomright, boat.bottomleft])
        pygame.draw.rect(screen, (230, 170, 40), (boat.x, boat.y + 30, boat.w, 10))
        lead = icon(self.game, self.partner, 72)
        screen.blit(lead, lead.get_rect(midbottom=(boat.centerx + 30, boat.top + 8)))
        pygame.draw.circle(screen, (255, 220, 40), self.sight, 30, 3)


class DannySledRace(Minigame):
    """Danny's sled race (the top of Navel Mountain; the anime's "Navel Maneuvers", Jordan 12-13: the sled race only,
    best of three): your sled against Danny's Nidoqueen down the snowy slope. Tap (or press Space) to push on; switch
    lane (tap above or below your sled, or the arrow keys) round the snow drifts, which slow you. Win two heats."""
    key = "danny"
    title = "Danny's Sled Race"
    how = "Race Danny's sled down Navel Mountain! Push on, dodge the drifts, and win two heats out of three."
    controls = (("Tap / tap above or below", "Push on / switch lane"), ("Space, Up / Down", "Push on / switch lane"))
    accent = (150, 200, 240)
    in_pool = False
    win_line = "You won the sled race! Danny's ready for a real battle now."
    LANES = 3
    HEATS = 3

    def target(self):
        return 2

    def goal_text(self):
        return f"Heat {self.heat} of {self.HEATS}: you {self.won} - Danny {self.lost}"

    def progress(self):
        return self.won, 2

    def setup(self):
        self.heat, self.won, self.lost = 1, 0, 0
        self._heat()

    def _heat(self):
        self.lane, self.me, self.foe, self.boost, self.slow = 1, 0.0, 0.0, 0.0, 0
        self.drifts = [[self.rng.randrange(self.LANES), 10 + i * 8 + self.rng.randint(0, 4)] for i in range(11)]
        self.pause = FPS   # (a moment between heats: "Heat 2!")

    def _lane_y(self, lane):
        top = self.area.top + 120
        return top + lane * (self.area.h - 200) // (self.LANES - 1)

    def _push(self):
        self.boost = min(3.0, self.boost + 0.9)

    def on_tap(self, pos):
        ly = self._lane_y(self.lane)
        if pos[1] < ly - 60 and self.lane > 0:
            self.lane -= 1
        elif pos[1] > ly + 60 and self.lane < self.LANES - 1:
            self.lane += 1
        else:
            self._push()

    def on_key(self, key):
        if key in (pygame.K_UP, pygame.K_w) and self.lane > 0:
            self.lane -= 1
        elif key in (pygame.K_DOWN, pygame.K_s) and self.lane < self.LANES - 1:
            self.lane += 1
        elif key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_RIGHT, pygame.K_d):
            self._push()

    def _end_heat(self, mine):
        if mine:
            self.won += 1
        else:
            self.lost += 1
        if self.won >= 2:
            self.score = 2
            self.win()
        elif self.lost >= 2:
            self.lose("Danny's Nidoqueen won two heats! Push harder and steer round the drifts.")
        else:
            self.heat += 1
            self._heat()

    def step(self):
        if self.pause:
            self.pause -= 1
            return
        speed = 0.12 + self.boost * 0.16
        if self.slow:
            self.slow -= 1
            speed *= 0.3
        self.boost = max(0.0, self.boost - 0.035)
        self.me += speed
        self.foe += 0.30 + self.level * 0.012
        for d in self.drifts:
            if d[0] == self.lane and abs(d[1] - self.me) < 0.6 and not self.slow:
                self.slow = FPS
        if self.me >= 100:
            self._end_heat(True)
        elif self.foe >= 100:
            self._end_heat(False)

    def render(self, screen):
        snow = pygame.Surface(self.area.size, pygame.SRCALPHA)
        snow.fill((235, 242, 250, 200))
        screen.blit(snow, self.area)
        span = self.W - 260
        fx = lambda d: 120 + int(span * d / 100)
        for lane in range(self.LANES):   # the sled tracks
            y = self._lane_y(lane)
            pygame.draw.line(screen, (200, 215, 235), (100, y + 26), (self.W - 100, y + 26), 3)
        pygame.draw.line(screen, (220, 60, 60), (fx(100), self.area.top + 20), (fx(100), self.area.bottom - 20), 6)
        for lane, d in self.drifts:
            if d < 100:
                pygame.draw.ellipse(screen, (255, 255, 255), (fx(d) - 30, self._lane_y(lane) - 10, 60, 34))
                pygame.draw.ellipse(screen, (190, 205, 225), (fx(d) - 30, self._lane_y(lane) - 10, 60, 34), 2)
        foe = icon(self.game, 31, 96)   # (Danny's Nidoqueen)
        screen.blit(foe, foe.get_rect(center=(fx(self.foe), self.area.bottom - 40)))
        me = icon(self.game, self.partner, 96)
        screen.blit(me, me.get_rect(center=(fx(self.me), self._lane_y(self.lane))))
        if self.pause:   # ("Heat 2!" for a moment between heats)
            theme.shadow_text(screen, f"Heat {self.heat}!", self.fonts["big"], self.W // 2, self.area.centery, align="center")
