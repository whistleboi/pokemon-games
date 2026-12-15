"""The Ultra Warp Ride (Ultra Sun / Ultra Moon's post-game; Alola batch 14c, 12-01).

On your legend's back through Ultra Space (12-14, Alola gap G8: Ultra Moon's own warp-ride tunnel, warp holes, energy
balls and electrified rocks, baked from its models by kanto_handoff/alola_rom_tools/smwarp.py into
assets/graphics/warp_ride - the tunnel a loop of frames, the rest sprites that grow as they come; your legend a 2D
sprite). Steer (arrows / WASD, or hold a finger where you want to go), as in the game (Bulbapedia's Gameplay; Jordan
12-14: "Remove the math twist and add the cannon interaction like energy balls and rocks"):
- fly into the energy balls: your legend takes in their energy and flies faster (farther, more light years). They come
  less often the farther you fly, and stop altogether near the end.
- miss the electrified rocks: one hit costs energy and slows you. Your energy also ebbs as you fly.
- fly through a warp hole to dive in - the ride is over and you land in its world; miss it and you fly on, farther.
  Slow down too much and a hole that comes near pulls you in, whether you steer for it or not.
- four tiers of hole, as the game's: plain, one halo, two halos, and two halos in a burst of light (the flower tier -
  sure to hold a Legendary Pokemon if one can be there). The rarer tiers come more often the farther you fly.
As in USUM, the farther you fly and the rarer the hole, the better the odds - of a Legendary Pokemon in the Ultra Space
Wilds, and of a shiny.
- red / blue / green / yellow holes: the four Ultra Space Wilds (Cliff, Water, Rocky, Cave) - one Pokemon a visit: one of
  that world's five, or one of its Legendary Pokemon (by the side you picked, Ultra Sun's or Ultra Moon's lists; some
  only with their partners in your party, as in the games)
- white holes: an Ultra Beast's own world (your side's), its Ultra Beast waiting there.
Run out of distance (MAX_LY) and the last hole takes you. The landing is kept in the story flag "al_warp_visitor"
({"area", "id", "level", "shiny"}): src/world/beast_hunt.py puts that Pokemon among the area's wild ones, once.

Played from the Ultra Wormhole (common._run_story_event, event {"minigame": "ultra_warp_ride"}); after the ride you are
in the world you dived into. Leaving mid-ride (Escape): back where you set out."""
import math
import os

import pygame

from src.config import FPS
from src.minigames.base import Minigame
from src.ui import theme

MAX_LY = 5000                    # (light years: the ride's end)
SPEED = 2600.0 / (40 * FPS)      # (light years a frame at full energy (1.0): about 40 seconds to MAX_LY)
HOLE_GAP = (3.2, 4.6)            # (seconds between holes)
HOLE_TIME = 4.2                  # (seconds a hole takes to reach you: the time to steer)
THING_TIME = 2.2                 # (seconds an energy ball or a rock takes to reach you)
THING_GAP = (0.45, 1.0)          # (seconds between them)
BALLS_END = 0.85                 # (of MAX_LY: past it no more energy balls - as the game's, rarer and then none)
BOOST = 0.22                     # (energy a ball gives; a rock's hit takes ZAP; the ride ebbs DRAIN a second)
ZAP = 0.30
DRAIN = 0.035
ENERGY = (0.3, 2.0)              # (energy's floor and top; you start at 1.0)
PULL = 0.6                       # (below this energy a hole that comes near pulls you in)
STEER = 0.05                     # (how far a frame of steering moves you, of the tunnel's half-width)
HIT = 0.30                       # (a hole's reach, + RING_HIT a tier: how close to its middle you must fly)
RING_HIT = 0.07
THING_HIT = 0.22                 # (how close a ball or rock must pass to touch you)
LEVEL = 60
COLOURS = {"red": (230, 70, 70), "blue": (70, 130, 240), "green": (80, 200, 100), "yellow": (240, 210, 60),
           "white": (245, 245, 255)}
WILDS = {"red": "ULTRA_SPACE_CLIFF", "blue": "ULTRA_SPACE_WATER", "green": "ULTRA_SPACE_ROCKY", "yellow": "ULTRA_SPACE_CAVE"}
# each Wilds world: its five (Bulbapedia's USUM walkthrough part 32), its Legendary Pokemon - both sides', Ultra Sun's,
# Ultra Moon's, and the ones that need two others in your party
WORLDS = {
    "ULTRA_SPACE_CLIFF": ([277, 334, 469, 561, 581], [144, 145, 146, 488], [250, 641], [642, 717],
                          {384: (382, 383), 645: (641, 642)}),
    "ULTRA_SPACE_WATER": ([195, 271, 419, 618, 689], [480, 481, 482], [381], [249, 380, 382],
                          {245: (243, 244), 646: (643, 644)}),
    "ULTRA_SPACE_ROCKY": ([274, 326, 452, 531, 695], [150, 638, 639, 640], [243, 483, 643, 716], [244, 644], {}),
    "ULTRA_SPACE_CAVE": ([219, 308, 450, 460, 558], [377, 378, 379], [383, 485], [484, 486], {487: (483, 484)}),
}
# the Ultra Beasts' worlds by side: (area, its Ultra Beast)
BEAST_WORLDS = {"SUN": [("ULTRA_DEEP_SEA", 793), ("ULTRA_JUNGLE", 794), ("ULTRA_PLANT", 796), ("ULTRA_FOREST", 798),
                        ("ULTRA_RUIN", 799)],
                "MOON": [("ULTRA_DEEP_SEA", 793), ("ULTRA_DESERT", 795), ("ULTRA_PLANT", 796), ("ULTRA_CRATER", 797),
                         ("ULTRA_RUIN", 799)]}
FLAG = "al_warp_visitor"


def _side(story):
    try:
        from src.world import alola_version
        return alola_version.version(story) or "SUN"
    except Exception:
        return "SUN"


def _party_ids(story):
    return {int(getattr(p, "id", 0) or 0) for p in getattr(story, "player_team", []) if p is not None}


def landing(story, colour, ly, rng, ring=1):
    """Where a dive into a colour hole at ly light years lands you, and who's there: {"area", "id", "level", "shiny"}.
    ring 1-4: the hole's tier (plain, one halo, two, the flower - rarer is better; the flower tier is sure to hold a
    Legendary Pokemon when one can be there, as in the game)."""
    from src.world import beast_hunt
    side = _side(story)
    far = max(0.0, min(1.0, ly / MAX_LY))
    shiny = rng.random() < 0.02 + 0.18 * far * ring / 3
    if colour == "white":
        area, pid = rng.choice(BEAST_WORLDS.get(side, BEAST_WORLDS["SUN"]))
        return {"area": area, "id": pid, "level": LEVEL, "shiny": shiny}
    area = WILDS[colour]
    five, both, sun, moon, needs = WORLDS[area]
    have = _party_ids(story)
    legends = list(both) + list(sun if side == "SUN" else moon) + [k for k, (a, b) in needs.items() if a in have and b in have]
    legends = [p for p in legends if not beast_hunt.owns(story, p)]
    if legends and (ring >= 4 or rng.random() < 0.05 + 0.55 * far * (0.6 + 0.2 * ring)):
        return {"area": area, "id": rng.choice(legends), "level": LEVEL, "shiny": shiny, "legend": True}
    return {"area": area, "id": rng.choice(five), "level": LEVEL, "shiny": shiny}


class UltraWarpRide(Minigame):
    key = "ultra_warp_ride"
    title = "Ultra Warp Ride"
    how = ("Fly through Ultra Space! Fly into the energy balls to speed up and dodge the electrified rocks that slow "
           "you. Steer into a warp hole to dive in - or let it pass and fly farther: the farther you go and the more "
           "halos a hole has, the rarer what's waiting on the other side. Too slow, and a hole pulls you in!")
    controls = (("Arrows / WASD, or hold a finger", "Steer"),)
    accent = (150, 90, 220)
    in_pool = False   # (only from the Ultra Wormhole)
    win_line = "You dived through the warp hole!"

    def __init__(self, game, on_done, **kw):
        super().__init__(game, on_done, **kw)

    def goal_text(self):
        return "Steer into a warp hole"

    def progress(self):
        return int(self.ly), MAX_LY

    def setup(self):
        self.ly = 0.0
        self.energy = 1.0
        self.hole = None          # {"colour", "ring" 1-4, "x", "y", "t" frames left}
        self.next_hole = int(1.5 * FPS)
        self.things = []          # (energy balls and rocks coming: {"kind": "ball" / "rock", "x", "y", "t", "look"})
        self.next_thing = int(0.8 * FPS)
        self.flash = None         # ("ball" / "rock", frames left: the hit's burst on your legend)
        self.result = None
        self.popups = []
        self.px = self.py = 0.0   # (you, in the tunnel: -1..1 across, -1..1 up and down)
        self.vx = 0.0
        self.aim = None           # (a finger held on the screen: where to steer)

    def _new_hole(self):
        far = self.ly / MAX_LY
        w = {"red": 1.0, "blue": 1.0, "green": 1.0, "yellow": 1.0, "white": 0.6 + far}
        colour = self.rng.choices(list(w), weights=list(w.values()))[0]
        ring = self.rng.choices([1, 2, 3, 4], weights=[6, 3 * (0.5 + far), 1 + 2 * far, 0.15 + 1.6 * far * far])[0]
        self.hole = {"colour": colour, "ring": ring, "x": self.rng.uniform(-0.75, 0.75), "y": self.rng.uniform(-0.6, 0.6),
                     "t": int(HOLE_TIME * FPS)}

    def ball_odds(self):
        """How likely the next thing is an energy ball: fewer the farther you fly, none past BALLS_END."""
        far = self.ly / MAX_LY
        return 0.0 if far >= BALLS_END else 0.6 * (1.0 - far / BALLS_END) + 0.1

    def _new_thing(self):
        kind = "ball" if self.rng.random() < self.ball_odds() else "rock"
        self.things.append({"kind": kind, "x": self.rng.uniform(-0.85, 0.85), "y": self.rng.uniform(-0.7, 0.7),
                            "t": int(THING_TIME * FPS), "look": self.rng.randrange(3)})

    def reach(self, h=None):
        h = h or self.hole
        return HIT + RING_HIT * h["ring"]

    # ---- steering
    def _view(self):
        a = self.area
        r0 = min(a.w * 0.36, a.h * 0.46)
        return a.centerx, a.centery - 30, r0

    def _to_tunnel(self, pos):
        cx, cy, r0 = self._view()
        return max(-1.0, min(1.0, (pos[0] - cx) / r0)), max(-1.0, min(1.0, (pos[1] - cy) / (r0 * 0.75)))

    def on_tap(self, pos):
        self.aim = self._to_tunnel(pos)

    def on_motion(self, pos):
        if self.aim is not None:
            self.aim = self._to_tunnel(pos)

    def on_release(self, pos):
        self.aim = None

    def _steer(self):
        dx = dy = 0.0
        try:
            keys = pygame.key.get_pressed()
            dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
            dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        except pygame.error:
            pass
        if self.aim is not None and not (dx or dy):
            ax, ay = self.aim[0] - self.px, self.aim[1] - self.py
            d = math.hypot(ax, ay)
            if d > STEER:
                dx, dy = ax / d, ay / d
            else:
                dx, dy = ax / STEER, ay / STEER
        h = self.hole
        if h and self.energy < PULL and h["t"] < 1.6 * FPS:   # (too slow: the hole's pull, as the game's)
            gx, gy = h["x"] - self.px, h["y"] - self.py
            d = math.hypot(gx, gy)
            if d > 1e-3:
                pull = 1.3 * (PULL - self.energy) / PULL + 0.5
                dx, dy = dx + pull * gx / d, dy + pull * gy / d
        self.vx = 0.8 * self.vx + 0.2 * dx
        self.px = max(-1.0, min(1.0, self.px + STEER * dx))
        self.py = max(-1.0, min(1.0, self.py + STEER * dy))

    def dive(self, colour, ring):
        """Into the hole: where it leads, who waits there (kept for the landing: FLAG)."""
        story = self.game.story_manager
        self.result = landing(story, colour, self.ly, self.rng, ring)
        story.story_flags[FLAG] = dict(self.result)
        story.story_flags["al_warp_best_ly"] = max(int(story.story_flags.get("al_warp_best_ly", 0) or 0), int(self.ly))
        self.message = f"{int(self.ly)} light years - into the {colour} warp hole!"
        self.win()

    def win(self):
        msg = self.message
        super().win()
        self.message = msg or self.win_line

    def _say(self, text):
        self.popups.append([self.W // 2, self.area.centery - 120, text, int(1.2 * FPS)])

    def step(self):
        lo, hi = ENERGY
        self.energy = max(lo, self.energy - DRAIN / FPS)
        self.ly += SPEED * self.energy
        self._steer()
        for th in self.things:
            th["t"] -= 1
            if th["t"] == 0 and math.hypot(self.px - th["x"], self.py - th["y"]) <= THING_HIT:
                th["hit"] = True
                if th["kind"] == "ball":
                    self.energy = min(hi, self.energy + BOOST)
                    self._say("Energy! Faster!")
                else:
                    self.energy = max(lo, self.energy - ZAP)
                    self._say("Zap! Slowed down...")
                self.flash = (th["kind"], int(0.5 * FPS))
        self.things = [th for th in self.things if th["t"] > 0]
        if self.flash:
            self.flash = (self.flash[0], self.flash[1] - 1) if self.flash[1] > 1 else None
        if self.ly < MAX_LY:
            self.next_thing -= 1
            if self.next_thing <= 0:
                self._new_thing()
                self.next_thing = int(self.rng.uniform(*THING_GAP) * FPS)
        h = self.hole
        if h:
            h["t"] -= 1
            if h["t"] <= 0:
                if math.hypot(self.px - h["x"], self.py - h["y"]) <= self.reach(h) or self.ly >= MAX_LY:
                    return self.dive(h["colour"], h["ring"])   # (flown through - or the ride's end: the last hole takes you)
                self._say("Missed it - flying on!")
                self.hole = None
                self.next_hole = int(self.rng.uniform(*HOLE_GAP) * FPS)
        else:
            self.next_hole -= 1
            if self.next_hole <= 0 or self.ly >= MAX_LY:
                self._new_hole()
        for p in self.popups:
            p[1] -= 1
            p[3] -= 1
        self.popups = [p for p in self.popups if p[3] > 0]

    # ---- drawing: depth by scale (a thing z away - 1 far, 0 at you - is drawn f(z) as big; f(0) = 1)
    @staticmethod
    def f(z):
        return 1.0 / (1.0 + 7.0 * max(0.0, z))

    def _bend(self, z):
        """The tunnel's middle at depth z: it curves away from you (screen offset, in r0s)."""
        t = self.frames / FPS
        return 0.3 * math.sin(t * 0.7) * z, 0.18 * math.sin(t * 0.45 + 1.0) * z

    def _legend_img(self, size):
        cache = UltraWarpRide.__dict__.get("_imgs")
        if cache is None:
            cache = UltraWarpRide._imgs = {}
        sid = 791 if _side(self.game.story_manager) == "SUN" else 792
        if (sid, size) not in cache:
            try:
                sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers", f"{sid}.png")).convert_alpha()
                fw, fh = sheet.get_width() // 4, sheet.get_height() // 4
                cache[(sid, size)] = pygame.transform.scale(sheet.subsurface((0, 3 * fh, fw, fh)).copy(), (size, size))   # (from behind)
            except (pygame.error, FileNotFoundError, ValueError):
                s = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.ellipse(s, (240, 200, 90) if sid == 791 else (150, 120, 230), s.get_rect().inflate(-10, -size // 3))
                cache[(sid, size)] = s
        return cache[(sid, size)]

    def _at(self, x, y, z):
        """Screen point of tunnel point (x, y) at depth z, the view leaning with you."""
        cx, cy, r0 = self._view()
        k = self.f(z)
        bx, by = self._bend(z)
        # (you see from just behind your legend: the far end swings against your steering)
        return (int(cx + ((x - self.px * 0.55) * k + self.px * 0.55 + bx) * r0),
                int(cy + ((y - self.py * 0.55) * k + self.py * 0.55 + by) * r0 * 0.75))

    # ---- Ultra Moon's own pictures (assets/graphics/warp_ride, baked from its warp-ride models by
    # kanto_handoff/alola_rom_tools/smwarp.py): the tunnel as a loop of frames, the warp holes, their halos, the charge
    def _pic(self, name, size=None):
        cache = UltraWarpRide.__dict__.get("_pics")
        if cache is None:
            cache = UltraWarpRide._pics = {}
        key = (name, size)
        if key not in cache:
            try:
                img = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "warp_ride", name))
                img = img.convert_alpha() if name.endswith(".png") else img.convert()
            except (pygame.error, FileNotFoundError):
                img = None
            if img is not None and size:
                img = pygame.transform.smoothscale(img, size)
            cache[key] = img
        return cache[key]

    def _tunnel(self, i, size):
        n = UltraWarpRide.__dict__.get("_nframes")
        if n is None:
            d = os.path.join(self.game.assets.assets_dir, "graphics", "warp_ride")
            n = UltraWarpRide._nframes = len([f for f in os.listdir(d) if f.startswith("tunnel_")]) if os.path.isdir(d) else 0
        return self._pic("tunnel_%02d.jpg" % (i % n), size) if n else None

    def render(self, screen):
        a = self.area
        cx, cy, r0 = self._view()
        clip = screen.get_clip()
        screen.set_clip(a)
        # the tunnel: its loop of frames rushing at you, leaning against your steering and swaying with its curve
        m = 90
        bg = self._tunnel(self.frames // 2, (a.w + 2 * m, a.h + 2 * m))
        if bg is not None:
            bx, by = self._bend(1.0)
            ox = max(-m, min(m, int(-self.px * 0.55 * m + bx * m * 0.8)))
            oy = max(-m, min(m, int(-self.py * 0.55 * m + by * m * 0.8)))
            screen.blit(bg, (a.x - m + ox, a.y - m + oy))
        else:
            pygame.draw.rect(screen, (10, 6, 26), a)
        # what's coming, far first: the hole (far behind them) and the energy balls and rocks
        items = []
        h = self.hole
        if h:
            items.append((h["t"] / (HOLE_TIME * FPS), "hole", h))
        for th in self.things:
            items.append((th["t"] / (THING_TIME * FPS), th["kind"], th))
        for z, kind, it in sorted(items, key=lambda i: -i[0]):
            if kind == "hole":
                self._draw_hole(screen, it, z, r0)
                continue
            x, y = self._at(it["x"], it["y"], z)
            d = max(6, int(THING_HIT * r0 * self.f(z) * (2.6 if kind == "ball" else 3.0)))
            img = self._pic("ball.png" if kind == "ball" else "rock_%d.png" % it["look"], (d, d))
            if img is not None:
                if kind == "rock":   # (a slow tumble)
                    img = pygame.transform.rotate(img, (self.frames * 2 + it["look"] * 120) % 360)
                screen.blit(img, img.get_rect(center=(x, y)))
            else:
                pygame.draw.circle(screen, (255, 255, 255) if kind == "ball" else (90, 60, 120), (x, y), d // 2)
        self._draw_you(screen, r0)
        screen.set_clip(clip)
        f = self.fonts
        bar = pygame.Rect(0, 0, 360, 20)   # (your legend's energy: its speed)
        bar.midtop = (self.W // 2, a.top + 16)
        pygame.draw.rect(screen, (20, 14, 40), bar.inflate(6, 6), border_radius=8)
        lo, hi = ENERGY
        fill = bar.copy()
        fill.w = int(bar.w * (self.energy - lo) / (hi - lo))
        pygame.draw.rect(screen, (255, 240, 120) if self.energy >= PULL else (240, 90, 90), fill, border_radius=6)
        theme.shadow_text(screen, "Energy", f["label"], bar.left - 12, bar.top - 2, align="right", color=(255, 255, 255))
        theme.shadow_text(screen, f"{int(self.ly)} light years", f["button"], 30, a.bottom - 60, color=(255, 255, 255))
        for x, y, text, _t in self.popups:
            theme.shadow_text(screen, text, f["button"], x, y, align="center", color=(255, 240, 120))

    def _draw_hole(self, screen, h, z, r0):
        k = self.f(z)
        x, y = self._at(h["x"], h["y"], z)
        d = max(8, int(self.reach(h) * r0 * k * 2.3))
        tier = h["ring"]
        if tier >= 4:   # (the flower tier: the burst of light behind it)
            img = self._pic("charge.png", (int(d * 2.2), int(d * 2.2)))
            if img is not None:
                img = pygame.transform.rotate(img, self.frames * 3 % 360)
                screen.blit(img, img.get_rect(center=(x, y)))
        for j, s in ((3, 1.75), (2, 1.38)):   # (the better holes' halos: one, then two - as the game's tiers)
            if tier >= j:
                img = self._pic("halo_%s.png" % h["colour"], (int(d * s), int(d * s)))
                img and screen.blit(img, img.get_rect(center=(x, y)))
        img = self._pic("hole_%s.png" % h["colour"], (d, d))
        if img is not None:
            screen.blit(img, img.get_rect(center=(x, y)))
        else:
            pygame.draw.circle(screen, COLOURS[h["colour"]], (x, y), d // 2, 4)

    def _draw_you(self, screen, r0):
        # where you'll pass through (a sight), and your legend from behind, just below it, leaning as you steer
        lx, ly = self._at(self.px, self.py, 0.0)
        pygame.draw.circle(screen, (255, 255, 255), (lx, ly), 9, 2)
        pygame.draw.line(screen, (255, 255, 255), (lx - 16, ly), (lx - 6, ly), 2)
        pygame.draw.line(screen, (255, 255, 255), (lx + 6, ly), (lx + 16, ly), 2)
        img = self._legend_img(120)
        if abs(self.vx) > 0.05:
            img = pygame.transform.rotate(img, -self.vx * 18)
        r = img.get_rect(midtop=(lx, ly + int(0.16 * r0) + int(math.sin(self.frames / 9) * 5)))
        screen.blit(img, r)
        if self.flash:   # (a ball's energy taken in / a rock's shock)
            kind, n = self.flash
            s = int(150 + 60 * (1 - n / (0.5 * FPS)))
            fx = self._pic("charge.png" if kind == "ball" else "rock_spark.png", (s, s))
            if fx is not None:
                fx = fx.copy()
                fx.set_alpha(int(255 * n / (0.5 * FPS)))
                screen.blit(fx, fx.get_rect(center=r.center))
