"""Hyperspace Lumiose (Jordan, 11-06; one city and its rift core, 12-01): Legends: Z-A's Hyperspace - Lumiose itself,
twisted. You get in with a donut (src/world/donuts.py, src/states/donut.py) through a rift portal in the hub: its taste
picks the rift, which is only a theme (kalos_area_data's HYPERSPACE_THEMES) laid over one Hyperspace Lumiose, seven
copies of the walked Lumiose districts joined as the real city (dev/builders/town_maps/kalos.py). The theme brings the
sheen's tint, the wild Pokemon and trainers of every district you walk into, and holes torn in the streets.

The goal (Jordan 12-01: "Reach the rift core"): the core glows at a random street tile of a far district each visit
(donuts.start_run); reach it before the clock runs out (about ten minutes; a Rainbow donut of the rift's taste adds more;
battles pause it) for the rift's prize. Time out, or run out of Pokemon, and you're back at the hub. The portal home
stands in the middle of every district."""
import random

import pygame

from src.config import FPS
from src.states.overworld.dungeon import DungeonState
from src.world import donuts, kalos_mega_dimension as zmd

HUB = "HYPERSPACE_LUMIOSE"
THEME_KEYS = ("wild_pool_percentages", "trainer_pool", "level", "battle_type")   # (what a theme puts into a district)


def _run(game):
    """The visit under way (story flag donuts.RUN), made up on the spot if there isn't one (a district entered some
    other way): the first theme, the full clock, no core."""
    story = game.story_manager
    run = story.story_flags.get(donuts.RUN)
    themes = donuts.themes(game)
    if not isinstance(run, dict) or run.get("theme") not in themes:
        key = next(iter(themes), None)
        run = {"theme": key, "left": int(((themes.get(key) or {}).get("hyperspace") or {}).get("seconds", 600)), "core": None, "seed": 0}
        story.story_flags[donuts.RUN] = run
    return run


PIECES = 7   # (a theme's pieces in each district)


class HyperspaceState(DungeonState):
    _PIECES = {}   # (name: (prop, size) - loaded once)

    def __init__(self, game, restore_data=None, classic=False):
        if getattr(self, "_hs_ready", False):  # back from a battle's exit: the zone goes on as it was
            super().__init__(game, restore_data=restore_data, classic=classic)
            return
        story = game.story_manager
        self.hs_run = _run(game)
        theme = donuts.themes(game).get(self.hs_run["theme"]) or {}
        area = (game.loader.area_data.get("STORY_PROGRESSION") or {}).get(story.current_area_key)
        if isinstance(area, dict) and (area.get("hyperspace") or {}).get("city"):   # (the district takes the theme's Pokemon)
            for k in THEME_KEYS:
                if k in theme:
                    area[k] = theme[k]
            if zmd.za_game(story):   # (a Lumiose City game's Mega Dimension, G12: Z-A's Hyperspace levels on our scale)
                area["level"] = zmd.RIFT_LEVEL.get(int((theme.get("hyperspace") or {}).get("stars", 0)), area.get("level"))
        super().__init__(game, restore_data=restore_data, classic=classic)
        self._hs_ready = True
        self.hs = dict(theme.get("hyperspace") or {})
        self.clock = int(self.hs_run.get("left", self.hs.get("seconds", 600))) * FPS
        self._tear_gaps()
        self._place_pieces()
        self.banner = 150

    # ---------------------------------------------------------------- the city's holes and the core
    def _tear_gaps(self):
        """Z-A's tears in the city: a few holes in this district's open squares (never where you stand, the ways out or
        the core), the same each time you come back this visit."""
        f = self.run.floor
        core = self._core_here()
        rng = random.Random("%s:%s" % (self.hs_run.get("seed", 0), self.area_key))
        wide = [(x, y) for y in range(1, f.h - 1) for x in range(1, f.w - 1)
                if all(f.walkable(x + a, y + b) and (x + a, y + b) not in f.exits for a in (-1, 0, 1) for b in (-1, 0, 1))
                and abs(x - self.run.player[0]) + abs(y - self.run.player[1]) > 4 and (core is None or abs(x - core[0]) + abs(y - core[1]) > 3)]
        self.gaps = set(rng.sample(wide, min(len(wide), int(self.hs.get("gaps", 0)))))
        from src.dungeon import core as _core
        for x, y in list(self.gaps):
            if f.mover_at(x, y) is None and (x, y) not in f.items:
                f.tiles[y][x] = _core.WALL
            else:
                self.gaps.discard((x, y))

    def _place_pieces(self):
        """The theme's pieces (its "props": models cut from X's own zone scenes - kanto_handoff/kalos_map_tools/
        xsceneprop.py) stood about this district's open squares, seeded like the holes: most on the street, sized to two to
        four tiles across and in the way like any statue; every third one out of place - floating, tipped and slowly turning."""
        names = [n for n in self.hs.get("props", []) if self._piece(n)]
        self.pieces = []
        if not names:
            return
        f = self.run.floor
        core = self._core_here()
        rng = random.Random("%s:%s:pieces" % (self.hs_run.get("seed", 0), self.area_key))
        wide = [(x, y) for y in range(2, f.h - 2) for x in range(2, f.w - 2)
                if all(f.walkable(x + a, y + b) and (x + a, y + b) not in f.exits for a in (-1, 0, 1) for b in (-1, 0, 1))
                and abs(x - self.run.player[0]) + abs(y - self.run.player[1]) > 3 and (core is None or abs(x - core[0]) + abs(y - core[1]) > 3)
                and (x, y) not in getattr(self, "gaps", ())]
        rng.shuffle(wide)
        from src.dungeon import core as _core
        used = set()
        for x, y in wide:
            if len(self.pieces) >= PIECES or any(abs(x - a) + abs(y - b) < 8 for a, b in used):
                continue
            name = rng.choice(names)
            odd = len(self.pieces) % 3 == 2
            size = max(self._piece(name)[1])
            k = (4.0 / size if size > 4.0 else max(1.0, 2.0 / size)) * (rng.uniform(0.8, 1.2) if odd else 1.0)
            r = max(0, int(size * k / 2 - 0.3))   # (the tiles it stands on: its middle, and a ring more for a big one)
            if not odd and not all(f.walkable(x + a, y + b) and (x + a, y + b) not in f.exits and (x + a, y + b) not in self.gaps
                                   and abs(x + a - self.run.player[0]) + abs(y + b - self.run.player[1]) > 2
                                   and f.mover_at(x + a, y + b) is None and (x + a, y + b) not in f.items   # (never on a Pokemon or an item)
                                   for a in range(-r - 1, r + 2) for b in range(-r - 1, r + 2)):
                continue
            used.add((x, y))
            self.pieces.append({"name": name, "at": (x, y), "odd": odd, "scale": k, "yaw": rng.uniform(0, 360),
                                "tilt": rng.uniform(25, 70) if odd else 0.0, "lift": rng.uniform(1.2, 2.6) if odd else 0.0,
                                "spin": rng.choice((-1, 1)) * rng.uniform(8, 20) if odd else 0.0})
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    if not odd:
                        f.tiles[y + b][x + a] = _core.WALL   # (a piece on the street stands in your way)

    def _piece(self, name):
        """(the live3d prop, its (width, depth) in tiles) or None."""
        cache = HyperspaceState._PIECES
        if name not in cache:
            from src.dungeon import live3d
            pr = live3d.prop(self.game, name)
            size = None
            if pr is not None:
                import os
                import numpy as np
                d = np.load(os.path.join(self.game.assets.assets_dir or "assets", "3d", "unova", "prop_%s.npz" % name))
                v = np.concatenate([d[k][:, :3] for k in d.files if k.startswith("v")])
                size = (float(np.ptp(v[:, 0])) or 1.0, float(np.ptp(v[:, 2])) or 1.0)
            cache[name] = (pr, size) if pr is not None else None
        return cache[name]

    def _dl_props(self, sc, h):
        t = pygame.time.get_ticks() / 1000.0
        out = []
        for p in getattr(self, "pieces", ()):
            got = self._piece(p["name"])
            if not got:
                continue
            x, y = p["at"]
            up = p["lift"] + (0.25 * __import__("math").sin(t * 1.1 + x) if p["odd"] else 0.0)
            out.append((got[0], (x + 0.5, h(x, y) + up, sc.wz(x, y) + 0.5), False, (p["yaw"] + p["spin"] * t, p["tilt"], p["scale"])))
        return out

    def _core_here(self):
        c = self.hs_run.get("core")
        return (int(c[1]), int(c[2])) if c and c[0] == self.area_key else None

    def _core_reached(self):
        story = self.game.story_manager
        self.mode = "MAP"
        stone = next((s for s in self.hs.get("stones", []) if story.inventory.get(s, 0) <= 0), None)
        lines = ["You reached the rift core! %s settles, and the streets stop shimmering." % self.hs.get("theme", "The rift")]
        if stone:
            story.inventory[stone] = 1
            from src.pokemon import forms
            lines.append(f"You found a {forms.item_label(stone).upper()}! A new Mega Stone!")
        else:
            story.add_item("RARE_CANDY", 3)
            lines.append("You found 3 RARE CANDY!")
        berry = self.hs.get("star_berry")
        if berry:
            story.add_item(berry, 2)
            lines.append(f"You found 2 {berry.replace('_', ' ')} too! Star berries make stronger donuts.")
        got = zmd.add_core(story, self.hs.get("stars", 0))   # (Z-A's Survey Points, G12)
        if got:
            lines.append("Survey Points +{:,} ({:,} in all)!".format(got, zmd.points(story)))
        story.story_flags.pop(donuts.RUN, None)
        self.say(lines, then=lambda: self._leave(HUB))

    def _enemies(self):
        return [m for m in self.run.floor.movers if m.kind in ("wild", "trainer")]

    def _stairs_blocked(self):
        return False

    def _collapse(self):
        self.mode = "MAP"
        self.game.story_manager.story_flags.pop(donuts.RUN, None)
        self.say(["Hyperspace is fading away...", "You were pulled back to the Hyperspace hub!"],
                 then=lambda: self._leave(HUB))

    def _leave(self, target):
        if target == HUB:   # (the portal home: the visit's over)
            self.game.story_manager.story_flags.pop(donuts.RUN, None)
        return super()._leave(target)

    # ---------------------------------------------------------------- the loop
    def update(self):
        super().update()
        if self.dialogue_box.visible:
            return
        if self.mode in ("MAP", "SPOTTED"):
            self.clock -= 1
            if self.clock % FPS == 0:
                self.hs_run["left"] = max(0, self.clock // FPS)   # (the clock goes with you, district to district)
            if self.clock <= 0:
                return self._collapse()
        core = self._core_here()
        if self.mode == "MAP" and core and self.anim == 0 and \
                abs(self.run.player[0] - core[0]) + abs(self.run.player[1] - core[1]) <= 1:
            self._core_reached()

    # ---------------------------------------------------------------- third person (Jordan 12-01: "try a 3rd person POV in
    # hyperspace, so the camera follows the player from behind as if it were a 3d model") - on by default here; V switches
    # back to the usual view. The camera sits low behind you and swings round as you turn; the arrows go by where you face
    # (up: on; left / right: turn that way and go; down: turn round), and you're seen from behind.
    THIRD = {"pitch": 58.0, "dist": 10.5, "lift": 0.6, "fov": 50.0, "turn": 0.14, "ahead": 1.2}   # (12-01, Jordan: higher and further back,
    #                                                                                    so your lead can run behind you in view)

    def _third(self):
        return False   # (12-01, Jordan: "make the hisui version of the camera be the only one ... all 3d areas": Hyperspace too
        #  uses live3d.PLAY_CAM now; this turning camera behind you is kept for reference, V no longer switches)

    def _grav_way(self, way):
        if not self._third() or not way:
            return super()._grav_way(way)
        fx, fy = self.facing if any(self.facing) else (0, -1)
        return {(0, -1): (fx, fy), (0, 1): (-fx, -fy), (-1, 0): (fy, -fx), (1, 0): (-fy, fx)}.get(tuple(way), way)

    def _dl_cam(self):
        if not self._third():
            return super()._dl_cam()
        import math
        from src.dungeon import live3d
        fx, fy = self._dl_feet()
        sc, _cam = self._dl_live()
        px, pz = fx + 0.5, sc.wz(fx, fy) + 0.5
        py = self._dl_height(fx, fy)
        f = self.facing if any(self.facing) else (0, -1)
        goal = math.degrees(math.atan2(-f[0], -f[1]))   # (behind you: yaw 0 looks north, as the DS camera does)
        cur = getattr(self, "_tp_yaw", None)
        cur = goal if cur is None else cur + ((goal - cur + 540) % 360 - 180) * self.THIRD["turn"]
        self._tp_yaw = cur
        t = self.THIRD
        a = math.radians(cur)   # (looking a little ahead of you: you mid-view, your lead a step below you on screen)
        return live3d.follow(px - math.sin(a) * t["ahead"], py + t["lift"], pz - math.cos(a) * t["ahead"], t["pitch"], t["dist"], cur, t["fov"])

    def _player_img(self):
        if not self._third():
            return super()._player_img()
        keep = self.facing
        self.facing = (0, -1)   # (the camera's behind you: your back, whichever way you face)
        try:
            return super()._player_img()
        finally:
            self.facing = keep


    def _draw_rest(self, screen, view, fonts, at):
        """(Jordan 12-01) Hyperspace's iridescence over the city, in the rift's own colour; its holes; the core's glow."""
        from src.vfx import sheen
        self._draw_marks(screen, view)
        sheen.draw(self, screen, view, tint=self.hs.get("tint") or donuts.TASTE_COLOR.get(self.hs.get("taste")))
        super()._draw_rest(screen, view, fonts, at)

    def _spot(self, view, x, y, up=0.0):
        """Where a tile lands on screen in the live view (or None)."""
        live = self._dl_live()
        if not live:
            return None
        sc = live[0]
        p = sc.project(view.size, self._dl_cam(), (x + 0.5, self._dl_height(x, y) + up, sc.wz(x, y) + 0.5))
        return None if p is None else (int(view.x + p[0]), int(view.y + p[1]))

    def _draw_marks(self, screen, view):
        clip = screen.get_clip()
        screen.set_clip(view)
        for x, y in getattr(self, "gaps", ()):   # (a tear in the street: the void shows through)
            p = self._spot(view, x, y)
            if p:
                r = pygame.Rect(0, 0, 46, 24)
                r.center = p
                pygame.draw.ellipse(screen, (12, 6, 22), r)
                pygame.draw.ellipse(screen, (190, 120, 255), r, 2)
        core = self._core_here()
        if core:
            t = pygame.time.get_ticks() / 1000.0
            base, top = self._spot(view, *core), self._spot(view, *core, up=3.0)
            if base and top:
                tint = tuple(self.hs.get("tint") or (255, 255, 255))
                glow = pygame.Surface(view.size, pygame.SRCALPHA)
                bx, by = base[0] - view.x, base[1] - view.y
                tx, ty = top[0] - view.x, top[1] - view.y
                pygame.draw.line(glow, tint + (120,), (bx, by), (tx, ty), 10)   # (a beam up into the sky)
                k = 1 + 0.15 * __import__("math").sin(t * 4)
                for rad, a in ((34, 60), (24, 110), (14, 220)):
                    pygame.draw.circle(glow, tint + (a,), (bx, by - 18), int(rad * k))
                pygame.draw.circle(glow, (255, 255, 255, 235), (bx, by - 18), int(8 * k))
                screen.blit(glow, view.topleft)
        screen.set_clip(clip)

    def _draw_hud(self, screen):
        super()._draw_hud(screen)
        if not hasattr(self, "clock"):
            return
        fonts = self.game.assets.fonts
        secs = max(0, self.clock // FPS)
        text = f"TIME {secs // 60}:{secs % 60:02d}" + ("   CORE " + self._core_hint() if self.hs_run.get("core") else "")
        if self.game.story_manager.story_flags.get(zmd.ON):   # (Z-A's survey, G12)
            text += "   SURVEY {:,}".format(zmd.points(self.game.story_manager))
        t = fonts["label"].render(text, True, (255, 255, 255))
        pill = t.get_rect(topleft=(24, self._minimap_rect().bottom + 14)).inflate(26, 10)  # (under the mini-map)
        hurry = secs <= 30 and (pygame.time.get_ticks() // 300) % 2
        pygame.draw.rect(screen, (150, 30, 40) if hurry else (40, 24, 70), pill, border_radius=10)
        pygame.draw.rect(screen, (200, 120, 255), pill, 2, border_radius=10)
        screen.blit(t, t.get_rect(center=pill.center))


    def _core_hint(self):
        """Which way the core is: here, its direction and steps; elsewhere, the district it's in."""
        c = self.hs_run.get("core")
        if not c:
            return "?"
        here = self._core_here()
        if here is None:
            name = str(((self.game.loader.area_data.get("STORY_PROGRESSION") or {}).get(c[0]) or {}).get("route_name") or c[0])
            return "in " + name.split(": ")[-1]
        dx, dy = here[0] - self.run.player[0], here[1] - self.run.player[1]
        way = ("N" if dy < -abs(dx) / 2 else "S" if dy > abs(dx) / 2 else "") + ("W" if dx < -abs(dy) / 2 else "E" if dx > abs(dy) / 2 else "")
        return "%s %d" % (way or "here", abs(dx) + abs(dy))
