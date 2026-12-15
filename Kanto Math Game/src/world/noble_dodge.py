"""The Noble dodge (Hisui canon gaps G7, 12-14; Jordan via the hub: "Use 3d assets. Maybe show a directional arrow they
need to press before the timer runs out. Make sure it works on overworld as well.").

A frenzied Noble lunges: a direction arrow comes up over it - Legends: Arceus's own lock-on pieces (the field aiming
screen, dev/builders/hisui_dodge_ui.py): the diamond, its two chevrons pointing the way to dodge, and the lock-on ring
closing in on it. Press that way (arrow keys / WASD, or tap that side of the arrow) before the ring closes: dodged. The
wrong way, or too late: the attack lands (the red miss mark, PLA's own).

- In battle (src/world/noble.py): before each balm throw. Dodged, the Noble's attack misses; caught, it lands as usual.
- On the arena (src/world/noble.py overworld()): as the Noble fight begins, a DodgeState over the map (the live 3D view
  behind it). Dodged, the Noble loses its footing and its first turn; caught, your lead takes a quarter of its HP.

Dodge: the round itself (where it points, when it started, how long it gives you, how it went), shared by both.
"""
import math
import os
import random

import pygame

WAYS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
TURN = {"up": 0, "left": 90, "down": 180, "right": -90}   # (the chevrons point up as drawn)
KEYS = {pygame.K_UP: "up", pygame.K_w: "up", pygame.K_DOWN: "down", pygame.K_s: "down",
        pygame.K_LEFT: "left", pygame.K_a: "left", pygame.K_RIGHT: "right", pygame.K_d: "right"}
# (how long the ring takes to close, ms: a little less for each Noble in story order - ours, PLA gives no figure)
TIME = {900: 1800, 549: 1650, 59: 1550, 101: 1450, 713: 1400, 483: 1300, 484: 1300, 493: 1200}
TIME_DEFAULT = 1500
SHOW_MS = 650   # (the result stays up this long)
WINDUP = 400    # (the arrow is up this long before the ring starts closing: time to see it)
_art = {}


def _img(name):
    if name not in _art:
        path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "graphics", "hisui_dodge", name + ".png")
        try:
            _art[name] = pygame.image.load(path).convert_alpha()
        except Exception:
            try:
                _art[name] = pygame.image.load(path)
            except Exception:
                _art[name] = None
    return _art[name]


def time_for(species):
    try:
        return TIME.get(int(species), TIME_DEFAULT)
    except (TypeError, ValueError):
        return TIME_DEFAULT


class Dodge:
    """One dodge round: way (up / down / left / right), limit (ms), result None while it's open, then True / False."""

    def __init__(self, species=None, rng=random, now=None):
        self.way = rng.choice(sorted(WAYS))
        self.limit = time_for(species)
        self.start = (pygame.time.get_ticks() if now is None else now) + WINDUP
        self.result = None
        self.ended = None

    def left(self, now=None):
        """The share of time left, 1 -> 0."""
        now = pygame.time.get_ticks() if now is None else now
        return max(0.0, min(1.0, 1.0 - (now - self.start) / float(self.limit)))

    def press(self, way, now=None):
        if self.result is None:
            self.result = way == self.way
            self.ended = pygame.time.get_ticks() if now is None else now
        return self.result

    def tick(self, now=None):
        """Too late: caught. Returns True once the round is over and its result has been shown."""
        now = pygame.time.get_ticks() if now is None else now
        if self.result is None and self.left(now) <= 0:
            self.result, self.ended = False, now
        return self.result is not None and now - self.ended >= SHOW_MS

    def handle(self, events, centre=None):
        """Arrow keys / WASD, or a tap on that side of the arrow (centre: where it's drawn). True: an event was used."""
        used = False
        for e in events:
            if e.type == pygame.KEYDOWN and e.key in KEYS:
                self.press(KEYS[e.key])
                used = True
            elif e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1 and centre is not None:
                dx, dy = e.pos[0] - centre[0], e.pos[1] - centre[1]
                if abs(dx) + abs(dy) > 12:
                    self.press(("right" if dx > 0 else "left") if abs(dx) > abs(dy) else ("down" if dy > 0 else "up"))
                    used = True
        return used

    def draw(self, screen, centre, scale=2.0, now=None):
        """The lock-on arrow over the Noble: the diamond, the chevrons pointing the way, the ring closing in."""
        now = pygame.time.get_ticks() if now is None else now
        cx, cy = int(centre[0]), int(centre[1])
        gold = (255, 214, 120)
        if self.result is None:
            k = self.left(now)
            ring = _img("pokeget_lock_curve")
            if ring is not None:   # (four of the lock-on brackets, closing on the diamond as time runs out)
                size = int(ring.get_width() * (0.55 + 1.1 * k) * scale / 2.0)
                r = pygame.transform.smoothscale(ring, (size, size))
                tint = (255, int(120 + 110 * k), int(80 + 60 * k))
                r.fill(tint + (255,), special_flags=pygame.BLEND_RGBA_MULT)
                for a in (0, 90, 180, 270):
                    rr = pygame.transform.rotate(r, a)
                    screen.blit(rr, rr.get_rect(center=(cx, cy)))
            edge = _img("pokeget_lock_arrow_frame")
            if edge is not None:   # (the diamond: its edge, four ways round)
                e = pygame.transform.smoothscale(edge, (int(edge.get_width() * scale), int(edge.get_height() * scale)))
                e.fill(gold + (255,), special_flags=pygame.BLEND_RGBA_MULT)
                h = e.get_width() // 2
                for a, (ox, oy) in ((0, (-h, -h)), (90, (h, -h)), (180, (h, h)), (270, (-h, h))):   # (the edge is a "/")
                    ee = pygame.transform.rotate(e, a)
                    screen.blit(ee, ee.get_rect(center=(cx + ox, cy + oy)))
            pulse = (now // 90) % 6 / 6.0
            dx, dy = WAYS[self.way]
            for i, name in enumerate(("pokeget_lock_arrow_middle", "pokeget_lock_arrow_top")):
                ch = _img(name)
                if ch is None:
                    continue
                c = pygame.transform.smoothscale(ch, (int(ch.get_width() * scale), int(ch.get_height() * scale)))
                c.fill((255, 255, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
                c = pygame.transform.rotate(c, TURN[self.way])
                push = (i * 0.55 + pulse * 0.35) * 20 * scale
                screen.blit(c, c.get_rect(center=(cx + dx * push, cy + dy * push)))
        else:
            mark = _img("pokeget_center_battle_00" if self.result else "pokeget_arrow_ng")
            if mark is not None:
                m = pygame.transform.smoothscale(mark, (int(mark.get_width() * scale * 1.3), int(mark.get_height() * scale * 1.3)))
                if self.result:
                    m.fill(gold + (255,), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(m, m.get_rect(center=(cx, cy)))
        return pygame.Rect(cx - 60 * scale, cy - 60 * scale, 120 * scale, 120 * scale)


def words(dodge, name):
    """The line that says how it went."""
    if dodge.result:
        return f"You dodged {name}'s attack!"
    return f"{name}'s attack caught you!"


class DodgeState:
    """A dodge round over another screen (the Noble's arena, the live 3D view behind): back is drawn under it, done(result)
    is called once it's over."""

    def __init__(self, game, back, species, name, done, centre=None):
        self.game, self.back, self.name, self.done = game, back, name, done
        self.dodge = Dodge(species)
        self.centre = centre
        self._over = False

    def start(self):
        pass

    def _centre(self):
        if self.centre is not None:
            return self.centre
        w, h = self.game.screen.get_size()
        return (w // 2, int(h * 0.42))

    def handle_events(self, events):
        self.dodge.handle(events, self._centre())

    def update(self, *a):
        if not self._over and self.dodge.tick():
            self._over = True
            self.done(self.dodge.result)

    def draw(self):
        screen = self.game.screen
        try:
            self.back.draw()
        except Exception:
            pass
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((30, 8, 4, 70))
        screen.blit(shade, (0, 0))
        f = self.game.assets.fonts
        text = f"{self.name} is about to attack!" if self.dodge.result is None else words(self.dodge, self.name)
        t = f["label"].render(text, True, (255, 236, 200))
        cx, cy = self._centre()
        screen.blit(t, t.get_rect(center=(cx, cy - 150)))
        self.dodge.draw(screen, (cx, cy))
        if self.dodge.result is None:
            k = self.dodge.left()
            bar = pygame.Rect(0, 0, 260, 8)
            bar.center = (cx, cy + 150)
            pygame.draw.rect(screen, (40, 28, 24), bar.inflate(4, 4), border_radius=4)
            pygame.draw.rect(screen, (232, 120, 40), (bar.x, bar.y, int(bar.w * k), bar.h), border_radius=3)
        _ = math
