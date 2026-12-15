"""Poke Pelago's screen (src/world/pelago.py): the island view of Ultra Moon's bottom screen, from the game's own art -
each island at each phase drawn from Ultra Moon's models from above and in front (assets/graphics/pelago/<isle><phase>.png,
baked by kanto_handoff/alola_rom_tools/smpelago.py), with 2D sprites on it as the game has: your PC Pokemon wandering
(their walking sprites), fallen beans, planted plots, bathers. The buttons, bean icons, crates, the pools' drinks and the
bubbles are the island view's own pictures (pelago/ui/). Where each sprite stands comes from the models too
(pelago/pelago.json: the plots, pools, the bean tree and the lawns, projected with the pictures' camera).

Tap: the bean tree (beans fall), a bean (picked up), a plot (plant / pick / how long), a pool's drink (put in, take out,
cool down), a bathing Pokemon (Mohn's word; a ready Egg hatches), the crate (beans in). Keys: left / right change island,
H the hut, Esc back."""
import json
import math
import os

import pygame

from src.states.base import GameState
from src.world import pelago as pl

DIR = ("graphics", "pelago")


class PelagoState(GameState):
    def __init__(self, game, back):
        super().__init__(game)
        self.back = back
        self.story = game.story_manager
        self.isle = 0
        self.t = 0
        self.msg = []
        self.sprites = {}
        self.pics = {}
        try:
            with open(os.path.join(game.assets.assets_dir, *DIR, "pelago.json"), encoding="utf-8") as fh:
                self.J = json.load(fh)
        except (OSError, ValueError):
            self.J = {}
        w, h = game.width, game.height
        sw, sh = self.J.get("size", [w, h])
        self.kx, self.ky = w / max(1, sw), h / max(1, sh)
        pl.state(self.story)
        if pl.phase(self.story, "abeens") >= 1:
            pl.shake(self.story, 3)   # (beans dropped while you were away)
        pl.settle(self.story)

    # ------------------------------------------------------------ layout
    def at(self, p):
        return int(p[0] * self.kx), int(p[1] * self.ky)

    def pic(self, name, size=None):
        """One of the island view's pictures (pelago/<name>.png), scaled to size (w, h) or to a height (int)."""
        key = (name, size)
        if key not in self.pics:
            try:
                img = pygame.image.load(os.path.join(self.game.assets.assets_dir, *DIR, name + ".png")).convert_alpha()
            except (pygame.error, FileNotFoundError):
                img = pygame.Surface((8, 8), pygame.SRCALPHA)
            if isinstance(size, int):
                size = (max(1, int(img.get_width() * size / max(1, img.get_height()))), size)
            if size:
                img = pygame.transform.smoothscale(img, size)
            self.pics[key] = img
        return self.pics[key]

    def rects(self):
        w, h = self.game.width, self.game.height
        return {"back": pygame.Rect(18, h - 84, 104, 72), "hut": pygame.Rect(w - 122, h - 84, 104, 72),
                "left": pygame.Rect(14, h // 2 - 50, 50, 100), "right": pygame.Rect(w - 64, h // 2 - 50, 50, 100),
                "crate": pygame.Rect(w - 130, h - 214, 112, 112)}

    def isle_key(self):
        return pl.ISLES[self.isle]

    def stalk_rect(self):
        x, y, ww, hh = self.J.get("tree", {}).get(str(max(1, pl.phase(self.story, "abeens"))), [590, 200, 100, 200])
        return pygame.Rect(int(x * self.kx), int(y * self.ky), int(ww * self.kx), int(hh * self.ky))

    def bean_spots(self):
        """Where each bean on the ground lies (fixed by its place in the list)."""
        spots = self.J.get("beans") or [(640, 400)]
        return [self.at(spots[i % len(spots)]) for i in range(len(pl.state(self.story)["ground"]))]

    def plot_spots(self):
        """Aplenny's 18 plots: three wedges of six round the well (the first six the front wedge, built first)."""
        return [self.at(p) for p in self.J.get("plots", [])]

    def bath(self, b):
        return (self.J.get("baths") or [{"spots": [], "sign": (640, 360)}] * 3)[b]

    def bath_rects(self):
        out = []
        for b in range(3):
            pts = [self.at(p) for p in self.bath(b)["spots"]] or [(640, 360)]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            out.append(pygame.Rect(min(xs) - 30, min(ys) - 50, max(xs) - min(xs) + 60, max(ys) - min(ys) + 70))
        return out

    def sign_rect(self, b):
        x, y = self.at(self.bath(b)["sign"])
        return pygame.Rect(x - 40, y - 46, 80, 48)

    def bath_spots(self, b, n):
        return [self.at(p) for p in self.bath(b)["spots"][:n]]

    def lawn(self, isle):
        e = self.J.get("lawn", {}).get(isle)
        if not e:
            return None
        (cx, cy), (xx, _), (_, zy) = self.at(e["c"]), self.at(e["x"]), self.at(e["z"])
        return cx, cy, abs(xx - cx), abs(zy - cy)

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
        isle = self.isle_key()
        ph = pl.phase(self.story, isle)
        s.blit(self.pic("%s%d" % (isle, max(1, ph)), (w, h)), (0, 0))
        if ph < 1:   # (not built: the island as it will be, in shadow)
            dark = pygame.Surface((w, h), pygame.SRCALPHA)
            dark.fill((10, 20, 40, 150))
            s.blit(dark, (0, 0))
            self.text("Not built yet - ask Mohn at the Raft Hut", w // 2, h // 2, (255, 255, 255))
        elif isle == "abeens":
            self.draw_abeens(s)
        elif isle == "aplenny":
            self.draw_aplenny(s)
        else:
            self.draw_avue(s)
        if ph >= 1:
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

    def draw_wanderers(self, s, mons, isle, size=52):
        e = self.lawn(isle)
        if not e:
            return
        cx, cy, rx, ry = e
        for k, (_idx, p) in enumerate(mons):
            a = self.t / 240 + k * 2.1
            x = cx + int(math.cos(a + k) * rx * 0.8)
            y = cy + int(math.sin(a * 1.3 + k) * ry * 0.8)
            img = self.walker(int(p.id), size)
            s.blit(img, img.get_rect(midbottom=(x, y)))

    def bubble(self, s, x, y, kind):
        img = self.pic("ui/" + kind, 34)
        s.blit(img, img.get_rect(midbottom=(x, y)))

    def draw_abeens(self, s):
        for (x, y), kind in zip(self.bean_spots(), pl.state(self.story)["ground"]):
            img = self.pic("ui/bean_" + kind, 26)
            s.blit(img, img.get_rect(center=(x, y)))
        n = (6, 12, 18)[pl.phase(self.story, "abeens") - 1]
        self.draw_wanderers(s, pl.visitors(self.story, "abeens", min(n, 8)), "abeens")

    def draw_aplenny(self, s):
        n = pl.PLOTS.get(pl.phase(self.story, "aplenny"), 0)
        mound = self.pic("ui/mound", 26)
        for i, (x, y) in enumerate(self.plot_spots()[:n]):
            p = pl.plots(self.story)[i]
            if not p:
                continue
            s.blit(mound, mound.get_rect(center=(x, y)))
            g = pl.growth(self.story, i)
            size = 30 if g >= 1.0 else 12 + int(12 * g)   # (the Berry swells as it grows; ripe, full size)
            img = self.berry(p["berry"], size)
            s.blit(img, img.get_rect(midbottom=(x, y - 4)))
        spots = self.plot_spots()[:n]   # (the visitors tend the plots: each works its way along the built ones)
        for k, (_idx, p) in enumerate(pl.visitors(self.story, "aplenny", (3, 6, 9)[pl.phase(self.story, "aplenny") - 1])):
            step = (self.t // 180 + k * 5) % max(1, len(spots))
            (x0, y0), (x1, y1) = spots[step], spots[(step + 1) % len(spots)]
            f = min(1.0, (self.t % 180) / 90.0)
            img = self.walker(int(p.id), 44)
            s.blit(img, img.get_rect(midbottom=(int(x0 + (x1 - x0) * f) + 18, int(y0 + (y1 - y0) * f) + 6)))

    def draw_avue(self, s):
        n = pl.BATHS.get(pl.phase(self.story, "avue"), 0)
        for b in range(n):
            hot = pl.overheated(self.story, b)
            mons = pl.bath_mons(self.story, b)
            for (x, y), (_idx, p) in zip(self.bath_spots(b, len(mons)), mons):
                bob = int(math.sin(self.t / 25 + x) * 2)
                img = self.egg(34) if getattr(p, "is_egg", False) else self.walker(int(p.id), 46)
                s.blit(img, img.get_rect(midbottom=(x, y + 10 + bob)))
                if pl.egg_ready(p) or hot:
                    self.bubble(s, x + 14, y - 34, "alert" if pl.egg_ready(p) else "ask")
            sg = self.sign_rect(b)
            img = self.pic("ui/bath%d" % (b + 1), 48)
            s.blit(img, img.get_rect(center=sg.center))
            self.text(str(b + 1), sg.right - 6, sg.top + 6, (255, 255, 255))

    def draw_crate(self, s):
        r = self.rects()["crate"]
        img = self.pic("ui/crate%d" % max(1, pl.phase(self.story, self.isle_key())), (r.w, r.h))
        if pl.crate_until(self.story, self.isle_key()) <= pl.NOW():   # (empty: the crate faded, as unfilled)
            img = img.copy()
            img.set_alpha(140)
        s.blit(img, r)

    def draw_hud(self, s):
        w, h = s.get_size()
        r = self.rects()
        isle = self.isle_key()
        ph = pl.phase(self.story, isle)
        thumb = self.pic("ui/thumb_" + isle, 48)
        s.blit(thumb, (18, 12))
        self.text("%s%s" % (pl.NAMES[isle], ("  -  phase %d" % ph) if ph else ""), 18 + thumb.get_width() + 12, 18,
                  (255, 255, 255), "button", False)
        x = w - 400
        for k in pl.KINDS:   # (the bean counts, as the island view's corner)
            img = self.pic("ui/pile_" + k, 40)
            s.blit(img, (x, 12))
            self.text(str(pl.beans(self.story, k)), x + 48, 18, (255, 255, 255), "label", False)
            x += 130
        s.blit(self.pic("ui/back", (r["back"].w, r["back"].h)), r["back"])
        s.blit(self.pic("ui/hut", (r["hut"].w, r["hut"].h)), r["hut"])
        arrow = self.pic("ui/arrow", (r["right"].w, r["right"].h))
        s.blit(arrow, r["right"])
        s.blit(pygame.transform.flip(arrow, True, False), r["left"])
        if self.msg:
            box = pygame.Rect(140, h - 96, w - 290, 70)
            pygame.draw.rect(s, (25, 35, 60), box, border_radius=12)
            pygame.draw.rect(s, (255, 255, 255), box, 2, border_radius=12)
            self.text(self.msg[0], box.centerx, box.centery)
