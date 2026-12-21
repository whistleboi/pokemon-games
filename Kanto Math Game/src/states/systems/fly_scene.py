"""Fly's scene, always in three parts (Jordan 12-20, UI polish 10; the first one was his 11-08):
1. UP - over the map you're on, Pikachu comes down on its balloons, you catch the rope and it lifts you out of the map;
2. OVER - one place picked at random (src/states/systems/fly_stages.py: real 3D maps out of the games - Glaseado's peaks,
   Mt. Chimney, a seabed...), Pikachu carrying you across it. No live 3D here: the flat sky or mountains;
3. DOWN - over the town you've come to, it sets you down on your own spot and flies off (Landing: drawn by Game._frame over
   the new map, game.fly_arrival).
In co-op everyone hangs on, and every device sees it. A tap skips to the landing, a tap there ends it."""
import math
import os
import random

import pygame

from src.config import FPS
from src.coop import world
from src.minigames.pikafly import frames as pikachu_frames
from src.states.base import GameState

DOWN_TO_YOU, GRAB, RISE = 26, 7, 28   # (part 1, in frames: Pikachu comes, you catch hold, up you go)
UP = DOWN_TO_YOU + GRAB + RISE
OVER = 92                             # (part 2)
LOWER, AWAY = 34, 24                  # (part 3: down to the ground, then Pikachu goes)
WAIT_STAGE = 60                       # (frames part 2's place is waited for behind the white, at most)
FLAT = {"sky": "background.png", "mountains": "mountain_bg.png"}   # (assets/graphics/fly: without live 3D)
LONG = 85                             # (a person's height the rope and Pikachu are sized to)
ROPE, ROPE_COLOR = 62, (122, 84, 46)


def _players(game):
    """Who's dangling: the host, then whoever's connected."""
    out = [getattr(game, "player_character", "") or "red"]
    host = getattr(game, "coop_host", None)
    if host is not None:
        out += [g.get("char") or "female" for g in host.guests.values() if g["cid"] is not None]
    return out


def carrier(game):
    """Who carries you (Jordan 11-17, game-wide): if you have ever caught a Pikachu (any region, even one in the PC: the
    Pokedex's caught record), Pikachu's balloons (this scene's own: None); else the party Pokemon that knows Fly (else your
    lead) carries you on the rope."""
    story = getattr(game, "story_manager", None)
    if caught_pikachu(game):
        return None
    team = [m for m in (getattr(story, "player_team", None) or []) if getattr(m, "id", 0)]
    if not team:
        return None
    return next((m for m in team if "FLY" in (getattr(m, "moves", None) or [])), None) or team[0]


def caught_pikachu(game):
    """Has a Pikachu (any form: Pinkan, a cap...) ever been caught: the Pokedex's caught record, every region's."""
    try:
        dex = game.data.data.get("pokedex", {}) or {}
    except AttributeError:
        return False
    return any(isinstance(v, dict) and (str(v.get("id")) == "25" or "PIKACHU" in str(v.get("name", "")).upper())
               for v in dex.values())


def carrier_frames(game):
    """The carrier's following-Pokemon sheet (assets/graphics/dungeon/followers), its four steps facing right, doubled; None for
    Pikachu's balloons."""
    mon = carrier(game)
    if mon is None:
        return None
    try:
        from src.states.overworld.dungeon import follower_names
        base = os.path.join(game.assets.assets_dir, "graphics", "dungeon", "followers")
        path = next((p for p in (os.path.join(base, f"{n}.png") for n in follower_names(game, mon)) if os.path.isfile(p)), None)
        if not path:
            return None
        sheet = pygame.image.load(path).convert_alpha()
        s = sheet.get_width() // 4
        return [pygame.transform.scale(sheet.subsurface((i * s, 2 * s, s, s)), (s * 2, s * 2)) for i in range(4)]
    except (pygame.error, OSError, ValueError, TypeError, ImportError):
        return None


def _ease_out(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def _ease_in(u):
    u = max(0.0, min(1.0, u))
    return u * u


def _white(screen, k):
    if k > 0:
        veil = pygame.Surface(screen.get_size())
        veil.fill((255, 255, 255))
        veil.set_alpha(int(255 * min(1.0, k)))
        screen.blit(veil, (0, 0))


# ---------------------------------------------------------------- you, on the map
def is_map(state):
    """A map you walk (a town's, a route's, a cave's, or the co-op guest's)."""
    return hasattr(state, "_player_img") or hasattr(state, "draw_backdrop")


def map_behind(state):
    """The walked map under the screens you picked Fly on, or None (a town that is still a menu)."""
    for _ in range(8):
        if state is None or is_map(state):
            return state
        state = next((getattr(state, n) for n in ("previous_state", "back", "return_state", "previous") if getattr(state, n, None) is not None), None)
    return None


def stand_in(host, how):
    """DungeonState._player_img while the scene lifts you: your picture's size, empty ("hide") or in one loud colour ("mark")."""
    game = host.game
    game.fly_lift = None
    try:
        img = host._player_img()
    finally:
        game.fly_lift = how
    if img is None:
        return None
    if how == "mark":
        game._fly_shape = img.get_bounding_rect().size
        return pygame.mask.from_surface(img).to_surface(setcolor=(255, 0, 255, 255), unsetcolor=(0, 0, 0, 0))
    key = ("hide",) + img.get_size()
    kept = game.__dict__.setdefault("_fly_blank", {})
    if key not in kept:
        kept[key] = pygame.Surface(img.get_size(), pygame.SRCALPHA)
    return kept[key]


def draw_map(host, how=None):
    """The map alone on the game's screen (no menu, no words); how: you left out ("hide") or marked ("mark")."""
    game = host.game
    game.fly_lift, game.fly_bare = how, True
    try:
        if hasattr(host, "_player_img"):
            host.draw()
        else:   # (a co-op guest's map)
            host.draw_backdrop(game.screen)
    finally:
        game.fly_lift, game.fly_bare = None, False


def spot(host):
    """Where you stand on the screen (a Rect round your picture): the map drawn with you marked, and without you."""
    game, screen = host.game, host.game.screen
    if hasattr(host, "_origin") and hasattr(host, "link"):   # (a co-op guest's map: its own tiles)
        ox, oy = host._origin()
        r = pygame.Rect(0, 0, 58, LONG)
        r.midbottom = (int(ox + host.player[0] * world.TILE + world.TILE // 2), int(oy + host.player[1] * world.TILE + world.TILE - 4))
        return r
    r = None
    try:
        import numpy as np
        draw_map(host, "mark")
        a = pygame.surfarray.array3d(screen).astype("i2")
        draw_map(host, "hide")
        b = pygame.surfarray.array3d(screen).astype("i2")
        game._fly_clean = screen.copy()   # (the map without you: lower_map's mirrored strip)
        got = (np.abs(a - b).sum(2) > 60) & (a[:, :, 1] < 60) & (a[:, :, 0] > 60) & (a[:, :, 2] > 60)
        xs, ys = np.where(got)
        if len(xs) > 40:
            r = pygame.Rect(int(xs.min()), int(ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
            w, h = game.__dict__.get("_fly_shape") or (1, 1)
            if r.h < r.w * h / w * 0.85:   # (someone stands in front of your legs)
                r.h = round(r.w * h / w)
            from src.world import rides
            if rides.active(host):   # (on a ride Pokemon: you alone are lifted, from its back)
                low = r.bottom
                r = pygame.Rect(0, 0, round(r.h * 0.42), round(r.h * 0.6))
                r.midbottom = (int(xs.min() + xs.max()) // 2, low)
    except Exception:
        r = None
    if r is None or r.h < 16 or r.h > 260:
        r = pygame.Rect(0, 0, 58, LONG)
        r.midbottom = (screen.get_width() // 2, int(screen.get_height() * 0.6))
    return r


def frame_of(host):
    """The map's own frame on the screen (the flyer goes no further), or None: the whole screen."""
    try:
        return pygame.Rect(host._view())
    except Exception:
        return None


def room_above(host, r, k):
    """How far the picture has to move down so Pikachu fits over you (you by the map's top edge: 0 almost always)."""
    f = frame_of(host)
    return max(0, min(260, int((f.top if f else 0) + 175 * k - r.top)))


def lower_map(screen, host, dy):
    """The map's picture moved dy down in its frame, what opens above it the same ground mirrored."""
    f = frame_of(host)
    dy = int(dy)
    if dy <= 0 or f is None or dy >= f.h:
        return
    pic = screen.subsurface(f).copy()
    screen.set_clip(f)
    screen.blit(pic, (f.x, f.y + dy))
    clean = host.game.__dict__.get("_fly_clean") or screen
    screen.blit(pygame.transform.flip((clean.subsurface(f) if clean is not screen else pic).subsurface((0, 0, f.w, dy)), False, True), f.topleft)
    screen.set_clip(None)


class Carrier:
    """Pikachu on its balloons (or the Pokemon that carries you), its rope, and everyone hanging on it."""
    def __init__(self, game, riders):
        self.game, self.riders = game, riders
        self.frames = carrier_frames(game) or pikachu_frames(game, "pikachu")
        self._kept = {}

    def _at(self, name, img, k):
        if abs(k - 1) < 0.03 or img is None:
            return img
        key = (name, round(k, 2))
        if key not in self._kept:
            self._kept[key] = pygame.transform.scale(img, (max(1, round(img.get_width() * k)), max(1, round(img.get_height() * k))))
        return self._kept[key]

    def drop(self, k=1.0):
        """From Pikachu's middle to the top of the first one hanging."""
        return (44 + ROPE - 6) * k

    def draw(self, screen, cx, cy, t, k=1.0, hanging=None, swing=1.0):
        n = len(self.riders) if hanging is None else hanging
        x, y = cx, cy + 44 * k
        wide = max(3, int(5 * k))
        for i in range(max(1, n)):
            sw = math.sin(t / 7 + i * 0.8) * swing
            end = (int(x + sw * 26 * k), int(y + ROPE * k))
            pygame.draw.line(screen, ROPE_COLOR, (int(x), int(y)), end, wide)
            pygame.draw.line(screen, (182, 136, 84), (int(x) - 1, int(y)), (end[0] - 1, end[1]), max(1, wide // 2))
            person = world.person_img(self.game, self.riders[i], (1, 0)) if i < n else None
            if person is None:
                break
            person = self._at(self.riders[i], person, k * LONG / max(1, person.get_height()))
            tilted = pygame.transform.rotate(person, -sw * 16)
            screen.blit(tilted, tilted.get_rect(midtop=(end[0], int(end[1] - 6 * k))))
            x, y = end[0], end[1] + person.get_height() - 14 * k
        pika = self._at(f"pika{(t // 3) % 4}", self.frames[(t // 3) % 4], k)
        screen.blit(pika, pika.get_rect(center=(int(cx), int(cy))))


class FlyScene(GameState):
    """Parts 1 and 2; go() then takes you there and Landing plays over the new map."""
    def __init__(self, game, go, style=None, riders=None, pump=None):
        super().__init__(game)
        from src.states.systems import fly_stages
        self.go, self.t, self.done, self.pump = go, 0, False, pump
        self.guest = style is not None
        usable = fly_stages.usable(game)
        style = style if style in usable or style in FLAT else None
        self.style = style or fly_stages.pick(game) or random.choice(tuple(FLAT))
        self.riders = riders or _players(game)
        self.carry = Carrier(game, self.riders)
        self.map = map_behind(getattr(game, "current_state", None))
        self.snapshot = game.screen.copy()
        self.at, self.waited, self.stage, self.bg, self.light = None, 0, None, None, None
        if self.style in FLAT:
            raw = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "fly", FLAT[self.style])).convert()
            k = game.height / raw.get_height()
            self.bg = pygame.transform.scale(raw, (int(raw.get_width() * k), game.height))
        else:
            self.stage = fly_stages.Stage(game, self.style)
            try:
                from src.world import day_light
                self.light = day_light.light(game, game.story_manager.get_current_region())
            except Exception:
                self.light = None
        host = getattr(game, "coop_host", None)
        if host is not None:  # (everyone sees it: the same one)
            for pid in list(host.guests):
                host.send(pid, {"t": "event", "fly": {"style": self.style, "riders": self.riders}})

    @property
    def part(self):
        return "up" if self.t < UP else "over"

    def finish(self):
        if not self.done:
            self.done = True
            if self.stage is not None:
                self.stage.release()
                self.stage = None
            _white(self.game.screen, 1)   # (the change of area starts, and is hidden, in the white)
            self.game.fly_arrival = Landing(self.game, self.riders, self.map if self.guest else None)
            self.go()

    def handle_events(self, events):
        if any(e.type == pygame.MOUSEBUTTONDOWN or e.type == pygame.KEYDOWN for e in events):
            self.finish()

    def update(self):
        if self.pump is not None and not self.pump():
            return
        if self.stage is not None and not self.stage.ready:
            try:
                self.stage.step(0.012 if self.t < UP - 1 else 0.06)
            except Exception:   # (a place that won't load: straight to the landing)
                self.finish()
                return
        if self.t == UP - 1 and self.stage is not None and not self.stage.ready:
            self.waited += 1
            if self.waited > WAIT_STAGE:
                self.finish()
            return
        self.t += 1
        if self.t >= UP + OVER:
            self.finish()

    # ---------------------------------------------------------------- part 1: out of the map
    def _draw_up(self, screen):
        W, H, t = self.game.width, self.game.height, self.t
        if self.at is None:
            self.at = spot(self.map) if self.map is not None else None
        if self.map is not None:
            draw_map(self.map, "hide" if t >= DOWN_TO_YOU else None)
        else:
            screen.blit(self.snapshot, (0, 0))
        r = self.at or pygame.Rect(W // 2 - 29, int(H * 0.5), 58, LONG)
        k = max(0.6, min(1.8, r.h / LONG))
        if self.map is not None:
            low = room_above(self.map, r, k) * _ease_out(t / 14)
            lower_map(screen, self.map, low)
            r = r.move(0, int(low))
        stop = r.top - self.carry.drop(k)   # (Pikachu's middle when the rope's end is at your hands)
        screen.set_clip(frame_of(self.map) if self.map is not None else None)
        if t < DOWN_TO_YOU:
            u = _ease_out(t / DOWN_TO_YOU)
            self.carry.draw(screen, r.centerx - (1 - u) * W * 0.42, stop - (1 - u) * (stop + 220 * k), t, k, 0, 1.2 - u)
        elif t < DOWN_TO_YOU + GRAB:   # (your weight on the rope: it dips)
            u = (t - DOWN_TO_YOU) / GRAB
            self.carry.draw(screen, r.centerx, stop + math.sin(u * math.pi) * 10 * k, t, k, 1, u * 0.3)
        else:
            u = (t - DOWN_TO_YOU - GRAB) / max(1, RISE - 1)
            up = _ease_in(u) * (r.bottom + 40 + 90 * k * (len(self.riders) - 1))
            n = min(len(self.riders), 1 + int(up / (75 * k)))   # (friends catch hold as the rope's end passes them)
            self.carry.draw(screen, r.centerx + 30 * u * u, stop - up, t, k, n, 0.3 + 0.7 * u)
        screen.set_clip(None)
        _white(screen, (t - (UP - 8)) / 7)

    # ---------------------------------------------------------------- part 2: over the peaks, under the sea
    def _draw_over(self, screen):
        W, H, t = self.game.width, self.game.height, self.t - UP
        u = t / OVER
        sea = False
        if self.stage is not None and self.stage.ready:
            screen.blit(self.stage.draw((W, H), u, t / FPS, self.light), (0, 0))
            sea = bool(self.stage.spec.get("sea"))
        elif self.bg is not None:
            x = (t * (18 if self.style == "sky" else 14)) % self.bg.get_width()
            screen.blit(self.bg, (-x, 0))
            if self.bg.get_width() - x < W:
                screen.blit(self.bg, (self.bg.get_width() - x, 0))
        if u < 0.25:
            x = -180 + (W * 0.4 + 180) * _ease_out(u / 0.25)
        elif u < 0.78:
            x = W * (0.4 + 0.12 * (u - 0.25) / 0.53)
        else:
            x = W * 0.52 + (W * 0.48 + 220) * _ease_in((u - 0.78) / 0.22)
        y = H * (0.3 if len(self.riders) < 3 else 0.12) + 14 * math.sin(t / 6)
        if sea:   # (in the water's own light)
            layer = pygame.Surface((W, H), pygame.SRCALPHA)
            self.carry.draw(layer, x, y, int(t * 0.7), 1.25, None, 0.8)
            layer.fill((150, 205, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(layer, (0, 0))
        else:
            self.carry.draw(screen, x, y, t, 1.25)
        _white(screen, max(1 - t / 7, (t - (OVER - 8)) / 7))

    def draw(self):
        screen = self.game.screen
        if self.done:
            _white(screen, 1)
        elif self.part == "up":
            self._draw_up(screen)
        else:
            self._draw_over(screen)


class Landing:
    """Part 3, over the map you've come to (game.fly_arrival, played by Game._frame): Pikachu lowers you onto your spot, lets
    go and flies off. Till you're down the map waits; after, you can walk while it goes."""
    def __init__(self, game, riders, old_map=None):
        self.game, self.riders = game, riders
        self.carry = Carrier(game, riders)
        self.t, self.at, self.done, self.waited = 0, None, False, 0
        self.leaving = (old_map, getattr(old_map, "area", None)) if old_map is not None else None   # (a guest: the host's
        #                                                                       trip takes a moment longer, so wait for it)

    def _state(self):
        return self.game.current_state

    def _travelling(self):
        """Still on the way (the change of area, behind the white)."""
        s = self._state()
        if type(s).__name__ == "AreaTransitionState":
            return bool(getattr(s, "quick", None))
        if isinstance(s, FlyScene):
            return True
        if self.leaving and s is self.leaving[0] and getattr(s, "area", None) == self.leaving[1] and self.waited < 3 * FPS:
            return True
        return False

    def holding(self):
        """True while the map waits for you to be set down."""
        return not self.done and is_map(self._state()) and self.t < LOWER and not self._travelling()

    def events(self, events):
        """A tap (or a key) on the way down: down at once. Nothing reaches the map till then."""
        if self.done or self._travelling() or not is_map(self._state()) or self.t >= LOWER:
            return events
        press = (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN)
        if any(e.type in press for e in events) and self.t > 2:
            self.end()
        return [e for e in events if e.type not in press + (pygame.MOUSEBUTTONUP,)]

    def end(self):
        self.done = True
        if getattr(self.game, "fly_arrival", None) is self:
            self.game.fly_arrival = None

    def _no_wipe(self):
        from src.vfx import area_changes   # (the white is this scene's own: no second fade over it)
        self.game._fade_left = 0
        if getattr(self.game, "area_wipe", None) is not None:
            if area_changes.ACTIVE is self.game.area_wipe:
                area_changes.ACTIVE = None
            self.game.area_wipe = None

    def draw(self):
        """Draws the frame in the map's place. True when it did."""
        s, screen = self._state(), self.game.screen
        if self._travelling():
            self.waited += 1
            self._no_wipe()
            _white(screen, 1)
            return True
        if not is_map(s):
            if type(s).__name__ != "AreaTransitionState":   # (somewhere else altogether, or a town that's a menu)
                self.end()
            return False
        W, t = self.game.width, self.t
        if t == 0:
            self._no_wipe()
        if t < LOWER:
            if t in (0, 8, 20):   # (the camera settles as you arrive)
                self.at = spot(s)
            draw_map(s, "hide")
        else:
            s.draw()
        r = self.at
        k = max(0.6, min(1.8, r.h / LONG))
        if t < LOWER:
            v = max(0.0, (t - LOWER * 0.45) / (LOWER * 0.55))
            low = room_above(s, r, k) * (1 - v * v * (3 - 2 * v))
            lower_map(screen, s, low)
            r = r.move(0, int(low))
        stop = r.top - self.carry.drop(k)
        screen.set_clip(frame_of(s))
        if t < LOWER:
            u = _ease_out(t / LOWER)
            high = stop + 220 * k + 60 + 90 * k * len(self.riders)
            n = len(self.riders) if u < 0.55 else 1   # (friends let go first)
            self.carry.draw(screen, r.centerx - (1 - u) * W * 0.12, stop - (1 - u) * high, t, k, n, 1 - u)
        else:
            u = (t - LOWER) / AWAY
            self.carry.draw(screen, r.centerx + W * 0.5 * _ease_in(u), stop - _ease_in(u) * (stop + 260 * k), t, k, 0, 0.6)
        screen.set_clip(None)
        _white(screen, 1 - t / 9)
        self.t += 1
        if self.t >= LOWER + AWAY:
            self.end()
        return True
