"""Super Training (12-13): pick a Pokemon, see its base points, play a stat's regimen as timed math, or use a training
bag. The rules are in src/pokemon/super_training.py; opened from the MENU (TRAINING) in every region."""
import math
import pygame

from src.states.poffin import _MenuState, _button_row
from src.ui.widgets import MathBattleUI
from src.utils import Utils
from src.config import WHITE, BLACK, GOLD, RED, GREEN
from src.pokemon import super_training as st

STAT_COLOR = {"HP": (110, 200, 90), "ATTACK": (240, 150, 60), "DEFENSE": (240, 210, 70), "SPATK": (90, 170, 240),
              "SPDEF": (150, 210, 110), "SPEED": (240, 110, 170)}


class SuperTrainingState(_MenuState):
    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.mon = None
        self.phase = "PICK"
        self.math_ui = None
        self.pending = None
        flags = self.story.story_flags
        if not flags.get("st_explained"):
            flags["st_explained"] = True
            self.pending = ["Welcome to Super Training!",
                            "Pick a stat's regimen and answer the problems in time to raise its base points.",
                            "Clear level 1 to open level 2, and level 2 to open level 3. Training bags may drop too!"]

    # -- choosing ------------------------------------------------------------
    def show_party(self):
        self.phase, self.mon = "PICK", None
        self.dialogue_box.set_visibility(False)
        team = [p for p in self.story.player_team if p is not None and not getattr(p, "is_egg", False)]
        specs = [(f"{p.display_name.upper()}  Lv{p.level}", (lambda p=p: self.pick(p)), (70, 120, 200), None) for p in team]
        buttons = _button_row(self.game, specs, 150, width=270, height=60, per_row=3)
        buttons += _button_row(self.game, [("LEAVE", self.leave, RED, None)], self.box_rect.top + 45, width=200)
        self.set_buttons(buttons)

    def pick(self, mon):
        self.mon = mon
        self.show_actions()

    def show_actions(self):
        self.phase = "WITH"
        self.dialogue_box.set_visibility(False)
        specs = [(st.LABEL[s].upper(), (lambda s=s: self.show_levels(s)), STAT_COLOR[s], None) for s in st.STATS]
        buttons = _button_row(self.game, specs, self.box_rect.top - 150, width=150, height=54, per_row=6)
        n = sum(st.bags(self.story).values())
        buttons += _button_row(self.game, [(f"BAGS ({n})", self.show_bags, (150, 110, 60), None),
                                           ("OTHER POKEMON", self.show_party, (120, 100, 160), None),
                                           ("LEAVE", self.leave, RED, None)], self.box_rect.top + 45, width=230)
        self.set_buttons(buttons)

    def show_levels(self, stat):
        if st.full(self.mon, stat):
            self.say([f"{self.mon.display_name.upper()}'s {st.LABEL[stat]} can't grow any more."], self.show_actions)
            return
        self.phase, self.stat = "LEVEL", stat
        specs = [(f"LEVEL {lv}  (+{st.LEVELS[lv]['gain']})", (lambda lv=lv: self.begin(lv)), STAT_COLOR[stat], None)
                 for lv in st.open_levels(self.story, stat)]
        specs.append(("BACK", self.show_actions, (110, 110, 130), None))
        self.set_buttons(_button_row(self.game, specs, self.box_rect.top + 45, width=230))

    # -- a regimen -------------------------------------------------------------
    def begin(self, level):
        self.level, self.asked, self.right = level, 0, 0
        spec = st.LEVELS[level]
        self.say([f"{st.LABEL[self.stat]} regimen, level {level}!",
                  f"{spec['problems']} problems, {spec['ms'] // 1000} seconds each. Get {spec['need']} right to clear it!"],
                 self.ask)

    def ask(self):
        self.dialogue_box.set_visibility(False)
        self.set_buttons([])
        self.problem, self.answer, self.options = self.game.math.generate(self.story.get_math_level(), num_options=4)
        if self.math_ui and self.math_ui in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.math_ui)
        self.math_ui = MathBattleUI(self.game, self.problem, self.options, self.on_answer)
        self.game.ui_manager.add_element(self.math_ui)
        self.asked_at = pygame.time.get_ticks()
        self.phase = "PLAY"

    def time_left(self):
        return max(0, st.LEVELS[self.level]["ms"] - (pygame.time.get_ticks() - self.asked_at))

    def on_answer(self, index):
        if self.phase != "PLAY":
            return
        late = pygame.time.get_ticks() - self.asked_at > st.LEVELS[self.level]["ms"]
        ok = self.options[index] == self.answer and not late
        self.right += 1 if ok else 0
        self._next("A goal!" if ok else ("Too slow!" if late else "Missed!"))

    def _next(self, msg):
        if self.math_ui:
            self.math_ui.set_visibility(False)
        self.phase = "WAIT"
        self.asked += 1
        if self.asked < st.LEVELS[self.level]["problems"]:
            self.say([msg], self.ask)
            return
        won, got, bag = st.finish(self.story, self.mon, self.stat, self.level, self.right)
        name = self.mon.display_name.upper()
        if not won:
            lines = [msg, f"{self.right} right - not quite! Try the regimen again."]
        else:
            lines = [msg, f"Regimen cleared! {name}'s {st.LABEL[self.stat]} +{got} base points."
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
        specs = [(f"{st.bag_name(k).upper()} x{n}", (lambda k=k: self.use_bag(k)), (150, 110, 60), None)
                 for k, n in sorted(have.items())]
        specs.append(("BACK", self.show_actions, (110, 110, 130), None))
        self.set_buttons(_button_row(self.game, specs, 160, width=270, height=56, per_row=3))

    def use_bag(self, key):
        ok, line = st.use_bag(self.story, self.mon, key)
        self.say([line], self.show_actions)

    # -- the rest -------------------------------------------------------------
    def leave(self):
        self.set_buttons([])
        if self.math_ui and self.math_ui in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.math_ui)
        self.game.change_state(self.previous_state)

    def update(self):
        super().update()
        if self.phase == "PLAY" and self.time_left() <= 0:
            self._next("Too slow!")

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, self.show_party)
        else:
            self.show_party()

    def _chart(self, screen, rect):
        """Its base points: a bar a stat (of 252), and the total (of 510)."""
        from src.pokemon import items as itemlib
        font = self.game.assets.fonts["label"]
        evs = getattr(self.mon, "evs", None) or {}
        row = rect.h // 7
        mid = row // 2 - font.get_height() // 2   # (left / right text is placed by its top)
        for i, s in enumerate(st.STATS):
            y = rect.y + i * row
            Utils.draw_text_outline(screen, st.LABEL[s], font, WHITE, rect.x, y + mid, align="left")
            bar = pygame.Rect(rect.x + 150, y + row // 2 - 9, rect.w - 230, 18)
            pygame.draw.rect(screen, BLACK, bar, border_radius=7)
            fill = bar.copy()
            fill.width = int(bar.width * min(1, int(evs.get(s, 0)) / itemlib.EV_STAT_CAP))
            if fill.width:
                pygame.draw.rect(screen, STAT_COLOR[s], fill, border_radius=7)
            Utils.draw_text_outline(screen, str(int(evs.get(s, 0))), font, WHITE, rect.right, y + mid, align="right")
        total = sum(int(v) for v in evs.values())
        Utils.draw_text_outline(screen, f"Base points {total} / {itemlib.EV_TOTAL}", font, GOLD, rect.x,
                                rect.y + 6 * row + mid, align="left")

    def draw(self):
        screen = self.game.screen
        top = self.box_rect.top
        screen.fill((26, 52, 92))
        pygame.draw.rect(screen, (40, 120, 70), (0, int(top * 0.62), self.game.width, top))   # (the pitch)
        for x in range(0, self.game.width, 120):
            pygame.draw.line(screen, (60, 150, 90), (x, int(top * 0.62)), (x - 80, top), 3)
        cx = self.game.width // 2
        Utils.draw_text_outline(screen, "SUPER TRAINING", self.game.assets.fonts["big"], GOLD, cx, 50)
        font = self.game.assets.fonts["label"]
        if self.mon is None:
            Utils.draw_text_outline(screen, "Who's training today?", font, WHITE, cx, 104)
        else:
            img = self.mon.image
            if img:
                h = int(top * 0.42)
                bob = int(5 * math.sin(pygame.time.get_ticks() / 220))
                img = pygame.transform.scale(img, (int(img.get_width() * h / img.get_height()), h))
                screen.blit(img, img.get_rect(midbottom=(self.game.width // 4, int(top * 0.62) + bob)))
            if self.phase in ("WITH", "LEVEL", "BAGS"):
                self._chart(screen, pygame.Rect(self.game.width // 2 - 40, 100, self.game.width // 2 - 20, int(top * 0.52)))
            if self.phase == "PLAY":
                spec = st.LEVELS[self.level]
                Utils.draw_text_outline(screen, f"{st.LABEL[self.stat]} Lv{self.level}  -  {self.asked + 1} / {spec['problems']}"
                                        f"   goals {self.right}", font, WHITE, cx, 104)
                ratio = self.time_left() / spec["ms"]
                bar = pygame.Rect(cx - 250, 140, 500, 20)
                pygame.draw.rect(screen, BLACK, bar, border_radius=8)
                fill = bar.copy()
                fill.width = int(bar.width * ratio)
                pygame.draw.rect(screen, GREEN if ratio > 0.5 else GOLD if ratio > 0.25 else RED, fill, border_radius=8)
        if not self.dialogue_box.visible and self.phase != "PLAY":
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
