"""Super Training (12-13): pick a Pokemon, see its base points, play a stat's regimen, or use a training bag. The rules are
in src/pokemon/super_training.py; opened from the MENU (TRAINING) in every region.

12-20 (UI polish, Jordan: "the amie/super training/contests/etc. should have the native math checks removed. those mechanics
should work as cannon with the redesign"): no math. A regimen is X/Y's: your Pokemon shoots balls at the goal while a big
balloon floats in front of it - score enough goals before the time runs out. Aim with the pointer (or the arrows) and tap
(or A) to shoot; the balloon blocks what hits it, and it grows and speeds up at each level. The Royal RPG look
(src/ui/rpg.py) for the menus and the base-point chart."""
import math
import random
import pygame

from src.states.poffin import _MenuState
from src.ui import rpg, theme
from src.pokemon import super_training as st
from src.states.amie import trimmed

ACCENT = (52, 120, 200)
STAT_COLOR = {"HP": (110, 200, 90), "ATTACK": (240, 150, 60), "DEFENSE": (240, 210, 70), "SPATK": (90, 170, 240),
              "SPDEF": (150, 210, 110), "SPEED": (240, 110, 170)}
# a regimen at each level: goals to score, seconds, the balloon's radius and speed
REGIMEN = {1: {"goals": 4, "secs": 30, "balloon": 72, "speed": 2.6},
           2: {"goals": 6, "secs": 30, "balloon": 88, "speed": 3.6},
           3: {"goals": 8, "secs": 30, "balloon": 104, "speed": 4.6}}
FLIGHT_MS = 420      # (a ball's flight to the goal)
COOLDOWN_MS = 300    # (the next ball, after one lands)


class SuperTrainingState(_MenuState):
    # (a regimen reads the arrows and A itself; the menus leave them to the buttons - src/ui/keyboard.py)
    own_arrows = property(lambda self: "enter" if self.phase == "PLAY" else None)

    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.mon = None
        self.phase = "PICK"
        self.pending = None
        self.level, self.stat = 1, "HP"
        self.right = self.asked = 0
        flags = self.story.story_flags
        if not flags.get("st_explained"):
            flags["st_explained"] = True
            self.pending = ["Welcome to Super Training!",
                            "Pick a stat's regimen and shoot balls past the balloon into the goal to raise its base points.",
                            "Clear level 1 to open level 2, and level 2 to open level 3. Training bags may drop too!"]
        W, H = game.width, game.height
        self.pitch = pygame.Rect(32, 96, W - 64, H - 96 - 110)
        self.bar = pygame.Rect(32, H - 98, W - 64, 76)
        self.goal = pygame.Rect(0, 0, 640, 230)
        self.goal.midtop = (self.pitch.centerx, self.pitch.y + 40)
        self.aim = list(self.goal.center)
        self.ball = None        # (in flight: [start ms, (from), (to)])
        self.marks = []         # ([x, y, text, color, life]: "GOAL!", "Blocked!")
        self.balloon_x = float(self.goal.centerx)
        self.balloon_dir = 1

    # -- buttons -------------------------------------------------------------
    def _row(self, specs, rect=None, w=200, font=None):
        r = rect or self.bar
        n = len(specs)
        gap = 12
        w = min(w, (r.w - 40 - gap * (n - 1)) // max(1, n))
        x = r.centerx - (n * w + (n - 1) * gap) // 2
        f = self.game.assets.fonts
        return [rpg.RpgButton((x + i * (w + gap), r.y + 12, w, r.h - 24), text, font or (f["button"] if len(text) < 11 else f["label"]),
                              cb, accent=acc or ACCENT)
                for i, (text, cb, acc) in enumerate(specs)]

    # -- choosing ------------------------------------------------------------
    def show_party(self):
        self.phase, self.mon = "PICK", None
        self.dialogue_box.set_visibility(False)
        team = [p for p in self.story.player_team if p is not None and not getattr(p, "is_egg", False)]
        f = self.game.assets.fonts
        buttons = []
        cw, ch = (self.pitch.w - 48 - 2 * 16) // 3, (self.pitch.h - 90 - 16) // 2
        for i, p in enumerate(team[:6]):
            x = self.pitch.x + 24 + (i % 3) * (cw + 16)
            y = self.pitch.y + 70 + (i // 3) * (ch + 16)
            b = rpg.RpgButton((x, y, cw, ch), f"{p.display_name.upper()}  Lv{p.level}", f["label"], (lambda p=p: self.pick(p)),
                              accent=ACCENT, gem=False)
            b.mon = p
            b.draw = (lambda surf, b=b: self._draw_card(surf, b))
            buttons.append(b)
        buttons += self._row([("LEAVE", self.leave, (150, 60, 60))], w=240)
        self.set_buttons(buttons)

    def _draw_card(self, surf, b):
        from src.pokemon import items as itemlib
        r, p = b.rect, b.mon
        lit = b.active or r.collidepoint(pygame.mouse.get_pos())
        rpg.gilded_frame(surf, r, ACCENT, fill=theme.mix(ACCENT, rpg.LEATHER, 0.7) if lit else rpg.LEATHER, gems=lit, radius=12)
        img = trimmed(p.image)
        if img is not None:
            h = min(r.h - 90, int((r.w - 30) * img.get_height() / max(1, img.get_width())))
            k = h / max(1, img.get_height())
            img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), h))
            surf.blit(img, img.get_rect(midbottom=(r.centerx, r.bottom - 56)))
        f = self.game.assets.fonts
        rpg.ink_text(surf, f"{p.display_name}  Lv{p.level}", f["label"], r.centerx, r.bottom - 40, align="center")
        total = sum(int(v) for v in (getattr(p, "evs", None) or {}).values())
        bar = pygame.Rect(r.x + 24, r.bottom - 22, r.w - 48, 10)
        pygame.draw.rect(surf, rpg.LEATHER_DARK, bar, border_radius=4)
        if total:
            pygame.draw.rect(surf, rpg.GOLD, (bar.x, bar.y, int(bar.w * min(1, total / itemlib.EV_TOTAL)), bar.h), border_radius=4)

    def pick(self, mon):
        self.mon = mon
        self.show_actions()

    def show_actions(self):
        self.phase = "WITH"
        self.dialogue_box.set_visibility(False)
        f = self.game.assets.fonts
        chart = self._chart_rect()
        buttons = []
        rh = chart.h // 7
        for i, s in enumerate(st.STATS):   # (each stat's row is its regimen's button)
            r = pygame.Rect(chart.right + 14, chart.y + i * rh + 4, 150, rh - 8)
            buttons.append(rpg.RpgButton(r, st.LABEL[s].upper(), f["label"], (lambda s=s: self.show_levels(s)), accent=STAT_COLOR[s]))
        n = sum(st.bags(self.story).values())
        buttons += self._row([(f"BAGS ({n})", self.show_bags, (150, 110, 60)), ("OTHERS", self.show_party, (120, 100, 160)),
                              ("LEAVE", self.leave, (150, 60, 60))], w=230)
        self.set_buttons(buttons)

    def show_levels(self, stat):
        if st.full(self.mon, stat):
            self.say([f"{self.mon.display_name.upper()}'s {st.LABEL[stat]} can't grow any more."], self.show_actions)
            return
        self.phase, self.stat = "LEVEL", stat
        specs = [(f"LEVEL {lv}  (+{st.LEVELS[lv]['gain']})", (lambda lv=lv: self.begin(lv)), STAT_COLOR[stat])
                 for lv in st.open_levels(self.story, stat)]
        specs.append(("BACK", self.show_actions, (110, 110, 130)))
        self.set_buttons(self._row(specs, w=260, font=self.game.assets.fonts["label"]))

    # -- a regimen: shoot past the balloon --------------------------------------
    def begin(self, level):
        self.level, self.asked, self.right = level, 0, 0
        spec = REGIMEN[level]
        self.say([f"{st.LABEL[self.stat]} regimen, level {level}!",
                  f"Score {spec['goals']} goals in {spec['secs']} seconds. Watch out for the balloon!"], self._kick_off)

    def _kick_off(self):
        self.set_buttons([])
        self.dialogue_box.set_visibility(False)
        self.ball, self.marks = None, []
        self.balloon_x, self.balloon_dir = float(self.goal.centerx), random.choice((-1, 1))
        self.aim = [self.goal.centerx, self.goal.centery]
        self.started = self.last_land = pygame.time.get_ticks()
        self.phase = "PLAY"

    def time_left(self):
        return max(0, REGIMEN[self.level]["secs"] * 1000 - (pygame.time.get_ticks() - self.started))

    def balloon(self):
        """The balloon's circle: (centre, radius)."""
        spec = REGIMEN[self.level]
        bob = int(14 * math.sin(pygame.time.get_ticks() / 380))
        return (int(self.balloon_x), self.goal.centery + 10 + bob), spec["balloon"]

    def _launch(self):
        return (self.pitch.centerx, self.pitch.bottom - 70)

    def shoot(self, at=None):
        """A ball at the aim (or at): False if one is still flying or the next isn't ready."""
        now = pygame.time.get_ticks()
        if self.phase != "PLAY" or self.ball is not None or now - self.last_land < COOLDOWN_MS:
            return False
        to = tuple(at) if at is not None else tuple(self.aim)
        self.ball = [now, self._launch(), to]
        self.asked += 1
        return True

    def _land(self):
        _t, _src, (x, y) = self.ball
        self.ball = None
        self.last_land = pygame.time.get_ticks()
        (bx, by), br = self.balloon()
        if (x - bx) ** 2 + (y - by) ** 2 <= br * br:
            self.marks.append([x, y, "Blocked!", (240, 120, 110), 50])
        elif self.goal.inflate(-24, -24).collidepoint(x, y):
            self.right += 1
            self.marks.append([x, y, "GOAL!", (255, 230, 120), 50])
            if self.right >= REGIMEN[self.level]["goals"]:
                self._finish()
        else:
            self.marks.append([x, y, "Wide!", (220, 220, 220), 40])

    def goal_spot(self):
        """A point in the goal the balloon is far from (the checks shoot there)."""
        (bx, _by), br = self.balloon()
        g = self.goal.inflate(-60, -60)
        x = g.x + 10 if bx > g.centerx else g.right - 10
        return (x, g.centery)

    def _finish(self):
        self.phase = "WAIT"
        self.ball = None
        spec = st.LEVELS[self.level]
        won = self.right >= REGIMEN[self.level]["goals"]
        right = spec["need"] if won else min(self.right, spec["need"] - 1)
        won, got, bag = st.finish(self.story, self.mon, self.stat, self.level, right)
        name = self.mon.display_name.upper()
        if not won:
            lines = ["Time's up!", f"{self.right} goal{'s' if self.right != 1 else ''} - not quite! Try the regimen again."]
        else:
            lines = [f"Regimen cleared! {name}'s {st.LABEL[self.stat]} +{got} base points."
                     if got else f"Regimen cleared! But {name}'s {st.LABEL[self.stat]} can't grow any more."]
            if bag:
                lines.append(f"A training bag dropped: the {st.bag_name(bag).upper()}!")
            if self.level < 3 and st.cleared(self.story, self.stat) == self.level:
                lines.append(f"Level {self.level + 1} of the {st.LABEL[self.stat]} regimen is open!")
        self.say(lines, self.show_actions)

    # -- training bags ---------------------------------------------------------
    def show_bags(self):
        self.phase = "BAGS"
        have = st.bags(self.story)
        if not have:
            self.say(["You don't have any training bags yet. Clear regimens to find some!"], self.show_actions)
            return
        f = self.game.assets.fonts
        buttons = []
        items = sorted(have.items())
        cw = (self.pitch.w - 48 - 2 * 14) // 3
        for i, (k, n) in enumerate(items[:12]):
            r = (self.pitch.x + 24 + (i % 3) * (cw + 14), self.pitch.y + 70 + (i // 3) * 66, cw, 56)
            buttons.append(rpg.RpgButton(r, f"{st.bag_name(k).upper()} x{n}", f["label"], (lambda k=k: self.use_bag(k)),
                                         accent=(150, 110, 60)))
        buttons += self._row([("BACK", self.show_actions, (110, 110, 130))], w=240)
        self.set_buttons(buttons)

    def use_bag(self, key):
        ok, line = st.use_bag(self.story, self.mon, key)
        self.say([line], self.show_actions)

    # -- the rest -------------------------------------------------------------
    def leave(self):
        self.set_buttons([])
        self.drop_problem()
        self.game.change_state(self.previous_state)

    def handle_events(self, events):
        if self.phase != "PLAY":
            return
        for e in events:
            if e.type == pygame.MOUSEMOTION:
                self.aim = list(e.pos)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.pitch.collidepoint(e.pos):
                self.aim = list(e.pos)
                self.shoot()
            elif e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                self.shoot()
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.show_actions()

    def update(self):
        super().update()
        for m in self.marks:
            m[1] -= 1
            m[4] -= 1
        self.marks = [m for m in self.marks if m[4] > 0]
        if self.phase != "PLAY":
            return
        keys = pygame.key.get_pressed()   # (the arrows move the aim)
        dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 10
        dy = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 10
        if dx or dy:
            self.aim = [max(self.pitch.x, min(self.pitch.right, self.aim[0] + dx)),
                        max(self.pitch.y, min(self.pitch.bottom - 120, self.aim[1] + dy))]
        spec = REGIMEN[self.level]   # (the balloon drifts side to side in front of the goal)
        self.balloon_x += self.balloon_dir * spec["speed"]
        lo, hi = self.goal.x + spec["balloon"] * 0.6, self.goal.right - spec["balloon"] * 0.6
        if not lo <= self.balloon_x <= hi:
            self.balloon_x = max(lo, min(hi, self.balloon_x))
            self.balloon_dir *= -1
        if self.ball is not None and pygame.time.get_ticks() - self.ball[0] >= FLIGHT_MS:
            self._land()
        if self.phase == "PLAY" and self.time_left() <= 0:
            self._finish()

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, self.show_party)
        else:
            self.show_party()

    # -- drawing --------------------------------------------------------------
    def _chart_rect(self):
        p = self.pitch
        return pygame.Rect(p.x + int(p.w * 0.36), p.y + 40, int(p.w * 0.64) - 40 - 164, p.h - 70)

    def _chart(self, screen, rect):
        """Its base points: a bar a stat (of 252), and the total (of 510)."""
        from src.pokemon import items as itemlib
        f = self.game.assets.fonts
        rpg.gilded_frame(screen, rect.inflate(32, 24), ACCENT, fill=rpg.LEATHER)
        evs = getattr(self.mon, "evs", None) or {}
        row = rect.h // 7
        for i, s in enumerate(st.STATS):
            cy = rect.y + i * row + row // 2
            rpg.ink_text(screen, st.LABEL[s], f["label"], rect.x, cy)
            bar = pygame.Rect(rect.x + 130, cy - 10, rect.w - 200, 20)
            rpg.inset(screen, bar, fill=rpg.LEATHER_DARK)
            fill = bar.inflate(-4, -4)
            fill.width = int(fill.width * min(1, int(evs.get(s, 0)) / itemlib.EV_STAT_CAP))
            if fill.width:
                pygame.draw.rect(screen, STAT_COLOR[s], fill, border_radius=6)
            rpg.ink_text(screen, str(int(evs.get(s, 0))), f["label"], rect.right, cy, align="right")
            lv = st.cleared(self.story, s)
            for k in range(3):   # (the regimen levels cleared)
                rpg.corner_gem(screen, bar.x + 8 + k * 16, cy + 20, STAT_COLOR[s] if k < lv else rpg.BRONZE, 4)
        total = sum(int(v) for v in evs.values())
        rpg.gold_text(screen, f"Base points {total} / {itemlib.EV_TOTAL}", f["label"], rect.x, rect.y + 6 * row + row // 2,
                      color=rpg.GOLD_LIGHT)

    def _draw_pitch(self, screen):
        p = self.pitch
        rpg.gilded_frame(screen, p, ACCENT, fill=(40, 120, 70))
        inner = p.inflate(-16, -16)
        field = pygame.Surface(inner.size)
        sky_h = int(inner.h * 0.18)
        for y in range(inner.h):
            if y < sky_h:
                c = theme.mix((120, 180, 240), (180, 220, 250), y / sky_h)
            else:
                band = ((y - sky_h) // 36) % 2
                c = theme.mix((52, 140, 80) if band else (60, 156, 90), (40, 110, 64), (y - sky_h) / (inner.h - sky_h))
            pygame.draw.line(field, c, (0, y), (inner.w, y))
        for k in range(-6, 7):   # (lines towards the goal)
            pygame.draw.line(field, (90, 176, 110), (inner.w // 2 + k * 60, sky_h), (inner.w // 2 + k * 200, inner.h), 1)
        mask = pygame.Surface(inner.size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=8)
        field = field.convert_alpha()
        field.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        screen.blit(field, inner)

    def _draw_goal(self, screen):
        g = self.goal
        net = pygame.Surface(g.size, pygame.SRCALPHA)
        net.fill((255, 255, 255, 40))
        for x in range(0, g.w, 22):
            pygame.draw.line(net, (255, 255, 255, 110), (x, 0), (x, g.h), 1)
        for y in range(0, g.h, 22):
            pygame.draw.line(net, (255, 255, 255, 110), (0, y), (g.w, y), 1)
        screen.blit(net, g)
        for tx in (0.18, 0.5, 0.82):   # (the glowing targets)
            c = (int(g.x + g.w * tx), g.centery)
            pygame.draw.circle(screen, (255, 230, 120), c, 26, 3)
            pygame.draw.circle(screen, (255, 230, 120), c, 10)
        pygame.draw.rect(screen, (250, 250, 250), (g.x - 10, g.y - 10, g.w + 20, 12), border_radius=4)
        pygame.draw.rect(screen, (250, 250, 250), (g.x - 10, g.y - 10, 12, g.h + 10), border_radius=4)
        pygame.draw.rect(screen, (250, 250, 250), (g.right - 2, g.y - 10, 12, g.h + 10), border_radius=4)

    def _draw_balloon(self, screen):
        (bx, by), br = self.balloon()
        col = STAT_COLOR[self.stat]
        pygame.draw.line(screen, (230, 230, 230), (bx, by + br), (bx + 6, self.goal.bottom + 30), 2)
        pygame.draw.circle(screen, theme.shade(col, 0.6), (bx + 3, by + 4), br)
        pygame.draw.circle(screen, col, (bx, by), br)
        pygame.draw.circle(screen, theme.mix(col, (255, 255, 255), 0.6), (bx - br // 3, by - br // 3), br // 4)
        pygame.draw.polygon(screen, theme.shade(col, 0.6), [(bx - 8, by + br + 10), (bx + 8, by + br + 10), (bx, by + br - 2)])
        for ex in (-br // 3, br // 3):   # (a face: the balloons are Pokemon-shaped in the games)
            pygame.draw.circle(screen, (30, 30, 40), (bx + ex, by - 4), max(4, br // 10))
        pygame.draw.arc(screen, (30, 30, 40), pygame.Rect(bx - br // 4, by + 4, br // 2, br // 4), math.pi, 2 * math.pi, 3)

    def _draw_play(self, screen):
        f = self.game.assets.fonts
        self._draw_goal(screen)
        self._draw_balloon(screen)
        img = trimmed(getattr(self.mon, "back_image", None) or self.mon.image)
        if img is not None:
            h = 190
            k = h / max(1, img.get_height())
            img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), h))
            screen.blit(img, img.get_rect(midbottom=(self.pitch.centerx - 150, self.pitch.bottom - 14)))
        if self.ball is not None:
            t0, (x0, y0), (x1, y1) = self.ball
            u = min(1, (pygame.time.get_ticks() - t0) / FLIGHT_MS)
            x = x0 + (x1 - x0) * u
            y = y0 + (y1 - y0) * u - math.sin(u * math.pi) * 90
            r = int(26 - 14 * u)
            pygame.draw.circle(screen, (0, 0, 0), (int(x) + 3, int(y) + 4), r)
            pygame.draw.circle(screen, (250, 250, 250), (int(x), int(y)), r)
            pygame.draw.circle(screen, STAT_COLOR[self.stat], (int(x), int(y)), r, 4)
        else:
            x0, y0 = self._launch()
            pygame.draw.circle(screen, (250, 250, 250), (x0, y0), 26)
            pygame.draw.circle(screen, STAT_COLOR[self.stat], (x0, y0), 26, 4)
        ax, ay = self.aim
        pygame.draw.circle(screen, (255, 255, 255), (int(ax), int(ay)), 22, 3)
        pygame.draw.line(screen, (255, 255, 255), (ax - 30, ay), (ax - 12, ay), 3)
        pygame.draw.line(screen, (255, 255, 255), (ax + 12, ay), (ax + 30, ay), 3)
        pygame.draw.line(screen, (255, 255, 255), (ax, ay - 30), (ax, ay - 12), 3)
        pygame.draw.line(screen, (255, 255, 255), (ax, ay + 12), (ax, ay + 30), 3)
        for x, y, text, col, life in self.marks:
            theme.shadow_text(screen, text, f["button"], int(x), int(y), align="center", color=col)
        # the score board and the clock
        spec = REGIMEN[self.level]
        board = pygame.Rect(self.pitch.right - 250, self.pitch.bottom - 110, 230, 96)
        rpg.gilded_frame(screen, board, STAT_COLOR[self.stat], fill=rpg.LEATHER_DARK, radius=8)
        rpg.gold_text(screen, f"{st.LABEL[self.stat].upper()}  Lv{self.level}", f["caption"], board.x + 18, board.y + 20,
                      color=rpg.GOLD_LIGHT)
        rpg.ink_text(screen, f"GOALS {self.right} / {spec['goals']}", f["label"], board.centerx, board.y + 48, align="center")
        clock = pygame.Rect(board.x + 16, board.bottom - 24, board.w - 32, 12)
        pygame.draw.rect(screen, rpg.LEATHER, clock, border_radius=5)
        ratio = self.time_left() / (spec["secs"] * 1000)
        if ratio:
            pygame.draw.rect(screen, (120, 210, 120) if ratio > 0.5 else rpg.GOLD if ratio > 0.25 else (220, 80, 70),
                             (clock.x, clock.y, int(clock.w * ratio), clock.h), border_radius=5)
        rpg.ink_text(screen, f"{self.time_left() // 1000 + (1 if self.time_left() % 1000 else 0)}s", f["caption"],
                     board.right - 18, board.y + 20, align="right", color=rpg.INK_DIM)

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, self.game.width // 2, 14, "SUPER TRAINING", f["button"], ACCENT, min_w=380)
        self._draw_pitch(screen)
        if self.mon is None:
            rpg.gold_text(screen, "WHO'S TRAINING TODAY?", f["label"], self.pitch.centerx, self.pitch.y + 38, align="center",
                          color=(255, 255, 255))
        elif self.phase == "PLAY":
            self._draw_play(screen)
        else:
            img = trimmed(self.mon.image)
            if img:
                h = min(int(self.pitch.h * 0.5), int(self.pitch.w * 0.3 * img.get_height() / max(1, img.get_width())))
                bob = int(5 * math.sin(pygame.time.get_ticks() / 220))
                img = pygame.transform.scale(img, (int(img.get_width() * h / img.get_height()), h))
                screen.blit(img, img.get_rect(midbottom=(self.pitch.x + self.pitch.w * 0.18, self.pitch.bottom - 40 + bob)))
            rpg.ink_text(screen, f"{self.mon.display_name.upper()}  Lv{self.mon.level}", f["s_med"],
                         int(self.pitch.x + self.pitch.w * 0.18), self.pitch.y + 40, align="center")
            if self.phase in ("WITH", "LEVEL", "WAIT"):
                self._chart(screen, self._chart_rect())
        if not self.dialogue_box.visible:
            rpg.gilded_frame(screen, self.bar, ACCENT, fill=rpg.LEATHER_DARK, radius=8)
        if self.phase == "PLAY":
            rpg.ink_text(screen, "Aim with the pointer or arrows - tap or A to shoot!", f["label"], self.bar.centerx,
                         self.bar.centery, align="center")
        self.game.ui_manager.draw(screen)
        rpg.hint_chips(screen, [("ESC", "Back")], f["caption"], y=self.game.height - 11)
