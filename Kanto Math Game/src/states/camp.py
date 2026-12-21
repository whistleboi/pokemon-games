# [REF-0075: Galar camping and curry]
"""
Galar camping: SET UP CAMP on a Galar route or in the Wild Area.
  REST        heals the whole party and cures status (once per day at each spot)
  COOK CURRY  up to 3 berries go in the pot, then Shield's three stages (12-20: no
              math): fan the flames, stir, put your heart into it. The
              curry's class (Koffing to Charizard) sets the bonus: every class heals
              and cures, better ones also give XP and a little affection.
"""
import datetime
import math
import pygame

from src.states.poffin import _MenuState, _button_row
from src.ui import cook_games, rpg, show_art
from src.utils import Utils
from src.config import WHITE, RED, GREEN, GRAY
from src.pokemon.poffin import BERRIES, berry_name
from src.pokemon import moves as movelib, affection, items
from src.world import levels

STAGES = ("Fan the Flames!", "Give It a Good Stirring!", "Put Your Heart into It!")
STAGE_HOW = ("Press again and again! Keep the fire in the green.",
             "Drag in circles, or hold an arrow key. Keep it in the green.", "Press as the ring meets the heart!")
STIR_BAND, STIR_MS = (0.6, 1.6), 6000
MAX_BERRIES = 3
# (name, points needed, share of a level in XP, affection)
CURRY_CLASSES = (("Koffing", 0, 0.0, 0), ("Wobbuffet", 2, 0.25, 2), ("Milcery", 4, 0.5, 4),
                 ("Copperajah", 6, 0.75, 6), ("Charizard", 8, 1.0, 10))


def curry_class(points):
    return [c for c in CURRY_CLASSES if points >= c[1]][-1]


class CampState(_MenuState):
    scenery = None
    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.area = self.story.current_area_key
        self.phase = "MENU"
        self.berries = []
        self.selected = []

    def _today(self):
        return datetime.date.today().isoformat()

    def _used(self, what):
        return self.story.story_flags.get(f"camp_{what}_{self.area}") == self._today()

    def _mark(self, what):
        self.story.story_flags[f"camp_{what}_{self.area}"] = self._today()

    def show_menu(self):
        self.phase = "MENU"
        self.dialogue_box.set_visibility(False)
        self.set_buttons(_button_row(self.game, [
            ("REST", self.rest, GRAY if self._used("rest") else (70, 150, 90), None),
            ("COOK CURRY", self.show_berries, GRAY if self._used("curry") else (210, 120, 40), None),
            ("PACK UP", self.leave, RED, None)], self.box_rect.top + 45, width=230))

    def _heal_all(self):
        for p in self.story.player_team:
            if p:
                p.heal_full()

    # -- rest ----------------------------------------------------------------
    def rest(self):
        if self._used("rest"):
            self.say(["Your team already rested at this camp today.", "Try cooking some curry!"], self.show_menu)
            return
        self._mark("rest")
        self._heal_all()
        if self.game.assets.heal_sfx:
            self.game.assets.heal_sfx.play()
        self.say(["You rested by the campfire with your Pokemon...",
                  "Your team is fully healed and refreshed!"], self.show_menu)

    # -- curry ---------------------------------------------------------------
    def owned_berries(self):
        return [b for b in BERRIES if self.story.inventory.get(b, 0) > 0]

    def show_berries(self):
        if self._used("curry"):
            self.say(["You already cooked curry at this camp today."], self.show_menu)
            return
        self.phase = "BERRIES"
        self.dialogue_box.set_visibility(False)
        specs = []
        for b in self.owned_berries()[:8]:
            mark = "> " if b in self.selected else ""
            specs.append((f"{mark}{berry_name(b)} x{self.story.inventory[b]}", (lambda b=b: self.toggle(b)),
                          (170, 90, 60), self.icon(b)))
        buttons = _button_row(self.game, specs, self.box_rect.top + 14, width=270, height=56)
        buttons += _button_row(self.game, [("COOK!", self.begin, GREEN, None), ("BACK", self.show_menu, RED, None)],
                               self.box_rect.top - 76, width=200, height=56)
        self.set_buttons(buttons)

    def toggle(self, berry):
        if berry in self.selected:
            self.selected.remove(berry)
        elif len(self.selected) < MAX_BERRIES:
            self.selected.append(berry)
        self.show_berries()

    def begin(self):
        inv = self.story.inventory
        for b in self.selected:
            inv[b] -= 1
            if inv[b] <= 0:
                del inv[b]
        self.berries, self.selected = list(self.selected), []
        self._mark("curry")
        self.stir = self.good = self.quick = 0
        self.phase = "COOK"
        added = (", ".join(berry_name(b) for b in self.berries) + " went into the pot!") if self.berries \
            else "No berries... it'll be a plain curry."
        self.say([added], self.cook_stage)

    def cook_stage(self):
        """Shield's next stage: fan, stir or heart."""
        self.phase = "STIR"
        self.spoon = cook_games.Spoon((self.game.width // 2, self.box_rect.top // 2 + 40))
        self.play_game((cook_games.FanGame, lambda: cook_games.StirGame(self.spoon, STIR_BAND, STIR_MS), cook_games.HeartGame)[self.stir](),
                  self.cooked)

    def cooked(self):
        g = self.game_on
        grade = g.grade()
        self.good += grade > 0
        self.quick += grade == 2
        msg = ("Perfect! It smells amazing!" if grade == 2 else "Nice! It's coming along." if grade else
               ("The fire got away from you...", "The curry splattered a bit!" if self.stir == 1 and g.spilled() else
                "The bottom scorched a little...", "Your heart wasn't quite in it...")[self.stir])
        self.phase = "COOK"
        self.stir += 1
        self.say([msg], self.finish if self.stir >= len(STAGES) else self.cook_stage)

    def draw_cooking(self, screen):
        """The stage being played, over the camp."""
        f, g, k = self.game.assets.fonts, self.game_on, self.stir
        cx = self.game.width // 2
        rpg.ribbon(screen, cx, 84, STAGES[k], f["button"], (210, 120, 40), min_w=460)
        bar = self.box_rect.inflate(-32, -20)
        rpg.gilded_frame(screen, bar, (210, 120, 40))
        rpg.ink_text(screen, STAGE_HOW[k], f["label"], bar.centerx, bar.y + 36, align="center")
        if k < 2:
            g.draw_bar(screen, pygame.Rect(bar.x + 32, bar.y + 76, bar.w - 64, 38))
        else:
            g.draw(screen, (cx, self.box_rect.top // 2 + 60), show_art.pic(self.game, "contest/heart", 4))
        if k == 1:
            cook_games.draw_way(self.game, screen, self.spoon.center, 1, 3)
            a = self.spoon.angle
            pygame.draw.circle(screen, rpg.GOLD_LIGHT, (int(self.spoon.center[0] + 128 * math.cos(a)), int(self.spoon.center[1] + 128 * math.sin(a))), 14)

    def finish(self):
        name, _, share, love = curry_class(self.good + self.quick + len(self.berries))
        lines = [f"Your curry is ready... it's {name} Class!"]
        if name == "Koffing":
            lines.append("It's... edible. Your Pokemon ate it anyway. They're healed, at least!")
        else:
            lines.append("Everyone dug in! Your team is fully healed.")
        cap = levels.xp_cap(self.story)
        for p in self.story.player_team:
            if not p:
                continue
            items.friend_gain(p, 1)
            if love:
                affection.add(p, love, daily=False)
            if share and p.level < cap:
                old = p.level
                if p.gain_xp(math.ceil(p.xp_to_next * share), cap):
                    lines.append(f"{p.display_name.upper()} grew to Lv {p.level}!")
                    lines.extend(movelib.learn_new_moves(self.game, p, old))
        self._heal_all()  # after any level-ups, so the new max HP is full too
        if share:
            lines.append("Your Pokemon gained experience from the hearty meal!")
        if name == "Charizard":
            lines.append("A Charizard Class curry! You're a true curry master!")
            self.story.story_flags["made_charizard_curry"] = True
        self.game.data.save()
        self.say(lines, self.show_menu)

    def leave(self):
        self.set_buttons([])
        if hasattr(self.previous_state, "is_resuming"):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        self.say(["You set up camp. Your Pokemon gather around the tent!"], self.show_menu)

    def draw(self):
        screen = self.game.screen
        top = self.box_rect.top
        w = self.game.width
        if self.scenery is None:   # (the route's own battle scenery, by the time of day)
            bg = self.game.assets.get_random_battle_background("outdoor", self.story.current_area_key or "")
            self.scenery = pygame.transform.smoothscale(bg, (w, top)) if bg else pygame.Surface((w, top))
            if not bg:
                self.scenery.fill((50, 95, 55))
        screen.blit(self.scenery, (0, 0))
        # Shield's own tent, fire and pot (kanto_handoff/unova_map_tools/camp_art.py)
        ground = top - 60
        show_art.blit(screen, show_art.pic(self.game, "camp/tent"), midbottom=(int(w * 0.2), ground))
        fx = w // 2
        glow = pygame.Surface((240, 110), pygame.SRCALPHA)
        flick = int(26 * math.sin(pygame.time.get_ticks() / 110))
        pygame.draw.ellipse(glow, (255, 150, 40, 90 + flick), glow.get_rect())
        pygame.draw.ellipse(glow, (255, 210, 90, 100 + flick), glow.get_rect().inflate(-90, -44))
        screen.blit(glow, glow.get_rect(center=(fx, ground - 34)))
        show_art.blit(screen, show_art.pic(self.game, "camp/fire"), midbottom=(fx, ground))
        if self.phase in ("COOK", "STIR"):
            show_art.blit(screen, show_art.pic(self.game, "camp/pot", 2), midbottom=(fx, ground + 6))
        # The party around the fire
        team = [p for p in self.story.player_team if p and p.image]
        for i, p in enumerate(team):
            img = pygame.transform.scale(p.image, (120, 120))
            x = int(w * 0.62) + (i % 3) * 120
            y = ground - 210 + (i // 3) * 100 + int(4 * math.sin(pygame.time.get_ticks() / 300 + i))
            screen.blit(img, (x, y))
        cx = w // 2
        rpg.ribbon(screen, cx, 14, "CAMP", self.game.assets.fonts["button"], (70, 150, 90))
        if self.phase == "BERRIES":
            msg = f"Add up to {MAX_BERRIES} berries (or none), then COOK!"
            Utils.draw_text_outline(screen, msg, self.game.assets.fonts["label"], WHITE, cx, 100)
        if self.game_on:
            self.draw_cooking(screen)
        if not self.dialogue_box.visible and self.phase != "STIR":
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
