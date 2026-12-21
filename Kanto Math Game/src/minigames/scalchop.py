"""Scalchop Island's festival events (the Decolore Islands, D3 12-20; the anime's Scalchop King Competition, BW126): the target
throw, the tile break and the Aqua Jet show, each played with an Oshawott (the festival lends you one). An event on a map asks
for one with "minigame": its key here, and "win_flag", set the first time it is won ("won": the lines that follow)."""
import math

import pygame

from src.minigames.base import Minigame, icon
from src.minigames.orange import CissyChallenge
from src.minigames.timing import RhythmTiles
from src.config import FPS

OSHAWOTT, DEWOTT = 501, 502


def _shell(screen, x, y, r, spin=0.0):
    """A thrown scalchop: a small ribbed fan."""
    pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in (spin + math.pi * (1.0 + k / 8) for k in range(9))]
    pts.append((x + r * .5 * math.cos(spin + math.pi / 2), y + r * .5 * math.sin(spin + math.pi / 2)))
    pygame.draw.polygon(screen, (250, 232, 170), pts)
    for p in pts[1:-1:2]:
        pygame.draw.line(screen, (206, 172, 96), pts[-1], p, 2)
    pygame.draw.polygon(screen, (150, 112, 52), pts, 2)


class ScalchopThrow(CissyChallenge):
    """Event 2: targets pop up over the pool; throw your scalchop at each before it sinks again."""
    key = "scalchop_throw"
    title = "Scalchop Target Throw"
    how = "Targets pop up over the pool and sink again. Throw your scalchop at each one while it's up!"
    controls = (("Tap a target", "Throw the scalchop"), ("Arrows + Space", "Aim and throw"))
    win_line = "What an arm! That's the target throw won."
    HITS, MISSES = 10, 6

    def goal_text(self):
        return f"Hit {self.HITS} targets (missed {self.missed}/{self.MISSES})"

    def target(self):
        return self.HITS

    def _round2(self):   # (no race here: the targets are the whole event)
        self.score = self.HITS
        self.win()

    def lose(self, why):
        super().lose("Too many targets sank out of reach. Oshawott wants another go!")

    def render(self, screen):
        thrown, self.splash = self.splash, []
        super().render(screen)
        self.splash = thrown
        for x, y, k in thrown:   # (it flies out, spinning, and is back in your hand)
            _shell(screen, x, y + k * 4, 12 + k, k * .7)


class ScalchopBreak(Minigame):
    """Event 3: the marker swings along the bar; strike while it's in the bright part. Each stack of tiles is harder."""
    key = "scalchop_tiles"
    title = "Scalchop Tile Break"
    how = "The marker swings to and fro. Strike while it's in the bright part to break the stack!"
    controls = (("Tap anywhere", "Strike"), ("Space", "Strike"))
    accent = (232, 150, 60)
    in_pool = False
    win_line = "Every stack in pieces! That's the tile break won."
    STACKS, TRIES = 5, 3

    def target(self):
        return self.STACKS

    def goal_text(self):
        return f"Break {self.STACKS} stacks (chances left: {self.TRIES - self.missed})"

    def setup(self):
        self.missed, self.t, self.shown = 0, 0.0, 0
        self._new()

    def _new(self):
        self.half = max(0.055, 0.13 - self.score * 0.017)         # half the bright part's width, of the whole bar
        self.mid = self.rng.uniform(0.2, 0.8)
        self.speed = (0.42 + self.score * 0.09) / FPS             # swings a frame

    def at(self):
        """Where the marker is, 0 to 1."""
        return 0.5 - 0.5 * math.cos(self.t * 2 * math.pi)

    def step(self):
        self.t += self.speed
        self.shown = max(0, self.shown - 1) if self.shown > 0 else min(0, self.shown + 1)

    def _strike(self):
        if abs(self.at() - self.mid) <= self.half:
            self.score += 1
            self.shown = FPS // 2
            self.check_goal()
            if self.phase == "PLAY":
                self._new()
        else:
            self.missed += 1
            self.shown = -FPS // 2
            if self.missed >= self.TRIES:
                self.lose("The tiles are tougher than they look. Wait for the bright part, then strike!")

    def on_tap(self, pos):
        self._strike()

    def on_key(self, key):
        if key in (pygame.K_SPACE, pygame.K_RETURN):
            self._strike()

    def render(self, screen):
        a = self.area
        bar = pygame.Rect(a.x + 160, a.bottom - 120, a.w - 320, 40)
        pygame.draw.rect(screen, (60, 66, 84), bar, border_radius=12)
        good = pygame.Rect(0, 0, int(bar.w * self.half * 2), bar.h)
        good.center = (bar.x + int(bar.w * self.mid), bar.centery)
        pygame.draw.rect(screen, (120, 220, 130), good.clip(bar), border_radius=8)
        pygame.draw.rect(screen, (255, 255, 255), bar, 3, border_radius=12)
        mx = bar.x + int(bar.w * self.at())
        pygame.draw.polygon(screen, (255, 236, 110), [(mx - 14, bar.y - 24), (mx + 14, bar.y - 24), (mx, bar.y - 2)])
        pygame.draw.line(screen, (255, 236, 110), (mx, bar.y), (mx, bar.bottom), 4)
        n, w, h, y0 = 3 + self.score, 240, 22, bar.y - 90
        cx = a.centerx + 90
        for k in range(n):   # (the stack; just broken, its halves fall apart)
            y = y0 - k * (h + 4)
            d = max(0, self.shown) * 3
            for s in (-1, 1):
                r = pygame.Rect(0, 0, w // 2 - 1, h)
                r.center = (cx + s * (w // 4 + d), y + d // 2)
                pygame.draw.rect(screen, (190, 96, 66), r, border_radius=4)
                pygame.draw.rect(screen, (120, 54, 38), r, 2, border_radius=4)
        jump = 0 if not self.shown else int(26 * abs(self.shown) / (FPS // 2))
        me = icon(self.game, OSHAWOTT, 150)
        screen.blit(me, me.get_rect(center=(cx - 220, y0 - 40 - jump)))
        _shell(screen, cx - 150, y0 - 60 - jump, 24, self.t * 6 if self.shown else 0)


class AquaJetShow(RhythmTiles):
    """Event 4: an Aqua Jet show to the festival band: a move on every beat."""
    key = "scalchop_show"
    title = "Aqua Jet Show"
    how = "The festival band plays! Hit each lane as its Pokemon reaches the white line, and Oshawott makes its move."
    accent = (60, 150, 230)
    in_pool = False
    win_line = "The whole crowd is on its feet! That's the Aqua Jet show won."

    def target(self):
        return 24


GAMES = {g.key: g for g in (ScalchopThrow, ScalchopBreak, AquaJetShow)}


def play(state, ev, back, show, say_then):
    """Run a map event's festival game: say its lines, play it, then back to the map; won for the first time, "win_flag"
    and its lines."""
    game = state.game
    flags = game.story_manager.story_flags

    def done(won):
        back()
        if won:
            flags[ev["win_flag"]] = True
            show(ev.get("won") or ["You won the event!"])
    say_then(lambda: game.change_state(GAMES[ev["minigame"]](game, done, level=2, partner=OSHAWOTT, team=[OSHAWOTT, DEWOTT])))
