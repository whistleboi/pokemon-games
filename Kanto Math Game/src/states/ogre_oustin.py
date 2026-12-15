"""Ogre Oustin' - Kitakami's festival game, played (Jordan 12-09: "Ogre Oustin' as a minigame you play").

As The Teal Mask runs it (Bulbapedia, "Ogre Oustin'"): you ride your Koraidon / Miraidon round one of Kitakami's fields,
popping the ogre balloons - red, green, blue and gray, one for each of Ogerpon's masks - for the Berries inside (a Liechi,
Salac, Apicot or Ganlon Berry), and carry them back to the Berry Tables at your base. Your pouch holds 30. Once the tables
have Berries on them, wild Pokemon come for them - Skwovet and Munchlax, then Greedent, and in the higher stages a fast
Snorlax (never on Easy) - and every Berry they eat comes off your total: scare them off. Each stage is 120 seconds, and
by its end the tables must hold 10 Berries more than the last stage needed (10, 20, 30... each stage's tables start
empty; the Berries banked count to your score). Easy is 3 stages, Normal 6,
Hard 10. Heading back to base at once (the BASE button) throws away what you carry. The field is one of six, picked at
random: Apple Hills, Kitakami Wilds, Paradise Barrens, Reveler's Road, Wistful Fields' north or south - the real map,
seen from above, the game's own ground (town_maps.json's picture, drawn as the flat map view draws it).

Controls: arrow keys / WASD to ride (or hold the mouse / a finger where to go); SPACE or R scares off the Pokemon near
you; B or the BASE button rides back to base. The festival's first round (the story's, with Kieran) is Easy, and Kieran
guards the tables. Scores and prizes: src/world/ogre_oustin.py. on_done(result) at the end."""
import math
import random
import types

import pygame

from src.states.base import GameState
from src.ui import theme

MODES = {"EASY": 3, "NORMAL": 6, "HARD": 10}
STAGE_SECONDS = 120
BREAK_SECONDS = 5          # (between stages: ride out and spread out before the clock starts)
POUCH = 30
PER_STAGE = 10             # (one player: the tables must hold 10 x the stage's number - Bulbapedia's table)
DT = 1.0 / 60              # (a frame)
# The fields: (map, its name, which half). Kitakami Wilds is the Timeless Woods' map (town_maps' key for it).
ARENAS = [("APPLE_HILLS", "Apple Hills", None), ("KITAKAMI_TIMELESS_WOODS", "Kitakami Wilds", None),
          ("KITAKAMI_PARADISE_BARRENS", "Paradise Barrens", None), ("KITAKAMI_REVELERS_ROAD", "Reveler's Road", None),
          ("WISTFUL_FIELDS", "Wistful Fields (North)", "north"), ("WISTFUL_FIELDS", "Wistful Fields (South)", "south")]
# The balloons: Ogerpon's masks - Hearthflame red (Liechi: Attack), Teal green (Salac: Speed), Wellspring blue (Apicot: Sp. Def),
# Cornerstone gray (Ganlon: Defense)
BALLOONS = [("RED", (226, 64, 52), "LIECHI_BERRY"), ("GREEN", (64, 176, 84), "SALAC_BERRY"),
            ("BLUE", (62, 112, 226), "APICOT_BERRY"), ("GRAY", (150, 150, 160), "GANLON_BERRY")]
# The invaders: species -> (name, speed in tiles a second, seconds a Berry takes it to eat, Berries it eats before it's full
# and wanders off)
INVADERS = {819: ("Skwovet", 1.7, 2.4, 3), 446: ("Munchlax", 1.4, 2.0, 4), 820: ("Greedent", 1.6, 1.5, 6),
            143: ("Snorlax", 2.4, 1.0, 10)}
WIN_W, WIN_H = 44, 30      # (the field, in tiles)
S = 34                     # (px a tile on screen)
RIDE_SPEED = 6.0           # (tiles a second: riding)
SCARE_RADIUS, SCARE_COOLDOWN = 3.6, 0.8
TOUCH = 0.95               # (how near you pop a balloon)
TABLE_REACH = 1.9          # (how near you drop your Berries on the tables)
BALLOON_COUNT = 30          # (balloons out at once at most)
BALLOON_GAP = 3.0           # (seconds: a new row floats in)
ROW = (3, 6)                # (a row of balloons, one colour, a Berry in each: as the game strings them across the field)
BALLOON_ART = (1, 0, 2, 3)   # (BALLOONS' red, green, blue, gray -> Scarlet's own balloon pictures, assets/graphics/ogre_oustin/
#   balloon_<n>.png: its ogre balloon model ob1010 drawn with each mask's texture by dev/builders/build_ogre_balloons.py -
#   0 Teal (green), 1 Hearthflame (red), 2 Wellspring (blue), 3 Cornerstone (gray). Jordan 12-09: "use the actual
#   ogerpon balloon assets")
TURN = 150.0                # (degrees a second: turning, behind-you view)
SEA = set("o[]{}:")


FIELDS_DIR = "graphics/ogre_oustin"   # (assets/graphics/ogre_oustin: the six fields baked from Scarlet's scenes - fields.json, <slug>.jpg)
_BAKED = {}


def slug(name):
    return "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_")


def baked_fields(game):
    """{field name: {"origin": [x0, y0]}} from assets/graphics/ogre_oustin/fields.json ({} if none)."""
    import json
    import os
    root = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
    if root not in _BAKED:
        try:
            with open(os.path.join(root, FIELDS_DIR, "fields.json"), encoding="utf-8") as f:
                _BAKED[root] = json.load(f)
        except (OSError, ValueError):
            _BAKED[root] = {}
    return _BAKED[root]


def need(stage):
    """Berries the tables must hold at the end of this stage (1-based)."""
    return PER_STAGE * int(stage)


def invaders_for(mode, stage):
    """Who comes for the Berries in this stage: Skwovet and Munchlax first, Greedent from the middle stages, Snorlax in the
    higher ones (not on Easy)."""
    n = MODES.get(mode, 3)
    kinds = [819, 446]
    if stage >= max(2, math.ceil(n * 0.4)):
        kinds.append(820)
    if mode != "EASY" and stage >= max(3, math.ceil(n * 0.6)):
        kinds.append(143)
    return kinds


def spawn_gap(mode, stage):
    """Seconds between invaders while the tables hold Berries: sooner as the stages go on."""
    return max(3.0, {"EASY": 9.0, "NORMAL": 8.0, "HARD": 7.0}.get(mode, 9.0) - 0.45 * (stage - 1))


# ------------------------------------------------------------------------------------------------ the field
class Arena:
    """One of Kitakami's fields: WIN_W x WIN_H tiles of the real map round its most open spot, its picture and where you
    can ride. base: the Berry Tables' tile."""

    def __init__(self, game, key, name, half=None, rng=None):
        self.game, self.key, self.name, self.half = game, key, name, half
        self.spec, self.origin = None, (0, 0)   # (the map's own picture spec, untouched: its live 3D scene)
        self.rng = rng or random.Random()
        self.grid, self.image, self.kinds, self.roofs, self.theme = None, None, {}, None, None
        try:
            self._from_map(game)
        except Exception:   # (no such map here: a plain meadow, so the game still plays)
            self.grid = None
        if self.grid is None:
            self._meadow()
        self.w, self.h = len(self.grid[0]), len(self.grid)
        self.open = [[self._open_cell(self.grid[y][x]) for x in range(self.w)] for y in range(self.h)]
        self.base = self._base()
        self.reach = self._reachable()   # (the ground you can ride to from the tables: no balloon on a cut-off ledge)

    @staticmethod
    def _open_cell(c):
        from src.dungeon import art as _art
        return c in _art.OPEN and c not in SEA

    def _from_map(self, game):
        from src.states.overworld import dungeon as _dg
        m = (_dg.recipe_for(game, self.key) or {}).get("art") or {}
        fl = (m.get("floors") or [m])[0] if m.get("floors") else m
        full = fl.get("art") or m.get("art") or []
        if not full:
            return
        H, W = len(full), len(full[0])
        ww, wh = min(WIN_W, W), min(WIN_H, H)
        baked = (baked_fields(game).get(self.name) or {}).get("origin")
        if baked:   # (the field baked with its picture: dev/builders/build_ogre_oustin_fields.py)
            at = (int(baked[0]), int(baked[1]))
        else:
            got = self.candidates(full)
            if not got:
                return
            at = got[0][1:]
        x0, y0 = at
        self.grid = [row[x0:x0 + ww] for row in full[y0:y0 + wh]]
        self.kinds = m.get("buildings", {})
        r = dict(fl.get("roofs") or m.get("roofs") or {})
        self.spec = r.get("_picture") if isinstance(r.get("_picture"), dict) else None
        if isinstance(r.get("_picture"), dict):   # (the map's own picture, shifted to the window: as the flat map view does)
            pc = dict(r["_picture"]); a0 = pc.get("at") or [0, 0]
            pc["at"] = [a0[0] + x0, a0[1] + y0]; r["_picture"] = pc
        self.roofs, self.theme = r or None, fl.get("theme") or m.get("theme")
        self.origin = (x0, y0)

    def candidates(self, full):
        """Windows for the field, best first: [(score, x0, y0)]. Well inside the map (its edges are padding), mostly open
        ground with some trees and rocks in it (about 80% open: Scarlet's fields are open meadows), in this field's half."""
        H, W = len(full), len(full[0])
        ww, wh = min(WIN_W, W), min(WIN_H, H)
        y_lo, y_hi = 0, H
        if self.half == "north":
            y_hi = H // 2 + wh // 2
        elif self.half == "south":
            y_lo = H // 2 - wh // 2
        pre = [[0] * (W + 1) for _ in range(H + 1)]   # (a running count of open tiles: any window's count at once)
        for y in range(H):
            row, acc, up, cur = full[y], 0, pre[y], pre[y + 1]
            for x in range(W):
                acc += 1 if self._open_cell(row[x]) else 0
                cur[x + 1] = up[x + 1] + acc
        m = 8 if min(W - ww, H - wh) > 20 else 0
        out = []
        for y0 in range(max(m, y_lo), max(y_lo, min(H - m, y_hi) - wh) + 1, 3):
            for x0 in range(m, W - ww - m + 1, 3):
                n = pre[y0 + wh][x0 + ww] - pre[y0][x0 + ww] - pre[y0 + wh][x0] + pre[y0][x0]
                k = n / float(ww * wh)
                if k >= 0.6:
                    out.append((-abs(k - 0.82), x0, y0))
        out.sort(reverse=True)
        return out

    def _meadow(self):
        rng = random.Random(7)
        g = []
        for y in range(WIN_H):
            row = []
            for x in range(WIN_W):
                edge = x in (0, WIN_W - 1) or y in (0, WIN_H - 1)
                row.append("T" if edge or rng.random() < 0.05 else ("," if rng.random() < 0.3 else "."))
            g.append("".join(row))
        self.grid, self.kinds, self.roofs, self.theme = g, {}, None, None

    def picture(self):
        """The field's picture at S px a tile (made once): Scarlet's own ground from above, else the flat map's, else plain."""
        if self.image is None:
            img = self._baked_picture()
            if img is None:
                img = self._live_picture()
            if img is None:
                try:
                    from src.dungeon import art as _art
                    from src.states.overworld.dungeon import TILE
                    img = pygame.transform.smoothscale(_art.surface(self.grid, self.kinds, TILE, self.roofs, self.theme),
                                                       (self.w * S, self.h * S))
                except Exception:
                    img = None
            if img is None:
                img = pygame.Surface((self.w * S, self.h * S))
                for y in range(self.h):
                    for x in range(self.w):
                        img.fill((112, 176, 88) if self.open[y][x] else (54, 92, 56), (x * S, y * S, S, S))
            self.image = img
        return self.image

    def _baked_picture(self):
        import os
        if not (baked_fields(self.game).get(self.name) or {}).get("origin"):
            return None
        root = getattr(self.game.assets, "assets_dir", None) or "assets"
        try:
            img = pygame.image.load(os.path.join(root, FIELDS_DIR, slug(self.name) + ".jpg"))
        except (pygame.error, OSError, FileNotFoundError):
            return None
        return pygame.transform.smoothscale(img, (self.w * S, self.h * S))

    LIVE_FOV = 14.0   # (degrees: a narrow lens from high up - the field nearly flat, as a map)

    def _live_picture(self):
        """The field as Scarlet draws it, seen from straight above (the live 3D scene behind the map: src/dungeon/live3d.py),
        cut to the window's tiles; None where there's no scene (no 3D card, the checks)."""
        spec = self.spec or {}
        if getattr(self.game, "live3d", True) is False or not str(spec.get("f") or "").startswith("sv_ground/"):
            return None
        try:
            from src.dungeon import live3d
            if not live3d.available(self.game):
                return None
            sc = live3d.scene_of(self.game, spec.get("f"), spec.get("at"))
            if sc is None:
                return None
            x0, y0 = self.origin
            cx, cy = x0 + self.w / 2, y0 + self.h / 2
            hs = [v for v in (sc.ground_at(int(x0 + i), int(y0 + j)) for i in range(0, self.w, 4) for j in range(0, self.h, 4)) if v is not None]
            gy = sorted(hs)[len(hs) // 2] if hs else 0.0
            half = math.radians(self.LIVE_FOV / 2)
            dist = (self.h / 2 + 2) / math.tan(half)
            size = (int(self.w * S * 1.1), int(self.h * S * 1.1))
            cam = live3d.follow(cx, gy, sc.wz(cx, cy), 89.5, dist, 0.0, self.LIVE_FOV)
            shot = sc.render(size, cam, backdrop=False)
            a = sc.project(size, cam, (x0, gy, sc.wz(x0, y0)))
            b = sc.project(size, cam, (x0 + self.w, gy, sc.wz(x0 + self.w, y0 + self.h)))
            if not a or not b or b[0] - a[0] < 50 or b[1] - a[1] < 50:
                return None
            box = pygame.Rect(int(a[0]), int(a[1]), int(b[0] - a[0]), int(b[1] - a[1])).clip(shot.get_rect())
            return pygame.transform.smoothscale(shot.subsurface(box).copy(), (self.w * S, self.h * S))
        except Exception:
            return None

    def walk(self, x, y):
        tx, ty = int(math.floor(x)), int(math.floor(y))
        return 0 <= tx < self.w and 0 <= ty < self.h and self.open[ty][tx]

    def _flood(self, start):
        """{tile: steps from start} over the open ground joined to it."""
        dist, todo = {start: 0}, [start]
        for x, y in todo:   # (todo grows as it goes: a breadth-first walk)
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in dist and 0 <= nx < self.w and 0 <= ny < self.h and self.open[ny][nx]:
                    dist[(nx, ny)] = dist[(x, y)] + 1
                    todo.append((nx, ny))
        return dist

    def _base(self):
        """The Berry Tables' tile: in the widest stretch of ground joined together, its most open spot near the middle."""
        seen, biggest = set(), set()
        for y in range(self.h):
            for x in range(self.w):
                if self.open[y][x] and (x, y) not in seen:
                    part = set(self._flood((x, y)))
                    seen |= part
                    if len(part) > len(biggest):
                        biggest = part
        cx, cy = self.w / 2, self.h / 2
        best, at = None, (int(cx), int(cy))
        for x, y in biggest:
            if 2 <= x < self.w - 2 and 2 <= y < self.h - 2:
                room = sum(self.open[y + dy][x + dx] for dy in (-2, -1, 0, 1, 2) for dx in (-2, -1, 0, 1, 2))
                score = room * 4 - math.hypot(x - cx, y - cy)
                if best is None or score > best:
                    best, at = score, (x, y)
        return at[0] + 0.5, at[1] + 0.5

    def _reachable(self):
        """The ground you can ride to from the tables, each tile's steps to them (the invaders follow these)."""
        self.steps = self._flood((int(self.base[0]), int(self.base[1])))
        return set(self.steps)

    def next_step(self, x, y):
        """Where a Pokemon at (x, y) heads for the tables along the ground: the middle of the next tile nearer them."""
        t = (int(math.floor(x)), int(math.floor(y)))
        here = self.steps.get(t)
        if here is None:
            return self.base
        best = min(((nx, ny) for nx, ny in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1))
                    if (nx, ny) in self.steps), key=lambda q: self.steps[q], default=t)
        return (best[0] + 0.5, best[1] + 0.5) if self.steps.get(best, here) < here else self.base

    def open_tiles(self, near=None, lo=0.0, hi=1e9):
        out = []
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in self.reach:
                    d = math.hypot(x + 0.5 - near[0], y + 0.5 - near[1]) if near else 0
                    if lo <= d <= hi:
                        out.append((x + 0.5, y + 0.5))
        return out


# ------------------------------------------------------------------------------------------------ the game
class OgreOustinState(GameState):
    def __init__(self, game, on_done=None, mode=None, story_round=False, play=None, arena=None, rng=None,
                 allowed=None):
        super().__init__(game)
        self.rng = rng or random.Random()
        self.on_done = on_done
        self.story_round = story_round
        self.play = play   # (the map you came from: its sprite makers, for you and the Pokemon)
        self.mode = "EASY" if story_round else mode
        self.allowed = list(allowed or MODES)   # (the difficulties open: src/world/ogre_oustin.unlocked)
        if arena is None:
            key, name, half = self.rng.choice(ARENAS)
            arena = Arena(game, key, name, half, self.rng)
        self.arena = arena
        self.phase = "MENU" if self.mode is None else "READY"
        self.stage, self.cleared = 1, 0
        self.pos = list(self.arena.base)
        self.facing = (0, 1)
        self.carry = 0                       # (Berries in your pouch)
        self.carry_c = [0] * len(BALLOONS)   # (... by colour: the pouches at the top right)
        self.table_c = [0] * len(BALLOONS)   # (on the tables by colour: the four table counters)
        self.yaw = 0.0                       # (degrees: which way you face, the camera behind you; 0 = north)
        self._sc = None                      # (the field's live 3D scene: None not looked yet, False none)
        self.table = 0                       # (Berries on the tables, this stage)
        self.banked = 0                      # (Berries on the tables at the end of each stage cleared: the score)
        self.best = 0
        self.timer = BREAK_SECONDS
        self.balloons, self.invaders, self.pops, self.notes = [], [], [], []
        self.scare_cd, self.scare_fx, self.spawn_t = 0.0, 0.0, 0.0
        self.guard_t = 0.0                   # (Kieran's next scare, in the story round)
        self.pointer = None
        self.result = None
        self.frames = 0
        bx, by = self.arena.base
        self.tables = [(bx - 1.2, by - 0.9), (bx + 1.2, by - 0.9), (bx - 1.2, by + 0.9), (bx + 1.2, by + 0.9)]
        if self.phase == "READY":
            self._fill_balloons()

    def start(self):
        self.game.transitioning = False
        self.game.ui_manager.elements.clear()

    # ------------------------------------------------------------------ the field's things
    def _fill_balloons(self, upto=BALLOON_COUNT):
        """Rows of balloons, one colour each, a Berry in every balloon (Scarlet strings them in lines across the field)."""
        spots = self.arena.open_tiles(self.arena.base, 3.0)
        self.rng.shuffle(spots)
        taken = {(int(b["x"]), int(b["y"])) for b in self.balloons}
        for x, y in spots:
            if len(self.balloons) >= upto:
                break
            if (int(x), int(y)) in taken:
                continue
            colour = self.rng.randrange(len(BALLOONS))
            a = self.rng.random() * 6.283
            dx, dy = math.cos(a) * 0.9, math.sin(a) * 0.9
            for k in range(self.rng.randint(*ROW)):
                bx, by = x + dx * k, y + dy * k
                t = (int(bx), int(by))
                if len(self.balloons) >= upto or t not in self.arena.reach or t in taken:
                    break
                self.balloons.append({"x": bx, "y": by, "c": colour, "n": 1, "bob": k * 0.7})
                taken.add(t)

    def _spawn_invader(self):
        kinds = invaders_for(self.mode, self.stage)
        pid = self.rng.choice(kinds)
        spots = self.arena.open_tiles(self.arena.base, 9.0, 16.0) or self.arena.open_tiles(self.arena.base, 5.0)
        if not spots:
            return
        x, y = self.rng.choice(spots)
        self.invaders.append({"id": pid, "x": x, "y": y, "eat": 0.0, "flee": 0.0, "face": (0, 1)})

    def scare(self):
        """Scare off the Pokemon near you (as the R button does): they run and are gone."""
        if self.scare_cd > 0 or self.phase != "PLAY":
            return 0
        self.scare_cd, self.scare_fx = SCARE_COOLDOWN, 0.35
        n = 0
        for v in self.invaders:
            if v["flee"] <= 0 and math.hypot(v["x"] - self.pos[0], v["y"] - self.pos[1]) <= SCARE_RADIUS:
                v["flee"] = 1.4
                n += 1
        return n

    def to_base(self):
        """Ride straight back to base: what you carry is thrown away (as in the game)."""
        if self.phase not in ("PLAY", "READY"):
            return
        if self.carry:
            self._note(f"Back to the tables - the {self.carry} Berries you carried are gone!")
        self.carry = 0
        self.carry_c = [0] * len(BALLOONS)
        self.pos = list(self.arena.base)

    def _note(self, text, secs=2.2):
        self.notes.append([text, secs])
        self.notes = self.notes[-3:]

    # ------------------------------------------------------------------ a frame
    def _move(self, dx, dy, dt):
        if not (dx or dy):
            return
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        self.facing = (int(round(dx)), int(round(dy))) if abs(dx) > abs(dy) * 0.4 or abs(dy) > abs(dx) * 0.4 else self.facing
        if abs(dx) >= abs(dy):
            self.facing = (1 if dx > 0 else -1, 0)
        else:
            self.facing = (0, 1 if dy > 0 else -1)
        step = RIDE_SPEED * dt
        nx, ny = self.pos[0] + dx * step, self.pos[1] + dy * step
        if self.arena.walk(nx, self.pos[1]):
            self.pos[0] = nx
        if self.arena.walk(self.pos[0], ny):
            self.pos[1] = ny

    def _input_dir(self):
        keys = pygame.key.get_pressed()
        if self._scene() is not None:   # (behind you: left / right turn you and the camera, up rides on, down backs off)
            turn = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
            if self.pointer is not None:   # (held on the picture: turn toward that side, ride on)
                turn = max(-1.0, min(1.0, (self.pointer[0] - self.game.width / 2) / (self.game.width / 4)))
            self.yaw = (self.yaw - turn * TURN * DT) % 360
            go = (keys[pygame.K_UP] or keys[pygame.K_w] or self.pointer is not None) - (keys[pygame.K_DOWN] or keys[pygame.K_s]) * 0.6
            a = math.radians(self.yaw)
            return -math.sin(a) * go, -math.cos(a) * go
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        if not (dx or dy) and self.pointer is not None:
            wx, wy = self._to_world(self.pointer)
            ddx, ddy = wx - self.pos[0], wy - self.pos[1]
            if math.hypot(ddx, ddy) > 0.3:
                dx, dy = ddx, ddy
        return dx, dy

    def tick(self, dt=DT, move=None):
        """One frame of play (move: (dx, dy) to ride that way, else the keys / pointer)."""
        self.frames += 1
        for n in self.notes:
            n[1] -= dt
        self.notes = [n for n in self.notes if n[1] > 0]
        self.pops = [[x, y, c, t - dt] for x, y, c, t in self.pops if t - dt > 0]
        if self.phase not in ("READY", "PLAY"):
            return
        self._move(*(move if move is not None else self._input_dir()), dt)
        self.scare_cd = max(0.0, self.scare_cd - dt)
        self.scare_fx = max(0.0, self.scare_fx - dt)
        # balloons: touch one to pop it
        for b in list(self.balloons):
            if math.hypot(b["x"] - self.pos[0], b["y"] - self.pos[1]) <= TOUCH:
                self.balloons.remove(b)
                self.pops.append([b["x"], b["y"], b["c"], 0.4])
                room = POUCH - self.carry
                if room <= 0:
                    self._note("Your pouch is full! Take the Berries to the tables.")
                else:
                    got = min(room, b["n"])
                    self.carry += got
                    self.carry_c[b["c"]] += got
        self.balloon_t = getattr(self, "balloon_t", BALLOON_GAP) - dt
        if self.balloon_t <= 0:
            self.balloon_t = BALLOON_GAP
            self._fill_balloons(min(BALLOON_COUNT, len(self.balloons) + 1))
        # the tables: drop off what you carry
        if self.carry and any(math.hypot(tx - self.pos[0], ty - self.pos[1]) <= TABLE_REACH for tx, ty in self.tables):
            self.table += self.carry
            self._split(self.carry_c, self.carry)
            self.table_c = [a + b for a, b in zip(self.table_c, self.carry_c)]
            self._note(f"+{self.carry} Berr{'y' if self.carry == 1 else 'ies'} on the tables!")
            self.carry = 0
        self.timer -= dt
        if self.phase == "READY":
            if self.timer <= 0:
                self.phase, self.timer, self.spawn_t = "PLAY", STAGE_SECONDS, spawn_gap(self.mode, self.stage)
                self._note(f"Stage {self.stage}: get {need(self.stage)} Berries on the tables!")
            return
        self._invaders_tick(dt)
        if self.timer <= 0:
            self._stage_end()
        self._split(self.carry_c, self.carry)
        self._split(self.table_c, self.table)

    def _split(self, by_colour, total):
        """Keep a by-colour count in step with its total (eaten, thrown away, a new stage): the biggest colours lose first."""
        while sum(by_colour) > total:
            by_colour[by_colour.index(max(by_colour))] -= 1
        if sum(by_colour) < total:
            by_colour[0] += total - sum(by_colour)

    def _invaders_tick(self, dt):
        if self.table > 0:
            self.spawn_t -= dt
            if self.spawn_t <= 0:
                self._spawn_invader()
                self.spawn_t = spawn_gap(self.mode, self.stage)
        bx, by = self.arena.base
        if self.story_round:   # (Kieran keeps watch by the tables: now and then he shoos off one that got there)
            self.guard_t -= dt
            if self.guard_t <= 0:
                self.guard_t = 4.0
                near = [v for v in self.invaders if v["flee"] <= 0 and math.hypot(v["x"] - bx, v["y"] - by) <= 3.0]
                if near:
                    near[0]["flee"] = 1.4
                    self._note("Kieran: Shoo! Go on!")
        for v in list(self.invaders):
            name, speed, eat, full = INVADERS[v["id"]]
            if v["flee"] > 0:   # (running off, then gone)
                v["flee"] -= dt
                ax, ay = v["x"] - self.pos[0], v["y"] - self.pos[1]
                d = math.hypot(ax, ay) or 1
                v["x"] += ax / d * speed * 1.8 * dt
                v["y"] += ay / d * speed * 1.8 * dt
                v["face"] = (1 if ax > 0 else -1, 0) if abs(ax) > abs(ay) else (0, 1 if ay > 0 else -1)
                if v["flee"] <= 0:
                    self.invaders.remove(v)
                continue
            tx, ty = min(self.tables, key=lambda t: math.hypot(t[0] - v["x"], t[1] - v["y"]))
            if math.hypot(tx - v["x"], ty - v["y"]) > 2.5:   # (far off: along the ground, round the cliffs)
                tx, ty = self.arena.next_step(v["x"], v["y"])
            ax, ay = tx - v["x"], ty - v["y"]
            d = max(1e-6, math.hypot(ax, ay))
            if d > 0.8 or (tx, ty) not in self.tables:
                v["x"] += ax / d * speed * dt
                v["y"] += ay / d * speed * dt
                v["face"] = (1 if ax > 0 else -1, 0) if abs(ax) > abs(ay) else (0, 1 if ay > 0 else -1)
                continue
            v["eat"] += dt   # (at the table: a Berry gone every so often)
            if v["eat"] >= eat and self.table > 0:
                v["eat"] = 0.0
                self.table -= 1
                v["ate"] = v.get("ate", 0) + 1
                if v["ate"] >= full:   # (full up: off it wanders)
                    v["flee"] = 2.0
                if self.rng.random() < 0.25:
                    self._note(f"{name} is eating your Berries!")

    def _stage_end(self):
        self.best = max(self.best, self.table)
        if self.table >= need(self.stage):
            self.cleared = self.stage
            self.banked += self.table
            if self.stage >= MODES[self.mode]:
                return self._finish(True)
            self.stage += 1
            self.phase, self.timer = "READY", BREAK_SECONDS
            self.invaders.clear()
            self.table = 0   # (the next stage's tables start empty)
            self._fill_balloons()   # (fresh rows across the field for it)
            self._note(f"Stage clear! Next: {need(self.stage)} Berries.", 3.0)
            return
        self._finish(False)

    def _finish(self, all_clear):
        self.phase = "END"
        self.invaders.clear()
        from src.world import ogre_oustin as _oo
        total = self.banked + (0 if all_clear else self.table)   # (a stage not cleared: what reached the tables still counts)
        self.result = {"mode": self.mode, "stages": MODES[self.mode], "cleared": self.cleared, "all_clear": bool(all_clear),
                       "berries": total, "score": _oo.score(total, self.cleared), "arena": self.arena.name,
                       "story_round": self.story_round}
        self.result["lines"] = _oo.reward(self.game, self.result)

    def leave(self):
        """Out of the game (the results read, or quit part-way: what's on the tables counts)."""
        if self.phase in ("READY", "PLAY"):
            self._finish(False)
        self.game.ui_manager.elements.clear()
        if self.on_done:
            self.on_done(self.result)

    # ------------------------------------------------------------------ events
    def _buttons(self):
        W, H = self.game.width, self.game.height
        return {"SCARE": pygame.Rect(24, H - 140, 300, 56), "BASE": pygame.Rect(24, H - 76, 300, 56)}

    def _mode_rects(self):
        W, H = self.game.width, self.game.height
        return {m: pygame.Rect(W // 2 - 190, int(H * 0.34) + i * 96, 380, 76) for i, m in enumerate(MODES)}

    def pick_mode(self, mode):
        if mode not in self.allowed:
            return self._note(f"{mode.title()} opens once you clear {list(MODES)[list(MODES).index(mode) - 1].title()}.")
        self.mode, self.phase, self.timer = mode, "READY", BREAK_SECONDS
        self._fill_balloons()

    def handle_events(self, events):
        for e in events:
            if self.phase == "MENU":
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    for m, r in self._mode_rects().items():
                        if r.collidepoint(e.pos):
                            self.pick_mode(m)
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                        self.pick_mode(list(MODES)[e.key - pygame.K_1])
                    elif e.key == pygame.K_ESCAPE:
                        return self.leave()
                continue
            if self.phase == "END":
                if (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1) or (e.type == pygame.KEYDOWN and e.key in (
                        pygame.K_RETURN, pygame.K_SPACE, pygame.K_z, pygame.K_ESCAPE)):
                    return self.leave()
                continue
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_SPACE, pygame.K_r):
                    self.scare()
                elif e.key in (pygame.K_b, pygame.K_y):
                    self.to_base()
                elif e.key == pygame.K_ESCAPE:
                    self._finish(False)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                bt = self._buttons()
                if bt["SCARE"].collidepoint(e.pos):
                    self.scare()
                elif bt["BASE"].collidepoint(e.pos):
                    self.to_base()
                else:
                    self.pointer = e.pos
            elif e.type == pygame.MOUSEMOTION and self.pointer is not None:
                self.pointer = e.pos
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                self.pointer = None

    def update(self):
        self.tick()

    # ------------------------------------------------------------------ drawing
    def _cam(self):
        W, H = self.game.width, self.game.height
        aw, ah = self.arena.w * S, self.arena.h * S
        cx = min(max(0, self.pos[0] * S - W / 2), max(0, aw - W)) if aw > W else -(W - aw) / 2
        cy = min(max(0, self.pos[1] * S - H / 2), max(0, ah - H)) if ah > H else -(H - ah) / 2
        return cx, cy

    def _to_world(self, p):
        cx, cy = self._cam()
        return (p[0] + cx) / S, (p[1] + cy) / S

    def _sprite(self, key, make, h):
        cache = self.__dict__.setdefault("_imgs", {})
        if key not in cache:
            try:
                img = make()
            except Exception:
                img = None
            if img is not None and img.get_height():
                k = h / img.get_height()
                img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(h))))
            cache[key] = img
        return cache[key]

    def _mon_img(self, pid, facing):
        play = self.play
        if play is None or not hasattr(play, "_follower_img"):
            return None
        mon = types.SimpleNamespace(id=pid, meta_id=None, form="normal", gender=None, is_shiny=False)
        return self._sprite(("mon", pid, facing, (pygame.time.get_ticks() // 160) % 4), lambda: play._follower_img(mon, facing),
                            S * (1.9 if pid == 143 else 1.3))

    def _legend_id(self):
        from src.world import paldea_version as pv
        inf = pv.info(self.game.story_manager) or {}
        return int(inf.get("legend_id") or 1007)

    def draw(self):
        screen = self.game.screen
        fonts = self.game.assets.fonts
        W, H = self.game.width, self.game.height
        screen.fill((24, 30, 24))
        if self.phase == "MENU":
            return self._draw_menu(screen, fonts)
        if self._scene() is not None:   # (12-09, Jordan's picture of the game: from behind you, low, on Scarlet's own field)
            self._draw3d(screen, fonts)
            self._draw_hud(screen, fonts)
            if self.phase == "END":
                self._draw_end(screen, fonts)
            return
        cx, cy = self._cam()
        screen.blit(self.arena.picture(), (-cx, -cy))
        to = lambda x, y: (int(x * S - cx), int(y * S - cy))
        t = pygame.time.get_ticks() / 1000.0
        # the Berry Tables, and what's on them
        per = [self.table // 4 + (1 if k < self.table % 4 else 0) for k in range(4)]
        for k, (tx, ty) in enumerate(self.tables):
            r = pygame.Rect(0, 0, int(S * 1.5), int(S * 0.9)); r.center = to(tx, ty)
            pygame.draw.rect(screen, (120, 78, 40), r, border_radius=6)
            pygame.draw.rect(screen, (70, 44, 22), r, 3, border_radius=6)
            for j in range(min(per[k], 12)):
                col = BALLOONS[(j + k) % 4][1]
                pygame.draw.circle(screen, col, (r.x + 8 + (j % 6) * (r.w - 16) // 5, r.y + 9 + (j // 6) * 12), 5)
        # balloons: the ogre's face on each
        for b in self.balloons:
            x, y = to(b["x"], b["y"] - 0.35 + 0.08 * math.sin(t * 2 + b["bob"]))
            col = BALLOONS[b["c"]][1]
            rad = int(S * (0.30 + 0.05 * b["n"]))
            pygame.draw.line(screen, (230, 230, 230), (x, y + rad), (x, y + rad + 10), 1)
            pygame.draw.circle(screen, col, (x, y), rad)
            pygame.draw.circle(screen, theme.mix(col, (255, 255, 255), 0.5), (x - rad // 3, y - rad // 3), max(2, rad // 4))
            pygame.draw.circle(screen, (30, 30, 30), (x - rad // 3, y), max(1, rad // 6))
            pygame.draw.circle(screen, (30, 30, 30), (x + rad // 3, y), max(1, rad // 6))
            pygame.draw.polygon(screen, (250, 240, 210), [(x - rad // 2, y - rad + 2), (x - rad // 3, y - rad - 6), (x - rad // 6, y - rad + 3)])
            pygame.draw.polygon(screen, (250, 240, 210), [(x + rad // 2, y - rad + 2), (x + rad // 3, y - rad - 6), (x + rad // 6, y - rad + 3)])
        for x, y, c, life in self.pops:   # (popping: a burst of the balloon's colour)
            px, py = to(x, y - 0.35)
            for a in range(8):
                ang = a * math.pi / 4
                d = (0.4 - life) * 90
                pygame.draw.circle(screen, BALLOONS[c][1], (int(px + math.cos(ang) * d), int(py + math.sin(ang) * d)), 3)
        # the invaders
        for v in self.invaders:
            img = self._mon_img(v["id"], v["face"])
            x, y = to(v["x"], v["y"])
            if img is not None:
                screen.blit(img, img.get_rect(midbottom=(x, y + S // 3)))
            else:
                pygame.draw.circle(screen, (90, 70, 60), (x, y), int(S * 0.4))
            if v["flee"] > 0:
                f = fonts["small"].render("!", True, (255, 230, 80))
                screen.blit(f, f.get_rect(midbottom=(x, y - S)))
        # Kieran by the tables (the story round)
        if self.story_round and self.play is not None and hasattr(self.play, "_stand_in_img"):
            look = "sheet:b2_c13.png"
            img = self._sprite(("kieran",), lambda: self.play._stand_in_img(look, {"face": "d"}), S * 1.5)
            if img is not None:
                bx, by = self.arena.base
                screen.blit(img, img.get_rect(midbottom=to(bx, by + 0.4)))
        # you, riding
        x, y = to(*self.pos)
        ride = self._mon_img(self._legend_id(), self.facing)
        if ride is not None:
            ride = pygame.transform.scale(ride, (int(ride.get_width() * 1.35), int(ride.get_height() * 1.35)))
            screen.blit(ride, ride.get_rect(midbottom=(x, y + S // 3)))
        me = None
        if self.play is not None and hasattr(self.play, "_player_img"):
            me = self._sprite(("me", self.facing), self.play._player_img, S * 1.4)
        if me is not None:
            screen.blit(me, me.get_rect(midbottom=(x, y - S // 3)))
        elif ride is None:
            pygame.draw.circle(screen, (230, 60, 50), (x, y), int(S * 0.45))
        if self.scare_fx > 0:   # (the scare: a ring going out)
            rr = int(SCARE_RADIUS * S * (1 - self.scare_fx / 0.35))
            pygame.draw.circle(screen, (255, 230, 80), (x, y), max(4, rr), 3)
        self._draw_hud(screen, fonts)
        if self.phase == "END":
            self._draw_end(screen, fonts)

    # ------------------------------------------------------------------ behind you, in 3D
    def _scene(self):
        """The field's live 3D scene (Scarlet's ground: src/dungeon/live3d.py), or None - no 3D here, or the checks'
        headless runs without it, which play the same game drawn from above."""
        if self._sc is None:
            self._sc = False
            spec = self.arena.spec or {}
            if getattr(self.game, "live3d", True) is not False and str(spec.get("f") or "").startswith("sv_ground/"):
                try:
                    from src.dungeon import live3d
                    if live3d.available(self.game):
                        self._sc = live3d.scene_of(self.game, spec.get("f"), spec.get("at")) or False
                except Exception:
                    self._sc = False
        return self._sc or None

    def _p3(self, x, y, up=0.0):
        """A spot on the field (its tiles) as a point in the scene: on the ground under it, up tiles above."""
        sc = self._sc
        wx, wy = self.arena.origin[0] + x, self.arena.origin[1] + y
        h = sc.ground_at(int(wx), int(wy))
        if h is None:
            h = getattr(self, "_last_h", 0.0)
        self._last_h = h
        return (wx, h + up, sc.wz(wx, wy))

    def _balloon_img(self, c):
        """An ogre balloon: Scarlet's own (BALLOON_ART), else one drawn here - the mask's face, horns, a string."""
        def own():
            import os
            root = getattr(self.game.assets, "assets_dir", None) or "assets"
            return pygame.image.load(os.path.join(root, FIELDS_DIR, f"balloon_{BALLOON_ART[c]}.png")).convert_alpha()

        def make():
            try:
                return own()
            except (pygame.error, OSError, FileNotFoundError):
                pass
            col = BALLOONS[c][1]
            img = pygame.Surface((64, 92), pygame.SRCALPHA)
            pygame.draw.line(img, (235, 235, 235), (32, 58), (32, 92), 2)
            pygame.draw.ellipse(img, col, (6, 8, 52, 54))
            pygame.draw.ellipse(img, theme.shade(col, 0.6), (6, 8, 52, 54), 3)
            pygame.draw.ellipse(img, theme.mix(col, (255, 255, 255), 0.55), (16, 16, 14, 10))
            for sx in (-1, 1):   # (the horns, the eyes, the fangs)
                pygame.draw.polygon(img, (250, 236, 200), [(32 + sx * 10, 14), (32 + sx * 18, 0), (32 + sx * 22, 18)])
                pygame.draw.ellipse(img, (30, 26, 30), (32 + sx * 11 - 5, 30, 10, 8))
                pygame.draw.polygon(img, (250, 250, 250), [(32 + sx * 7, 46), (32 + sx * 3, 46), (32 + sx * 5, 53)])
            pygame.draw.arc(img, (30, 26, 30), (20, 36, 24, 14), 3.4, 6.0, 2)
            return img
        return self._sprite(("balloon", c), make, 92)

    def _table_img(self):
        def make():
            img = pygame.Surface((96, 56), pygame.SRCALPHA)
            pygame.draw.rect(img, (70, 44, 22), (8, 26, 8, 30)); pygame.draw.rect(img, (70, 44, 22), (80, 26, 8, 30))
            pygame.draw.rect(img, (132, 86, 44), (0, 14, 96, 16), border_radius=4)
            pygame.draw.rect(img, (84, 52, 26), (0, 14, 96, 16), 2, border_radius=4)
            return img
        return self._sprite(("table",), make, 56)

    def _rider_img(self):
        """You on your ride, from behind (both pictures as the map draws them), as one picture."""
        frame = (pygame.time.get_ticks() // 160) % 4
        def make():
            ride = self._mon_img(self._legend_id(), (0, -1))
            me = None
            if self.play is not None and hasattr(self.play, "_player_img"):
                was = getattr(self.play, "facing", None)
                self.play.facing = (0, -1)   # (your back, as the camera behind you sees you)
                try:
                    me = self.play._player_img()
                finally:
                    self.play.facing = was
            if ride is None and me is None:
                return None
            mw, mh = me.get_size() if me is not None else (0, 0)
            if ride is not None and me is not None:   # (the ride a little bigger than you, you sat on its back)
                bb = ride.get_bounding_rect()
                k = mh * 1.15 / max(1, bb.height)
                ride = pygame.transform.scale(ride.subsurface(bb), (max(1, int(bb.width * k)), max(1, int(bb.height * k))))
            rw, rh = ride.get_size() if ride is not None else (0, 0)
            img = pygame.Surface((max(rw, mw), rh + int(mh * 0.45)), pygame.SRCALPHA)
            if me is not None:
                img.blit(me, ((img.get_width() - mw) // 2, 0))
            if ride is not None:
                img.blit(ride, ((img.get_width() - rw) // 2, img.get_height() - rh))
            return img
        cache = self.__dict__.setdefault("_imgs", {})
        key = ("rider", frame)
        if key not in cache:
            try:
                cache[key] = make()
            except Exception:
                cache[key] = None
        return cache[key]

    def _draw3d(self, screen, fonts):
        from src.dungeon import live3d
        from src.world import third_cam
        sc = self._sc
        W, H = self.game.width, self.game.height
        t = pygame.time.get_ticks() / 1000.0
        sprites, shadows = [], []
        for tx, ty in self.tables:
            sprites.append((self._table_img(), self._p3(tx, ty), 0.75))
        if self.story_round and self.play is not None and hasattr(self.play, "_stand_in_img"):
            k = self._sprite(("kieran",), lambda: self.play._stand_in_img("sheet:b2_c13.png", {"face": "d"}), 64)
            if k is not None:
                bx, by = self.arena.base
                sprites.append((k, self._p3(bx, by + 0.2), 1.6))
        for b in self.balloons:
            sprites.append((self._balloon_img(b["c"]), self._p3(b["x"], b["y"], 0.55 + 0.12 * math.sin(t * 2 + b["bob"])), 1.15))
        for v in self.invaders:
            face = third_cam.facing(v["face"], self.yaw) or (0, 1)
            img = self._mon_img(v["id"], face)
            if img is not None:
                p = self._p3(v["x"], v["y"])
                sprites.append((img, p, 2.1 if v["id"] == 143 else 1.1))
                shadows.append(p)
        me = self._rider_img()
        mp = self._p3(*self.pos)
        if me is not None:
            sprites.append((me, mp, 1.9))
        shadows.append(mp)
        cam = live3d.play_cam(mp[0], mp[1], mp[2], sc, self.yaw, state=self)
        screen.blit(sc.render((W, H), cam, sprites, shadows=shadows, you=me), (0, 0))
        to = lambda x, y, up=0.0: sc.project((W, H), cam, self._p3(x, y, up))
        for x, y, c, life in self.pops:   # (popping: a burst of the balloon's colour)
            q = to(x, y, 1.0)
            if q:
                for a in range(10):
                    ang, d = a * math.pi / 5, (0.4 - life) * 160
                    pygame.draw.circle(screen, BALLOONS[c][1], (int(q[0] + math.cos(ang) * d), int(q[1] + math.sin(ang) * d)), 5)
        for v in self.invaders:
            if v["flee"] > 0:
                q = to(v["x"], v["y"], 1.6)
                if q:
                    f = fonts["label"].render("!", True, (255, 230, 80))
                    screen.blit(f, f.get_rect(midbottom=(int(q[0]), int(q[1]))))
        if self.scare_fx > 0:   # (the roar: a ring along the ground going out)
            r = SCARE_RADIUS * (1 - self.scare_fx / 0.35)
            ring = [to(self.pos[0] + math.cos(a / 12 * 6.283) * r, self.pos[1] + math.sin(a / 12 * 6.283) * r, 0.1) for a in range(13)]
            ring = [(int(q[0]), int(q[1])) for q in ring if q]
            if len(ring) > 2:
                pygame.draw.lines(screen, (255, 230, 80), False, ring, 4)

    # ------------------------------------------------------------------ the HUD (as Scarlet lays it out)
    def _draw_hud(self, screen, fonts):
        W, H = self.game.width, self.game.height
        # the clock: a ring running down, the seconds in it
        cx, cy, r = 96, 92, 56
        pygame.draw.circle(screen, (110, 74, 40), (cx, cy), r + 8)
        pygame.draw.circle(screen, (62, 40, 22), (cx, cy), r + 8, 3)
        pygame.draw.circle(screen, (44, 44, 48), (cx, cy), r)
        whole = BREAK_SECONDS if self.phase == "READY" else STAGE_SECONDS
        frac = max(0.0, min(1.0, self.timer / whole))
        col = (240, 200, 60) if self.phase == "READY" else ((80, 200, 90) if frac > 0.25 else (230, 80, 60))
        if frac > 0:
            pygame.draw.arc(screen, col, (cx - r + 6, cy - r + 6, 2 * r - 12, 2 * r - 12),
                            math.pi / 2, math.pi / 2 + frac * 2 * math.pi, 10)
        n = fonts["label"].render(str(max(0, int(math.ceil(self.timer)))), True, (255, 255, 255))
        screen.blit(n, n.get_rect(center=(cx, cy)))
        theme.shadow_text(screen, f"Stage {self.stage}/{MODES.get(self.mode, 3)}" + ("  Ready!" if self.phase == "READY" else ""),
                          fonts["small"], cx, cy + r + 16, align="center")
        theme.shadow_text(screen, self.arena.name, fonts["small"], cx, cy + r + 42, align="center")
        # the four Berry Tables, by colour, and what they need
        bw, gap = 104, 16
        x0 = W // 2 - (4 * bw + 3 * gap) // 2 - 60
        for k, (_n, col, _b) in enumerate(BALLOONS):
            box = pygame.Rect(x0 + k * (bw + gap), 18, bw, 62)
            pygame.draw.rect(screen, col, box, border_radius=8)
            pygame.draw.rect(screen, theme.shade(col, 0.55), box, 3, border_radius=8)
            face = self._balloon_img(k)
            if face is not None:
                fw, fh = face.get_size()   # (the mask on the balloon's front)
                f = pygame.transform.smoothscale(face.subsurface((int(fw * 0.2), int(fh * 0.04), int(fw * 0.6), int(fh * 0.6))), (52, 52))
                screen.blit(f, f.get_rect(center=box.center))
            pill = pygame.Rect(box.x + 6, box.bottom + 6, bw - 12, 38)
            pygame.draw.rect(screen, (40, 42, 48), pill, border_radius=19)
            v = fonts["label"].render(str(self.table_c[k]), True, (255, 255, 255))
            screen.blit(v, v.get_rect(center=pill.center))
        need_box = pygame.Rect(x0 + 4 * (bw + gap), 30, 120, 74)
        pygame.draw.rect(screen, (40, 42, 48), need_box, border_radius=12)
        theme.shadow_text(screen, "Tables", fonts["small"], need_box.centerx, need_box.y + 8, align="center")
        got = fonts["label"].render(f"{self.table}/{need(self.stage)}", True,
                                    (120, 230, 120) if self.table >= need(self.stage) else (255, 255, 255))
        screen.blit(got, got.get_rect(center=(need_box.centerx, need_box.y + 50)))
        # your pouch, by colour
        board = pygame.Rect(W - 330, 26, 300, 96)
        pygame.draw.rect(screen, (196, 160, 112), board, border_radius=10)
        pygame.draw.rect(screen, (110, 74, 40), board, 4, border_radius=10)
        for k, (_n, col, _b) in enumerate(BALLOONS):
            bx = board.x + 40 + k * 64
            pygame.draw.circle(screen, (238, 230, 214), (bx, board.y + 34), 22)
            pygame.draw.circle(screen, col, (bx, board.y + 34), 12)
            pill = pygame.Rect(bx - 24, board.y + 58, 48, 30)
            pygame.draw.rect(screen, col, pill, border_radius=15)
            v = fonts["small"].render(str(self.carry_c[k]), True, (255, 255, 255))
            screen.blit(v, v.get_rect(center=pill.center))
        theme.shadow_text(screen, f"Pouch {self.carry}/{POUCH}", fonts["small"], board.centerx, board.bottom + 8, align="center")
        # the map of the field: the tables, the balloons, the Pokemon, you
        self._draw_minimap(screen, pygame.Rect(W - 250, H - 190, 226, 166))
        if self.phase in ("READY", "PLAY"):
            mouse = pygame.mouse.get_pos()
            names = {"SCARE": "Roar  (R)", "BASE": "Return to Berry Tables  (B)"}
            for label, r in self._buttons().items():
                box = r.copy()
                pygame.draw.rect(screen, (30, 34, 40) if not box.collidepoint(mouse) else (54, 60, 70), box, border_radius=10)
                pygame.draw.rect(screen, (255, 255, 255) if box.collidepoint(mouse) else (90, 96, 110), box, 2, border_radius=10)
                theme.shadow_text(screen, names[label], fonts["small"], box.x + 18, box.y + 16)
        for i, (text, _t) in enumerate(self.notes):
            theme.shadow_text(screen, text, fonts["small"], W // 2, H - 60 - i * 30, align="center")

    def _draw_minimap(self, screen, box):
        a = self.arena
        cache = self.__dict__.setdefault("_imgs", {})
        if ("mini", box.size) not in cache:
            pic = a._baked_picture() if hasattr(a, "_baked_picture") else None
            if pic is None:
                pic = pygame.Surface((a.w, a.h))
                for y in range(a.h):
                    for x in range(a.w):
                        pic.set_at((x, y), (120, 178, 96) if a.open[y][x] else (70, 96, 66))
            cache[("mini", box.size)] = pygame.transform.smoothscale(pic, box.size)
        screen.blit(cache[("mini", box.size)], box)
        pygame.draw.rect(screen, (240, 236, 226), box, 4, border_radius=6)
        to = lambda x, y: (int(box.x + x / a.w * box.w), int(box.y + y / a.h * box.h))
        for tx, ty in self.tables:
            pygame.draw.rect(screen, (110, 70, 34), (*[c - 3 for c in to(tx, ty)], 7, 5))
        for b in self.balloons:
            pygame.draw.circle(screen, BALLOONS[b["c"]][1], to(b["x"], b["y"]), 3)
        for v in self.invaders:
            pygame.draw.circle(screen, (40, 30, 30), to(v["x"], v["y"]), 4)
        x, y = to(*self.pos)
        ang = math.radians(self.yaw)
        tip = (x - math.sin(ang) * 10, y - math.cos(ang) * 10)
        left = (x - math.sin(ang + 2.5) * 7, y - math.cos(ang + 2.5) * 7)
        right = (x - math.sin(ang - 2.5) * 7, y - math.cos(ang - 2.5) * 7)
        pygame.draw.polygon(screen, (255, 220, 60), [tip, left, right])
        pygame.draw.polygon(screen, (40, 30, 10), [tip, left, right], 2)

    def _draw_menu(self, screen, fonts):
        W, H = self.game.width, self.game.height
        top = pygame.Rect(40, 24, W - 80, int(H * 0.2))
        theme.draw_textbox(screen, top)
        theme.shadow_text(screen, "OGRE OUSTIN'", fonts["label"], top.centerx, top.y + 14, align="center")
        theme.shadow_text(screen, "Pop the ogre balloons, carry the Berries to the tables, and scare off the hungry Pokemon!",
                          fonts["small"], top.centerx, top.y + 56, align="center")
        mouse = pygame.mouse.get_pos()
        for m, r in self._mode_rects().items():
            ok = m in self.allowed
            theme.command_button(screen, r, m.title(), fonts["button"], theme.POKEMON if ok else theme.CARD_OFF,
                                 hover=ok and r.collidepoint(mouse), small=fonts["small"],
                                 sub=f"{MODES[m]} stages" if ok else "locked")
        for i, (text, _t) in enumerate(self.notes):
            theme.shadow_text(screen, text, fonts["small"], W // 2, H - 60 - i * 30, align="center")

    def _draw_end(self, screen, fonts):
        W, H = self.game.width, self.game.height
        box = pygame.Rect(W // 2 - 380, int(H * 0.24), 760, int(H * 0.5))
        theme.draw_textbox(screen, box)
        r = self.result or {}
        head = "ALL STAGES CLEAR!" if r.get("all_clear") else f"Stages cleared: {r.get('cleared', 0)}/{r.get('stages', 3)}"
        theme.shadow_text(screen, head, fonts["label"], box.centerx, box.y + 18, align="center")
        theme.shadow_text(screen, f"Berries brought in: {r.get('berries', 0)}    Score: {r.get('score', 0)}",
                          fonts["small"], box.centerx, box.y + 62, align="center")
        for i, line in enumerate((r.get("lines") or [])[:7]):
            theme.shadow_text(screen, line, fonts["small"], box.centerx, box.y + 104 + i * 30, align="center")
