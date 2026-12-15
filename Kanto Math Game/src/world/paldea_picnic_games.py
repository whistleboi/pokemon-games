"""The picnic's two games (Jordan's sign-off picks, 12-15: "3d with 2d sprites"), played on the live 3D map where your
picnic stands, with Scarlet's own ball, shower head and wash effects (kanto_handoff/paldea_rom_tools/picnic_props.py and
picnic_fx.py -> prop_sv_picnic_ball / _shower.npz, assets/graphics/paldea/picnic_fx.png).

  BallGame   your team stands in a ring with you and the ball goes round. When it comes to you, hit it (any action key or
             a tap) as it lands: the closer to your hands, the better. It speeds up; GOAL hits, or a miss, ends it.
  WashGame   up close with one of your Pokemon: rub suds all over it (drag, or the arrows), then rinse every bit off under
             the shower. It ends shining.

Each is a GameState over the walked map (back): done(result) runs when it ends - the ball game's hits, or True / False."""
import math
import os
import random

import pygame

from src.states.base import GameState
from src.minigames.base import name_of

ACTION = (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_f, pygame.K_x)
STEER = {pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
         pygame.K_a: (-1, 0), pygame.K_d: (1, 0), pygame.K_w: (0, -1), pygame.K_s: (0, 1)}
BALL, SHOWER = "sv_picnic_ball", "sv_picnic_shower"
CELL = 96
BUBBLE, SUDS, DROP, STAR, GLINT = 0, (1, 2, 3, 4), 5, 6, 7
GOLD, DARK = (255, 226, 90), (24, 30, 46)


def fx(game, i, size):
    """One of Scarlet's wash effects (a cell of picnic_fx.png) at size px, or None."""
    store = game.assets.__dict__.setdefault("_picnic_fx", {})
    size = max(2, int(size))
    if "sheet" not in store:
        try:
            store["sheet"] = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "paldea", "picnic_fx.png")).convert_alpha()
        except (pygame.error, OSError):
            store["sheet"] = None
    sh = store["sheet"]
    if (i, size) not in store:
        if len(store) > 400:   # (many sizes, as things fly about)
            store.clear()
            store["sheet"] = sh
        store[(i, size)] = pygame.transform.smoothscale(sh.subsurface((i * CELL, 0, CELL, CELL)), (size, size)) if sh else None
    return store[(i, size)]


class _Scene(GameState):
    """The live map seen by a camera of the game's own, people and props put in by the game."""
    END = 2.0

    def __init__(self, game, back, done):
        super().__init__(game)
        self.back, self.done = back, done
        self.sc = back._live()[0]
        self.last = None
        self.t = 0.0        # (seconds played)
        self.over = None    # (what it ended with, and how long ago)
        self.over_t = 0.0
        self.fonts = game.assets.fonts

    def ground(self, x, y):
        """A map point (tiles) -> its 3D place."""
        iy = int(y)
        return [x + 0.5, self.back._live_height(x, y), self.sc.wz(int(x), iy) + (y - iy) + 0.55]

    def mon(self, p, face):
        """(picture, height in tiles) of a Pokemon facing one of the four ways on screen."""
        from src.states.overworld import dungeon as dn
        from src.states.overworld.walk_town import LIVE_SPRITE
        img = self.back._icon(p, dn.TILE, flip=face[0] > 0, facing=face)
        return img, (dn.follower_height(p, img, LIVE_SPRITE) if img is not None else 1.0)

    def light(self, cam):
        """The map's own light and fog on a camera of ours."""
        was = self.back._live_cam()
        for k in ("night", "fog", "sky", "indoor"):
            if k in was:
                cam[k] = was[k]
        return cam

    def finish(self, result):
        if self.over is None:
            self.over, self.over_t = (result,), 0.0

    def leave(self):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.done(self.over[0] if self.over else None)

    def update(self):
        now = pygame.time.get_ticks()
        dt = 0.0 if self.last is None else min(0.1, (now - self.last) / 1000.0)
        self.last = now
        self.tick(dt)

    def tick(self, dt):
        self.t += dt
        if self.over is not None:
            self.over_t += dt
            if self.over_t > self.END:
                return self.leave()
        self.play(dt)

    def line(self, text, y, font="label", col=(255, 255, 255)):
        """A line of text on the picture, centred, outlined."""
        f = self.fonts.get(font) or self.fonts["label"]
        a, b = f.render(text, True, col), f.render(text, True, DARK)
        x = (self.game.width - a.get_width()) // 2
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)):
            self.game.screen.blit(b, (x + dx, y + dy))
        self.game.screen.blit(a, (x, y))

    def put_fx(self, i, at, size, alpha=255):
        im = fx(self.game, i, size)
        if im is None or at is None:
            return
        if alpha < 255:
            im = im.copy()
            im.fill((255, 255, 255, max(0, int(alpha))), special_flags=pygame.BLEND_RGBA_MULT)
        self.game.screen.blit(im, (at[0] - im.get_width() / 2, at[1] - im.get_height() / 2))

    def back_props(self):
        from src.world import paldea_picnic
        return list(paldea_picnic.props(self.back, self.sc, self.back._live_height, ball=False))


# ------------------------------------------------------------------------------------------------------ the ball game
class BallGame(_Scene):
    END = 2.2
    GOAL = 10
    GOOD, OK = 0.13, 0.30     # (seconds either side of the ball landing in your hands)
    HANDS = 1.35              # (tiles up: where it's hit)

    def __init__(self, game, back, team, centre, done, rng=random):
        super().__init__(game, back, done)
        self.rng, self.team = rng, team
        self.hits, self.note, self.note_t = 0, "", 9.0
        cx, cy = self.centre = centre
        table = (getattr(back, "_picnic", None) or {}).get("at") or (cx, cy - 1)
        self.away = away = math.atan2(cy - table[1], cx - table[0]) if tuple(table) != (cx, cy) else math.pi / 2   # (the table behind the team, never in front of the camera)
        n = len(team) + 1
        r = 2.6 + 0.2 * n
        self.spots = []
        for i in range(n):   # (you first, away from the table; the team round the ring)
            a = away + 2 * math.pi * i / n
            for k in (1.0, 0.8, 0.6, 0.4):   # (a tree or a drop there: in closer)
                q = (cx + math.cos(a) * r * k, cy + math.sin(a) * r * k)
                if back._open((int(round(q[0])), int(round(q[1])))):
                    break
            self.spots.append(q)
        self.hop = [9.0] * n
        self.at, self.to, self.k, self.time = 0, 1, 0.0, 1.0
        self.ready = 1.0      # (a moment before your first throw)
        self.drop = None
        self.passes = 0
        self.yaw = math.degrees(math.atan2(math.cos(away), math.sin(away)))   # (0: from the south, looking north)

    def pace(self):
        """Seconds a throw takes: quicker as you go."""
        return max(0.8, 1.4 - 0.055 * self.hits)

    def throw(self, a, b):
        self.at, self.to, self.k, self.time = a, b, 0.0, self.pace()
        self.hop[a] = 0.0

    def left(self):
        """Seconds till the ball is in the hands of whoever it's going to (below 0: past them)."""
        return (1.0 - self.k) * self.time

    def hit(self):
        """You swing at it."""
        if self.over or self.ready > 0 or self.to != 0:
            return
        d = abs(self.left())
        if d > self.OK:
            if self.k > 0.4:
                self.note, self.note_t = "Too soon!", 0.0
            return
        self.hits += 1
        self.note, self.note_t = ("Great!" if d <= self.GOOD else "Nice!"), 0.0
        if self.hits >= self.GOAL:
            self.note = "Everyone had a ball!"
            self.finish(self.hits)
        self.passes = 0
        self.throw(0, self.rng.randrange(1, len(self.spots)))

    def play(self, dt):
        self.hop = [h + dt for h in self.hop]
        self.note_t += dt
        if self.ready > 0:
            self.ready -= dt
            if self.ready <= 0:
                self.throw(0, self.rng.randrange(1, len(self.spots)))
            return
        if self.drop is not None:
            self.drop += dt
            return
        self.k += dt / self.time
        if self.to != 0 and self.k >= 1.0:   # (your Pokemon never miss: back to you, or on to another first)
            me, others = self.to, [i for i in range(1, len(self.spots)) if i != self.to]
            self.passes += 1
            on = others and self.passes < 3 and self.rng.random() < 0.4
            self.throw(me, self.rng.choice(others) if on else 0)
        elif self.to == 0 and self.left() < -self.OK:
            self.drop = 0.0
            if not self.over:
                self.note, self.note_t = "It got away!", 0.0
            self.finish(self.hits)

    def ball(self):
        """Where the ball is in 3D."""
        a, b = self.ground(*self.spots[self.at]), self.ground(*self.spots[self.to])
        if self.ready > 0:
            return [a[0], a[1] + self.HANDS, a[2]]
        k = self.k
        if k <= 1.0:
            p = [a[j] + (b[j] - a[j]) * k for j in range(3)]
            p[1] += self.HANDS + 2.6 * 4 * k * (1 - k)
            return p
        s = (k - 1.0) * self.time + (self.drop or 0.0)   # (past your hands: down behind you, bouncing away)
        dx, dz = b[0] - a[0], b[2] - a[2]
        n = math.hypot(dx, dz) or 1.0
        up = self.HANDS * max(0.0, 1 - (s / 0.45) ** 2) if s < 0.45 else abs(math.sin((s - 0.45) * 6)) * 0.5 * max(0.0, 1.6 - s)
        return [b[0] + dx / n * 1.5 * s, b[1] + 0.2 + up, b[2] + dz / n * 1.5 * s]

    def cam(self):
        """Behind you, over your shoulder, the whole ring in view."""
        from src.dungeon import live3d
        c = self.ground(*self.centre)
        cam = self.light(live3d.follow(c[0], c[1] + 0.6, c[2], 24.0, 11.5, self.yaw, 42.0))
        cam["eye"] = tuple(self.sc.clip_eye((c[0], c[1] + 1.5, c[2]), tuple(cam["eye"])))
        return cam

    def facing(self, i, to):
        a = math.radians(self.yaw)
        wx, wz = to[0] - self.spots[i][0], to[1] - self.spots[i][1]
        dx, dy = wx * math.cos(a) - wz * math.sin(a), wx * math.sin(a) + wz * math.cos(a)
        return ((1 if dx > 0 else -1), 0) if abs(dx) >= abs(dy) else (0, 1 if dy > 0 else -1)

    def me(self, face):
        was, self.back.facing = self.back.facing, face
        try:
            return self.back._player_img()
        finally:
            self.back.facing = was

    def draw(self):
        from src.dungeon import live3d
        from src.states.overworld import dungeon as dn
        from src.states.overworld.walk_town import LIVE_SPRITE
        size = (self.game.width, self.game.height)
        cam = self.cam()
        figs, shadows, you = [], [], None
        for i, q in enumerate(self.spots):
            face = self.facing(i, self.spots[self.to if self.at == i else self.at])
            if i == 0:
                img = you = self.me(face)
                tall = dn.live_height(img, LIVE_SPRITE) if img is not None else 1.5
            else:
                img, tall = self.mon(self.team[i - 1], face)
            at = self.ground(*q)
            shadows.append(tuple(at))
            h = self.hop[i]
            at[1] += math.sin(h / 0.35 * math.pi) * 0.5 if h < 0.35 else 0.0
            if self.over and self.over[0] >= self.GOAL:   # (all of them jumping for joy)
                at[1] += abs(math.sin(self.t * 7 + i)) * 0.35
            if img is not None:
                figs.append((img, tuple(at), tall))
        b = self.ball()
        ball = live3d.prop(self.game, BALL)
        self.sc.props = self.back_props() + ([(ball, tuple(b), False, (self.t * 200 % 360, 0.0, 2.4))] if ball is not None else [])
        shadows.append((b[0], self.ground(*self.spots[self.to])[1], b[2]))
        self.game.screen.blit(self.sc.render(size, cam, figs, shadows=shadows, you=you), (0, 0))
        if self.to == 0 and self.drop is None and self.ready <= 0 and not self.over:   # (a ring closing in as it comes to you)
            a = self.ground(*self.spots[0])
            at = self.sc.project(size, cam, (a[0], a[1] + self.HANDS, a[2]))
            left = self.left()
            if at and left < 1.0:
                pygame.draw.circle(self.game.screen, DARK, at, 31, 2)
                pygame.draw.circle(self.game.screen, GOLD if abs(left) <= self.OK else (255, 255, 255), at, int(29 + 90 * max(0.0, left)), 4)
        self.line("%d / %d" % (self.hits, self.GOAL), 18, "title" if "title" in self.fonts else "label")
        if self.note_t < 1.1 or self.over:
            self.line(self.note, 84, col=GOLD)
        elif self.hits == 0:
            self.line("Hit the ball when the ring closes: SPACE or a tap", self.game.height - 54)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.finish(self.hits)
                self.over_t = self.END
            elif (e.type == pygame.KEYDOWN and e.key in ACTION) or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1):
                self.hit()


# --------------------------------------------------------------------------------------------------------- the washing
class WashGame(_Scene):
    END = 2.6
    REACH = 0.17      # (of the Pokemon's height: how far the suds and the water spread from your hand)
    ENOUGH = 0.96

    def __init__(self, game, back, mon, at, done, rng=random):
        super().__init__(game, back, done)
        self.p, self.spot, self.rng = mon, at, rng
        self.stage = "soap"
        self.yaw = None
        self.foot = self.ground(*at)
        self.img, self.tall = self.mon(mon, (0, 1))
        self.box = self.img.get_bounding_rect(min_alpha=60) if self.img is not None else pygame.Rect(0, 0, 32, 32)
        self.dots = self._dots()   # (patches over its body: [u, v, suds 0..1, which puff, size] in parts of its height)
        self.hand = [0.0, 0.95]    # (u across, v up, in parts of its height)
        self.mouse = None
        self.bits = []             # (bubbles, drops and glints in the air: [kind, u, v, du, dv, age, life, size])
        self.rub = 0.0
        self.px = 300.0

    def wide(self):
        return self.img.get_width() / max(1, self.img.get_height()) if self.img is not None else 1.0

    def _dots(self):
        out = []
        if self.img is not None:
            mask = pygame.mask.from_surface(self.img, 60)
            w, h = self.img.get_size()
            r = self.box
            step, j = max(2, max(r.w, r.h) / 7.0), 0
            y = r.y + step / 2
            while y < r.bottom:
                x = r.x + step / 2 + (step / 2 if j % 2 else 0)
                while x < r.right:
                    if mask.get_at((min(w - 1, int(x)), min(h - 1, int(y)))):
                        out.append([(x - w / 2) / h, 1 - y / h, 0.0, self.rng.choice(SUDS), step / h * self.rng.uniform(1.5, 2.0)])
                    x += step
                y += step
                j += 1
        return out or [[0.0, 0.5, 0.0, 1, 0.2]]

    def soaped(self):
        return sum(1 for d in self.dots if d[2] >= 0.5) / len(self.dots)

    def work(self, dt):
        """The suds or the water where your hand is now."""
        u, v = self.hand
        for d in self.dots:
            if self.stage == "soap":
                if math.hypot(d[0] - u, d[1] - v) <= self.REACH:
                    d[2] = min(1.0, d[2] + dt * 5)
            elif self.stage == "rinse" and abs(d[0] - u) <= self.REACH and d[1] <= v + 0.05:   # (it runs down)
                d[2] = max(0.0, d[2] - dt * 3)

    def move(self, dt):
        """Your hand, by the arrows or the finger: how far it went."""
        was = tuple(self.hand)
        keys = pygame.key.get_pressed()
        dx = sum(w[0] for k, w in STEER.items() if keys[k])
        dy = sum(w[1] for k, w in STEER.items() if keys[k])
        if dx or dy:
            self.hand = [self.hand[0] + dx * dt * 0.9, self.hand[1] - dy * dt * 0.9]
        elif self.mouse is not None:
            self.hand = list(self.mouse)
        half = self.wide() / 2 + 0.15
        to = self.hand = [max(-half, min(half, self.hand[0])), max(0.0, min(1.25, self.hand[1]))]
        moved = math.dist(was, to)
        for s in range(1, 4):   # (a quick rub still covers the way it went)
            self.hand = [was[j] + (to[j] - was[j]) * s / 3 for j in (0, 1)]
            self.work(dt / 3 if moved < 0.002 else max(dt / 3, 0.05))
        return moved

    def play(self, dt):
        for b in self.bits:
            b[1] += b[3] * dt
            b[2] += b[4] * dt
            b[5] += dt
            if b[0] == DROP:
                b[4] -= 2.2 * dt
        self.bits = [b for b in self.bits if b[5] < b[6]][-90:]
        if self.over:
            if self.over[0] and self.rng.random() < dt * 14:
                d = self.rng.choice(self.dots)
                self.bits.append([self.rng.choice((STAR, GLINT)), d[0], d[1], 0, 0.02, 0.0, 0.6, self.rng.uniform(0.16, 0.34)])
            return
        if dt <= 0:
            return
        self.rub += self.move(dt)
        if self.stage == "soap":
            if self.rub > 0.12:
                self.rub = 0.0
                self.bits.append([BUBBLE, self.hand[0], self.hand[1], self.rng.uniform(-0.15, 0.15), self.rng.uniform(0.1, 0.3), 0.0, 1.6,
                                  self.rng.uniform(0.05, 0.12)])
            if self.soaped() >= self.ENOUGH:
                for d in self.dots:
                    d[2] = 1.0
                self.stage = "rinse"
                self.hand, self.mouse = [0.0, 1.15], None
        elif self.stage == "rinse":
            for _ in range(2):
                self.bits.append([DROP, self.hand[0] + self.rng.uniform(-0.12, 0.12), self.hand[1], self.rng.uniform(-0.1, 0.1), -0.5, 0.0, 0.5,
                                  self.rng.uniform(0.03, 0.06)])
            if self.soaped() <= 1 - self.ENOUGH:
                for d in self.dots:
                    d[2] = 0.0
                self.stage = "clean"
                self.finish(True)

    # (the camera looks straight at it, so a point on it is so far right and so far up the picture)
    def cam(self):
        from src.dungeon import live3d
        x, y, z = self.foot
        fov, share = 30.0, 0.6
        d = max(2.0, self.tall * max(1.0, self.wide() / 1.5) / share / 2 / math.tan(math.radians(fov / 2)))
        if self.yaw is None:   # (the first time: from the side with the clearest view)
            best, mid = None, (x, y + self.tall * 0.6, z)
            for a in (0, 45, -45, 90, -90, 135, -135, 180):
                c = live3d.follow(x, y + self.tall * 0.5, z, 8.0, d, a, fov)
                got = math.dist(self.sc.clip_eye(mid, tuple(c["eye"])), mid)
                if self.table_between(c["eye"]):
                    got -= 100.0
                if best is None or got > best[0] + 0.3:
                    best = (got, a)
            self.yaw = best[1]
        return self.light(live3d.follow(x, y + self.tall * 0.52, z, 8.0, d, self.yaw, fov))

    def table_between(self, eye):
        """Does the picnic table (or a chair) stand between the camera and it?"""
        at = (getattr(self.back, "_picnic", None) or {}).get("at")
        if at is None:
            return False
        x, _y, z = self.foot
        tx, _ty, tz = self.ground(*at)
        dx, dz = eye[0] - x, eye[2] - z
        n = dx * dx + dz * dz or 1.0
        k = ((tx - x) * dx + (tz - z) * dz) / n
        return k > 0 and math.hypot(x + dx * min(1.0, k) - tx, z + dz * min(1.0, k) - tz) < 2.2

    def spot3(self, u, v, near=0.0):
        a = math.radians(self.yaw)
        k = self.tall
        return (self.foot[0] + u * math.cos(a) * k + math.sin(a) * near, self.foot[1] + v * k, self.foot[2] - u * math.sin(a) * k + math.cos(a) * near)

    def draw(self):
        from src.dungeon import live3d
        size = (self.game.width, self.game.height)
        cam = self._cam = self.cam()
        props = self.back_props()
        if self.stage == "rinse":
            head = live3d.prop(self.game, SHOWER)
            if head is not None:
                props.append((head, self.spot3(self.hand[0], self.hand[1] + 0.02, 0.35), False, (self.yaw, 0.0, max(1.0, self.tall))))
        self.sc.props = props
        hop = abs(math.sin(self.over_t * 8)) * 0.12 * self.tall if self.over and self.over[0] else 0.0
        figs = [(self.img, (self.foot[0], self.foot[1] + hop, self.foot[2]), self.tall)] if self.img is not None else []
        self.game.screen.blit(self.sc.render(size, cam, figs, shadows=[tuple(self.foot)]), (0, 0))

        def on(u, v):
            return self.sc.project(size, cam, self.spot3(u, v))
        a, b = on(0, 0), on(0, 1)
        self.px = abs(b[1] - a[1]) if a and b else 300.0   # (its height on the picture)
        for u, v, s, pic, big in self.dots:
            if s > 0.05:
                self.put_fx(pic, on(u, v), self.px * big * (0.5 + 0.5 * s), 235 * min(1.0, s * 1.5))
        for kind, u, v, _du, _dv, age, life, big in self.bits:
            f = age / life
            k = math.sin(math.pi * f) if kind in (STAR, GLINT) else 1.0
            self.put_fx(kind, on(u, v), self.px * big * max(0.1, k), 255 * (1 - max(0.0, f - 0.7) / 0.3))
        if self.stage == "soap" and not self.over:   # (a handful of suds where your hand is)
            at = on(*self.hand)
            if at:
                self.put_fx(SUDS[1], at, self.px * 0.24)
                self.put_fx(BUBBLE, (at[0] + self.px * 0.07, at[1] - self.px * 0.07), self.px * 0.09)
        name = name_of(self.p)
        if self.over:
            return self.line("%s is sparkling clean!" % name if self.over[0] else "", 26, col=GOLD)
        done = self.soaped() if self.stage == "soap" else 1 - self.soaped()
        self.line(("Rub suds all over %s" if self.stage == "soap" else "Now rinse %s off") % name, 22)
        r = pygame.Rect(self.game.width // 2 - 130, 62, 260, 12)
        pygame.draw.rect(self.game.screen, DARK, r.inflate(6, 6), border_radius=8)
        pygame.draw.rect(self.game.screen, (126, 206, 255), (r.x, r.y, int(r.w * min(1.0, done / self.ENOUGH)), r.h), border_radius=6)
        self.line("Drag, or use the arrows", self.game.height - 48)

    def point(self, pos):
        """A place on the picture -> the same place on the Pokemon."""
        if not hasattr(self, "_cam"):
            return None
        a = self.sc.project((self.game.width, self.game.height), self._cam, self.spot3(0, 0))
        return [(pos[0] - a[0]) / self.px, (a[1] - pos[1]) / self.px] if a else None

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self.finish(False)
                self.over_t = self.END
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                self.mouse = self.point(e.pos)
            elif e.type == pygame.MOUSEMOTION and self.mouse is not None:
                self.mouse = self.point(e.pos)
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
                self.mouse = None
