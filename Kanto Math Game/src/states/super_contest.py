"""Hearthome's Contest Hall: Platinum's Super Contest (Sinnoh canon gap G8, 12-14). The rules are in
src/world/super_contest.py; this is the lobby and the stage. Other regions keep src/states/contest.py."""
import math
import pygame

from src.states.base import GameState
from src.ui.dialogue import ClassicDialogueBox
from src.ui.widgets import Button, MathBattleUI
from src.utils import Utils
from src.config import WHITE, BLACK, GOLD, GRAY, RED
from src.pokemon.contest import CATEGORY_COLOR, scarf_condition
from src.states.contest import draw_stage, draw_heart
from src.world import super_contest as sc

JUDGE_COLOR = ((230, 120, 170), (90, 150, 230), (240, 190, 60))


class SuperContestHallState(GameState):
    """The lobby: Johanna's welcome, then category, rank and Pokemon."""

    def __init__(self, game, previous_state, result=None):
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.box_rect = Utils.get_full_dialogue_rect(game)
        self.dialogue_box = ClassicDialogueBox(self.box_rect, [], game.assets.fonts["med"], visible=False)
        self.menu_buttons = []
        self.category = None
        self.pending_lines = self._welcome_lines() if result is None else result

    def _welcome_lines(self):
        flags = self.story.story_flags
        if not flags.get("sc_welcome"):
            flags["sc_welcome"] = True
            return ["Welcome to the Super Contest! I'm Johanna.",
                    "Three rounds in Platinum: Visual, Dance and Acting. Today the Judges look at condition, then Acting.",
                    "In Acting, pick a move and a Judge. A move that suits the contest raises that Judge's Voltage.",
                    "Fill the fifth star for a big bonus! And a Judge nobody else picked gives more hearts.",
                    "Every appeal needs a right answer. Good luck!"]
        return ["Welcome to the Super Contest!", "Would you like to enter today?"]

    # -- menus ----------------------------------------------------------
    def _clear_menu(self):
        for btn in self.menu_buttons:
            if btn in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(btn)
        self.menu_buttons = []

    def _add_buttons(self, specs, width=220):
        self._clear_menu()
        per_row = 5
        rows = [specs[i:i + per_row] for i in range(0, len(specs), per_row)]
        for r, row in enumerate(rows):
            total = len(row) * (width + 16) - 16
            x = self.game.width // 2 - total // 2
            for i, (text, cb, color) in enumerate(row):
                btn = Button((x + i * (width + 16), self.box_rect.top + 30 + r * 80, width, 64), text,
                             self.game.assets.fonts["caption"], cb, autosize=False, bg_color=color or (60, 90, 200))
                self.menu_buttons.append(btn)
                self.game.ui_manager.add_element(btn)

    def show_main_menu(self):
        self.dialogue_box.set_visibility(False)
        self._add_buttons([("ENTER", self.choose_category, None), ("LEAVE", self.leave, RED)])

    def choose_category(self):
        specs = [(c, (lambda c=c: self.choose_rank(c)), CATEGORY_COLOR[c]) for c in sc.CATEGORIES]
        self._add_buttons(specs + [("BACK", self.show_main_menu, GRAY)], width=190)

    def choose_rank(self, category):
        self.category = category
        specs = []
        for rank in sc.RANKS:
            ok = sc.rank_open(self.story, category, rank)
            won = self.story.story_flags.get(sc.won_flag(category, rank))
            label = rank + (" ★" if won else "") if ok else f"{rank} (locked)"
            specs.append((label, (lambda r=rank: self.choose_pokemon(r)) if ok else (lambda: None),
                          CATEGORY_COLOR[category] if ok else GRAY))
        self._add_buttons(specs + [("BACK", self.choose_category, GRAY)], width=200)

    def choose_pokemon(self, rank):
        from src.states.systems import PokemonPartyMenuState
        from src.pokemon import moves as moves_mod
        self._clear_menu()
        category = self.category

        def picked(index):
            team = self.story.player_team
            if index >= len(team):
                return
            mon = team[index]
            mv = [] if getattr(mon, "is_egg", False) else list(moves_mod.ensure_moves(self.game, mon) or [])
            if not sc.can_enter(mv):
                self.game.change_state(self)
                self._say(["A Pokemon needs at least two moves to act on stage."])
                return
            self.game.change_state(SuperContestState(self.game, self, mon, mv, category, rank))

        self.game.change_state(PokemonPartyMenuState(self.game, previous_state=self, context="use_item",
                                                     on_select=picked, on_cancel=lambda: self.game.change_state(self)))

    def leave(self):
        self._clear_menu()
        self.game.change_state(self.previous_state)

    def _say(self, lines):
        self._clear_menu()
        self.dialogue_box.reset(lines)
        self.dialogue_box.callback = self.show_main_menu

    def start(self):
        if self.dialogue_box not in self.game.ui_manager.elements:
            self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending_lines:
            lines, self.pending_lines = self.pending_lines, None
            self._say(lines)
        elif not self.dialogue_box.visible:
            self.show_main_menu()

    def handle_events(self, events):
        pass

    def update(self):
        self.dialogue_box.update()

    def draw(self):
        draw_stage(self.game.screen, self.game.width, self.box_rect.top)
        Utils.draw_text_outline(self.game.screen, "SUPER CONTEST", self.game.assets.fonts["big"], GOLD,
                                self.game.width // 2, 70)
        if not self.dialogue_box.visible:
            Utils.draw_textbox(self.game.screen, *self.box_rect)
        self.game.ui_manager.draw(self.game.screen)


class SuperContestState(GameState):
    def __init__(self, game, hall, mon, moves, category, rank, rng=None):
        super().__init__(game)
        self.hall, self.category, self.rank = hall, category, rank
        self.story = game.story_manager
        self.box_rect = Utils.get_full_dialogue_rect(game)
        self.dialogue_box = ClassicDialogueBox(self.box_rect, [], game.assets.fonts["med"], visible=False)
        self.buttons, self.math_ui = [], None
        self.started = False
        self.phase = "INTRO"
        self.player = sc.Entry(game.player_name or "YOU", mon, moves, scarf_condition(mon, category), True)
        rivals = sc.make_rivals(game, category, rank, rng)
        self.contest = sc.Contest(category, rank, [self.player] + rivals, rng)
        self.icons = {}
        for e in self.contest.entries:
            img = getattr(e.mon, "image", None)
            self.icons[e] = pygame.transform.smoothscale(img, (96, 96)) if img else None
        self.last_hearts = {}

    # -- flow -----------------------------------------------------------
    def say(self, lines, then):
        self._clear_buttons()
        self.dialogue_box.reset(lines)
        self.dialogue_box.callback = then

    def intro(self):
        lines = [f"The {self.rank.title()} Rank {self.category.title()} Super Contest begins!"]
        for e in self.contest.entries:
            lines.append(f"{'And you' if e.is_player else e.name}: {e.mon_name()}!")
        lines.append(f"Visual round! The Judges look at each Pokemon's {self.category.title()} condition.")
        self.contest.visual_round()
        best = max(self.contest.entries, key=lambda e: e.visual)
        lines.append(f"{best.mon_name()} looks the finest!" if best.visual else "Nobody has been fed many treats...")
        lines.append("Now the Acting round! Four performances each.")
        self.say(lines, self.next_turn)

    def next_turn(self):
        if self.contest.turn >= sc.TURNS:
            self.results()
            return
        self.picks, self.taken = [], []
        self._rivals_until_player()

    def _rivals_until_player(self):
        """Rivals ahead of you in the order pick; then it's your choice."""
        order = self.contest.order
        while len(self.picks) < len(order) and not order[len(self.picks)].is_player:
            e = order[len(self.picks)]
            move, judge, ok = self.contest.rival_pick(e, self.taken)
            self.picks.append((e, move, judge, ok))
            self.taken.append(judge)
        if len(self.picks) < len(order):
            self.show_moves()
        else:
            self.perform()

    def show_moves(self):
        self.phase = "MOVE"
        self.dialogue_box.set_visibility(False)
        self._clear_buttons()
        w, h, gap = 360, 64, 12
        x0 = self.game.width // 2 - (2 * w + 20) // 2
        y0 = self.box_rect.top + 14
        for i, move in enumerate(self.player.moves):
            cat, eff, base, _ = sc.move_info(move)
            ok = self.player.usable(move)
            label = f"{move.replace('-', ' ')}  {cat.title()} {'♥' * base}"
            self._button((x0 + (i % 2) * (w + 20), y0 + (i // 2) * (h + gap), w, h), label,
                         (lambda m=move: self.pick_move(m)) if ok else (lambda: None),
                         CATEGORY_COLOR[cat] if ok else GRAY)

    def pick_move(self, move):
        self.move = move
        self.phase = "JUDGE"
        self._clear_buttons()
        w = 240
        x0 = self.game.width // 2 - (3 * w + 40) // 2
        for j, name in enumerate(sc.JUDGES):
            n = self.taken.count(j)
            self._button((x0 + j * (w + 20), self.box_rect.top + 30, w, 64), f"{name} ({n})" if n else name,
                         lambda j=j: self.pick_judge(j), JUDGE_COLOR[j])
        self._button((x0, self.box_rect.top + 110, w, 50), "BACK", self.show_moves, GRAY)

    def pick_judge(self, judge):
        self.judge = judge
        self._clear_buttons()
        self.phase = "MATH"
        play = self.game.states["play"]
        self.problem, self.answer, self.options = play.generate_math_set(0, num_options=4)
        if self.math_ui and self.math_ui in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.math_ui)
        self.math_ui = MathBattleUI(self.game, self.problem, self.options, self.on_answer)
        self.game.ui_manager.add_element(self.math_ui)

    def on_answer(self, index):
        self.math_ui.set_visibility(False)
        self.player_pick(self.options[index] == self.answer)

    def player_pick(self, correct):
        self.picks.append((self.player, self.move, self.judge, correct))
        self.taken.append(self.judge)
        self._rivals_until_player()

    def perform(self):
        self.phase = "ACT"
        lines = []
        for e, move, judge, ok in self.picks:
            who = "" if e.is_player else f"{e.name}'s "
            lines.append(f"{who}{e.mon_name()} performed {move.replace('-', ' ').title()} for {sc.JUDGES[judge]}!")
        acts, hearts = self.contest.play_turn(self.picks)
        self.last_hearts = hearts
        lines += acts
        mine = hearts.get(self.player, 0)
        lines.append(f"Turn {self.contest.turn}: {self.player.mon_name()} earned {mine} heart{'s' if mine != 1 else ''}!")
        self.say(lines, self.next_turn)

    def results(self):
        self.phase = "RESULTS"
        rows = self.contest.results()
        lines = ["The results are in!"]
        for place, (e, v, a, t) in reversed(list(enumerate(rows, start=1))):
            lines.append(f"#{place}: {e.mon_name()} - Visual {v}, Acting {a}, total {t}")
        won = rows[0][0] is self.player
        from src.world import feats as _feats
        _feats.note(self.story, "contests")
        if won:
            _feats.note(self.story, "contest_wins")
            lines += self.rewards()
        else:
            place = [r[0] for r in rows].index(self.player) + 1
            lines += [f"{self.player.mon_name()} placed #{place}.", "Poffins raise condition. Try again!"]
        self.say(lines, self.finish)

    def rewards(self):
        flags, mon = self.story.story_flags, self.player.mon
        lines = [f"{self.player.name} and {self.player.mon_name()} win!"]
        rib = sc.ribbon_id(self.category, self.rank)
        ribbons = getattr(mon, "ribbons", None)
        if ribbons is not None and rib not in ribbons:
            ribbons.append(rib)
            lines.append(f"{self.player.mon_name()} received the {sc.ribbon_name(self.category, self.rank)}!")
        key = sc.won_flag(self.category, self.rank)
        first = not flags.get(key)
        flags[key] = True
        if first and self.rank != "MASTER":
            nxt = sc.RANKS[sc.RANKS.index(self.rank) + 1]
            lines.append(f"{nxt.title()} Rank {self.category.title()} is now open!")
        return lines

    def finish(self):
        self._clear_buttons()
        self.game.data.save()
        self.game.change_state(SuperContestHallState(self.game, self.hall.previous_state, result=[]))

    # -- helpers --------------------------------------------------------
    def _button(self, rect, text, cb, color):
        btn = Button(rect, text, self.game.assets.fonts["caption"], cb, autosize=False, bg_color=color)
        self.buttons.append(btn)
        self.game.ui_manager.add_element(btn)

    def _clear_buttons(self):
        for btn in self.buttons:
            if btn in self.game.ui_manager.elements:
                self.game.ui_manager.elements.remove(btn)
        self.buttons = []

    # -- state ----------------------------------------------------------
    def start(self):
        if self.dialogue_box not in self.game.ui_manager.elements:
            self.game.ui_manager.add_element(self.dialogue_box)
        if not self.started:
            self.started = True
            self.intro()

    def handle_events(self, events):
        pass

    def update(self):
        self.dialogue_box.update()

    def draw(self):
        screen, W = self.game.screen, self.game.width
        draw_stage(screen, W, self.box_rect.top, CATEGORY_COLOR[self.category])
        font, small = self.game.assets.fonts["caption"], self.game.assets.fonts["label"]
        from src.ui import theme
        # The three Judges and their Voltage.
        jw = 300
        jx = W // 2 - (3 * jw + 40) // 2
        for j, name in enumerate(sc.JUDGES):
            rect = pygame.Rect(jx + j * (jw + 20), 30, jw, 70)
            theme.card(screen, rect, accent=JUDGE_COLOR[j])
            theme.shadow_text(screen, name, font, rect.x + 12, rect.y + 8, color=JUDGE_COLOR[j])
            for k in range(sc.VOLTAGE_MAX):
                cx, cy = rect.x + 24 + k * 34, rect.y + 50
                on = k < self.contest.voltage[j]
                pts = [(cx + 11 * math.cos(a) * (1 if i % 2 == 0 else 0.45), cy + 11 * math.sin(a) * (1 if i % 2 == 0 else 0.45))
                       for i, a in enumerate(-math.pi / 2 + n * math.pi / 5 for n in range(10))]
                pygame.draw.polygon(screen, GOLD if on else (70, 60, 80), pts)
                pygame.draw.polygon(screen, BLACK, pts, 1)
        # The four contestants, in this turn's order.
        order = self.contest.order or self.contest.entries
        cw, gap = 270, 16
        x0 = W // 2 - (4 * cw + 3 * gap) // 2
        for i, e in enumerate(order):
            rect = pygame.Rect(x0 + i * (cw + gap), 120, cw, 150)
            theme.card(screen, rect, selected=e.is_player, accent=theme.BAG)
            if self.icons.get(e):
                screen.blit(self.icons[e], (rect.x + 6, rect.y + 30))
            theme.shadow_text(screen, e.name, font, rect.x + 12, rect.y + 8,
                              color=(170, 120, 20) if e.is_player else theme.TEXT)
            theme.shadow_text(screen, e.mon_name(), font, rect.x + 108, rect.y + 44)
            draw_heart(screen, rect.x + 108, rect.y + 80, 24)
            theme.shadow_text(screen, str(e.acting), small, rect.x + 142, rect.y + 74, color=(214, 70, 110))
            got = self.last_hearts.get(e)
            if got:
                theme.shadow_text(screen, f"+{got}", small, rect.x + 108, rect.y + 112, color=(170, 120, 20))
        label = f"{self.rank} RANK {self.category}  -  ACTING {min(self.contest.turn + (self.phase != 'ACT'), sc.TURNS)}/{sc.TURNS}"
        Utils.draw_text_outline(screen, label, font, WHITE, W // 2, 296)
        if self.phase == "MOVE":
            Utils.draw_text_outline(screen, "Pick a move", font, GOLD, W // 2, self.box_rect.top - 24)
        elif self.phase == "JUDGE":
            _, _, _, text = sc.move_info(self.move)
            Utils.draw_text_outline(screen, f"{self.move.replace('-', ' ')}: {text}  Now pick a Judge.", small, GOLD,
                                    W // 2, self.box_rect.top - 24)
        mon = self.player.mon
        img = getattr(mon, "image", None)
        if img:
            big = pygame.transform.smoothscale(img, (200, 200))
            bob = int(6 * math.sin(pygame.time.get_ticks() / 300))
            screen.blit(big, big.get_rect(midbottom=(W // 2, self.box_rect.top - 40 + bob)))
        if not self.dialogue_box.visible and self.phase != "MATH":
            Utils.draw_textbox(screen, *self.box_rect)
        self.game.ui_manager.draw(screen)
