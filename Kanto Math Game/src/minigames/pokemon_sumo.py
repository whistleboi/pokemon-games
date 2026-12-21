"""Pokemon Sumo (the Decolore Islands' Harvest Island, D5b 12-21; the anime's BW134): no moves, only shoving. Push the rival out of the
ring: PUSH while it's open, never while it's braced, and SIDESTEP when it charges. Your own lead Pokemon wrestles. The ring is Harvest
Island's own 3D scene (Ultra Moon's Iki Town stage), rendered. An event on a map asks for it with "minigame": "pokemon_sumo", "win_flag",
and "rival": {"id", "name", "level" 0-3 (0 falls over at the first push), "tall": its height in the ring, "lose"}."""
import math
import os

import pygame

from src.minigames.base import Minigame, species_name
from src.config import FPS

GREEN, RED, BLUE = (110, 220, 120), (240, 110, 96), (120, 170, 250)


class PokemonSumo(Minigame):
    key = "pokemon_sumo"
    title = "Pokemon Sumo"
    how = "No moves allowed! PUSH when your rival is open. Wait while it's braced. SIDESTEP when it charges!"
    controls = (("PUSH button / Right", "Push"), ("SIDESTEP button / Left", "Step aside"))
    accent = (196, 132, 60)
    in_pool = False
    win_line = "Out of the ring! You win the bout!"
    MID, FLOOR, HALF = 0.507, 0.735, 0.25      # the ring in the picture: its middle, its floor, and from the middle to the edge
    PUSHED, BOUNCED, DODGED, HIT = 0.16, 0.11, 0.22, 0.28

    def __init__(self, game, on_done, rival=None, **kw):
        self.rival = dict({"id": 614, "name": "Beartic", "level": 1}, **(rival or {}))
        super().__init__(game, on_done, **kw)

    def target(self):
        return 100

    def goal_text(self):
        return f"Push {self.rival['name']} out of the ring!"

    def progress(self):
        return max(0, min(100, int(round(50 + self.pos * 50)))), 100

    def setup(self):
        folder = os.path.join(self.game.assets.assets_dir, "graphics")
        self.backdrop = None
        self.bg = pygame.transform.smoothscale(pygame.image.load(os.path.join(folder, "minigames", "pokemon_sumo", "ring.png")).convert(), (self.W, self.H))
        self.art = [self._mon(folder, self.partner, 2, 170), self._mon(folder, self.rival["id"], 1, self.rival.get("tall", 190))]
        self.pos = 0.0                       # where the two of them are: -1 you're out .. +1 the rival is
        self.shown, self.wait, self.side, self.shove = 0.0, 0, 0, 0
        self.said, self.said_t = "", 0
        self.turns = 0
        self._turn("brace")

    def _mon(self, folder, pid, row, tall):
        path = os.path.join(folder, "dungeon", "followers", "%d.png" % pid)
        sheet = pygame.image.load(path if os.path.exists(path) else os.path.join(folder, "dungeon", "followers", "25.png")).convert_alpha()
        w, h = sheet.get_width() // 4, sheet.get_height() // 4
        frames = [sheet.subsurface((c * w, row * h, w, h)) for c in range(4)]
        box = frames[0].get_bounding_rect().unionall([f.get_bounding_rect() for f in frames[1:]])
        k = max(2, round(tall / box.h))
        return [pygame.transform.scale(f.subsurface(box), (box.w * k, box.h * k)) for f in frames]

    # ---- the rival's turn: "open" (push it!), "brace" (don't), "charge" (it leans back, then runs at you)
    def _turn(self, state=None):
        lv = self.rival["level"]
        if state is None:
            self.turns += 1
            if lv == 0:
                state = "open"
            elif self.state == "open":
                state = "charge" if self.turns % 4 == 2 or self.rng.random() < .15 + .08 * lv else "brace"
            else:
                state = "open"
        self.state = state
        self.clock = int(FPS * {"open": 1.25 - .12 * lv, "brace": self.rng.uniform(.6, 1.2), "charge": 1.05 - .08 * lv}[state])

    def _say(self, text):
        self.said, self.said_t = text, FPS

    def _move(self, by):
        self.pos = max(-1.0, min(1.0, self.pos + by))
        if self.pos >= 1:
            self.win()
        elif self.pos <= -1:
            self.lose(self.rival.get("lose") or "You're out of the ring! Shake it off, and try again.")

    def step(self):
        self.wait, self.side, self.shove, self.said_t = (max(0, n - 1) for n in (self.wait, self.side, self.shove, self.said_t))
        self.shown += (self.pos - self.shown) * .2
        self.clock -= 1
        if self.clock > 0:
            return
        if self.state == "charge":
            if self.side:
                self._say("It ran right past you!")
                self._move(self.DODGED)
            else:
                self._say("Oof! Sidestep when it charges.")
                self._move(-self.HIT)
            if self.phase == "PLAY":
                self._turn("open")
            return
        self._turn()

    def push(self):
        if self.wait or self.side:
            return
        self.wait, self.shove = int(FPS * .42), FPS // 5
        if self.state == "open":
            self._say("Push!")
            self._move(2.0 if self.rival["level"] == 0 else self.PUSHED)
            if self.phase == "PLAY":   # (one good shove each time it's open: it digs in again, so mashing the button won't win)
                self._turn()
        elif self.state == "brace":
            self._say("It's braced! Wait for it.")
            self._move(-self.BOUNCED)

    def sidestep(self):
        if not self.wait and not self.side:
            self.side = int(FPS * .55)
            self.wait = int(FPS * .7)

    def _keys(self):
        w, h = 250, 78
        y = self.H - h - 18
        return pygame.Rect(self.W // 2 - w - 20, y, w, h), pygame.Rect(self.W // 2 + 20, y, w, h)

    def on_tap(self, pos):
        left, right = self._keys()
        if left.collidepoint(pos):
            self.sidestep()
        elif right.collidepoint(pos):
            self.push()

    def on_key(self, key):
        if key in (pygame.K_RIGHT, pygame.K_d, pygame.K_SPACE):
            self.push()
        elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_DOWN, pygame.K_s):
            self.sidestep()

    def _text(self, screen, text, font, colour, centre):
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            t = font.render(text, True, (24, 26, 40))
            screen.blit(t, t.get_rect(center=(centre[0] + dx, centre[1] + dy)))
        t = font.render(text, True, colour)
        screen.blit(t, t.get_rect(center=centre))

    def render(self, screen):
        t, fonts = self.anim, self.fonts
        cx = self.W * (self.MID + self.HALF * self.shown)
        floor = int(self.H * self.FLOOR)
        me, foe = (a[(t // 10) % 4] for a in self.art)
        lean = 0
        if self.state == "charge" and self.phase == "PLAY":   # (it leans back, further and further, then comes)
            lean = int(46 * min(1, 1 - self.clock / FPS)) if self.clock > FPS // 6 else -30
        mx = cx - me.get_width() // 2 - 8 + (14 if self.shove else 0) - (74 if self.side else 0)
        fx = cx + foe.get_width() // 2 + 8 + lean + (10 if self.shove and self.state == "open" else 0)
        my = floor + (26 if self.side else 0)
        for img, x, y in sorted(((foe, fx, floor), (me, mx, my)), key=lambda q: q[2]):
            pygame.draw.ellipse(screen, (70, 52, 40), (int(x - img.get_width() * .42), y - 12, int(img.get_width() * .84), 22))
            screen.blit(img, (int(x - img.get_width() / 2), int(y - img.get_height() - (abs(math.sin(t * .2)) * 4 if self.state == "charge" and img is foe else 0))))
        if self.phase == "PLAY":
            word, colour = {"open": ("OPEN!", GREEN), "brace": ("BRACED", BLUE), "charge": ("IT'S CHARGING!", RED)}[self.state]
            self._text(screen, word, fonts["dialog"], colour, (int(fx), floor - foe.get_height() - 30))
            if self.said_t:
                self._text(screen, self.said, fonts["button"], (255, 246, 214), (self.W // 2, self.area.top + 40))
            left, right = self._keys()
            for r, label, on, c in ((left, "SIDESTEP", self.state == "charge", (200, 92, 78)), (right, "PUSH", self.state == "open", (74, 160, 84))):
                pygame.draw.rect(screen, c if on else tuple(int(v * .55) for v in c), r, border_radius=16)
                pygame.draw.rect(screen, (255, 246, 214), r, 3, border_radius=16)
                s = fonts["button"].render(label, True, (255, 255, 255))
                screen.blit(s, s.get_rect(center=r.center))


def play(state, ev, back, show, say_then):
    """Run a map event's bout: its lines, the bout, then back to the map; won, "win_flag" and its lines."""
    game = state.game
    lead = next((m.id for m in game.story_manager.player_team if m), 25)
    rival = dict(ev.get("rival") or {})
    rival.setdefault("name", species_name(game, rival.get("id", 614)))

    def done(won):
        back()
        if won:
            game.story_manager.story_flags[ev["win_flag"]] = True
            show(ev.get("won") or ["You win the bout!"])
    say_then(lambda: game.change_state(PokemonSumo(game, done, rival=rival, level=2, partner=lead, team=[rival.get("id", 614)])))
