"""Poke Pelago's screen (src/world/pelago.py): the island view of Sun / Moon's bottom screen (Bulbapedia's Isle Abeens,
Isle Aplenny and Isle Avue pictures as the look), drawn in code - a round island in a blue sea, a sand rim, your PC
Pokemon wandering about (their walking sprites), the bean counts top right, the arrows at the sides to change island,
BACK bottom left and Mohn's Raft Hut bottom right.

Tap: the beanstalk (beans fall), a bean (picked up), a plot (plant / pick / how long), a bath's sign (put in, take out,
cool down), a bathing Pokemon (Mohn's word; a ready Egg hatches), the crate (beans in). Keys: left / right change island,
H the hut, Esc back."""
import math
import os

import pygame

from src.states.base import GameState
from src.world import pelago as pl

SEA = (40, 120, 210)
SEA2 = (70, 160, 235)
SAND = (232, 205, 140)
SAND2 = (205, 170, 105)
GRASS = (110, 190, 95)
GRASS2 = (90, 165, 80)
SOIL = (150, 100, 60)
SOIL2 = (120, 78, 45)
WATER = (175, 225, 240)
ROCK = (150, 140, 130)
BEAN_COL = {"plain": (220, 70, 70), "patterned": (90, 160, 235), "rainbow": (250, 200, 60)}


class PelagoState(GameState):
    def __init__(self, game, back):
        super().__init__(game)
        self.back = back
        self.story = game.story_manager
        self.isle = 0
        self.t = 0
        self.msg = []
        self.sprites = {}
        w, h = game.width, game.height
        self.cx, self.cy = w // 2, h // 2 + 30
        self.rx, self.ry = int(min(w * 0.36, 470)), int(min(h * 0.40, 290))
        pl.state(self.story)
        if pl.phase(self.story, "abeens") >= 1:
            pl.shake(self.story, 3)   # (beans dropped while you were away)
        pl.settle(self.story)

    # ------------------------------------------------------------ layout
    def rects(self):
        w, h = self.game.width, self.game.height
        return {"back": pygame.Rect(18, h - 92, 74, 74), "hut": pygame.Rect(w - 92, h - 92, 74, 74),
                "left": pygame.Rect(14, h // 2 - 40, 56, 80), "right": pygame.Rect(w - 70, h // 2 - 40, 56, 80),
                "crate": (pygame.Rect(self.cx - 130, self.cy + int(self.ry * 0.66), 54, 46) if self.isle_key() == "avue"
                          else pygame.Rect(self.cx + int(self.rx * 0.55), self.cy + int(self.ry * 0.38), 54, 46))}

    def isle_key(self):
        return pl.ISLES[self.isle]

    def stalk_rect(self):
        return pygame.Rect(self.cx - 50, self.cy - 190, 100, 210)

    def bean_spots(self):
        """Where each bean on the ground lies (fixed by its place in the list)."""
        out = []
        for i, _k in enumerate(pl.state(self.story)["ground"]):
            a = (i * 2.399) % (2 * math.pi)
            d = 0.45 + 0.35 * ((i * 0.618) % 1.0)
            out.append((self.cx + int(math.cos(a) * self.rx * 0.75 * d), self.cy + 40 + int(math.sin(a) * self.ry * 0.6 * d)))
        return out

    def plot_spots(self):
        """Aplenny's 18 plots: three wedges of six round the well."""
        out = []
        for wedge in range(3):
            base = -math.pi / 2 + wedge * 2 * math.pi / 3 + math.pi / 3
            for k in range(6):
                ring, step = divmod(k, 3)
                a = base + (step - 1) * 0.42
                d = 0.48 + ring * 0.28
                out.append((self.cx + int(math.cos(a) * self.rx * d), self.cy + int(math.sin(a) * self.ry * d)))
        return out

    def bath_rects(self):
        out = []
        for b in range(3):
            x = self.cx + (b - 1) * int(self.rx * 0.62)
            out.append(pygame.Rect(0, 0, int(self.rx * 0.56), int(self.ry * 0.62)))
            out[-1].center = (x, self.cy + 20)
        return out

    def sign_rect(self, b):
        r = self.bath_rects()[b]
        return pygame.Rect(r.centerx - 26, r.bottom + 6, 52, 34)

    def bath_spots(self, b, n):
        r = self.bath_rects()[b]
        return [(r.x + r.w * (0.22 + 0.28 * (i % 3)), r.y + r.h * (0.35 + 0.35 * (i // 3))) for i in range(n)]

    # ------------------------------------------------------------ pictures
    def walker(self, pid, size=56):
        key = ("w", pid, size)
        if key not in self.sprites:
            img = None
            try:
                sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers",
                                                       f"{pid}.png")).convert_alpha()
                fw, fh = sheet.get_width() // 4, sheet.get_height() // 4
                frames = [sheet.subsurface((c * fw, 0, fw, fh)).copy() for c in range(4)]
                box = frames[0].get_bounding_rect(min_alpha=1)   # (the sheet's frames have room round the Pokemon:
                for fr in frames[1:]:                             #  cut to it, so `size` is the Pokemon's own height)
                    box = box.union(fr.get_bounding_rect(min_alpha=1))
                k = size / max(1, box.h)
                img = [pygame.transform.scale(fr.subsurface(box).copy(), (max(1, int(box.w * k)), size)) for fr in frames]
            except (pygame.error, FileNotFoundError, ValueError):
                s = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(s, (240, 240, 240), (size // 2, size // 2), size // 3)
                img = [s] * 4
            self.sprites[key] = img
        return self.sprites[key][(self.t // 10) % 4]

    def egg(self, size=44):
        key = ("egg", size)
        if key not in self.sprites:
            from src.pokemon import breeding
            img = breeding.egg_sprite(self.game)
            if img is None:
                img = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.ellipse(img, (245, 240, 220), img.get_rect().inflate(-8, -2))
            else:
                box = img.get_bounding_rect(min_alpha=1)
                img = img.subsurface(box) if box.w else img
            self.sprites[key] = pygame.transform.scale(img, (size, int(size * 1.15)))
        return self.sprites[key]

    def berry(self, name, size=30):
        from src.minigames.base import item
        return item(self.game, str(name).lower().replace("_", "-"), size)

    # ------------------------------------------------------------ input
    def say(self, *lines):
        self.msg = [l for l in lines if l]

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.close()
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    self.turn(-1)
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self.turn(1)
                elif e.key in (pygame.K_h, pygame.K_x):
                    self.hut()
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE) and self.msg:
                    self.msg = self.msg[1:]
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                self.tap(e.pos)

    def turn(self, d):
        self.isle = (self.isle + d) % len(pl.ISLES)
        self.msg = []
        pl.settle(self.story)

    def close(self):
        try:
            self.game.data.save()
        except Exception:
            pass
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)

    def tap(self, pos):
        r = self.rects()
        if self.msg and len(self.msg) > 1:
            self.msg = self.msg[1:]
            return
        self.msg = []
        if r["back"].collidepoint(pos):
            return self.close()
        if r["hut"].collidepoint(pos):
            return self.hut()
        if r["left"].collidepoint(pos):
            return self.turn(-1)
        if r["right"].collidepoint(pos):
            return self.turn(1)
        isle = self.isle_key()
        if pl.phase(self.story, isle) < 1:
            return self.say("Mohn: Nothing's built here yet. Come to my Raft Hut and we'll get it going!")
        if r["crate"].collidepoint(pos):
            return self.crate()
        if isle == "abeens":
            return self.tap_abeens(pos)
        if isle == "aplenny":
            return self.tap_aplenny(pos)
        return self.tap_avue(pos)

    def tap_abeens(self, pos):
        for i, (x, y) in enumerate(self.bean_spots()):
            if math.hypot(pos[0] - x, pos[1] - y) < 22:
                kind = pl.pick_up(self.story, i)
                return self.say("You picked up a %s Bean!" % kind.title())
        if self.stalk_rect().collidepoint(pos):
            n = pl.shake(self.story)
            return self.say("Some beans fell from the Poke Beanstalk!" if n else "The Poke Beanstalk has no beans to drop right now.")

    def tap_aplenny(self, pos):
        for i, (x, y) in enumerate(self.plot_spots()[:pl.PLOTS.get(pl.phase(self.story, "aplenny"), 0)]):
            if math.hypot(pos[0] - x, pos[1] - y) < 26:
                p = pl.plots(self.story)[i]
                if not p:
                    return self.plant(i)
                g = pl.growth(self.story, i)
                if g >= 1.0:
                    berry, n = pl.harvest(self.story, i)
                    return self.say("You picked %d %s!" % (n, berry.replace("_", " ").title() + ("" if n == 1 else "s")))
                hours, _ = pl._berry_info(p["berry"])
                left = max(1, int(math.ceil(hours * (1 - g))))
                return self.say("Your Pokemon are tending the %s. About %d more hour%s." % (
                    p["berry"].replace("_", " ").title(), left, "" if left == 1 else "s"))

    def plant(self, i):
        from src.states.systems.pick_list import PickListState
        rows = [("%s  x%d" % (k.replace("_", " ").title(), n), k) for k, n in sorted(self.story.inventory.items())
                if str(k).endswith("_BERRY") and n > 0]
        if not rows:
            return self.say("You don't have any Berries to plant.")

        def done(v):
            if v and pl.plant(self.story, i, v):
                self.say("You planted the %s. Your Pokemon will look after it!" % v.replace("_", " ").title())
        self.game.change_state(PickListState(self.game, self, "PLANT A BERRY", rows, done))

    def tap_avue(self, pos):
        n = pl.BATHS.get(pl.phase(self.story, "avue"), 0)
        for b in range(n):
            if self.sign_rect(b).collidepoint(pos):
                return self.bath_menu(b)
            mons = pl.bath_mons(self.story, b)
            for (x, y), (idx, p) in zip(self.bath_spots(b, len(mons)), mons):
                if math.hypot(pos[0] - x, pos[1] - y) < 30:
                    if pl.egg_ready(p):
                        return self.hatch(idx)
                    return self.say(pl.mood(p, pl.overheated(self.story, b)))
            if self.bath_rects()[b].collidepoint(pos):
                return self.bath_menu(b)

    def bath_menu(self, b):
        from src.states.systems.pick_list import PickListState
        if pl.cool(self.story, b):
            return self.say("Mohn: There we go - a splash of cool water. They're all feeling better!")
        rows = []
        if len(pl.bath_mons(self.story, b)) < pl.BATH_SIZE:
            rows.append(("PUT A POKEMON IN", "add"))
        if pl.bath_mons(self.story, b):
            rows.append(("TAKE ONE OUT", "out"))

        def done(v):
            if v == "add":
                self.pick_mon(b)
            elif v == "out":
                self.take_out(b)
        if not rows:
            return
        self.game.change_state(PickListState(self.game, self, "HOT SPRING %d" % (b + 1), rows, done))

    def pick_mon(self, b):
        from src.states.systems.pick_list import PickListState
        busy = pl.bathing(self.story)
        rows = [("%s  Lv%d" % (p.display_name, p.level) if not getattr(p, "is_egg", False) else "Egg", i)
                for i, p in enumerate(self.story.pc_pokemon) if p is not None and i not in busy]
        if not rows:
            return self.say("There's no one in your Boxes to send.")

        def done(v):
            if v is not None and pl.add_to_bath(self.story, b, v):
                self.say("Into the hot spring it goes. Ahh...")
        self.game.change_state(PickListState(self.game, self, "FROM YOUR BOXES", rows, done))

    def take_out(self, b):
        from src.states.systems.pick_list import PickListState
        rows = [(p.display_name, idx) for idx, p in pl.bath_mons(self.story, b)]

        def done(v):
            if v is not None:
                pl.remove_from_bath(self.story, b, v)
                self.say("Back to your Box, all warm.")
        self.game.change_state(PickListState(self.game, self, "TAKE OUT", rows, done))

    def hatch(self, idx):
        from src.pokemon import breeding
        from src.states.systems import EvolutionState
        egg = self.story.pc_pokemon[idx]
        self.game.change_state(EvolutionState(self.game, egg, breeding.species_id(self.game, egg), idx,
                                              next_form=egg.form or "normal", context="pc", return_state=self))

    def crate(self):
        from src.states.systems.pick_list import PickListState
        isle = self.isle_key()
        if pl.crate_until(self.story, isle) > pl.NOW():
            left = int((pl.crate_until(self.story, isle) - pl.NOW()) // 60) + 1
            return self.say("The crate's beans keep the Pokemon going for about %d more minutes." % left)
        rows = [("%s BEANS  x%d" % (k.upper(), pl.beans(self.story, k)), k) for k in pl.KINDS if pl.beans(self.story, k) > 0]
        if not rows:
            return self.say("You have no beans for the crate.")

        def done(v):
            if v:
                ok, line = pl.fill_crate(self.story, isle, v, pl.CRATE_SIZE.get(max(1, pl.phase(self.story, isle)), 20))
                self.say(line)
        self.game.change_state(PickListState(self.game, self, "THE CRATE", rows, done))

    def hut(self):
        from src.states.systems.pick_list import PickListState
        rows = []
        for isle in pl.ISLES:
            nd = pl.can_develop(self.story, isle)
            if nd:
                rows.append(("BUILD %s (%d Pokemon, %d beans)" % (pl.NAMES[isle].upper(), nd[1], nd[2]), ("dev", isle)))
        rows += [("SWAP PATTERNED BEAN (3)", ("swap", "patterned")), ("SWAP RAINBOW BEAN (7)", ("swap", "rainbow")),
                 ("SEND A BEAN BOTTLE", ("bottle", None))]

        def done(v):
            if not v:
                return
            if v[0] == "dev":
                _ok, lines = pl.develop(self.story, v[1])
                self.say(*lines)
            elif v[0] == "swap":
                self.say(pl.swap(self.story, v[1])[1])
            else:
                self.say(pl.bottle(self.story)[1])
        self.game.change_state(PickListState(self.game, self, "MOHN'S RAFT HUT", rows, done))

    def update(self):
        self.t += 1
        if self.t % 600 == 0:
            pl.settle(self.story)

    # ------------------------------------------------------------ drawing
    def draw(self):
        s = self.game.screen
        w, h = s.get_size()
        s.fill(SEA)
        for i in range(0, h, 26):   # (the sea's ripples)
            off = int(math.sin(self.t / 30 + i / 40) * 20)
            pygame.draw.line(s, SEA2, (off - 20 + (i * 37) % 120, i), (off + 60 + (i * 37) % 120, i), 2)
            pygame.draw.line(s, SEA2, (w // 2 + off + (i * 53) % 300, i + 12), (w // 2 + off + 70 + (i * 53) % 300, i + 12), 2)
        isle = self.isle_key()
        isl = pygame.Rect(0, 0, self.rx * 2, self.ry * 2)
        isl.center = (self.cx, self.cy)
        pygame.draw.ellipse(s, SAND2, isl.inflate(16, 16))
        pygame.draw.ellipse(s, SAND, isl)
        inner = isl.inflate(-int(self.rx * 0.14), -int(self.ry * 0.16))
        built = pl.phase(self.story, isle) >= 1
        if not built:
            pygame.draw.ellipse(s, (180, 175, 140), inner)
            self.text("Not built yet - ask Mohn at the Raft Hut", self.cx, self.cy, (60, 50, 40))
        elif isle == "abeens":
            self.draw_abeens(s, inner)
        elif isle == "aplenny":
            self.draw_aplenny(s, inner)
        else:
            self.draw_avue(s, inner)
        if built:
            self.draw_crate(s)
        self.draw_hud(s)

    def text(self, t, x, y, col=(255, 255, 255), font="label", center=True):
        from src.utils import Utils
        f = self.game.assets.fonts[font]
        if center:
            Utils.draw_text_outline(self.game.screen, t, f, col, x, y)
        else:
            img = f.render(t, True, col)
            self.game.screen.blit(img, (x, y))

    def draw_fence(self, s, inner):
        for k in range(26):
            a = math.pi + k * math.pi / 25
            x, y = self.cx + int(math.cos(a) * inner.w * 0.49), self.cy + int(math.sin(a) * inner.h * 0.49)
            pygame.draw.line(s, (240, 235, 220), (x, y), (x, y - 14), 3)
        pygame.draw.arc(s, (240, 235, 220), inner.inflate(-6, -6).move(0, -10), 0, math.pi, 2)

    def draw_wanderers(self, s, mons, area, size=56):
        for k, (_idx, p) in enumerate(mons):
            a = self.t / 240 + k * 2.1
            x = area.centerx + int(math.cos(a + k) * area.w * 0.32)
            y = area.centery + int(math.sin(a * 1.3 + k) * area.h * 0.28)
            img = self.walker(int(p.id), size)
            s.blit(img, img.get_rect(midbottom=(x, y)))

    def draw_abeens(self, s, inner):
        pygame.draw.ellipse(s, GRASS, inner)
        pygame.draw.ellipse(s, GRASS2, inner.inflate(-int(inner.w * 0.3), -int(inner.h * 0.3)), 3)
        self.draw_fence(s, inner)
        st = self.stalk_rect()
        ph = pl.phase(self.story, "abeens")
        top = st.bottom - int(st.h * (0.55 + 0.15 * ph))
        pygame.draw.line(s, (70, 140, 60), (st.centerx, st.bottom), (st.centerx, top), 14)
        for k in range(3 + ph * 2):   # (leaves up the stalk)
            y = st.bottom - 30 - k * (st.bottom - top - 30) // max(1, 2 + ph * 2)
            side = -1 if k % 2 else 1
            leaf = pygame.Rect(0, 0, 70, 26)
            leaf.midleft = (st.centerx, y) if side > 0 else (st.centerx - 70, y)
            pygame.draw.ellipse(s, (95, 185, 70), leaf)
            pygame.draw.ellipse(s, (60, 130, 50), leaf, 2)
        pygame.draw.circle(s, (120, 200, 90), (st.centerx, top), 34)
        for (x, y), kind in zip(self.bean_spots(), pl.state(self.story)["ground"]):
            pygame.draw.ellipse(s, BEAN_COL[kind], (x - 11, y - 7, 22, 14))
            pygame.draw.ellipse(s, (255, 255, 255), (x - 6, y - 5, 6, 4))
        n = (6, 12, 18)[ph - 1]
        self.draw_wanderers(s, pl.visitors(self.story, "abeens", min(n, 8)), inner)

    def draw_aplenny(self, s, inner):
        pygame.draw.ellipse(s, GRASS, inner)
        n = pl.PLOTS.get(pl.phase(self.story, "aplenny"), 0)
        for wedge in range(3):   # (three wedges of soil round the middle, as the island's own picture)
            a0 = -math.pi / 2 + wedge * 2 * math.pi / 3 + 0.12
            a1 = a0 + 2 * math.pi / 3 - 0.24
            pts = [(self.cx + math.cos(a0) * inner.w * 0.14, self.cy + math.sin(a0) * inner.h * 0.14)]
            for k in range(13):
                a = a0 + (a1 - a0) * k / 12
                pts.append((self.cx + math.cos(a) * inner.w * 0.48, self.cy + math.sin(a) * inner.h * 0.48))
            pts.append((self.cx + math.cos(a1) * inner.w * 0.14, self.cy + math.sin(a1) * inner.h * 0.14))
            pygame.draw.polygon(s, SOIL if wedge * 6 < n else (165, 150, 120), pts)
        well = pygame.Rect(0, 0, 90, 64)
        well.center = (self.cx, self.cy)
        pygame.draw.ellipse(s, ROCK, well)
        pygame.draw.ellipse(s, (60, 70, 90), well.inflate(-28, -22))
        for i, (x, y) in enumerate(self.plot_spots()[:n]):
            pygame.draw.ellipse(s, SOIL2, (x - 24, y - 12, 48, 24))
            p = pl.plots(self.story)[i]
            if not p:
                continue
            g = pl.growth(self.story, i)
            if g < 1.0:
                hgt = 8 + int(28 * g)
                pygame.draw.line(s, (60, 150, 60), (x, y), (x, y - hgt), 4)
                pygame.draw.ellipse(s, (90, 190, 70), (x - 12, y - hgt - 6, 24, 12))
            else:
                pygame.draw.line(s, (60, 150, 60), (x, y), (x, y - 30), 4)
                img = self.berry(p["berry"], 30)
                s.blit(img, img.get_rect(center=(x, y - 34)))
        self.draw_wanderers(s, pl.visitors(self.story, "aplenny", (3, 6, 9)[pl.phase(self.story, "aplenny") - 1]),
                            inner.inflate(-60, -40), 48)

    def draw_avue(self, s, inner):
        pygame.draw.ellipse(s, (150, 110, 90), inner)
        pygame.draw.ellipse(s, (120, 90, 75), inner, 6)
        pier = pygame.Rect(0, 0, 120, int(self.ry * 0.5))
        pier.midtop = (self.cx, inner.bottom - 30)
        pygame.draw.rect(s, (160, 110, 70), pier)
        for k in range(1, 5):
            pygame.draw.line(s, (120, 80, 50), (pier.x + k * pier.w // 5, pier.y), (pier.x + k * pier.w // 5, pier.bottom), 2)
        n = pl.BATHS.get(pl.phase(self.story, "avue"), 0)
        for b, r in enumerate(self.bath_rects()):
            pygame.draw.ellipse(s, ROCK, r.inflate(14, 14))
            pygame.draw.ellipse(s, WATER if b < n else (130, 125, 115), r)
            if b >= n:
                continue
            for k in range(3):   # (steam)
                yy = r.y - 6 - ((self.t + k * 25) % 70) * 0.6
                pygame.draw.circle(s, (240, 245, 250), (r.x + r.w * (0.3 + 0.2 * k), int(yy)), 6)
            hot = pl.overheated(self.story, b)
            mons = pl.bath_mons(self.story, b)
            for (x, y), (_idx, p) in zip(self.bath_spots(b, len(mons)), mons):
                img = self.egg(40) if getattr(p, "is_egg", False) else self.walker(int(p.id), 52)
                s.blit(img, img.get_rect(midbottom=(int(x), int(y) + 12)))
                if pl.egg_ready(p) or hot:
                    pygame.draw.circle(s, (255, 255, 255), (int(x) + 16, int(y) - 40), 12)
                    self.text("!" if pl.egg_ready(p) else "@", int(x) + 16, int(y) - 40, (200, 60, 160) if hot else (230, 80, 60))
            sg = self.sign_rect(b)
            pygame.draw.rect(s, (200, 160, 100), sg, border_radius=4)
            pygame.draw.rect(s, (120, 80, 50), sg, 2, border_radius=4)
            self.text(str(b + 1), sg.centerx, sg.centery, (80, 50, 30))

    def draw_crate(self, s):
        r = self.rects()["crate"]
        pygame.draw.rect(s, (150, 100, 55), r, border_radius=4)
        pygame.draw.rect(s, (90, 60, 30), r, 3, border_radius=4)
        pygame.draw.line(s, (90, 60, 30), (r.x, r.centery), (r.right, r.centery), 2)
        if pl.crate_until(self.story, self.isle_key()) > pl.NOW():
            for k in range(3):
                pygame.draw.ellipse(s, BEAN_COL[pl.KINDS[k]], (r.x + 6 + k * 15, r.y - 6, 14, 10))

    def draw_hud(self, s):
        w, h = s.get_size()
        r = self.rects()
        isle = self.isle_key()
        ph = pl.phase(self.story, isle)
        self.text("%s%s" % (pl.NAMES[isle], ("  -  phase %d" % ph) if ph else ""), 24, 18, (255, 255, 255), "button", False)
        x = w - 380
        for k in pl.KINDS:   # (the bean counts, as the island view's corner)
            pygame.draw.ellipse(s, BEAN_COL[k], (x, 26, 30, 20))
            pygame.draw.ellipse(s, (255, 255, 255), (x + 6, 29, 8, 5))
            self.text(str(pl.beans(self.story, k)), x + 40, 18, (255, 255, 255), "label", False)
            x += 120
        for key, label in (("back", "BACK"), ("hut", "HUT")):
            c = r[key].center
            pygame.draw.circle(s, (60, 150, 230), c, 37)
            pygame.draw.circle(s, (255, 255, 255), c, 37, 3)
            self.text(label, c[0], c[1], (255, 255, 255))
        for key, sign in (("left", -1), ("right", 1)):
            rr = r[key]
            pts = [(rr.centerx - 14 * sign, rr.top), (rr.centerx + 14 * sign, rr.centery), (rr.centerx - 14 * sign, rr.bottom)]
            pygame.draw.polygon(s, (90, 170, 240), pts)
            pygame.draw.polygon(s, (255, 255, 255), pts, 3)
        if self.msg:
            box = pygame.Rect(120, h - 96, w - 240, 70)
            pygame.draw.rect(s, (25, 35, 60), box, border_radius=12)
            pygame.draw.rect(s, (255, 255, 255), box, 2, border_radius=12)
            self.text(self.msg[0], box.centerx, box.centery)
