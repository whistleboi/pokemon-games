"""The Pokewalker's two games (HGSS; Johto gaps 12-14), as Bulbapedia's Pokewalker page tells them - our own drawing.

POKE RADAR (10 watts): four bushes; a "!" pops over one - tap it before the time runs out. A cleared round may start a battle
or go on to the next (up to four: "!!" on the third, "!!!" on the fourth, which always ends in a battle); more rounds, rarer
Pokemon (src/world/pokewalker.radar_find). A wrong bush on the first round does nothing; later, the Pokemon flees.
The battle: both sides have 4 HP; a wild one beaten to 0 faints and can't be caught. ATTACK, EVADE or CATCH; the wild one attacks, evades or runs (the page's table). A catch
works by its HP left (4: 18%, 3: 29%, 2: 49%, 1: 91%); missed, it flees. Lose and up to 10 watts are gone.
DOWSING (3 watts): an item is under one of six tufts. Two tries; after a miss: "It's near!" (the next tuft over) or "It's far
away..." (two or more off)."""
import random
import time

import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils
from src.config import WHITE

ACCENT = (120, 150, 110)
INK = (40, 50, 40)


def bush(screen, r):
    """A round leafy bush in r (the Radar's four)."""
    cx, by = r.centerx, r.bottom - 10
    for dx, dy, rad, col in ((-48, -40, 46, (46, 110, 52)), (48, -40, 46, (46, 110, 52)), (0, -70, 56, (58, 134, 62)),
                             (-26, -34, 44, (70, 152, 70)), (28, -32, 44, (70, 152, 70)), (0, -50, 40, (92, 176, 84))):
        pygame.draw.circle(screen, (24, 60, 30), (cx + dx, by + dy), rad + 3)
    for dx, dy, rad, col in ((-48, -40, 46, (46, 110, 52)), (48, -40, 46, (46, 110, 52)), (0, -70, 56, (58, 134, 62)),
                             (-26, -34, 44, (70, 152, 70)), (28, -32, 44, (70, 152, 70)), (0, -50, 40, (92, 176, 84))):
        pygame.draw.circle(screen, col, (cx + dx, by + dy), rad)


def tuft(screen, r, looked):
    """A grass tuft in r (Dowsing's six); a looked-in one darker."""
    base = (70, 120, 56) if looked else (96, 168, 72)
    dark = (40, 80, 36)
    cx, by = r.centerx, r.bottom - 12
    for k in range(-3, 4):
        h = 90 - abs(k) * 14
        pts = [(cx + k * 16 - 12, by), (cx + k * 22, by - h), (cx + k * 16 + 12, by)]
        pygame.draw.polygon(screen, dark, [(x, y + (2 if i != 1 else -2)) for i, (x, y) in enumerate(pts)])
        pygame.draw.polygon(screen, base, pts)


class _WalkerScreen(GameState):
    title = "POKEWALKER"

    def __init__(self, game, back, rng=None):
        super().__init__(game)
        self.back = back
        self.rng = rng or random
        self.msg = ""
        self.done_lines = None
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.leave, bg_color=theme.BACK, autosize=False)
        self.buttons = [self.btn_back]

    def story(self):
        return self.game.story_manager

    def walk(self):
        from src.world import pokewalker
        return pokewalker.state(self.story())

    def course(self):
        from src.world import pokewalker
        return pokewalker.courses()[self.walk()["course"]]

    def leave(self):
        from src.world import pokewalker
        lines = self.done_lines
        self.game.data.save()
        pokewalker._say(self.game, self.back, lines)

    def start(self):
        for b in self.buttons:
            self.game.ui_manager.add_element(b)

    spots = ()   # (the bushes / tufts: (rect, callback), drawn and tapped here, number keys too)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 1) == 1:
                for r, cb in self.spots:
                    if r.collidepoint(e.pos):
                        cb()
                        break
            elif e.type == pygame.KEYDOWN and pygame.K_1 <= e.key <= pygame.K_9:
                k = e.key - pygame.K_1
                if k < len(self.spots):
                    self.spots[k][1]()

    def _hide(self, b):
        els = self.game.ui_manager.elements
        if b in els:
            els.remove(b)

    def _frame(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        theme.menu_background(screen, ACCENT, self.title, f["button"], title_x=176)
        st = self.walk()
        Utils.draw_text_outline(screen, f"{self.course()['name']}   {int(st.get('watts', 0)):,} W   {int(st.get('today', 0)):,} steps today",
                                f["med"], WHITE, self.game.width // 2, theme.HEADER_H + 26, outline_color=INK)
        if self.msg:
            Utils.draw_text_outline(screen, self.msg, f["med"], WHITE, self.game.width // 2, 520, outline_color=INK)


class RadarState(_WalkerScreen):
    title = "POKE RADAR"
    LIMIT = (2.4, 2.0, 1.7, 1.4)   # (seconds to tap the bush, round by round)

    def __init__(self, game, back, rng=None):
        super().__init__(game, back, rng)
        f = game.assets.fonts
        w = game.width
        self.spots = [(pygame.Rect(w // 2 - 430 + k * 220, 290, 200, 160), (lambda k=k: self.tap(k))) for k in range(4)]
        self.acts = [CommandButton((w // 2 - 390 + k * 270, 600, 240, 70), label, f["button"], (lambda a=a: self.act(a)),
                                   bg_color=ACCENT, autosize=False)
                     for k, (label, a) in enumerate((("ATTACK", "attack"), ("EVADE", "evade"), ("CATCH", "catch")))]
        self.round, self.mark, self.t0 = 0, None, 0.0
        self.foe, self.foe_hp, self.my_hp, self.over = None, 4, 4, False
        self.next_round()

    # ---- the bushes
    def next_round(self):
        self.round += 1
        self.mark = self.rng.randrange(4)
        self.t0 = time.time()
        self.msg = ["", "!", "!", "!!", "!!!"][self.round] + "  Tap the bush that moved!"

    def tap(self, k):
        if self.foe is not None or self.over:
            return
        if k != self.mark:
            if self.round > 1:
                return self.end("The Pokemon fled...")
            return
        if self.round >= 4 or self.rng.random() < 0.5:
            return self.meet()
        self.next_round()

    def timed_out(self):
        return self.foe is None and not self.over and time.time() - self.t0 > self.LIMIT[min(self.round, 4) - 1]

    def meet(self):
        from src.world import pokewalker
        p = pokewalker.radar_find(self.walk(), self.course(), self.round, self.rng)
        if p is None:
            return self.end("Nothing was there...")
        self.foe = p
        self.foe_mon = pokewalker._new_mon(self.game, p)
        self.foe_hp, self.my_hp = pokewalker.rules()["hp"], pokewalker.rules()["hp"]
        self.spots = ()
        for b in self.acts:
            self.game.ui_manager.add_element(b)
        self.msg = f"A wild {self.foe_mon.name} appeared!"

    # ---- the battle
    def act(self, mine):
        from src.world import pokewalker
        if self.foe is None or self.over:
            return
        theirs = self.rng.choices(("attack", "evade", "run"), (45, 40, 15))[0]
        name = self.foe_mon.name
        if mine == "catch":
            p = pokewalker.rules()["catch"][str(max(1, min(4, self.foe_hp)))]
            if self.rng.random() < p:
                rec = {"id": self.foe["id"], "level": self.foe["level"], "gender": self.foe.get("gender"), "moves": self.foe.get("moves", [])}
                gone = pokewalker.keep(self.story(), "caught", rec)
                return self.end(f"You caught {name}!" + (" (The oldest one you held was let go.)" if gone else ""))
            return self.end(f"{name} broke free and ran away!")
        crit = 1 if self.rng.random() < 0.125 else 0
        if mine == "attack" and theirs == "attack":
            self.foe_hp -= 1 + crit; self.my_hp -= 1; self.msg = "You both attacked!"
        elif mine == "attack" and theirs == "evade":
            self.my_hp -= 1; self.msg = f"{name} dodged and hit back!"
        elif mine == "attack":
            self.my_hp -= 1; self.foe_hp -= 2; self.msg = f"{name} tried to run - a critical hit!"
        elif theirs == "attack":
            self.foe_hp -= 1; self.msg = f"You dodged {name}'s attack and hit back!"
        elif theirs == "evade":
            self.msg = "You stared each other down..."
        else:
            return self.end(f"{name} ran away!")
        if self.foe_hp <= 0:   # (beaten, it can't be caught: catch it before)
            return self.end(f"{name} fainted... It can't be caught now.")
        if self.my_hp <= 0:
            st = self.walk()
            lost = min(int(st.get("watts", 0)), pokewalker.rules()["lose_watts"])
            st["watts"] = int(st.get("watts", 0)) - lost
            return self.end(f"Your Pokemon was beaten... You lost {lost} watts.")

    def end(self, msg):
        self.over = True
        self.msg = msg
        self.done_lines = [msg]
        for b in self.acts:
            self._hide(b)

    def update(self):
        if self.timed_out():
            self.end("Too slow... the Pokemon got away.")

    def draw(self):
        self._frame()
        screen, f = self.game.screen, self.game.assets.fonts
        if self.foe is None and not self.over:
            left = max(0.0, self.LIMIT[min(self.round, 4) - 1] - (time.time() - self.t0))
            shake = int(4 * __import__("math").sin(time.time() * 30))
            for k, (r, _cb) in enumerate(self.spots):
                bush(screen, r.move(shake if k == self.mark else 0, 0))
                if k == self.mark:
                    Utils.draw_text_outline(screen, ["", "!", "!", "!!", "!!!"][self.round], f["button"], (255, 220, 80),
                                            r.centerx, r.y - 20, outline_color=INK)
            pygame.draw.rect(screen, (240, 220, 90), (self.game.width // 2 - 200, 470, int(400 * left / self.LIMIT[0]), 14), border_radius=6)
        elif self.foe is not None:
            img = getattr(self.foe_mon, "image", None)
            if img is not None:
                screen.blit(pygame.transform.scale(img, (240, 240)), (self.game.width // 2 + 120, 190))
            Utils.draw_text_outline(screen, f"{self.foe_mon.name}  Lv{self.foe['level']}", f["med"], WHITE, self.game.width // 2 + 240, 180, outline_color=INK)
            for side, hp, x in (("YOU", self.my_hp, self.game.width // 2 - 300), ("WILD", self.foe_hp, self.game.width // 2 + 240)):
                for k in range(4):
                    pygame.draw.rect(screen, (230, 80, 80) if k < hp else (90, 90, 90), (x - 70 + k * 36, 450, 30, 22), border_radius=4)
            mon = None
            from src.world import pokewalker
            mon = pokewalker.walker_mon(self.game)
            if mon is not None and getattr(mon, "image", None) is not None:
                screen.blit(pygame.transform.flip(pygame.transform.scale(mon.image, (240, 240)), True, False), (self.game.width // 2 - 420, 190))
        self.game.ui_manager.draw(screen)


class DowseState(_WalkerScreen):
    title = "DOWSING"

    def __init__(self, game, back, rng=None):
        super().__init__(game, back, rng)
        from src.world import pokewalker
        f = game.assets.fonts
        w = game.width
        self.item = pokewalker.dowse_item(self.walk(), self.course(), self.rng)
        self.at = self.rng.randrange(6)
        self.tries = 2
        self.looked = set()
        self.spots = [(pygame.Rect(w // 2 - 480 + k * 165, 300, 145, 140), (lambda k=k: self.look(k))) for k in range(6)]
        self.msg = "Something's hidden in the grass. Pick a tuft!" if self.item else "Nothing to find here today..."
        if not self.item:
            self.done_lines = [self.msg]
            self.tries = 0

    def look(self, k):
        from src.world import pokewalker
        if self.tries <= 0 or k in self.looked:
            return
        self.looked.add(k)
        self.tries -= 1
        if k == self.at:
            gone = pokewalker.keep(self.story(), "found", self.item)
            name = self.item.replace("_", " ").title()
            self.msg = f"Found a {name}!" + (" (The oldest item held was let go.)" if gone else "")
            self.tries = 0
        elif self.tries > 0:
            self.msg = "It's near!" if abs(k - self.at) == 1 else "It's far away..."
        else:
            self.msg = "Nothing... The item stayed hidden."
        if self.tries <= 0:
            self.done_lines = [self.msg]

    def update(self):
        pass

    def draw(self):
        self._frame()
        screen, f = self.game.screen, self.game.assets.fonts
        for k, (r, _cb) in enumerate(self.spots):
            tuft(screen, r, k in self.looked)
            if self.tries <= 0 and k == self.at and self.item:
                Utils.draw_text_outline(screen, "*", f["button"], (255, 230, 90), r.centerx, r.y - 20, outline_color=INK)
        Utils.draw_text_outline(screen, f"Tries left: {self.tries}", f["med"], WHITE, self.game.width // 2, 470, outline_color=INK)
        self.game.ui_manager.draw(screen)
