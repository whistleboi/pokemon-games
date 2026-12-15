"""Galar's camp with Sword / Shield's curry (G15 batch 1, 12-15; the rules in src/world/galar_curry.py).

The menu-era camp (src/states/camp.py) keeps its tent and REST; in Galar its COOK CURRY takes a key ingredient (or
none) and one to ten Berries, cooks in Shield's three stages - Fan the Flames!, Give It a Good Stirring!, Put Your Heart
into It! - each a timed sum here (as the camp's stirs were), and the CURRY DEX lists every kind made.
Batch 2 (12-15): opened from the MENU on a walked route (Shield's X-menu Camp: src/world/galar_curry.menu_camp); the camp
is a 3D stage - the route's own live scene where you stand, Shield's tent, pot and firebase models stood in it
(kanto_handoff/galar_rom_tools/swcampprop.py -> assets/3d/unova/prop_gl_camp_*.npz), your party's walking sprites round
the fire, you by the pot (the flat camp where there's no 3D, the checks). The curry shows as Shield's own picture
(assets/graphics/galar_curry/curry_NN.png, one a key ingredient); after it a Pokemon may bring you something, or a wild one
join you (galar_curry.gift / joiner).
"""
import math
import pygame

from src.states.camp import CampState, STIR_TIME_MS
from src.states.poffin import _button_row
from src.config import RED, GRAY, GOLD
from src.world import galar_curry as gc
from src.utils import Utils

STAGES = ("Fan the Flames!", "Give It a Good Stirring!", "Put Your Heart into It!")


def _pick(state, title, rows, chose):
    from src.states.systems.pick_list import PickListState
    state.set_buttons([])
    state.game.change_state(PickListState(state.game, state, title, rows, chose))


class GalarCampState(CampState):
    TENT, TENT_AT, RING, DIST, LOOK = "tent01", (0.0, -2.6), 2.2, 9.5, -0.4   # (the stage: tent, your Pokemon's ring, the camera)

    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.ingredient = None
        self.picked = []
        self._began = False
        self.result = None
        self.map = previous_state   # (the walked map behind the camp: its 3D scene - kept, the MENU re-points previous_state)
        self.spot = None
        self.turn = 0.0   # (the tent's, degrees)
        self._pics = {}

    def start(self):
        if self._began:   # (back from a pick list)
            self.game.ui_manager.add_element(self.dialogue_box)
            return
        self._began = True
        super().start()

    def show_menu(self):
        self.phase = "MENU"
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [
            ("REST", self.rest, GRAY if self._used("rest") else (70, 150, 90), None),
            ("COOK CURRY", self.show_berries, GRAY if self._used("curry") else (210, 120, 40), None),
            ("CURRY DEX", self.show_dex, (150, 90, 170), None),
            ("PACK UP", self.leave, RED, None)], self.box_rect.top + 45, width=200))

    # -- the Curry Dex
    def show_dex(self):
        d = gc.dex(self.story)
        rows = [("%03d %s" % (n, gc.name_of(n)), n) for n in range(1, gc.DEX_SIZE + 1) if str(n) in d]
        if not rows:
            return self.say(["The Curry Dex is empty. Cook a curry to fill its first page!"], self.show_menu)

        def chose(n):
            if n is None:
                return self.show_menu()
            e = d[str(n)]
            area = self.game.loader.area_data.get("STORY_PROGRESSION", {}).get(e.get("area") or "", {}).get("name") \
                or str(e.get("area") or "").replace("_", " ").title()
            who = ""
            if e.get("with"):
                try:
                    who = " with " + str(self.game.loader.fetch_specific(int(e["with"])).get("name", "")).title()
                except Exception:
                    who = ""
            self.say(["%03d %s: best %s Class." % (n, gc.name_of(n), gc.CLASSES[int(e.get("best", 0))]),
                      "First cooked at %s on %s%s." % (area, e.get("date"), who)], self.show_dex)
        _pick(self, "CURRY DEX  %d / %d" % (len(d), gc.DEX_SIZE), rows, chose)

    # -- the ingredient, then the Berries
    def show_berries(self):
        if self._used("curry"):
            return self.say(["You already cooked curry at this camp today."], self.show_menu)
        if not gc.usable_berries(self.story):
            return self.say(["Curry needs at least one Berry. Find some, then come back!"], self.show_menu)
        inv = self.story.inventory
        rows = [("NO INGREDIENT", "none")] + [("%s x%d" % (self._label(k), inv[k]), k) for k in gc.KEYS if inv.get(k)]
        self.picked = []

        def chose(v):
            if v is None:
                return self.show_menu()
            self.ingredient = None if v == "none" else v
            self._pick_berry()
        _pick(self, "KEY INGREDIENT", rows, chose)

    def _label(self, k):
        from src.pokemon import forms
        return {"BOBS_FOOD_TIN": "Bob's Food Tin", "BACHS_FOOD_TIN": "Bach's Food Tin",
                "SMOKE_POKE_TAIL": "Smoke-Poke Tail"}.get(k) or forms.item_label(k)

    def _left(self, b):
        return self.story.inventory.get(b, 0) - self.picked.count(b)

    def _pick_berry(self):
        rows = []
        if self.picked:
            rows.append(("COOK! (%d BERR%s)" % (len(self.picked), "Y" if len(self.picked) == 1 else "IES"), "cook"))
        if len(self.picked) < gc.MAX_BERRIES:
            rows += [("%s x%d" % (self._label(b), self._left(b)), b) for b in gc.usable_berries(self.story) if self._left(b) > 0]

        def chose(v):
            if v is None:
                return self.show_menu()
            if v == "cook":
                return self.begin()
            self.picked.append(v)
            self._pick_berry()
        _pick(self, "BERRIES %d / %d" % (len(self.picked), gc.MAX_BERRIES), rows, chose)

    def begin(self):
        inv = self.story.inventory
        for k in self.picked + ([self.ingredient] if self.ingredient else []):
            inv[k] -= 1
            if inv[k] <= 0:
                del inv[k]
        self.berries, self.selected = list(self.picked), []
        self._mark("curry")
        self.result = None
        self.stir = self.good = self.quick = 0
        self.phase = "COOK"
        what = ("The %s and " % self._label(self.ingredient) if self.ingredient else "") + \
            "%d Berr%s went into the pot!" % (len(self.berries), "y" if len(self.berries) == 1 else "ies")
        self.say([what, STAGES[0]], self.ask)

    def _next(self, msg):
        self.math_ui.set_visibility(False)
        self.phase = "COOK"
        self.stir += 1
        if self.stir >= len(STAGES):
            return self.say([msg], self.finish)
        self.say([msg, STAGES[self.stir]], self.ask)

    def finish(self):
        cls = gc.rating(self.good + self.quick, 2 * len(STAGES))
        no, name = gc.kind(self.ingredient, self.berries)
        lead = next((p for p in self.story.player_team if p and not getattr(p, "is_egg", False)), None)
        new = gc.record(self.story, no, cls, lead.id if lead else None)
        lines = ["It's %s! %s Class!" % (name, gc.CLASSES[cls])]
        if new:
            lines.append("A new curry for the Curry Dex! (%d / %d)" % (len(gc.dex(self.story)), gc.DEX_SIZE))
        lines.append("Everyone dug in!")
        lines += gc.eat(self.game, self.ingredient, self.berries, cls, self.more())
        if cls == 4:
            self.story.story_flags["made_charizard_curry"] = True
        self.result = (no, name, cls)
        got = gc.gift(self.story)
        if got:
            lines.append("%s brought you something... a %s!" % (got[0].upper(), gc.label(got[1])))
        lines += self.their_gift()
        lines += gc.joiner(self.game, cls)
        self.game.data.save()
        self.say(lines, self.show_menu)

    def more(self):
        return 0.0

    def their_gift(self):
        return []

    # -- the 3D stage
    def _live(self):
        m = self.map
        try:
            got = m._dl_live() if hasattr(m, "_dl_live") and hasattr(m, "run") else m._live() if hasattr(m, "_live_height") else None
        except Exception:
            got = None
        return got[0] if got else None

    def _place(self, sc):
        """The camp's spot: where you stand on the route, the tent two tiles north of you."""
        if self.spot is None:
            px, py = self.map.run.player if hasattr(self.map, "run") else self.map.player
            self.spot = (float(px), float(py))
        return self.spot

    def _h(self, x, y):
        f = getattr(self.map, "_dl_height", None) if hasattr(self.map, "run") else getattr(self.map, "_live_height", None)
        try:
            v = f(x, y)
            g = f(*self.ground()) if self.spot else v
            return v if abs(v - g) < 1.0 else g   # (off the walkable ground no height is known: the camp's own)
        except Exception:
            return 0.0

    def ground(self):
        """A tile whose height the camp goes by."""
        return self.spot

    def _p3(self, sc, x, y, up=0.0):
        return (x + 0.5, self._h(x, y) + up, sc.wz(x, y) + 0.5)

    def _team_spot(self, i, n, t):
        """(x, y, facing) of your i-th Pokemon of n now."""
        cx, cy = self.spot
        a = 2 * math.pi * i / max(1, n) + 0.6
        r = self.RING + 0.25 * math.sin(t * 0.7 + i)
        x, y = cx + r * math.cos(a + 0.15 * math.sin(t * 0.4 + i)), cy + 0.6 + r * math.sin(a)
        return x, y, (0, 1) if math.sin(a) < 0 else (0, -1)

    def _others(self, sc, t, sprites, shadows):
        """More figures on the stage (a visit's campers and their Pokemon)."""

    def draw_stage(self, screen):
        """The live 3D camp, else False (no scene: the flat camp)."""
        sc = self._live()
        if sc is None:
            return False
        from src.dungeon import live3d
        from src.states.overworld.dungeon import live_height, follower_height
        W, H = self.game.width, self.game.height
        t = pygame.time.get_ticks() / 1000.0
        cx, cy = self._place(sc)
        props = []
        for name, (dx, dy), turn in ((self.TENT, self.TENT_AT, self.turn), ("firebase", (0.0, 0.6), 0.0), ("pot", (0.0, 0.6), 0.0)):
            p = live3d.prop(self.game, "gl_camp_" + name)
            if p is not None:
                props.append((p, self._p3(sc, cx + dx, cy + dy, 0.12 if name == "pot" else 0.0), False, (turn, 0.0, 1.0)))
        sprites, shadows = [], []
        team = [p for p in self.story.player_team if p and not getattr(p, "is_egg", False)]
        for i, p in enumerate(team):   # (round the fire, each pottering about its own spot)
            x, y, face = self._team_spot(i, len(team), t)
            try:
                img = self.map._icon(p, 64, facing=face)
            except Exception:
                img = None
            if img is not None:
                q = self._p3(sc, x, y, 0.05 * abs(math.sin(t * 3 + i)))
                sprites.append((img, q, follower_height(p, img, 1.5)))
                shadows.append(q)
        me = None
        try:
            was = self.map.facing
            self.map.facing = (0, -1)
            me = self.map._player_img()
            self.map.facing = was
        except Exception:
            me = None
        if me is not None:
            q = self._p3(sc, cx, cy + 1.6)
            sprites.append((me, q, live_height(me, 1.5)))
            shadows.append(q)
        self._others(sc, t, sprites, shadows)
        old = getattr(sc, "props", None)
        sc.props = props
        mid = self._p3(sc, cx, cy + self.LOOK)
        cam = live3d.follow(mid[0], mid[1], mid[2], 34.0, self.DIST, 8.0 * math.sin(t * 0.08), 40.0)
        try:
            screen.blit(sc.render((W, H), cam, sprites, shadows=shadows, you=me), (0, 0))
        finally:
            sc.props = old
        if self.phase in ("COOK", "STIR"):   # (the fire's glow under the pot)
            q = sc.project((W, H), cam, self._p3(sc, cx, cy + 0.6, 0.2))
            if q:
                glow = pygame.Surface((160, 90), pygame.SRCALPHA)
                pygame.draw.ellipse(glow, (255, 150, 40, 70 + int(30 * math.sin(t * 9))), glow.get_rect())
                screen.blit(glow, glow.get_rect(center=(int(q[0]), int(q[1]))))
        return True

    def title(self):
        return "CAMP"

    def _curry_pic(self, no, size=300):
        row = 0 if no == 151 else (no - 1) // 6
        if (row, size) not in self._pics:
            import os
            path = os.path.join(self.game.assets.assets_dir or "assets", "graphics", "galar_curry", "curry_%02d.png" % row)
            try:
                img = pygame.image.load(path).convert_alpha()
                self._pics[(row, size)] = pygame.transform.smoothscale(img, (size, size * img.get_height() // img.get_width()))
            except (pygame.error, OSError, FileNotFoundError):
                self._pics[(row, size)] = None
        return self._pics[(row, size)]

    def draw(self):
        screen = self.game.screen
        if not self.draw_stage(screen):
            return self._draw_flat()
        cx = self.game.width // 2
        fonts = self.game.assets.fonts
        Utils.draw_text_outline(screen, self.title(), fonts["big"], GOLD, cx, 50)
        if self.phase == "STIR":
            from src.config import BLACK, GREEN, RED as _R
            ratio = max(0.0, min(1.0, self.time_left() / float(STIR_TIME_MS)))
            bar = pygame.Rect(cx - 250, 95, 500, 22)
            pygame.draw.rect(screen, BLACK, bar, border_radius=8)
            fill = bar.copy()
            fill.width = int(bar.width * ratio)
            pygame.draw.rect(screen, GREEN if ratio > 0.5 else GOLD if ratio > 0.25 else _R, fill, border_radius=8)
        if self.phase == "STIR" and self.stir < len(STAGES):
            Utils.draw_text_outline(screen, STAGES[self.stir], fonts["label"], GOLD, cx, 140)
        if self.result and self.phase == "COOK":   # (the curry, served: Shield's picture of it)
            pic = self._curry_pic(self.result[0])
            if pic is not None:
                screen.blit(pic, pic.get_rect(center=(cx, self.box_rect.top // 2 + 20)))
        if self.story.story_flags.get(gc.GOLD):
            Utils.draw_text_outline(screen, "GOLDEN POT", fonts["caption"] if "caption" in fonts else fonts["label"], GOLD, cx, 80)
        if not self.dialogue_box.visible and self.phase != "STIR":
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)

    def _draw_flat(self):
        super().draw()
        screen = self.game.screen
        if self.phase == "STIR" and self.stir < len(STAGES):
            Utils.draw_text_outline(screen, STAGES[self.stir], self.game.assets.fonts["label"], GOLD,
                                    self.game.width // 2, 180)
        if self.result and self.phase == "COOK":
            pic = self._curry_pic(self.result[0], 220)
            if pic is not None:
                screen.blit(pic, pic.get_rect(center=(self.game.width // 2, self.box_rect.top // 2 + 40)))


class CampVisitState(GalarCampState):
    """Another Trainer's camp (G16, 12-15; src/world/galar_camps.py): the same 3D stage at their own tent, the campers by the
    pot, their Pokemon round the outside and yours nearer in. CHAT, POKEMON (meet theirs), PLAY, COOK (together), LEAVE."""
    DIST, LOOK = 11.5, 0.2
    YOURS = [(2.3, 2.2), (-2.3, 2.2), (2.9, 0.8), (-2.9, 0.8), (3.0, -0.7), (-3.0, -0.7)]   # (by the pot: your Pokemon...
    THEIRS = [(4.0, 1.7), (-4.0, 1.7), (4.4, 0.0), (-4.4, 0.0), (4.1, -1.6), (-4.1, -1.6), (2.8, -2.4), (-2.8, -2.4),   # ...theirs)
              (5.4, 0.9), (-5.4, 0.9), (5.4, -1.0), (-5.4, -1.0), (0.9, -1.6), (-0.9, -1.6), (2.2, -1.4), (-2.2, -1.4),
              (5.3, 2.4), (-5.3, 2.4), (0.2, 3.0), (3.2, 3.0), (-3.2, 3.0)]
    FIRES = [(0.0, 2.6), (1.0, 2.6), (-1.0, 2.6), (2.4, 2.2), (-2.4, 2.2), (3.4, 1.2), (-3.4, 1.2), (3.6, 0.0), (-3.6, 0.0)]
    PEOPLE = (((-1.5, 0.5), (1, 0)), ((1.5, 0.5), (-1, 0)), ((-1.2, -0.7), (0, 1)))   # (round the pot; where each looks)

    def __init__(self, game, previous_state, camp, rec=None):
        super().__init__(game, previous_state)
        self.camp, self.rec, self.talk, self.met = camp, rec, 0, None
        self.mine, self.theirs_at = list(self.YOURS), list(self.THEIRS[:8])
        if rec:   # (the stage stands before their tent as it stands on the map)
            (x, y), self.turn, self.TENT = rec["at"], float(rec.get("yaw") or 0.0), rec.get("model", "tent01")
            free = self._free()
            ok = lambda a, b: (round(a), round(b)) in free   # noqa: E731

            def room(d):   # (how much open ground a fire there has: close by counts most)
                fx, fy = x + d[0], y + d[1]
                return (3 * sum(ok(fx + i, fy + j) for i in (-2, -1, 0, 1, 2) for j in (0, 1, 2))
                        + sum(ok(fx + i, fy + j) for i in range(-5, 6) for j in (-2, -1, 0, 1, 2, 3)) - 2 * self.FIRES.index(d))
            dx, dy = rec.get("fire") or max(self.FIRES, key=room)
            self.spot, self.TENT_AT = (x + dx, y + dy), (-dx, -dy)
            mine = [s for s in self.YOURS + self.THEIRS if ok(self.spot[0] + s[0], self.spot[1] + s[1])] + self.YOURS
            self.mine = mine[:6]
            far = [s for s in self.THEIRS if ok(self.spot[0] + s[0], self.spot[1] + s[1]) and s not in self.mine]
            self.theirs_at = (far + [s for s in self.THEIRS if s not in far])[:8]

    def _free(self):
        """The map's open tiles."""
        from src.states.overworld.walk_town import custom
        art = (custom(self.game).get(self.map.area_key) or {}).get("art") or []
        return {(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c not in "co~"}

    def _team_spot(self, i, n, t):
        dx, dy = self.mine[i % 6]
        wob = 0.18 * math.sin(t * 0.7 + i * 1.9)
        return self.spot[0] + dx + wob, self.spot[1] + dy + 0.1 * math.sin(t * 0.9 + i), (-1, 0) if dx > 0 else (1, 0)

    def title(self):
        return ("%s'S CAMP" % self._host()).upper()

    def ground(self):
        return self.rec["by"] if self.rec else self.spot

    def _host(self):
        return self.camp["campers"][0][0]

    def _used(self, what):
        from src.world import galar_camps
        return galar_camps.used(self.story, self.camp, what)

    def _mark(self, what):
        from src.world import galar_camps
        galar_camps.mark(self.story, self.camp, what)

    def start(self):
        if self._began:
            self.game.ui_manager.add_element(self.dialogue_box)
            return
        self._began = True
        self.game.ui_manager.add_element(self.dialogue_box)
        names = [c[0] for c in self.camp["campers"]]
        who = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
        self.say(["You joined %s at camp. Your Pokemon ran off to say hello!" % who], self.show_menu)

    def show_menu(self):
        self.phase, self.met = "MENU", None
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [
            ("CHAT", self.chat, (70, 130, 190), None),
            ("POKEMON", self.meet, (150, 90, 170), None),
            ("PLAY", self.play, GRAY if self._used("play") else (70, 150, 90), None),
            ("COOK", self.show_berries, GRAY if self._used("curry") else (210, 120, 40), None),
            ("LEAVE", self.leave, RED, None)], self.box_rect.top + 45, width=205))

    def chat(self):
        lines = self.camp["lines"]
        line = lines[self.talk % len(lines)]
        self.talk += 1
        self.say([line], self.show_menu)

    def meet(self):
        from src.world import galar_camps as cs
        rows = [(cs.mon_name(self.game, m).upper(), i) for i, m in enumerate(self.camp["mons"])]

        def chose(i):
            if i is None:
                return self.show_menu()
            pid, nick, whose = self.camp["mons"][i]
            self.met = i
            from src.states.systems.pokedex import play_cry
            play_cry(self.game, pid)
            name = nick or cs.mon_name(self.game, self.camp["mons"][i])
            self.say(["%s came over to you!" % name.upper(),
                      "%s: %s %s!" % (self.camp["campers"][whose][0], name, cs.MEETING[(pid + i) % len(cs.MEETING)])], self.show_menu)
        _pick(self, "%s POKEMON" % ("THEIR" if len(self.camp["campers"]) > 1 else self._host().upper() + "'S"), rows, chose)

    def play(self):
        from src.world import galar_camps as cs
        if self._used("play"):
            return self.say(["Everyone's played out for today. Come back tomorrow!"], self.show_menu)
        self._mark("play")
        lines = ["Your Pokemon played with %s's!" % self._host(), "Everyone got a little closer to you."] + cs.play(self.game)
        self.game.data.save()
        self.say(lines, self.show_menu)

    # -- cooking together: their key ingredient, your Berries and theirs
    def show_berries(self):
        if self._used("curry"):
            return self.say(["You already cooked with %s today. Come back tomorrow!" % self._host()], self.show_menu)
        if not gc.usable_berries(self.story):
            return self.say(["%s: You'll need at least one Berry for the pot. Come back when you've found some!" % self._host()],
                            self.show_menu)
        self.picked, self.ingredient = [], None
        self.say(["%s: Let's cook! I've got the %s. You bring the Berries!" % (self._host(), self._label(self.camp["key"]))],
                 self._pick_berry)

    def begin(self):
        from src.world import galar_camps as cs
        mine = list(self.picked)
        self.theirs = cs.adds(self.camp, mine)
        super().begin()   # (your Berries leave the Bag; the camp's own don't come out of it)
        self.ingredient = self.camp["key"]
        self.berries = mine + [b for _n, bs in self.theirs for b in bs]
        what = ["The %s and your %d Berr%s went into the pot!" % (self._label(self.ingredient), len(mine), "y" if len(mine) == 1 else "ies")]
        for name, bs in self.theirs:
            kinds = sorted(set(bs), key=bs.index)
            what.append("%s added %s!" % (name, " and ".join("%d %s" % (bs.count(b), self._label(b)) for b in kinds)))
        self.say(what + [STAGES[0]], self.ask)

    def more(self):
        from src.world import galar_camps as cs
        return cs.MATE_EXP * len(self.camp["campers"])

    def their_gift(self):
        from src.world import galar_camps as cs
        got = cs.mate_gift(self.game, self.camp)
        return ["%s brought you something... a %s!" % (got[0].upper(), gc.label(got[1]))] if got else []

    def _others(self, sc, t, sprites, shadows):
        from types import SimpleNamespace
        from src.states.overworld.dungeon import live_height, follower_height
        cx, cy = self.spot
        for (_n, sheet, _b), ((dx, dy), face) in zip(self.camp["campers"], self.PEOPLE):
            try:
                img = self.map._sheet_frame(sheet, face)
            except Exception:
                img = None
            if img is not None:
                q = self._p3(sc, cx + dx, cy + dy)
                sprites.append((img, q, live_height(img, 1.5)))
                shadows.append(q)
        fm = self.game.loader.area_data.get("FORM_MAP", {}) or {}
        for i, (pid, _nick, _w) in enumerate(self.camp["mons"]):
            if i == self.met:   # (the one you called: at your side)
                x, y, face = cx + 1.1, cy + 1.7, (-1, 0)
            else:
                dx, dy = self.theirs_at[i % 8]
                x, y = cx + dx + 0.25 * math.sin(t * 0.6 + i * 2.1), cy + dy + 0.12 * math.sin(t * 0.8 + i)
                face = ((-1, 0) if dx > 0 else (1, 0)) if abs(dx) > 1.5 else (0, 1) if dy < 0 else (0, -1)
            img = self.map._mon_img(pid, facing=face)
            if img is None:
                continue
            q = self._p3(sc, x, y, 0.05 * abs(math.sin(t * 2.6 + i * 1.3)))
            mon = SimpleNamespace(id=pid, meta_id=(fm.get(str(pid)) or {}).get("id"))
            sprites.append((img, q, follower_height(mon, img, 1.5)))
            shadows.append(q)
