"""Pokemon Dream Radar, played with the mouse (12-13, Jordan's gap card: "a Dream Radar point-and-click game made from the
real .cia's art"). The rules are src/world/dream_radar.py; the pictures, music and Burnet's words are the app's own.

The Research Lab (the app's title menu): Start Search (pick an extension), Development Lab (Burnet's upgrades and support
items), Send Research Data, Records. The Interdream Zone: the place you stood in, seen through the Radar's dream haze, all
the way round (360 degrees). The crosshair follows the mouse; move it to an edge (or use the arrow keys) to turn; hold the
mouse button (or Space) to fire the Beam. Dream Clouds burst into Dream Orbs; a stormy cloud can hold a Pokemon or an
item - a glowing sphere (or a Force of Nature flying free) that fights back with shots: keep the Beam on its centre until
the meter fills before the energy runs out. Support items: 1 Vortex Charge, 2 Dragnet Charge, 3 Energy Recharge.
At the title, the Special Extension codes are the app's, on the keyboard: arrow keys, X, Y, R, L."""
import math
import os
import random

import pygame

from src.states.base import GameState
from src.ui import theme
from src.world import dream_radar as DR

HAZE = (170, 120, 230)
KEYS = {pygame.K_UP: "UP", pygame.K_DOWN: "DOWN", pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT", pygame.K_x: "X",
        pygame.K_y: "Y", pygame.K_r: "R", pygame.K_l: "L"}
ORB_TINT = {"pink": (255, 150, 200), "green": (120, 240, 140), "orange": (255, 170, 70), "blue": (110, 170, 255)}
LAYER_LIFE = [9.0, 6.0, 4.5, 3.5, 2.8]


class Cloud:
    def __init__(self, x, y, kind, inside):
        self.x, self.y, self.kind, self.inside = x, y, kind, inside   # inside: None (orbs) / ("mon", id) / ("item", i) / ("legend", id)
        self.phase = random.random() * 6.28
        self.hit = 0.0
        self.pic = random.randint(0, 3)

    def size(self, t):
        return 0.75 + 0.25 * (0.5 + 0.5 * math.sin(t * 1.3 + self.phase)) if self.kind == "pink" else 1.0


class Orb:
    def __init__(self, x, y, vx, vy, color, layer, born, split):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.color, self.layer, self.born, self.split = color, layer, born, split


class Target:
    """The capture battle's quarry: a glowing sphere, or a Force of Nature flying free."""

    def __init__(self, x, y, what, fly, legend):
        self.x, self.y, self.what, self.fly, self.legend = x, y, what, fly, legend
        self.vx = self.vy = 0.0
        self.goal = (x, y)
        self.gauge = 0.0
        self.next_shot = 1.5
        self.hold = 0.0     # (Vortex Charge: held in place)
        self.slow = 0.0     # (Dragnet Charge: slowed)


class DreamRadarState(GameState):
    def __init__(self, game, back, then=None):
        super().__init__(game)
        self.back, self.then = back, then
        self.story = game.story_manager
        self.dr = DR.state(self.story)
        DR.regen(self.dr)
        self._imgs = {}
        self.t = 0.0
        self.mode = "title"
        self.buttons = []
        self.pages, self.after_talk = [], None
        self.keys_typed = []
        self.msg = ""
        self.pw = game.width * 3          # (the zone, all the way round)
        self.cam = 0.0
        self.aim = (game.width // 2, game.height // 2)
        self.firing = False
        self.bg = self._snapshot()
        self.lab_tab = "upgrades"
        self._music("title")
        if not self.dr.get("met"):
            self.dr["met"] = True
            self._talk(DR.say("EVENT_01_010") + ["Burnet: Use the Dream Radar from your C-Gear any time you're in Unova. "
                                                  "Tap Start Search to look into the Interdream Zone!"])

    # ------------------------------------------------------------------------------------------------ helpers
    def _music(self, name):
        try:
            self.game.music.play_file("dream_radar/" + name)
        except Exception:
            pass

    def _snapshot(self):
        """The place you stood in (the Radar's camera view): the screen behind the Bag."""
        screen = self.game.screen
        src = getattr(self.back, "previous_state", None) or self.back
        try:
            if src is not None:
                src.draw()
        except Exception:
            pass
        shot = screen.copy()
        w, h = shot.get_size()   # (the middle, without the map's buttons round the edge, softened like a camera behind the haze)
        mid = shot.subsurface(pygame.Rect(int(w * 0.2), int(h * 0.18), int(w * 0.6), int(h * 0.64))).copy()
        soft = pygame.transform.smoothscale(mid, (max(1, w // 6), max(1, h // 6)))
        return pygame.transform.smoothscale(soft, (w, h))

    def _img(self, name, size=None, turn=0, tint=None, alpha=None):
        k = (name, size, turn, tint, alpha)
        if k in self._imgs:
            return self._imgs[k]
        try:
            img = pygame.image.load(os.path.join(getattr(self.game.assets, "assets_dir", "assets"), "graphics", "dream_radar",
                                                 name + ".png")).convert_alpha()
        except Exception:
            img = None
        if img is not None:
            if size:
                s = size / max(img.get_width(), img.get_height())
                img = pygame.transform.smoothscale(img, (max(1, int(img.get_width() * s)), max(1, int(img.get_height() * s))))
            if tint:
                img = img.copy()
                img.fill(tint + (255,), special_flags=pygame.BLEND_RGBA_MULT)
            if alpha is not None:
                img.set_alpha(alpha)
        self._imgs[k] = img
        return img

    def _blit_c(self, screen, img, x, y):
        if img is not None:
            screen.blit(img, img.get_rect(center=(int(x), int(y))))

    def _talk(self, pages, then=None):
        self.pages = [p if p.startswith(("Burnet:", "(")) else "Burnet: " + p for p in pages]
        self.after_talk = then
        self.talk_from = self.mode
        self.mode = "talk"

    def _sx(self, wx):
        """World x -> screen x (the zone wraps round)."""
        d = (wx - self.cam + self.pw / 2) % self.pw - self.pw / 2
        return self.game.width / 2 + d

    def _wx(self, sx):
        return (self.cam + sx - self.game.width / 2) % self.pw

    def _button(self, rect, label, what, on=True):
        rect = pygame.Rect(rect)
        hover = rect.collidepoint(pygame.mouse.get_pos())
        fill = (250, 246, 255) if on else (190, 186, 200)
        pygame.draw.rect(self.game.screen, theme.mix(fill, (255, 220, 250), 0.5) if hover and on else fill, rect, border_radius=10)
        pygame.draw.rect(self.game.screen, (120, 70, 170), rect, 3, border_radius=10)
        f = self.game.assets.fonts["label"]
        theme.shadow_text(self.game.screen, label, f, rect.centerx, rect.centery - f.get_height() // 2,
                          color=(50, 30, 70) if on else (110, 100, 120), shadow=(255, 255, 255), align="center")
        if on:
            self.buttons.append((rect, what))

    # ------------------------------------------------------------------------------------------------ events
    def handle_events(self, events):
        for e in events:
            click = e.pos if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 else None
            key = e.key if e.type == pygame.KEYDOWN else None
            if self.mode == "talk":
                if click or key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z, pygame.K_ESCAPE):
                    self.pages.pop(0)
                    if not self.pages:
                        self.mode = self.talk_from if self.talk_from != "talk" else "title"
                        cb, self.after_talk = self.after_talk, None
                        if cb:
                            cb()
                continue
            if self.mode in ("zone", "battle"):
                hit = next((w for r, w in self.buttons if click and r.collidepoint(click)), None) if self.mode == "battle" else None
                if hit:
                    self._support(hit)
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    self.firing = True
                elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                    self.firing = False
                elif key == pygame.K_SPACE:
                    self.firing = True
                elif e.type == pygame.KEYUP and e.key == pygame.K_SPACE:
                    self.firing = False
                elif key == pygame.K_ESCAPE and self.mode == "zone":
                    self._end_zone()
                elif self.mode == "battle" and key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self._support(["vortex", "dragnet", "recharge"][key - pygame.K_1])
                continue
            if self.mode == "title" and key in KEYS:
                self.keys_typed = (self.keys_typed + [KEYS[key]])[-8:]
                sp = DR.code_match(self.keys_typed)
                if sp:
                    self.keys_typed = []
                    self._special(sp)
                continue
            if key == pygame.K_ESCAPE:
                self._click("back")
                continue
            if click:
                hit = next((w for r, w in self.buttons if r.collidepoint(click)), None)
                if hit:
                    self._click(hit)

    def _click(self, what):
        if self.mode == "title":
            if what == "search":
                self.mode = "ext"
            elif what == "lab":
                self.mode = "lab"
                self._music("menu")
            elif what == "send":
                self._send()
            elif what == "records":
                self.mode = "records"
            elif what in ("leave", "back"):
                self._leave()
        elif self.mode == "ext":
            if what == "back":
                self.mode = "title"
            else:
                self._start(what)
        elif self.mode == "lab":
            if what == "back":
                self.mode = "title"
                self._music("title")
            elif what in ("upgrades", "support"):
                self.lab_tab = what
            else:
                self._buy(what)
        elif self.mode in ("records", "result"):
            self.mode = "title"
            self._music("title")
        elif self.mode == "drop":
            self._drop(what)

    # ------------------------------------------------------------------------------------------------ the lab
    def _buy(self, what):
        dr = self.dr
        kind, key = what.split(":")
        if kind == "up":
            lv = dr["lv"][key]
            if lv >= 5:
                return self._talk(DR.say("SHOP_050", "Menu"))
            cost = DR.LEVEL_COST[lv]
        else:
            cost = DR.SUPPORT[key][1]
        if dr["orbs"] < cost:
            return self._talk(DR.say("SHOP_040", "Menu"))
        dr["orbs"] -= cost
        if kind == "up":
            dr["lv"][key] += 1
            if key == "scope":   # (a bigger Visoscope: more clouds in the zone from now on)
                dr["clouds"] = min(DR.max_clouds(dr), dr["clouds"] + 5)
        else:
            dr["sup"][key] += 1
        self._talk(DR.say("SHOP_030", "Menu") + DR.say("SHOP_060", "Menu"))

    def _send(self):
        data = self.dr["data"]
        if not (data["mons"] or data["legends"] or data["items"]):
            return self._talk(["There is no research data to send yet. Catch Pokemon and find items in the Interdream Zone!"])
        self._music("send")
        lines = DR.send(self.game)
        self._talk(["(Sending research data to the Pokemon you trust most...)"] + ["(" + l + ")" for l in lines],
                   then=lambda: self._music("title"))

    def _special(self, key):
        if DR.special_left(self.dr) <= 0:
            return self._talk(["The Special Extension can only be used three times a day. Try again tomorrow!"])
        DR.use_special(self.dr)
        self._talk([DR.EXTENSIONS[key][2], "A Special Extension is ready! Let's search!"], then=lambda: self._start(key))

    # ------------------------------------------------------------------------------------------------ the zone
    def _start(self, ext):
        dr = self.dr
        name, cost, _d = DR.EXTENSIONS[ext]
        DR.regen(dr)
        if ext in DR.LEGEND_OF:
            n = max(dr["clouds"], 4)
        else:
            n = dr["clouds"]
        if n <= 0:
            return self._talk(["The Dream Clouds haven't come back yet. One returns every five minutes - check again soon!"])
        if dr["orbs"] < cost:
            return self._talk(DR.say("SHOP_040", "Menu"))
        dr["orbs"] -= cost
        dr["explorations"] = dr.get("explorations", 0) + 1
        self.ext = ext
        storm, mon_share = DR.stormy_share(ext)
        self.clouds, self.orbs, self.fx, self.shots = [], [], [], []
        legend = DR.LEGEND_OF.get(ext)
        holder = random.randrange(n) if legend else -1
        for i in range(n):
            x = (i + random.random() * 0.7) * self.pw / n
            y = self.game.height * (0.22 + 0.42 * random.random())
            kind = "storm" if random.random() < storm else "pink"
            inside = None
            if i == holder:
                kind = "storm"
                inside = ("simitem", legend) if ext.startswith("sim") else ("legend", legend)
            elif kind == "storm" and random.random() < 0.55:
                inside = ("mon", DR.pick_mon(dr)) if random.random() < mon_share else ("item", DR.pick_item(dr, ext))
            self.clouds.append(Cloud(x, y, kind, inside))
        self.zone_n = n
        self.got = {c: 0 for c in DR.COLORS}
        self.caught = []
        self.color_i = 0
        self.mode = "zone"
        self.cam = 0.0
        self._music("field_a")
        if dr["explorations"] == 1:
            self._talk(DR.say("EVENT_03_010") + ["Aim with the mouse - move it to the screen's edge to look around - and hold "
                                                  "the button (or Space) to fire the Beam at a Dream Cloud!"])

    def _end_zone(self):
        dr = self.dr
        left = len(self.clouds)
        dr["clouds"] = left if left else 1   # (all harvested: one comes back at once, the rest one per five minutes)
        dr["cloud_t"] = __import__("time").time()
        DR.add_orbs(dr, self.got)
        self.firing = False
        lines = ["Dream Orbs collected: %d" % sum(self.got.values())]
        lines += ["  %s: %d" % (c.title(), n) for c, n in self.got.items() if n]
        lines += self.caught
        self.result = lines
        if 645 in dr["legends"] and not dr.get("credits"):
            dr["credits"] = True
            self.result.append("(The credits rolled... Burnet's Simulators are open now!)")
        self.mode = "result"
        self._music("title")
        if DR.overfull(dr):
            self.mode = "drop"

    def _drop(self, what):
        data = self.dr["data"]
        kind, v = what.split(":")
        if kind == "mon":
            data["mons"].pop(int(v))
        else:
            data["items"].pop(v, None)
        if not DR.overfull(self.dr):
            self.mode = "result"

    def _next_color(self):
        cs = DR.colors(self.dr)
        c = cs[self.color_i % len(cs)]
        self.color_i += 1
        return c

    def _burst(self, cl):
        self.clouds.remove(cl)
        self.fx.append(["burst_0", cl.x, cl.y, self.t, 0.6, 150])
        if cl.inside:
            return self._battle(cl)
        n = DR.orbs_from(cl.kind, cl.size(self.t), len(self.clouds) + 1)
        split = n >= 4
        for k in range(n):
            a = k * 6.283 / n + random.random() * 0.4
            self.orbs.append(Orb(cl.x, cl.y, math.cos(a) * 60, math.sin(a) * 40, self._next_color(), 0, self.t,
                                 split and k == n - 1))

    def _collect(self, o):
        self.orbs.remove(o)
        self.got[o.color] += 1
        self.fx.append(["hit_2", o.x, o.y, self.t, 0.35, 60])
        siblings = [p for p in self.orbs if p.layer == o.layer and p.born == o.born]
        if not siblings and o.layer < 4 and (o.split or o.layer > 0):   # (the last of a 4-5 orb burst splits in three, five layers)
            for k in range(3):
                a = k * 2.094 + random.random() * 0.5
                self.orbs.append(Orb(o.x, o.y, math.cos(a) * 80, math.sin(a) * 55, self._next_color(), o.layer + 1, self.t,
                                     k == 2))

    # ------------------------------------------------------------------------------------------------ capture
    def _battle(self, cl):
        kind, v = cl.inside
        legend = kind in ("legend", "simitem")
        fly = legend and v in DR.FORCES
        self.target = Target(cl.x, cl.y, cl.inside, fly, legend)
        self.energy = DR.ENERGY[self.dr["lv"]["energy"] - 1] / 10.0
        self.energy_max = self.energy
        self.shots = []
        self.mode = "battle"
        self._music("toros_a_battle" if fly else "legend_battle" if legend else "pokemon_battle")
        if self.dr.get("caught", 0) == 0 and not legend:
            self._talk(DR.say("EVENT_06_010"))
        elif fly:
            self._talk(["%s appeared - in a form adapted to the Interdream Zone!" % DR.NAMES[v]])

    def _support(self, key):
        if self.dr["sup"].get(key, 0) <= 0 or self.mode != "battle":
            return
        self.dr["sup"][key] -= 1
        tg = self.target
        if key == "vortex":
            tg.hold = 5.0
            self.fx.append(["vortex", tg.x, tg.y, self.t, 1.2, 200])
        elif key == "dragnet":
            tg.slow = 8.0
            self.fx.append(["net", tg.x, tg.y, self.t, 1.0, 200])
        else:
            self.energy = self.energy_max

    def _won(self):
        tg = self.target
        kind, v = tg.what
        if kind == "simitem":
            what = ("item", DR.pick_item(self.dr, self.ext))
        else:
            what = tg.what
        line = DR.catch(self.dr, what)
        self.caught.append(line)
        pic = ("mon_%d" % what[1]) if what[0] in ("mon", "legend") else ("item_%d" % what[1])
        self.reveal = (pic, self.t, line)
        self.mode = "reveal"
        self._music("field_a")

    def _lost(self):
        self.caught.append("(It got away...)")
        self.reveal = (None, self.t, "Out of energy... It got away!")
        self.mode = "reveal"
        self._music("field_a")

    # ------------------------------------------------------------------------------------------------ update
    def update(self):
        dt = min(0.05, self.game.clock.get_time() / 1000.0) if hasattr(self.game, "clock") else 1 / 60
        self.t += dt
        if self.mode not in ("zone", "battle", "reveal"):
            return
        w, h = self.game.width, self.game.height
        mx, my = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        turn = 0.0
        if mx < 70:
            turn = -(70 - mx) * 14
        elif mx > w - 70:
            turn = (mx - (w - 70)) * 14
        turn += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 900
        self.cam = (self.cam + turn * dt) % self.pw
        self.aim = (mx, my)
        if keys[pygame.K_SPACE]:
            self.firing = True
        self.fx = [f for f in self.fx if self.t - f[3] < f[4]]
        if self.mode == "reveal":
            if self.t - self.reveal[1] > 2.4:
                self.mode = "zone"
                self.target = None
                if not self.clouds and not self.orbs:
                    self._end_zone()
            return
        ax = self._wx(mx)
        if self.mode == "zone":
            for o in list(self.orbs):
                o.x = (o.x + o.vx * dt) % self.pw
                o.y += o.vy * dt
                o.vx *= 0.98; o.vy *= 0.98
                if self.t - o.born > LAYER_LIFE[o.layer]:
                    self.orbs.remove(o)
                    continue
                if self.firing and math.hypot(self._sx(o.x) - mx, o.y - my) < 34:
                    self._collect(o)
            for cl in list(self.clouds):
                r = 90 * cl.size(self.t)
                if self.firing and math.hypot(self._sx(cl.x) - mx, cl.y - my) < r:
                    cl.hit += dt
                    if cl.hit > 0.35:
                        self._burst(cl)
                        if self.mode != "zone":
                            return
                else:
                    cl.hit = max(0.0, cl.hit - dt)
            if not self.clouds and not self.orbs:
                self._end_zone()
            return
        # (the capture battle)
        tg = self.target
        speed = (260 if tg.fly else 190) * (0.35 if tg.slow > 0 else 1.0)
        tg.hold = max(0.0, tg.hold - dt)
        tg.slow = max(0.0, tg.slow - dt)
        near = math.hypot(self._sx(tg.x) - mx, tg.y - my) < 120
        if tg.hold <= 0:
            gx, gy = tg.goal
            if math.hypot(gx - tg.x, gy - tg.y) < 20 or (near and random.random() < dt * 1.5):
                tg.goal = ((tg.x + random.uniform(-w * 0.6, w * 0.6)) % self.pw, random.uniform(h * 0.18, h * 0.68))
                gx, gy = tg.goal
            dx = (gx - tg.x + self.pw / 2) % self.pw - self.pw / 2
            d = max(1.0, math.hypot(dx, gy - tg.y))
            tg.x = (tg.x + dx / d * speed * dt) % self.pw
            tg.y += (gy - tg.y) / d * speed * dt
        hitting = self.firing and math.hypot(self._sx(tg.x) - mx, tg.y - my) < (60 if tg.fly else 45)
        power = 0.13 + 0.035 * (self.dr["lv"]["beam"] - 1)
        if tg.legend:
            power *= 0.6
        if hitting:
            tg.gauge = min(1.0, tg.gauge + power * dt)
            if random.random() < dt * 8:
                self.fx.append(["hit_0", tg.x + random.uniform(-20, 20), tg.y + random.uniform(-20, 20), self.t, 0.3, 70])
        else:
            tg.gauge = max(0.0, tg.gauge - 0.03 * dt)
        tg.next_shot -= dt
        if tg.next_shot <= 0 and tg.hold <= 0:
            tg.next_shot = random.uniform(1.2, 2.6) if tg.legend else random.uniform(1.8, 3.2)
            self.shots.append([tg.x, tg.y, self.t])
        for s in list(self.shots):   # (a shot flies at you for 1.6 s; the Beam knocks it out)
            k = (self.t - s[2]) / 1.6
            sx = self._sx(s[0]) + (w / 2 - self._sx(s[0])) * k * 0.6
            sy = s[1] + (h * 0.75 - s[1]) * k * 0.6
            if self.firing and math.hypot(sx - mx, sy - my) < 20 + 40 * k:
                self.shots.remove(s)
                self.fx.append(["hit_3", self._wx(sx), sy, self.t, 0.3, 80])
            elif k >= 1:
                self.shots.remove(s)
                self.energy -= 2.0
                self.flash = self.t
        self.energy -= dt
        if tg.gauge >= 1.0:
            self._won()
        elif self.energy <= 0:
            self._lost()

    # ------------------------------------------------------------------------------------------------ drawing
    def _zone_bg(self, screen):
        w, h = screen.get_size()
        bg = self.bg
        if bg.get_size() != (w, h):
            bg = pygame.transform.smoothscale(bg, (w, h))
        off = -(self.cam % w)
        for k in range(-1, 3):   # (the room round you; every other copy mirrored so the seams meet)
            img = bg if (int((self.cam // w) + k) % 2 == 0) else self._mirror(bg)
            screen.blit(img, (off + k * w, 0))
        haze = pygame.Surface((w, h), pygame.SRCALPHA)
        haze.fill(HAZE + (int(95 + 20 * math.sin(self.t * 0.8)),))
        screen.blit(haze, (0, 0))

    def _mirror(self, bg):
        k = ("mirror", bg.get_size())
        if k not in self._imgs:
            self._imgs[k] = pygame.transform.flip(bg, True, False)
        return self._imgs[k]

    def _visor(self, screen):
        w, h = screen.get_size()
        pygame.draw.rect(screen, (30, 20, 50), (0, 0, w, h), 10)
        cur = self._img("beam_cursor", 96)
        self._blit_c(screen, cur, *self.aim)
        if self.firing:
            col = DR.BEAM_COLOR[self.dr["lv"]["beam"] - 1]
            for k, a in ((10, 70), (5, 150), (2, 255)):
                s = pygame.Surface((w, h), pygame.SRCALPHA)
                pygame.draw.line(s, col + (a,), (w // 2, h + 10), self.aim, k)
                screen.blit(s, (0, 0))
            self._blit_c(screen, self._img("hit_1", 60, tint=col), *self.aim)
        f = self.game.assets.fonts["label"]
        theme.shadow_text(screen, "%s   Clouds: %d   Orbs: %d" % (DR.EXTENSIONS[self.ext][0], len(self.clouds),
                                                                     sum(self.got.values())), f, 18, 14)
        # (the radar: which way the clouds are)
        cx, cy, R = w - 70, h - 70, 52
        pygame.draw.circle(screen, (20, 40, 60), (cx, cy), R)
        pygame.draw.circle(screen, (90, 220, 230), (cx, cy), R, 2)
        for cl in self.clouds:
            a = ((cl.x - self.cam) / self.pw) * 6.283
            col = (255, 230, 80) if cl.kind == "storm" else (255, 160, 210)
            pygame.draw.circle(screen, col, (int(cx + math.sin(a) * R * 0.75), int(cy - math.cos(a) * R * 0.75)), 4)
        pygame.draw.line(screen, (255, 255, 255), (cx, cy), (cx, cy - R + 6), 2)

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        self.buttons = []
        if self.mode in ("zone", "battle", "reveal") or (self.mode == "talk" and self.talk_from in ("zone", "battle")):
            self._draw_zone(screen)
        else:
            self._draw_menu(screen)
        if self.mode == "talk":
            self._draw_talk(screen)

    def _draw_zone(self, screen):
        w, h = screen.get_size()
        self._zone_bg(screen)
        for cl in self.clouds:
            sx = self._sx(cl.x)
            if -150 < sx < w + 150:
                s = cl.size(self.t)
                if cl.kind == "pink":
                    img = self._img("cloud_%d" % cl.pic, int(210 * s), tint=(255, 190, 220))
                else:
                    glow = 0.5 + 0.5 * math.sin(self.t * 2 + cl.phase)
                    img = self._img("cloud_%d" % cl.pic, 210, tint=(int(110 + 120 * glow), int(110 + 110 * glow), int(120 - 30 * glow)))
                self._blit_c(screen, img, sx, cl.y)
                if cl.hit:
                    self._blit_c(screen, self._img("ring_0", int(60 + 120 * cl.hit)), sx, cl.y)
        for o in self.orbs:
            sx = self._sx(o.x)
            life = 1 - (self.t - o.born) / LAYER_LIFE[o.layer]
            img = self._img("orb_0", 34, tint=ORB_TINT[o.color], alpha=255 if life > 0.25 or int(self.t * 10) % 2 else 90)
            self._blit_c(screen, img, sx, o.y)
        for name, x, y, born, life, size in self.fx:
            k = (self.t - born) / life
            img = self._img(name, max(8, int(size * (0.6 + 0.8 * k))))
            if img is not None:
                img = img.copy(); img.set_alpha(int(255 * (1 - k)))
                self._blit_c(screen, img, self._sx(x), y)
        if self.mode == "battle" or (self.mode == "talk" and self.talk_from == "battle"):
            self._draw_battle(screen)
        if self.mode == "reveal":
            pic, t0, line = self.reveal
            k = min(1.0, (self.t - t0) / 0.6)
            self._blit_c(screen, self._img("flare", int(300 * k)), w / 2, h * 0.42)
            if pic:
                self._blit_c(screen, self._img(pic, int(200 * k)), w / 2, h * 0.42)
            theme.draw_textbox(screen, pygame.Rect(w * 0.2, h * 0.72, w * 0.6, 60))
            theme.shadow_text(screen, line, self.game.assets.fonts["label"], w / 2, h * 0.72 + 18, align="center")
        self._visor(screen)

    def _draw_battle(self, screen):
        w, h = screen.get_size()
        tg = self.target
        sx = self._sx(tg.x)
        if tg.fly:
            n = {641: 27, 642: 25, 645: 26}[tg.what[1]]
            self._blit_c(screen, self._img("fly_%d_%d" % (tg.what[1], int(self.t * 20) % n), 230), sx, tg.y)
        else:
            pulse = 1 + 0.08 * math.sin(self.t * 6)
            self._blit_c(screen, self._img("sphere_1", int(140 * pulse)), sx, tg.y)
            self._blit_c(screen, self._img("sphere_0", int(90 * pulse)), sx, tg.y)
        if tg.hold > 0:
            self._blit_c(screen, self._img("vortex", 180), sx, tg.y)
        if tg.slow > 0:
            self._blit_c(screen, self._img("net", 150, alpha=160), sx, tg.y)
        for s in self.shots:
            k = (self.t - s[2]) / 1.6
            px = self._sx(s[0]) + (w / 2 - self._sx(s[0])) * k * 0.6
            py = s[1] + (h * 0.75 - s[1]) * k * 0.6
            self._blit_c(screen, self._img("shot_0", int(24 + 70 * k)), px, py)
        if getattr(self, "flash", -9) > self.t - 0.25:
            s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((255, 255, 255, 120)); screen.blit(s, (0, 0))
        # (the capture meter and the energy)
        bar = pygame.Rect(w // 2 - 200, 52, 400, 22)
        pygame.draw.rect(screen, (30, 20, 50), bar.inflate(8, 8), border_radius=8)
        pygame.draw.rect(screen, (255, 120, 200), (bar.x, bar.y, int(bar.w * tg.gauge), bar.h), border_radius=6)
        pygame.draw.rect(screen, (255, 255, 255), bar, 2, border_radius=6)
        f = self.game.assets.fonts["label"]
        theme.shadow_text(screen, "Energy %.1f" % max(0.0, self.energy), f, w // 2, 82, align="center",
                          color=(255, 120, 100) if self.energy < 4 else theme.TEXT)
        x = 18
        for i, key in enumerate(("vortex", "dragnet", "recharge")):
            n = self.dr["sup"].get(key, 0)
            r = pygame.Rect(x, h - 64, 180, 46)
            self._button(r, "%d %s x%d" % (i + 1, DR.SUPPORT[key][0].split()[0], n), key, on=n > 0)
            x += 190

    def _draw_menu(self, screen):
        w, h = screen.get_size()
        screen.fill((236, 232, 246))
        for y in range(0, h, 24):
            pygame.draw.line(screen, (226, 220, 240), (0, y), (w, y))
        f, fb = self.game.assets.fonts["label"], self.game.assets.fonts["button"]
        mode = self.talk_from if self.mode == "talk" else self.mode
        self._blit_c(screen, self._img("burnet", int(h * 0.62)), w * 0.80, h * 0.52)
        dr = self.dr
        theme.shadow_text(screen, "Dream Orbs: %d" % dr["orbs"], f, w - 24, 16, align="right")
        if mode == "title":
            self._blit_c(screen, self._img("logo", int(w * 0.36)), w * 0.33, h * 0.2)
            y = h * 0.4
            for label, what in (("Start Search", "search"), ("Development Lab", "lab"), ("Send Research Data", "send"),
                                ("Records", "records"), ("Leave Research Lab", "leave")):
                self._button((w * 0.14, y, w * 0.38, 54), label, what)
                y += 66
            DR.regen(dr)
            theme.shadow_text(screen, "Dream Clouds: %d / %d" % (dr["clouds"], DR.max_clouds(dr)), f, w * 0.14, h - 36)
        elif mode == "ext":
            theme.shadow_text(screen, "Start Search: pick an extension", fb, 30, 24)
            y = 80
            for key in DR.extensions(dr):
                name, cost, desc = DR.EXTENSIONS[key]
                self._button((30, y, w * 0.58, 44), "%s%s" % (name, "  (%d orbs)" % cost if cost else ""), key,
                             on=dr["orbs"] >= cost)
                theme.shadow_text(screen, desc, self.game.assets.fonts["caption"], 40, y + 46)
                y += 72
            self._button((30, h - 70, 160, 50), "Back", "back")
        elif mode == "lab":
            theme.shadow_text(screen, "Development Lab", fb, 30, 24)
            self._button((30, 70, 180, 44), "Upgrades", "upgrades")
            self._button((220, 70, 200, 44), "Support Items", "support")
            y = 140
            if self.lab_tab == "upgrades":
                for key, (name, desc) in DR.UPGRADES.items():
                    lv = dr["lv"][key]
                    cost = DR.LEVEL_COST[lv] if lv < 5 else 0
                    self._blit_c(screen, self._img("icon_" + key, 40), 52, y + 24)
                    self._button((80, y, w * 0.5, 48), "%s  Lv.%s%s" % (name, lv if lv < 5 else "MAX",
                                 "  -> %d orbs" % cost if cost else ""), "up:" + key, on=lv < 5)
                    theme.shadow_text(screen, desc, self.game.assets.fonts["caption"], 90, y + 50)
                    y += 84
            else:
                for key, (name, cost, desc) in DR.SUPPORT.items():
                    self._blit_c(screen, self._img("icon_" + key, 40), 52, y + 24)
                    self._button((80, y, w * 0.5, 48), "%s (have %d)  %d orbs" % (name, dr["sup"][key], cost), "sup:" + key)
                    theme.shadow_text(screen, desc, self.game.assets.fonts["caption"], 90, y + 50)
                    y += 84
            self._button((30, h - 70, 160, 50), "Back", "back")
        elif mode in ("records", "result", "drop"):
            if mode == "records":
                data = dr["data"]
                lines = ["Records", "Dream Orbs collected in all: %d" % dr["total"], "Pokemon and items caught: %d" % dr.get("caught", 0),
                         "Explorations: %d" % dr.get("explorations", 0),
                         "Legends met: " + (", ".join(DR.NAMES[m] for m in dr["legends"]) or "none yet"),
                         "Research data: %d Pokemon, %d legendary, %d kinds of items" % (len(data["mons"]), len(data["legends"]),
                                                                                         len(data["items"]))]
            else:
                lines = ["Exploration complete!"] + self.result
            y = 40
            for i, l in enumerate(lines):
                theme.shadow_text(screen, l, fb if i == 0 else f, 40, y)
                y += 46 if i == 0 else 30
            if mode == "drop":
                theme.shadow_text(screen, "The research data is full (6 Pokemon, 6 kinds of items). Pick one to let go:", f, 40, y + 10)
                y += 50
                data = dr["data"]
                if len(data["mons"]) > 6:
                    for i, m in enumerate(data["mons"]):
                        self._button((40 + (i % 4) * 190, y + (i // 4) * 54, 180, 46), DR.NAMES[m], "mon:%d" % i)
                else:
                    for i, k in enumerate(data["items"]):
                        self._button((40 + (i % 4) * 190, y + (i // 4) * 54, 180, 46), DR.item_name(int(k)), "item:" + k)
            else:
                self._button((40, h - 74, 160, 50), "OK", "back")

    def _draw_talk(self, screen):
        w, h = screen.get_size()
        if not self.pages:
            return
        box = pygame.Rect(24, h - 150, w - 48, 128)
        theme.draw_textbox(screen, box)
        f = self.game.assets.fonts["label"]
        words, line, y = self.pages[0].split(), "", box.y + 16
        for word in words:
            if f.size(line + " " + word)[0] > box.w - 40:
                theme.shadow_text(screen, line, f, box.x + 20, y)
                y += 28
                line = word
            else:
                line = (line + " " + word).strip()
        theme.shadow_text(screen, line, f, box.x + 20, y)

    def _leave(self):
        if self.back is not None:
            self.game.change_state(self.back)
        try:
            self.game.music.for_state(getattr(self.back, "previous_state", None) or self.back)
        except Exception:
            pass
        if self.then:
            self.then(["You put the Dream Radar away."])
