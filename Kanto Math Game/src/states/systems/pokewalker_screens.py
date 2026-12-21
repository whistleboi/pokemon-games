"""The Pokewalker's two games (HGSS; Johto gaps 12-14), as Bulbapedia's Pokewalker page tells them, out on Route 29's
grass in 3D (12-21, UI polish 13: src/ui/spot_stage.py FIELD) with the games' own bushes and tall grass.

POKE RADAR (10 watts): four bushes; a "!" pops over one - tap it before the time runs out. A cleared round may start a battle
or go on to the next (up to four: "!!" on the third, "!!!" on the fourth, which always ends in a battle); more rounds, rarer
Pokemon (src/world/pokewalker.radar_find). A wrong bush on the first round does nothing; later, the Pokemon flees.
The battle: both sides have 4 HP; a wild one beaten to 0 faints and can't be caught. ATTACK, EVADE or CATCH; the wild one attacks, evades or runs (the page's table). A catch
works by its HP left (4: 18%, 3: 29%, 2: 49%, 1: 91%); missed, it flees. Lose and up to 10 watts are gone.
DOWSING (3 watts): an item is under one of six tufts. Two tries; after a miss: "It's near!" (the next tuft over) or "It's far
away..." (two or more off)."""
import math
import os
import random
import time

import pygame

from src.states.base import GameState
from src.ui import rpg, spot_stage, theme
from src.ui.change_show import trimmed

ACCENT = (120, 150, 110)
STAGE = pygame.Rect(32, 84, 1216, 446)   # (the field, in its frame)
BAR = pygame.Rect(32, 542, 1216, 158)
_ART = {}


def art(name, cut, k):
    """A piece of a game's picture, k times its size."""
    key = (name, cut, k)
    if key not in _ART:
        pic = pygame.image.load(os.path.join("assets", "graphics", *name.split("/"))).convert_alpha()
        pic = trimmed(pic.subsurface(cut) if cut else pic)
        _ART[key] = pygame.transform.scale(pic, (pic.get_width() * k, pic.get_height() * k))
    return _ART[key]


def _set_down(screen, pic, x, y):
    shade = pygame.Surface((int(pic.get_width() * 0.9), 22), pygame.SRCALPHA)
    pygame.draw.ellipse(shade, (0, 0, 0, 80), shade.get_rect())
    screen.blit(shade, shade.get_rect(center=(x, y - 3)))
    screen.blit(pic, pic.get_rect(midbottom=(x, y)))


def bush(screen, r):
    """A round leafy bush in r (the Radar's four)."""
    _set_down(screen, art("tiles/alola/bush_green.png", (32, 0, 32, 32), 5), r.centerx, r.bottom)


def tuft(screen, r, looked):
    """A grass tuft in r (Dowsing's six: Emerald's tall grass); a looked-in one trodden flat."""
    _set_down(screen, art("dungeon/effects/gen3_grass_%d.png" % (1 if looked else 2), None, 8), r.centerx, r.bottom)


class _WalkerScreen(GameState):
    title = "POKEWALKER"

    def __init__(self, game, back, rng=None):
        super().__init__(game)
        self.back = back
        self.rng = rng or random
        self.msg = ""
        self.done_lines = None
        self.btn_back = rpg.back_button(game, self.leave)
        self.buttons = [self.btn_back]
        self.place = spot_stage.Still(game, "JOHTO", spot_stage.FIELD["JOHTO_ROUTE_29"])

    def loading(self):
        return self.place.spot is not None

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
        self.place.release()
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
        rpg.page(screen, ACCENT, self.title, f["button"])
        rpg.gilded_frame(screen, STAGE, ACCENT)
        inner = STAGE.inflate(-20, -20)
        pic = self.place.picture(inner.size)
        if pic is not None:
            screen.blit(pic, inner)
        else:
            for y in range(inner.h):
                c = theme.mix((150, 206, 240), (214, 238, 246), min(1, y / 150)) if y < 150 else theme.mix((120, 190, 110), (86, 150, 84), (y - 150) / (inner.h - 150))
                pygame.draw.line(screen, c, (inner.x, inner.y + y), (inner.right - 1, inner.y + y))
        pygame.draw.rect(screen, rpg.GOLD_DARK, inner, 2)
        st = self.walk()
        rpg.text_box(screen, BAR, ACCENT)
        x = BAR.right - 330
        pygame.draw.line(screen, rpg.BRONZE, (x - 24, BAR.y + 22), (x - 24, BAR.bottom - 22), 2)
        rpg.gold_text(screen, self.course()["name"], f["label"], x, BAR.y + 36, color=rpg.GOLD_LIGHT)
        for k, (word, n) in enumerate((("Watts", int(st.get("watts", 0))), ("Steps today", int(st.get("today", 0))))):
            rpg.ink_text(screen, word, f["label"], x, BAR.y + 74 + k * 36, color=rpg.INK_DIM)
            rpg.ink_text(screen, f"{n:,}", f["label"], BAR.right - 34, BAR.y + 74 + k * 36, align="right")
        if self.msg:
            rpg.wrapped(screen, self.msg.lstrip("! "), f["label"], BAR.x + 34, BAR.y + 38, x - 60 - BAR.x - 34, step=32, rows=2)


class RadarState(_WalkerScreen):
    title = "POKE RADAR"
    LIMIT = (2.4, 2.0, 1.7, 1.4)   # (seconds to tap the bush, round by round)

    def __init__(self, game, back, rng=None):
        super().__init__(game, back, rng)
        f = game.assets.fonts
        w = game.width
        self.spots = [(pygame.Rect(w // 2 - 470 + k * 246, 310, 200, 160), (lambda k=k: self.tap(k))) for k in range(4)]
        self.acts = [rpg.RpgButton((BAR.x + 30 + k * 262, BAR.bottom - 78, 246, 58), label, f["button"], (lambda a=a: self.act(a)), accent=col)
                     for k, (label, a, col) in enumerate((("ATTACK", "attack", (206, 84, 70)), ("EVADE", "evade", (80, 140, 206)), ("CATCH", "catch", (92, 170, 104))))]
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
            shake = int(5 * math.sin(time.time() * 30))
            for k, (r, _cb) in enumerate(self.spots):
                bush(screen, r.move(shake if k == self.mark else 0, 0))
                if k == self.mark:
                    mark = ["", "!", "!", "!!", "!!!"][self.round]
                    tag = pygame.Rect(0, 0, 40 + 22 * len(mark), 58)
                    tag.midbottom = (r.centerx, r.y - 14 - abs(shake))
                    pygame.draw.polygon(screen, (255, 252, 240), [(tag.centerx - 12, tag.bottom - 4), (tag.centerx + 12, tag.bottom - 4), (tag.centerx, tag.bottom + 14)])
                    pygame.draw.rect(screen, (255, 252, 240), tag, border_radius=14)
                    pygame.draw.rect(screen, rpg.GOLD_DARK, tag, 3, border_radius=14)
                    rpg.ink_text(screen, mark, f["button"], tag.centerx, tag.centery, align="center", color=(200, 60, 40))
            rpg.meter(screen, (BAR.x + 34, BAR.bottom - 48, 780, 16), left / self.LIMIT[0], (240, 196, 70))
        elif self.foe is not None:
            from src.world import pokewalker
            mine = pokewalker.walker_mon(self.game)
            floor = STAGE.bottom - 60
            for mon, x, hp, flip in ((mine, 380, self.my_hp, True), (self.foe_mon, 900, self.foe_hp, False)):
                img = trimmed(mon.image) if mon is not None and getattr(mon, "image", None) is not None else None
                if img is not None:
                    k = 230 / max(img.get_size()) if max(img.get_size()) > 60 else 3
                    img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
                    _set_down(screen, pygame.transform.flip(img, True, False) if flip else img, x, floor)
                tag = pygame.Rect(0, 0, 330, 74)
                tag.midtop = (x, STAGE.y + 24)
                rpg.text_box(screen, tag, ACCENT)
                level = getattr(mon, "level", None) if flip else self.foe["level"]
                name = str(getattr(mon, "display_name", None) or getattr(mon, "name", "?")).upper() if mon is not None else "YOU"
                rpg.ink_text(screen, name, f["label"], tag.x + 20, tag.y + 24)
                if level:
                    rpg.gold_text(screen, f"Lv{level}", f["label"], tag.right - 20, tag.y + 24, align="right", color=rpg.GOLD_LIGHT)
                for k in range(4):
                    pip = pygame.Rect(tag.x + 20 + k * 74, tag.y + 46, 66, 14)
                    pygame.draw.rect(screen, (22, 14, 10), pip.inflate(4, 4), border_radius=5)
                    pygame.draw.rect(screen, (226, 86, 76) if k < hp else (74, 60, 52), pip, border_radius=4)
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
        self.spots = [(pygame.Rect(w // 2 - 552 + k * 192, 300 + (k % 2) * 40, 144, 130), (lambda k=k: self.look(k))) for k in range(6)]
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
                rpg.shine(screen, (r.centerx, r.y + 10), 60, rpg.GOLD)
                img = self.game.assets.get_item_image(self.item)
                if img is not None:
                    img = pygame.transform.scale(img, (72, 72))
                    screen.blit(img, img.get_rect(center=(r.centerx, r.y + 10)))
        rpg.gold_text(screen, "TRIES LEFT", f["caption"], BAR.x + 34, BAR.bottom - 40, color=rpg.GOLD_LIGHT)
        for k in range(2):
            rpg.corner_gem(screen, BAR.x + 190 + k * 34, BAR.bottom - 40, ACCENT if k < self.tries else (84, 74, 66), 12)
        self.game.ui_manager.draw(screen)
