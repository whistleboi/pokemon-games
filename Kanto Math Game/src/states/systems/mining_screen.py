"""The Underground's dig screen (Sinnoh G7 part 1, 12-14): Platinum's mining game on src/world/mining.py's wall.
MiningState(game, back, wall, done): tap (or move with the arrows and press SPACE / ENTER) to hit the wall; PICK and HAMMER
on the right (TAB swaps); the crack bar at the top shows how much more the wall can take. When everything is out, or the
wall falls in, a tap ends it: back goes back on screen and done(items dug out) runs."""
import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.utils import Utils
from src.world import mining

CELL = 50
DEPTH_COL = {1: (205, 172, 122), 2: (190, 152, 102), 3: (164, 124, 82), 4: (140, 104, 68), 5: (112, 82, 56), 6: (88, 64, 44)}
FLOOR = (54, 38, 30)
SPHERE_COL = {"PRISM": (200, 230, 255), "PALE": (240, 236, 200), "RED": (230, 70, 70), "BLUE": (70, 120, 235), "GREEN": (70, 190, 90)}


def _thing_col(item):
    for k, c in SPHERE_COL.items():
        if f"_{k}_" in f"_{item}":
            return c
    if "SHARD" in item:
        return (180, 120, 230) if "MYSTERIOUS" in item else (200, 200, 120)
    if "PLATE" in item:
        return (220, 220, 230)
    if "FOSSIL" in item or "AMBER" in item or "BONE" in item:
        return (200, 170, 120)
    return (236, 200, 80)


class MiningState(GameState):
    def __init__(self, game, back, wall, done=None):
        super().__init__(game)
        self.back, self.wall, self.done = back, wall, done
        w, h = game.width, game.height
        self.grid = pygame.Rect(0, 0, CELL * mining.W, CELL * mining.H)
        self.grid.center = (w // 2 - 110, h // 2 + 30)
        side = self.grid.right + 40
        self.tools = {"PICK": pygame.Rect(side, self.grid.y + 40, 190, 120), "HAMMER": pygame.Rect(side, self.grid.y + 190, 190, 120)}
        self.bar = pygame.Rect(self.grid.x, self.grid.y - 46, self.grid.w, 24)
        self.cursor = [mining.W // 2, mining.H // 2]
        self.flash = 0
        self.ended = False
        self.backdrop = game.screen.copy()   # (the tunnel you dig in, behind the wall - batch 15)

    def _cell_at(self, pos):
        if not self.grid.collidepoint(pos):
            return None
        return ((pos[0] - self.grid.x) // CELL, (pos[1] - self.grid.y) // CELL)

    def _hit(self, x, y):
        if self.wall["over"]:
            return self._end()
        self.cursor = [x, y]
        mining.hit(self.wall, x, y)
        self.flash = 6

    def _end(self):
        if self.ended:
            return
        self.ended = True
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        got = mining.finish(self.game.story_manager, self.wall)
        if self.done:
            self.done(got)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if self.wall["over"] or e.key == pygame.K_ESCAPE:
                    if e.key == pygame.K_ESCAPE and not self.wall["over"]:
                        self.wall["over"] = "stopped"
                    return self._end()
                if e.key in (pygame.K_TAB, pygame.K_q, pygame.K_e):
                    self.wall["tool"] = "HAMMER" if self.wall["tool"] == "PICK" else "PICK"
                elif e.key in (pygame.K_LEFT, pygame.K_a):
                    self.cursor[0] = max(0, self.cursor[0] - 1)
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self.cursor[0] = min(mining.W - 1, self.cursor[0] + 1)
                elif e.key in (pygame.K_UP, pygame.K_w):
                    self.cursor[1] = max(0, self.cursor[1] - 1)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    self.cursor[1] = min(mining.H - 1, self.cursor[1] + 1)
                elif e.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_z, pygame.K_x):
                    self._hit(*self.cursor)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.wall["over"]:
                    return self._end()
                for k, r in self.tools.items():
                    if r.collidepoint(e.pos):
                        self.wall["tool"] = k
                        break
                else:
                    c = self._cell_at(e.pos)
                    if c:
                        self._hit(*c)

    def update(self):
        self.flash = max(0, self.flash - 1)

    def draw(self):
        screen, f = self.game.screen, self.game.assets.fonts
        screen.blit(self.backdrop, (0, 0))
        dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dim.fill((10, 6, 4, 170))
        screen.blit(dim, (0, 0))
        accent = (176, 120, 70)
        g, wall = self.grid, self.wall
        rpg.gilded_frame(screen, g.inflate(44, 128).move(0, -42), accent, fill=rpg.LEATHER_DARK, radius=12)
        shake = 3 if self.flash and wall["tool"] == "HAMMER" else (1 if self.flash else 0)
        ox = shake if self.flash % 2 else -shake
        rocks = {tuple(c) for r in wall["rocks"] for c in r}
        owner = {tuple(c): t for t in wall["things"] for c in t["cells"]}
        for y in range(mining.H):
            for x in range(mining.W):
                r = pygame.Rect(g.x + x * CELL + ox, g.y + y * CELL, CELL, CELL)
                d = wall["depth"][y][x]
                if d > 0:
                    pygame.draw.rect(screen, DEPTH_COL[d], r)
                    pygame.draw.rect(screen, tuple(max(0, c - 30) for c in DEPTH_COL[d]), r, 2)
                    if d % 2 == 1:
                        pygame.draw.line(screen, tuple(max(0, c - 50) for c in DEPTH_COL[d]), (r.x + 12, r.y + 14), (r.right - 14, r.bottom - 12), 2)
                    continue
                pygame.draw.rect(screen, FLOOR, r)
                if (x, y) in rocks:
                    pygame.draw.rect(screen, (120, 124, 132), r.inflate(-2, -2), border_radius=4)
                    pygame.draw.rect(screen, (170, 176, 186), r.inflate(-14, -14), 2, border_radius=3)
                elif (x, y) in owner:
                    pygame.draw.rect(screen, _thing_col(owner[(x, y)]["item"]), r.inflate(-4, -4), border_radius=6)
        for t in wall["things"]:   # (a treasure all the way out: its picture over it)
            if mining.dug(wall, t):
                xs, ys = [c[0] for c in t["cells"]], [c[1] for c in t["cells"]]
                box = pygame.Rect(g.x + min(xs) * CELL + ox, g.y + min(ys) * CELL, (max(xs) - min(xs) + 1) * CELL, (max(ys) - min(ys) + 1) * CELL)
                img = self.game.assets.get_item_image(t["item"]) if hasattr(self.game.assets, "get_item_image") else None
                if img is not None:
                    s = min(box.w, box.h) - 8
                    img = pygame.transform.smoothscale(img, (s, s))
                    screen.blit(img, img.get_rect(center=box.center))
                pygame.draw.rect(screen, (255, 230, 120), box, 3, border_radius=8)
        pygame.draw.rect(screen, rpg.GOLD_DARK, g.inflate(8, 8), 4, border_radius=6)
        cx, cy = self.cursor
        pygame.draw.rect(screen, rpg.GOLD_LIGHT, (g.x + cx * CELL + ox, g.y + cy * CELL, CELL, CELL), 3)
        # the crack bar: how much more the wall can take
        b = self.bar
        left = wall["meter"] / float(mining.MAX_WALL)
        rpg.gold_text(screen, "The Wall", f["label"], b.x, b.y - 26, color=rpg.GOLD_LIGHT)
        rpg.meter(screen, pygame.Rect(b.x + 150, b.y - 34, b.w - 150, 16), left,
                  (90, 200, 110) if left > 0.5 else (230, 190, 70) if left > 0.2 else (220, 70, 60))
        for k, r in self.tools.items():
            on = wall["tool"] == k
            rpg.gilded_frame(screen, r, accent, fill=theme.mix(accent, rpg.LEATHER, 0.55 if on else 0.85), gems=on, radius=12)
            if on:
                pygame.draw.rect(screen, rpg.GOLD_LIGHT, r, 3, border_radius=12)
            self._tool_icon(screen, k, r)
            rpg.ink_text(screen, k, f["button"], r.centerx, r.bottom - 30, align="center", color=rpg.INK if on else rpg.INK_DIM)
        side = self.tools["HAMMER"]
        tips = ["Tap the wall to dig.", "PICK: small hits.", "HAMMER: big hits,", "but the wall cracks", "twice as fast.", "TAB swaps tools."]
        if wall["over"]:
            tips = {"done": ["Everything was", "dug up!"], "collapsed": ["The wall fell in!"], "stopped": ["You stopped digging."]}[wall["over"]] + ["", "Tap to go on."]
        note = pygame.Rect(side.x - 10, side.bottom + 14, side.w + 50, len(tips) * 28 + 26)
        rpg.gilded_frame(screen, note, accent, fill=rpg.LEATHER, gems=False, radius=10)
        for i, line in enumerate(tips):
            rpg.ink_text(screen, line, f["caption"], note.x + 18, note.y + 26 + i * 28, color=rpg.GOLD_LIGHT if wall["over"] and i == 0 else rpg.INK)

    def _tool_icon(self, screen, k, r):
        c = (r.centerx, r.y + 44)
        pygame.draw.line(screen, (150, 100, 60), (c[0] - 26, c[1] + 26), (c[0] + 14, c[1] - 14), 7)
        if k == "PICK":
            pygame.draw.arc(screen, (190, 196, 206), (c[0] - 4, c[1] - 34, 44, 40), 0.3, 2.9, 6)
        else:
            pygame.draw.rect(screen, (150, 156, 168), (c[0] + 2, c[1] - 30, 32, 22), border_radius=3)
