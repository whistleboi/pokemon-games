"""Hearthome's Contest Hall: Platinum's Super Contest (Sinnoh canon gap G8, 12-14). The rules are in
src/world/super_contest.py; this is the lobby and the stage. Other regions keep src/states/contest.py."""
import math
import pygame

from src.states.base import GameState
from src.ui.dialogue import ClassicDialogueBox
from src.ui import rpg, show_art
from src.ui.theme import mix
from src.utils import Utils
from src.config import GOLD, GRAY, RED
from src.pokemon.contest import CATEGORY_COLOR
from src.states.contest import draw_plate, draw_stage, draw_wrapped, plate_rects
from src.world import super_contest as sc
from src.world import accessories as acc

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

    def _outfit(self):
        """Platinum: Johanna gives a dress or a tuxedo before your first contest (by who you play)."""
        from src.world.unova_story import FEMALE
        self.story.story_flags["sc_outfit"] = True
        return "dress" if str(getattr(self.game, "player_character", "")).lower() in FEMALE else "tuxedo"

    def _welcome_lines(self):
        flags = self.story.story_flags
        if not flags.get("sc_welcome"):
            flags["sc_welcome"] = True
            got = acc.give(self.story, "Glitter Powder")   # (Platinum: Judge Keira's thanks, in the hall)
            return ["Keira: Hi! I'm Keira, one of the Contest Judges. Welcome!",
                    "Keira: Here, a Glitter Powder. Put it on your Pokemon for a Contest!",
                    "You put the Glitter Powder in the Fashion Case!" if got and acc.has_case(self.story)
                    else "You got a Glitter Powder! (A Fashion Case from Jubilife TV will hold it.)",
                    "Johanna: Welcome to the Super Contest!",
                    f"Johanna: Every Coordinator dresses up for the stage. Here, a {self._outfit()} - it's yours!",
                    "Johanna: First the Visual round - condition and dress-up. Then the Acting round.",
                    "In Acting, pick a move and a Judge. A move that suits the contest raises that Judge's Voltage.",
                    "Fill the fifth star for a big bonus! And a Judge nobody else picked gives more hearts.",
                    "Good luck!"]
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
                btn = rpg.RpgButton((x + i * (width + 16), self.box_rect.top + 30 + r * 80, width, 64), text,
                                    self.game.assets.fonts["caption"], cb, accent=color or (60, 90, 200))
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
        draw_stage(self.game.screen, self.game.width, self.box_rect.top, game=self.game)
        rpg.ribbon(self.game.screen, self.game.width // 2, 14, "SUPER CONTEST", self.game.assets.fonts["button"], (190, 60, 110), min_w=420)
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
        self.buttons = []
        self.started = False
        self.phase = "INTRO"
        self.player = sc.Entry(game.player_name or "YOU", mon, moves, sc.condition_score(mon, category), True)
        rivals = sc.make_rivals(game, category, rank, rng)
        self.guests = sc.add_guests(game, category, rank, rivals, rng)
        self.contest = sc.Contest(category, rank, [self.player] + rivals, rng)
        self.icons = {}
        for e in self.contest.entries:
            img = getattr(e.mon, "image", None)
            self.icons[e] = pygame.transform.smoothscale(img, (96, 96)) if img else None
        self.last_hearts = {}
        self.page = 0

    # -- flow -----------------------------------------------------------
    def say(self, lines, then):
        self._clear_buttons()
        self.dialogue_box.reset(lines)
        self.dialogue_box.callback = then

    def intro(self):
        self.contest.theme = sc.pick_theme(self.rank, self.contest.rng)
        lines = [f"The {self.rank.title()} Rank {self.category.title()} Super Contest begins!"]
        for e in self.contest.entries:
            lines.append(f"{'And you' if e.is_player else e.name}: {e.mon_name()}!")
        if self.guests:
            lines.append("Special guest" + ("s" if len(self.guests) > 1 else "") + " today: "
                         + " and ".join(f"{e.name} with {e.mon.nickname}" for e in self.guests) + "!")
        lines.append(f"Visual round! The dress-up theme is... The {self.contest.theme}!")
        if acc.has_case(self.story) and acc.owned(self.story):
            lines.append(f"Dress up your Pokemon with up to {sc.slots(self.rank)} Accessories!")
            self.say(lines, self.show_dress)
        else:
            self.player.dress = []
            lines.append("You have no Fashion Case, so your Pokemon goes on as it is.")
            self.say(lines, self.visual)

    # -- dress-up -------------------------------------------------------
    def show_dress(self, page=None):
        self.phase = "DRESS"
        self.dialogue_box.set_visibility(False)
        self._clear_buttons()
        if self.player.dress is None:
            self.player.dress = []
        self.page = self.page if page is None else page
        owned = acc.owned(self.story)
        per = 12
        pages = max(1, (len(owned) + per - 1) // per)
        self.page %= pages
        w, h, gap = 242, 50, 10
        x0, y0 = 24 + (self.game.width - 480 - 3 * w - 2 * gap) // 2, 128
        for i, (name, have) in enumerate(owned[self.page * per:(self.page + 1) * per]):
            used = self.player.dress.count(name)
            ok = used < have and len(self.player.dress) < sc.slots(self.rank)
            self._button((x0 + (i % 3) * (w + gap), y0 + (i // 3) * (h + gap), w, h), f"{name} {have - used}",
                         (lambda n=name: self.wear(n)) if ok else (lambda: None), (200, 90, 160) if ok else GRAY)
        by = self.box_rect.top + 20
        if pages > 1:
            self._button((x0, by, 160, 56), "MORE", lambda: self.show_dress(self.page + 1), (60, 90, 200))
        self._button((x0 + 180, by, 200, 56), "TAKE OFF", self.take_off, GRAY)
        self._button((x0 + 400, by, 200, 56), "DONE", self.visual, GOLD)

    def wear(self, name):
        have = acc.case(self.story).get(name, 0)
        if len(self.player.dress) < sc.slots(self.rank) and self.player.dress.count(name) < have:
            self.player.dress.append(name)
        self.show_dress()

    def take_off(self):
        if self.player.dress:
            self.player.dress.pop()
        self.show_dress()

    def visual(self):
        self._clear_buttons()
        self.phase = "VISUAL"
        self.contest.visual_round()
        lines = [f"The Judges look over each Pokemon's {self.category.title()} condition and outfit."]
        for e in sorted(self.contest.entries, key=lambda e: e.visual):
            lines.append(f"{e.mon_name()}: condition {'♥' * e.red or '-'}, outfit {'♥' * e.pink or '-'}")
        lines += ["Now the Dance round! Each Pokemon leads two measures, and the others copy its steps.",
                  "Tap JUMP, FRONT, LEFT and RIGHT on the beat (or the arrow keys and Space)."]
        self.say(lines, self.start_dance)

    # -- the Dance round (G8-3) -----------------------------------------
    def start_dance(self):
        self.dance_order = sc.dance_order(self.contest)
        self.measure, self.moving, self.measure_got = 0, {}, {}
        self.next_measure()

    def next_measure(self):
        self._clear_buttons()
        self.phase = "DANCE_NEXT"
        if self.measure >= len(self.dance_order):
            mine = self.player.dance
            top = sc.dance_steps(self.rank) * 2 * len(self.dance_order)
            lines = [f"The Dance round is over! {self.player.mon_name()} scored {mine} of {top}."]
            for e in sorted(self.contest.entries, key=lambda e: -e.dance):
                if not e.is_player:
                    lines.append(f"{e.name}'s {e.mon_name()}: {e.dance}")
            lines.append("Now the Acting round! Four performances each.")
            self.say(lines, self.next_turn)
            return
        self.lead = self.dance_order[self.measure]
        first = self.measure == 0 or self.dance_order[self.measure - 1] is not self.lead
        if first and self.lead.is_player:
            self.say([f"Your turn to lead! {self.player.mon_name()} sets the steps - up to {sc.dance_steps(self.rank)} "
                      "in the first half, on the beat!", "Ready... and!"], self.begin_measure)
        elif first:
            self.say([f"{self.lead.name}'s {self.lead.mon_name()} leads! Watch, then copy its steps."], self.begin_measure)
        else:
            self.begin_measure()

    def begin_measure(self):
        self.phase = "DANCE"
        self.dialogue_box.set_visibility(False)
        self.beats = sc.dance_beats(self.category, self.rank)
        self.beat_ms = 60000 / sc.TEMPO[self.rank]
        self.t0 = self._now() + 2 * self.beat_ms        # two beats to count in
        self.taps, self.moving = [], {}
        self.pattern = None if self.lead.is_player else sc.lead_pattern(self.category, self.rank, self.contest.rng)
        self.rival_copies = {e: sc.rival_follow(self.rank, len(self.pattern or [0] * 4), self.contest.rng)
                             for e in self.contest.entries if not e.is_player and e is not self.lead}
        self._clear_buttons()
        w, gap = 220, 16
        x0 = self.game.width // 2 - (4 * w + 3 * gap) // 2
        for i, step in enumerate(sc.STEPS):
            self._button((x0 + i * (w + gap), self.box_rect.top + 40, w, 90), step.title(),
                         lambda st=step: self.tap(st), sc.STEP_COLOR[step])

    def _now(self):
        return pygame.time.get_ticks()

    def beat(self):
        return (self._now() - self.t0) / self.beat_ms

    def tap(self, step):
        if self.phase != "DANCE":
            return
        b = self.beat()
        self.taps.append((b, step))
        self.moving[self.player] = (step, b)

    def end_measure(self):
        half = self.beats / 2
        if self.lead.is_player:
            lead = sc.lead_from_taps(self.taps, self.category, self.rank)
            self.pattern = [(a, st) for a, st, _ in lead]
            lead_grades = [g for _, _, g in lead]
            copies = {e: c[:len(self.pattern)] for e, c in self.rival_copies.items()}
        else:
            lead_grades = [2] * len(self.pattern)
            copies = dict(self.rival_copies)
            copies[self.player] = sc.follow_grades(self.pattern, [(t - half, st) for t, st in self.taps if t >= half - sc.GOOD])
        self.measure_got = sc.score_measure(self.contest, self.lead, self.pattern, lead_grades, copies)
        self.my_grades = lead_grades if self.lead.is_player else copies[self.player]
        self.phase = "DANCE_SCORE"
        self.score_until = self._now() + 1400
        self.measure += 1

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
        w, h, gap = 330, 62, 12
        x0, y0 = self.box_rect.x + 24, self.box_rect.centery - h - gap // 2
        for i, move in enumerate(self.player.moves):
            ok = self.player.usable(move)
            self._button((x0 + (i % 2) * (w + 16), y0 + (i // 2) * (h + gap), w, h), move.replace("-", " "),
                         (lambda m=move: self.pick_move(m)) if ok else None, CATEGORY_COLOR[sc.move_info(move)[0]])

    def pick_move(self, move):
        self.move = move
        self.phase = "JUDGE"
        self._clear_buttons()
        w = 210
        x0 = self.box_rect.x + 24
        for j, name in enumerate(sc.JUDGES):
            n = self.taken.count(j)
            self._button((x0 + j * (w + 16), self.box_rect.top + 28, w, 62), f"{name} ({n})" if n else name,
                         lambda j=j: self.pick_judge(j), JUDGE_COLOR[j])
        self._button((x0, self.box_rect.top + 102, w, 50), "BACK", self.show_moves, GRAY)

    def pick_judge(self, judge):
        self.judge = judge
        self._clear_buttons()
        self.picks.append((self.player, self.move, judge, True))
        self.taken.append(judge)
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
        for place, (e, v, d, a, t) in reversed(list(enumerate(rows, start=1))):
            lines.append(f"#{place}: {e.mon_name()} - Visual {v}, Dance {d}, Acting {a}, total {t}")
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
        flags[key] = flags["sc_won_any"] = True   # (the Journal's page: J14 12-15)
        if first:   # (Platinum's first-win prize: an Accessory)
            name = sc.prize(self.category, self.rank)
            acc.give(self.story, name)
            lines.append(f"The Judges give you a {name} for your first win! It went in the Fashion Case.")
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
        btn = rpg.RpgButton(rect, text, self.game.assets.fonts["caption"], cb, accent=color)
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

    KEYS = {pygame.K_SPACE: "JUMP", pygame.K_UP: "FRONT", pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT",
            pygame.K_DOWN: "JUMP"}

    def handle_events(self, events):
        for ev in events:
            if ev.type == pygame.KEYDOWN and self.phase == "DANCE" and ev.key in self.KEYS:
                self.tap(self.KEYS[ev.key])

    def update(self):
        self.dialogue_box.update()
        if self.phase == "DANCE":
            b = self.beat()
            if self.pattern and not self.lead.is_player:     # the rivals step: the lead first, then the copies
                for at, step in self.pattern:
                    if 0 <= b - at < 0.3:
                        self.moving[self.lead] = (step, at)
                    if 0 <= b - (at + self.beats / 2) < 0.3:
                        for e in self.rival_copies:
                            self.moving[e] = (step, at + self.beats / 2)
            elif self.lead.is_player:
                half = self.beats / 2
                for t, step in self.taps:
                    if t < half and 0 <= b - (t + half) < 0.3:
                        for e in self.rival_copies:
                            self.moving[e] = (step, t + half)
            if b >= self.beats:
                self.end_measure()
        elif self.phase == "DANCE_SCORE" and self._now() >= self.score_until:
            self.next_measure()

    def _draw_dance(self, screen, W, f):
        """Platinum's staff (blue: the lead's half, pink: the copies'), the bouncing beat, the steps, and the four dancers."""
        half = self.beats / 2
        staff = pygame.Rect(W // 2 - 512, 176, 1024, 120)
        rpg.gilded_frame(screen, staff.inflate(20, 20), CATEGORY_COLOR[self.category])
        img = show_art.pic(self.game, "contest/staff", 4)
        if img:
            screen.blit(img, staff, (0, 16, staff.w, staff.h))
        lane = pygame.Rect(staff.x + 34, staff.y, staff.w - 68, staff.h)     # (the staff's bars, inside its heart edging)
        px = lambda b: lane.x + lane.w * b / self.beats
        for k in range(self.beats + 1):
            pygame.draw.line(screen, (255, 255, 255), (px(k), staff.y + 26), (px(k), staff.bottom - 8), 5 if k % 4 == 0 else 2)
        b = self.beat() if self.phase == "DANCE" else self.beats
        shown = []
        if self.pattern:
            for at, step in self.pattern:
                if self.lead.is_player or b >= at:
                    shown += [(at, step, 0.5), (at + half, step, 0.5)]
        if self.lead.is_player:
            for t, step in self.taps:
                if t < half:
                    shown += [(t, step, 0.5), (t + half, step, 0.5)]
        else:
            shown += [(t, step, 0.5) for t, step in self.taps]
        for at, step, size in shown:
            show_art.blit(screen, show_art.castanet(self.game, step, size), center=(int(px(at)), staff.centery + 10))
        if 0 <= b <= self.beats:
            hop = abs(math.sin(math.pi * b)) * 26
            show_art.blit(screen, show_art.pic(self.game, "contest/heart", 1), center=(int(px(b)), int(staff.y - 2 - hop)))
        rpg.gold_text(screen, "LEAD" if b < half else "COPY", f["label"], W // 2, staff.bottom + 28, align="center", color=rpg.GOLD_LIGHT)
        # the dancers
        n = len(self.contest.entries)
        for i, e in enumerate(self.contest.entries):
            x, y = W // 2 + (i - (n - 1) / 2) * 230, self.box_rect.top - 30
            step, at = self.moving.get(e, (None, -9))
            dt = b - at
            if step and dt < 0.4:
                dx = {"LEFT": -24, "RIGHT": 24}.get(step, 0)
                dy = {"JUMP": -40, "FRONT": 16}.get(step, 0)
                k = math.sin(math.pi * max(0, dt) / 0.4)
                x, y = x + dx * k, y + dy * k
            img = self.icons.get(e)
            if img:
                big = pygame.transform.smoothscale(img, (150, 150) if e is self.lead else (120, 120))
                screen.blit(big, big.get_rect(midbottom=(int(x), int(y))))
            show_art.blit(screen, show_art.pic(self.game, "contest/heart_small", 2), midright=(int(x) - 2, self.box_rect.top - 16))
            Utils.draw_text_outline(screen, str(e.dance), f["label"], (255, 255, 255), int(x) + 20, self.box_rect.top - 16)
        if self.phase == "DANCE_SCORE":
            words = {2: "Excellent!", 1: "Good", 0: "Miss"}
            Utils.draw_text_outline(screen, "  ".join(words[g] for g in self.my_grades) or "No steps!", f["label"], GOLD,
                                    W // 2, staff.bottom + 58)

    def _draw_board(self, screen, W, f):
        accent = CATEGORY_COLOR[self.category]
        # The three Judges and their Voltage.
        jw = 232
        for j, name in enumerate(sc.JUDGES):
            rect = pygame.Rect(W // 2 - (3 * jw + 24) // 2 + j * (jw + 12), 74, jw, 84)
            rpg.gilded_frame(screen, rect, JUDGE_COLOR[j], gems=False)
            show_art.blit(screen, show_art.pic(self.game, f"contest/judge{(1, 0, 2)[j]}", 3), midbottom=(rect.x + 34, rect.bottom - 4))
            rpg.gold_text(screen, name, f["caption"], rect.x + 70, rect.y + 24, color=mix(JUDGE_COLOR[j], (255, 255, 255), 0.45))
            for k in range(sc.VOLTAGE_MAX):
                star = show_art.pic(self.game, "contest/star", 2)
                at = (rect.x + 82 + k * 30, rect.y + 56)
                pygame.draw.circle(screen, rpg.LEATHER_DARK, at, 13)
                pygame.draw.circle(screen, rpg.BRONZE, at, 13, 1)
                if k < self.contest.voltage[j]:
                    show_art.blit(screen, star, center=at)
        # The four contestants, in this turn's order.
        order = self.contest.order or self.contest.entries
        for i, (e, rect) in enumerate(zip(order, plate_rects(W, self.box_rect.top))):
            draw_plate(screen, rect, e.name, e.mon_name(), self.icons.get(e), e.acting, self.last_hearts.get(e), f, self.game, accent,
                       e.is_player, i + 1 if self.contest.order else None)

    def _draw_choice(self, screen, f):
        """The panel under the stage: your moves, or the Judges; and what the move does."""
        rpg.gilded_frame(screen, self.box_rect.inflate(-8, -8), CATEGORY_COLOR[self.category])
        if self.phase == "MOVE":
            on = next((i for i, b in enumerate(self.buttons) if b.rect.collidepoint(pygame.mouse.get_pos())), 0)
            move = self.player.moves[min(on, len(self.player.moves) - 1)]
        else:
            move = self.move
        cat, _, hearts, text = sc.move_info(move)
        info = pygame.Rect(self.box_rect.x + 724, self.box_rect.y + 24, 0, self.box_rect.h - 48)
        info.width = self.box_rect.right - 28 - info.x
        rpg.inset(screen, info, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
        rpg.gold_text(screen, move.replace("-", " "), f["label"], info.x + 18, info.y + 26, color=rpg.GOLD_LIGHT)
        rpg.ink_text(screen, cat.title(), f["caption"], info.right - 18, info.y + 26, align="right", color=mix(CATEGORY_COLOR[cat], (255, 255, 255), 0.35))
        for k in range(hearts):
            show_art.blit(screen, show_art.pic(self.game, "contest/heart_small", 2), midleft=(info.x + 18 + k * 32, info.y + 60))
        draw_wrapped(screen, text, f["caption"], info.x + 18, info.y + 92, info.w - 36)

    def draw(self):
        screen, W, f = self.game.screen, self.game.width, self.game.assets.fonts
        accent = CATEGORY_COLOR[self.category]
        draw_stage(screen, W, self.box_rect.top, accent, self.game)
        if self.phase in ("DANCE", "DANCE_SCORE"):
            title = "DANCE"
        elif self.phase == "DRESS":
            title = "THEME: THE " + str(self.contest.theme).upper()
        elif self.contest.turn or self.phase in ("MOVE", "JUDGE", "ACT"):
            title = f"ACTING {min(self.contest.turn + (self.phase != 'ACT'), sc.TURNS)} / {sc.TURNS}"
        else:
            title = f"{self.rank} RANK {self.category}"
        rpg.ribbon(screen, W // 2, 10, title, f["button"], accent, min_w=420)
        if self.phase in ("DANCE", "DANCE_SCORE"):
            self._draw_dance(screen, W, f)
        elif self.phase != "DRESS":
            self._draw_board(screen, W, f)
        else:
            self._draw_dress(screen, W, f)
        mon = self.player.mon
        img = getattr(mon, "image", None)
        if img and not self.phase.startswith("DANCE"):
            big = pygame.transform.smoothscale(img, (220, 220))
            bob = int(6 * math.sin(pygame.time.get_ticks() / 300))
            mx = W - 230 if self.phase == "DRESS" else W // 2
            screen.blit(big, big.get_rect(midbottom=(mx, self.box_rect.top - (90 if self.phase == "DRESS" else 14) + bob)))
        if self.phase in ("MOVE", "JUDGE") and not self.dialogue_box.visible:
            self._draw_choice(screen, f)
        elif not self.dialogue_box.visible:
            rpg.gilded_frame(screen, self.box_rect.inflate(-8, -8), accent)
        self.game.ui_manager.draw(screen)
        if self.phase == "DANCE":
            for btn, step in zip(self.buttons, sc.STEPS):
                show_art.blit(screen, show_art.castanet(self.game, step, 1), center=(btn.rect.x + 52, btn.rect.centery))

    def _draw_dress(self, screen, W, f):
        dress = self.player.dress or []
        accent = CATEGORY_COLOR[self.category]
        rpg.gilded_frame(screen, pygame.Rect(24, 84, W - 480, self.box_rect.top - 100), accent)
        side = pygame.Rect(W - 440, 84, 416, self.box_rect.top - 100)
        rpg.gilded_frame(screen, side, accent)
        rpg.gold_text(screen, f"{len(dress)} / {sc.slots(self.rank)} on", f["label"], side.centerx, side.y + 28, align="center", color=rpg.GOLD_LIGHT)
        for i, name in enumerate(dress):
            r = pygame.Rect(side.x + 14 + (i % 2) * 196, side.y + 52 + (i // 2) * 32, 190, 28)
            rpg.inset(screen, r, fill=rpg.LEATHER_DARK, line=rpg.GOLD_DARK)
            font = f["caption"] if f["caption"].size(name)[0] <= r.w - 12 else f["tiny"]
            rpg.ink_text(screen, name, font, r.centerx, r.centery, align="center")
