# [REF-0074b: Pokemon Refresh]
"""
Pokemon Refresh (Alola gap G4, 12-14; Sun / Moon's lower-screen care, built on Pokemon-Amie, src/states/amie.py):
from Alola's party screen pick REFRESH on a Pokemon, then
  PET     - as in Amie;
  CLEAN   - battles leave dust, sand and splashes on it (one spot each four moves it has used since it was last
            cleaned, up to five); each spot wiped is a little affection;
  TREAT   - cure its status (poison, burn, sleep, paralysis, ice) the way Refresh's care tools do;
  BEANS   - feed it a Poke Bean. Sun and Moon grow beans on Poke Pelago, which we don't have (yet): your bean jar
            fills back up to BEAN_JAR each day instead. A Pokemon gets full after FULL beans a day.
Every gain goes through src/pokemon/affection.py and its daily cap, like Amie's.
"""
import datetime
import random
import pygame

from src.states.amie import AmieState
from src.config import RED
from src.pokemon import affection
from src.ui import rpg, spot_stage
from src.ui.hearts import draw_hearts

BEAN_JAR = 10          # beans a day
FULL = 5               # beans one Pokemon eats a day
MOVES_PER_SPOT, MAX_SPOTS = 4, 5
PET_GAIN, CLEAN_GAIN, TREAT_GAIN, BEAN_GAIN = 4, 3, 5, 6
DIRT = (("dust", (150, 120, 90)), ("sand", (225, 200, 130)), ("splash", (110, 160, 220)))
TREAT = {"poison": "a dab of medicine", "toxic": "a dab of medicine", "burn": "a cool spray",
         "sleep": "a gentle hair dryer", "paralysis": "a little massage", "freeze": "a warm hair dryer"}
JAR_FLAG = "refresh_beans"   # {"day": iso, "left": n}


def spots(mon):
    """How many dirt spots it carries now."""
    used = int(mon.counters.get("attacks", 0) or 0) - int(mon.counters.get("clean_at", 0) or 0)
    return max(0, min(MAX_SPOTS, used // MOVES_PER_SPOT))


def wipe(mon):
    """One spot cleaned: what's left after."""
    n = spots(mon)
    if n:
        left = n - 1
        mon.counters["clean_at"] = int(mon.counters.get("attacks", 0) or 0) - left * MOVES_PER_SPOT
    return spots(mon)


def beans_left(story):
    jar = story.story_flags.get(JAR_FLAG) or {}
    today = datetime.date.today().isoformat()
    return int(jar.get("left", BEAN_JAR)) if jar.get("day") == today else BEAN_JAR


def _take_bean(story):
    story.story_flags[JAR_FLAG] = {"day": datetime.date.today().isoformat(), "left": beans_left(story) - 1}


def eaten_today(mon):
    today = datetime.date.today().isoformat()
    return int(mon.counters.get("beans", 0) or 0) if mon.counters.get("beans_day") == today else 0


def open_for(game, mon, back):
    game.change_state(RefreshState(game, back, mon))


class RefreshState(AmieState):
    accent, title = (64, 176, 170), "POKEMON REFRESH"

    def __init__(self, game, previous_state, mon=None):
        super().__init__(game, previous_state)
        self.pending = None
        self.mon = mon
        flags = self.story.story_flags
        if not flags.get("refresh_explained"):
            flags["refresh_explained"] = True
            self.pending = ["Pokemon Refresh! Look after your Pokemon after its battles.",
                            "Wipe off the dirt, treat what ails it, and share a Poke Bean.",
                            "The more you care for it, the more it will love you."]
        self._seed = random.random()
        self.place = spot_stage.Still(game, "ALOLA")   # (out in Alola's sun: Hau'oli Outskirts in 3D; no 3D: Amie's room)

    def loading(self):
        return self.place.spot is not None

    def leave(self):
        self.place.release()
        super().leave()

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        go = self.show_actions if self.mon is not None else self.show_party
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, go)
        else:
            go()

    def show_actions(self):
        self.phase = "WITH"
        self.dialogue_box.set_visibility(False)
        specs = [("PET", self.pet, (230, 120, 160))]
        if spots(self.mon):
            specs.append(("CLEAN", self.clean, (150, 120, 90)))
        if getattr(self.mon, "status", None):
            specs.append(("TREAT", self.treat, (90, 170, 120)))
        specs.append((f"BEANS ({beans_left(self.story)})", self.bean, (230, 170, 60)))
        specs.append(("LEAVE", self.leave, RED))
        self.set_buttons(self._row(specs, w=226))

    def _gain(self, n, line):
        name = self.mon.display_name.upper()
        before = affection.hearts(self.mon)
        got = affection.add(self.mon, n)
        lines = [line.format(n=name)] + (self._heart_lines(before) if got else [])
        self.say(lines, self.show_actions)

    def clean(self):
        kind = DIRT[(spots(self.mon) + int(self._seed * 3)) % 3][0]
        left = wipe(self.mon)
        self._gain(CLEAN_GAIN, "You wiped the " + kind + " off {n}!" + ("" if left else " It's spotless now."))

    def treat(self):
        st = str(self.mon.status or "").lower()
        tool = TREAT.get(st, "some care")
        self.mon.cure_status()
        self._gain(TREAT_GAIN, f"You used {tool}. {{n}} feels much better!")

    def bean(self):
        if beans_left(self.story) <= 0:
            self.say(["The bean jar is empty. It fills up again tomorrow."], self.show_actions)
            return
        if eaten_today(self.mon) >= FULL:
            self.say([f"{self.mon.display_name.upper()} is full! It can't eat another bean today."], self.show_actions)
            return
        _take_bean(self.story)
        today = datetime.date.today().isoformat()
        self.mon.counters["beans"], self.mon.counters["beans_day"] = eaten_today(self.mon) + 1, today
        self._gain(BEAN_GAIN, random.choice(("{n} munched the Poke Bean happily!", "{n} gobbled up the Poke Bean!")))

    def _draw_room(self, screen):
        r = self.room.inflate(-20, -20)
        pic = self.place.picture((r.w, r.h))
        if pic is None:
            return super()._draw_room(screen)
        rpg.gilded_frame(screen, self.room, self.accent)
        screen.blit(pic, pic.get_rect(center=r.center))
        pygame.draw.rect(screen, rpg.GOLD_DARK, r, 2)

    def _draw_mon(self, screen):
        super()._draw_mon(screen)
        r = self._mon_rect()
        rnd = random.Random(int(self._seed * 1e6))
        for k in range(spots(self.mon)):   # (the dirt on it: a smudge of little blots)
            kind, col = DIRT[(k + int(self._seed * 3)) % 3]
            x, y = rnd.randint(r.left + r.w // 4, r.right - r.w // 4), rnd.randint(r.top + r.h // 4, r.bottom - r.h // 5)
            lay = pygame.Surface((64, 64), pygame.SRCALPHA)
            for n in range(9):
                bx, by, br = 32 + rnd.randint(-17, 17), 32 + rnd.randint(-13, 13), rnd.randint(4, 11)
                pygame.draw.circle(lay, (*col, 215), (bx, by), br)
                if kind == "splash":
                    pygame.draw.circle(lay, (225, 240, 255, 230), (bx - br // 3, by - br // 3), max(1, br // 4))
            screen.blit(lay, (x - 32, y - 32))

    def _draw_info(self, screen):
        if self.mon is None:
            return super()._draw_info(screen)
        f, r, mon = self.game.assets.fonts, self.info, self.mon
        from src.ui.dialogue import wrap_text
        rpg.gilded_frame(screen, r, self.accent)
        rpg.ink_text(screen, mon.display_name.upper(), f["s_med"], r.centerx, r.y + 34, align="center")
        rpg.gold_text(screen, f"Lv{mon.level}", f["label"], r.centerx, r.y + 66, align="center", color=rpg.GOLD_LIGHT)
        rpg.divider(screen, r.x + 20, r.y + 88, r.w - 40, gem=self.accent)
        draw_hearts(screen, mon, r.centerx, r.y + 124, size=34)
        for k, ln in enumerate(wrap_text(f"{mon.display_name} {affection.mood(mon).strip('()').strip()}", f["caption"], r.w - 40)[:2]):
            rpg.ink_text(screen, ln, f["caption"], r.centerx, r.y + 160 + k * 24, align="center", color=rpg.INK_DIM)
        dirt, st = spots(mon), getattr(mon, "status", None)
        rows = [("COAT", "Spotless" if not dirt else f"{dirt} spot{'s' if dirt > 1 else ''}", (225, 200, 130) if dirt else (120, 210, 150)),
                ("HEALTH", str(st).title() if st else "Fine", (240, 130, 110) if st else (120, 210, 150)),
                ("BEANS", f"{eaten_today(mon)} / {FULL} today", rpg.INK)]
        for k, (word, says, col) in enumerate(rows):
            y = r.y + 214 + k * 54
            rpg.inset(screen, pygame.Rect(r.x + 20, y, r.w - 40, 46), fill=rpg.LEATHER_DARK, line=rpg.BRONZE)
            rpg.gold_text(screen, word, f["caption"], r.x + 34, y + 23, color=rpg.GOLD_LIGHT)
            rpg.ink_text(screen, says, f["caption"], r.right - 34, y + 23, align="right", color=col)
        rpg.gold_text(screen, "CARE TODAY", f["caption"], r.x + 24, r.bottom - 84, color=rpg.GOLD_LIGHT)
        rpg.meter(screen, (r.x + 24, r.bottom - 60, r.w - 48, 16), min(1, affection.gain_today(mon) / affection.DAILY_CAP), self.accent)
