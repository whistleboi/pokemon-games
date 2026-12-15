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
from src.states.poffin import _button_row
from src.utils import Utils
from src.config import WHITE, GOLD, RED
from src.pokemon import affection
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
        specs = [("PET", self.pet, (230, 120, 160), None)]
        if spots(self.mon):
            specs.append(("CLEAN", self.clean, (150, 120, 90), None))
        if getattr(self.mon, "status", None):
            specs.append(("TREAT", self.treat, (90, 170, 120), None))
        specs.append((f"BEANS ({beans_left(self.story)})", self.bean, (230, 170, 60), None))
        specs.append(("LEAVE", self.leave, RED, None))
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=200))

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

    def draw(self):
        screen = self.game.screen
        top = self.box_rect.top
        screen.fill((200, 236, 230))
        pygame.draw.rect(screen, (170, 215, 205), (0, int(top * 0.7), self.game.width, top))
        cx = self.game.width // 2
        Utils.draw_text_outline(screen, "POKEMON REFRESH", self.game.assets.fonts["big"], GOLD, cx, 60)
        font = self.game.assets.fonts["label"]
        if self.mon is None:
            Utils.draw_text_outline(screen, "Who would you like to look after?", font, WHITE, cx, 110)
        else:
            img = self.mon.image
            if img:
                h = int(top * 0.5)
                img = pygame.transform.scale(img, (int(img.get_width() * h / img.get_height()), h))
                r = img.get_rect(midbottom=(cx, int(top * 0.78)))
                screen.blit(img, r)
                rnd = random.Random(int(self._seed * 1e6))
                for k in range(spots(self.mon)):
                    col = DIRT[(k + int(self._seed * 3)) % 3][1]
                    x, y = rnd.randint(r.left + r.w // 5, r.right - r.w // 5), rnd.randint(r.top + r.h // 4, r.bottom - r.h // 6)
                    pygame.draw.circle(screen, col, (x, y), 14)
                    pygame.draw.circle(screen, (90, 70, 50), (x, y), 14, 2)
            st = getattr(self.mon, "status", None)
            label = f"{self.mon.display_name.upper()} {affection.mood(self.mon)}" + (f"  [{str(st).upper()}]" if st else "")
            Utils.draw_text_outline(screen, label, font, WHITE, cx, 110)
            draw_hearts(screen, self.mon, cx, int(top * 0.86))
        if not self.dialogue_box.visible:
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
