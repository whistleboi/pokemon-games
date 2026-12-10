"""The Ultra Warp Ride (Ultra Sun / Ultra Moon's post-game; Alola batch 14c, 12-01).

On your legend's back through Ultra Space: warp holes come at you out of the dark, each with a quick question from the
game's own question generator (game.math, the battles' levels). Answer it right and you dive into that hole - the ride
is over and you land in its world; let it pass (or miss the answer) and you fly on, farther. As in USUM, the farther you
fly and the rarer the hole, the better the odds - of a Legendary Pokemon in the Ultra Space Wilds, and of a shiny.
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
SPEED = 2600.0 / (40 * FPS)      # (light years a frame: about 40 seconds to MAX_LY... a little more with the holes)
HOLE_GAP = (3.2, 4.6)            # (seconds between holes)
HOLE_TIME = 3.4                  # (seconds a hole takes to reach you: the time to answer)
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
    ring 1-3: the hole's size (a bigger ring is rarer - better odds)."""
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
    if legends and rng.random() < 0.05 + 0.55 * far * (0.6 + 0.2 * ring):
        return {"area": area, "id": rng.choice(legends), "level": LEVEL, "shiny": shiny, "legend": True}
    return {"area": area, "id": rng.choice(five), "level": LEVEL, "shiny": shiny}


class UltraWarpRide(Minigame):
    key = "ultra_warp_ride"
    title = "Ultra Warp Ride"
    how = ("Fly through Ultra Space! Each warp hole asks a question - answer it right to dive in. Let it pass to fly on: "
           "the farther you go and the bigger the ring, the rarer what's waiting on the other side.")
    controls = (("Tap an answer", "Dive into the hole"), ("1 / 2 / 3", "Answer"))
    accent = (150, 90, 220)
    in_pool = False   # (only from the Ultra Wormhole)
    win_line = "You dived through the warp hole!"

    def __init__(self, game, on_done, **kw):
        super().__init__(game, on_done, **kw)

    def goal_text(self):
        return "Dive into a warp hole"

    def progress(self):
        return int(self.ly), MAX_LY

    def setup(self):
        self.ly = 0.0
        self.hole = None          # {"colour", "ring", "t" frames left, "q": [text, ans, opts, answered]}
        self.next_hole = int(1.5 * FPS)
        self.stars = [(self.rng.uniform(-1, 1), self.rng.uniform(-1, 1), self.rng.uniform(0.1, 1)) for _ in range(90)]
        self.result = None
        self.popups = []

    def _ask(self):
        story = self.game.story_manager
        try:
            text, ans, opts = self.game.math.generate(story.get_math_level(), num_options=3)
        except Exception:
            a, b = self.rng.randint(1, 9), self.rng.randint(1, 9)
            text, ans = f"{a} + {b} = ?", a + b
            opts = sorted({ans, ans + 1, max(0, ans - 2)})
        return [text, ans, list(opts), None]

    def _new_hole(self):
        far = self.ly / MAX_LY
        w = {"red": 1.0, "blue": 1.0, "green": 1.0, "yellow": 1.0, "white": 0.6 + far}
        colour = self.rng.choices(list(w), weights=list(w.values()))[0]
        ring = self.rng.choices([1, 2, 3], weights=[6, 3 * (0.5 + far), 1 + 2 * far])[0]
        self.hole = {"colour": colour, "ring": ring, "t": int(HOLE_TIME * FPS), "q": self._ask()}

    def _answer_rects(self):
        n = len(self.hole["q"][2]) if self.hole else 0
        w, gap = 200, 24
        x0 = self.W // 2 - (n * w + (n - 1) * gap) // 2
        return [pygame.Rect(x0 + i * (w + gap), self.area.bottom - 120, w, 70) for i in range(n)]

    def _answer(self, i):
        h = self.hole
        if not h or h["q"][3] is not None or i >= len(h["q"][2]):
            return
        h["q"][3] = str(h["q"][2][i]) == str(h["q"][1])
        if h["q"][3]:
            self.dive(h["colour"], h["ring"])
        else:
            self.popups.append([self.W // 2, self.area.centery, "Missed it - flying on!", int(1.2 * FPS)])

    def on_tap(self, pos):
        for i, r in enumerate(self._answer_rects()):
            if r.collidepoint(pos):
                return self._answer(i)

    def on_key(self, key):
        for i, k in enumerate(((pygame.K_1, pygame.K_KP1), (pygame.K_2, pygame.K_KP2), (pygame.K_3, pygame.K_KP3))):
            if key in k:
                return self._answer(i)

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

    def step(self):
        self.ly += SPEED
        if self.hole:
            self.hole["t"] -= 1
            if self.hole["t"] <= 0:
                if self.ly >= MAX_LY:   # (the end of the ride: the last hole takes you)
                    return self.dive(self.hole["colour"], self.hole["ring"])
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

    # ---- drawing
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

    def render(self, screen):
        a = self.area
        cx, cy = a.centerx, a.centery - 40
        pygame.draw.rect(screen, (14, 8, 30), a)
        t = self.frames / FPS
        for i, (x, y, z) in enumerate(self.stars):   # (the stars rushing past: a tunnel of light)
            zz = (z - t * 0.35) % 1.0 + 0.02
            sx, sy = cx + int(x / zz * 120), cy + int(y / zz * 90)
            if a.collidepoint(sx, sy):
                r = max(1, int(3 * (1 - zz)))
                pygame.draw.circle(screen, (200, 190, 255), (sx, sy), r)
        h = self.hole
        if h:
            k = 1 - h["t"] / (HOLE_TIME * FPS)
            r = int(20 + k * 220) * (0.8 + 0.2 * h["ring"])
            col = COLOURS[h["colour"]]
            for j in range(3):
                pygame.draw.circle(screen, col, (cx, cy), int(r * (1 - j * 0.18)), max(2, 6 - j * 2))
            q = h["q"]
            box = pygame.Rect(0, 0, 560, 64)
            box.midtop = (self.W // 2, a.top + 14)
            theme.draw_textbox(screen, box)
            f = self.fonts
            theme.shadow_text(screen, q[0], f["button"], box.centerx, box.centery - f["button"].get_height() // 2 + 14, align="center")
            for i, rr in enumerate(self._answer_rects()):
                c = theme.POKEMON
                if q[3] is not None:
                    c = (70, 170, 90) if str(q[2][i]) == str(q[1]) else theme.BACK
                theme.command_button(screen, rr, f"{i + 1}:  {q[2][i]}", f["label"], c)
        img = self._legend_img(170)
        screen.blit(img, img.get_rect(center=(cx, a.bottom - 210 + int(math.sin(self.frames / 9) * 6))))
        f = self.fonts
        theme.shadow_text(screen, f"{int(self.ly)} light years", f["button"], 30, a.bottom - 60, color=(255, 255, 255))
        for x, y, text, _t in self.popups:
            theme.shadow_text(screen, text, f["button"], x, y, align="center", color=(255, 240, 120))
