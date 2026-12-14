"""Hoenn's Contest Spectacular on screen (Hoenn canon gap G9, 12-14): the shared contest screen (src/states/contest.py)
with Omega Ruby / Alpha Sapphire's rules (src/world/spectacular.py) - the Introduction Round, then five turns of the
Talent Round with each move's own condition and effect, combinations, the excitement meter and Spectacular Talents.
Your Pokemon appeals with the moves it knows (as in ORAS); each appeal still needs a right answer."""
import random

from src.states.contest import ContestState, Contestant, CATEGORY_COLOR
from src.pokemon.contest import SCARVES
from src.world import spectacular as sp

# Rivals' Introduction Round points by rank (ours: across the rank's heart table)
RIVAL_INTRO = {"NORMAL": (20, 75), "SUPER": (100, 220), "HYPER": (190, 370), "MASTER": (340, 590)}


def _mega(game, pokemon):
    """True if it holds its own Mega Stone (it Mega Evolves at its first Spectacular Talent)."""
    held = getattr(pokemon, "held_item", None)
    forms = (getattr(game.assets, "mega_forms", None) or {}) if hasattr(game, "assets") else {}
    if not forms:
        import json, os
        try:
            forms = json.load(open(os.path.join(game.assets.assets_dir, "data", "mega_forms.json"), encoding="utf-8"))
        except (OSError, ValueError):
            forms = {}
    return bool(held) and any(f.get("item") == held for f in forms.get(str(getattr(pokemon, "id", "")), []))


class SpectacularState(ContestState):
    def __init__(self, game, hall, pokemon, category, rank):
        super().__init__(game, hall, pokemon, category, rank)
        self.rng = random.Random()
        from src.pokemon.moves import ensure_moves
        mine = [str(m).upper() for m in ensure_moves(game, pokemon)][:4]
        self.moves = [(m, sp.move_info(m)[0]) for m in mine] or [("TACKLE", "TOUGH")]
        lo, hi = RIVAL_INTRO[rank]
        self.star_moves = {}
        self._add_stars()
        self.entries = {}
        for c in self.contestants:
            if c.is_player:
                pts = sp.intro_points(getattr(pokemon, "condition", None) or {}, category,
                                      SCARVES.get(getattr(pokemon, "held_item", None)))
                moves = [m for m, _ in self.moves]
            elif c in self.star_moves:   # (Lisia, Chaz, Wallace: near the top of the rank, their own moves)
                pts = self.rng.randint((lo + 2 * hi) // 3, hi)
                moves = list(self.star_moves[c])
            else:
                pts = self.rng.randint(lo, hi)
                moves = self._rival_moveset(c.pokemon)
            c.condition = pts
            self.entries[c] = sp.Entry(c.name, c.pokemon.display_name.upper(), pts, moves,
                                       mega=_mega(game, c.pokemon), is_player=c.is_player,
                                       skill=0.95 if c in self.star_moves else (c.skill or (0.8, 0))[0])
        self.talent = sp.Talent(category, list(self.entries.values()), self.rng)

    def _add_stars(self):
        """Lisia, Chaz or Wallace take a rival's place when they enter (ORAS)."""
        from src.pokemon.data import Pokemon
        rivals = [c for c in self.contestants if not c.is_player]
        for (who, pid, nick, gender, held, moves), old in zip(sp.stars_for(self.story, self.category, self.rank, self.rng), rivals):
            mon = Pokemon(self.game.loader.fetch_specific(pid), self.game.assets, size_mult=3.0)
            if nick:
                mon.nickname = nick
            mon.gender = gender
            if held:
                mon.held_item = held
            star = Contestant(who, mon, old.condition, skill=(0.95, 0.9))
            self.contestants[self.contestants.index(old)] = star
            self.star_moves[star] = moves

    def _rival_moveset(self, mon):
        """Four moves from its learnset: up to two of the contest's condition, a combination if it has one."""
        learn = [str(m.get("name") or "").upper() for m in
                 self.game.assets.movesets.get(str(getattr(mon, "meta_id", mon.id)), {}).get("moves", [])]
        learn = list(dict.fromkeys(m for m in learn if m in sp.data()["moves"])) or ["TACKLE"]
        self.rng.shuffle(learn)
        fit = [m for m in learn if sp.move_info(m)[0] == self.category][:2]
        pair = next(((a, b) for a in learn for b in sp.data()["combos"].get(a, []) if b in learn), None)
        out = list(dict.fromkeys(fit + list(pair or ()) + learn))
        return out[:4]

    # -- the rounds -----------------------------------------------------
    def intro(self):
        rank, cat = self.rank.title(), sp.NAMES[self.category]
        lines = [f"Welcome to the {rank} Rank {cat} Contest Spectacular!"]
        for c in self.contestants:
            lines.append(f"{'And our challenger' if c.is_player else 'Entering'}: {c.name} and "
                         f"{c.pokemon.display_name.upper()}!")
        self.say(lines, self.condition_round)

    def condition_round(self):
        lines = [f"The Introduction Round! The audience shows how {sp.NAMES[self.category].lower()} each Pokemon looks!"]
        best = max(e.intro for e in self.entries.values())
        for c, e in self.entries.items():
            h = sp.intro_hearts(e.intro, self.rank)
            c.last_gain = h
            lines.append(f"{e.mon}: {'*' * h or '-'}{'  The crowd goes wild for it!' if e.intro == best else ''}")
        lines.append("Now, the Talent Round! Five turns. Fill the excitement meter for a Spectacular Talent!")
        self.say(lines, self.next_turn)

    def on_answer(self, index):
        correct = self.options[index] == self.answer
        self.math_ui.set_visibility(False)
        choices = {}
        for c, e in self.entries.items():
            if c.is_player:
                choices[e] = (self.chosen[0], correct)
            else:
                choices[e] = (sp.pick_move(e, self.talent, self.rng), self.rng.random() < e.skill)
        lines = self.talent.play_turn(choices)
        for c, e in self.entries.items():
            c.hearts, c.last_gain, c.last_move = e.hearts, e.turn_gain, e.last
        self.crowd = self.talent.excite
        mine = next(e for e in self.entries.values() if e.is_player)
        lines.append(f"{mine.mon}: {mine.turn_gain:+d} hearts this turn.")
        if correct and self._start_move_anim(self.chosen[0], lambda: self.say(lines[1:], self.next_turn)):
            self.say(lines[:1], self._play_move_anim)
        else:
            self.say(lines, self.next_turn)

    def next_turn(self):
        mine = next(e for e in self.entries.values() if e.is_player)
        if self.turn + 1 <= sp.TURNS and (mine.out_for_good or mine.skip_next):
            # (can't appeal this turn: the others go on without it)
            self.turn += 1
            choices = {e: (sp.pick_move(e, self.talent, self.rng), self.rng.random() < e.skill)
                       for c, e in self.entries.items() if not c.is_player}
            lines = self.talent.play_turn(choices)
            for c, e in self.entries.items():
                c.hearts, c.last_gain = e.hearts, e.turn_gain
            self.crowd = self.talent.excite
            self.say(lines or ["..."], self.next_turn)
            return
        super().next_turn()

    def results(self):
        self.phase = "RESULTS"
        board = sp.totals(list(self.entries.values()))
        by_entry = {e: c for c, e in self.entries.items()}
        lines = ["The results are in!"]
        for place, (e, pts) in reversed(list(enumerate(board, start=1))):
            lines.append(f"#{place}: {e.name} and {e.mon} - {pts} points")
        won = by_entry[board[0][0]] is self.player
        from src.world import feats as _feats
        _feats.note(self.story, "contests")
        if won:
            _feats.note(self.story, "contest_wins")
        self.outcome_lines = self._rewards(won) if won else [
            f"{self.player.pokemon.display_name.upper()} placed #{[by_entry[e] for e, _ in board].index(self.player) + 1}.",
            "Raise its condition with Pokeblocks, and look for moves that combine!"]
        lisia = next((e for c, e in self.entries.items() if c.name == "Lisia"), None)
        self.outcome_lines = self.outcome_lines + sp.lisia_lines(self.story, self.rank, won, won and lisia is not None)
        area = getattr(self.hall.previous_state, "area_key", None) or self.story.current_area_key
        sp.after_contest(self.story, area, self.rank)   # (fans wait in the lobby with gifts - G9 part 2)
        self.outcome_lines = self.outcome_lines + ["Your fans are waiting by the lobby's door!"]
        self.say(lines + self.outcome_lines, self.finish)


# ---- the Berry Blender (G9 part 4, 12-14): the blenders at the lobby's tables (Emerald's Lilycove lobby, which our four
# halls share). You put in a Berry and three blend partners add theirs; then the blender spins - three quick sums, as our
# game does it in place of Emerald's timed presses. The blend's colour follows ORAS's Kit (src/states/berry_patch.py
# blocks_from, Rainbow from four colours); each right answer is a better chance of a "+" block, all three: sure.
from src.states.berry_patch import _BerryPick, berry_colour, _COLOUR_BLOCK   # noqa: E402

BLEND_SUMS = 3
BLEND_PARTNERS = ("Blend partner", "Old blender", "Young blender")
PARTNER_BERRIES = ["CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY", "ORAN_BERRY", "PERSIM_BERRY"]


def blend(mine, partners, right, rng=None):
    """The block you get: (key, [colours]). right: sums answered right (0-3)."""
    rng = rng or random.Random()
    cols = [berry_colour(b)[0] for b in [mine] + list(partners)]
    counts = {}
    for c in cols:
        counts[c] = counts.get(c, 0) + 1
    if len(counts) >= 4:
        block = "RAINBOW_POKEBLOCK"
    else:
        top = max(counts.values())
        mine_col = cols[0]   # (a tie: your own Berry's colour wins)
        block = _COLOUR_BLOCK[mine_col if counts[mine_col] == top else rng.choice(sorted(c for c, n in counts.items() if n == top))]
    plus = right >= BLEND_SUMS or rng.random() < right / (BLEND_SUMS + 1)
    return block + ("_PLUS" if plus else ""), cols


class BerryBlenderState(_BerryPick):
    @property
    def title(self):
        return "BERRY BLENDER: it's spinning - answer quickly!" if self.mine else "BERRY BLENDER: choose a Berry to put in"

    def __init__(self, game, previous_state, rng=None):
        super().__init__(game, previous_state)
        self.rng = rng or random.Random()
        self.mine, self.partners, self.right, self.asked = None, [], 0, 0
        self.math_ui = None

    def show(self):
        from src.states.poffin import _button_row
        from src.config import RED
        self.dialogue_box.set_visibility(False)
        if not self.owned():
            self.say(["You don't have any Berries to blend.", "Pick them from Berry trees in soft soil!"], self.back)
            return
        controls = [("BACK", self.back, RED, None)]
        if len(self.owned()) > 8:
            controls.insert(0, ("MORE BERRIES", self.next_page, (90, 90, 140), None))
        self.set_buttons(self.berry_buttons() + _button_row(self.game, controls, self.box_rect.top - 76, width=200, height=56))

    def chose(self, berry):
        from src.pokemon.poffin import berry_name
        inv = self.story.inventory
        inv[berry] -= 1
        if inv[berry] <= 0:
            del inv[berry]
        self.mine = berry
        self.partners = [self.rng.choice(PARTNER_BERRIES) for _ in BLEND_PARTNERS]
        lines = [f"You put in a {berry_name(berry)}."] + [f"{who} put in a {berry_name(b)}." for who, b in zip(BLEND_PARTNERS, self.partners)]
        self.say(lines + ["The blender is spinning! Answer quickly to keep it going!"], self.ask)

    def ask(self):
        from src.ui.widgets import MathBattleUI
        self.set_buttons([])
        play = self.game.states["play"]
        self.problem, self.answer, self.options = play.generate_math_set(0, num_options=4)
        if self.math_ui and self.math_ui in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.math_ui)
        self.math_ui = MathBattleUI(self.game, self.problem, self.options, self.on_answer)
        self.game.ui_manager.add_element(self.math_ui)

    def on_answer(self, index):
        self.math_ui.set_visibility(False)
        good = self.options[index] == self.answer
        self.right += 1 if good else 0
        self.asked += 1
        say = "Perfect timing! The blender spins faster!" if good else "Oops! The blender slowed down..."
        if self.asked < BLEND_SUMS:
            self.say([say], self.ask)
            return
        block, _ = blend(self.mine, self.partners, self.right, self.rng)
        inv = self.story.inventory
        inv[block] = inv.get(block, 0) + 1
        name = block.replace("_", " ").title().replace("Pokeblock", "Pokéblock").replace(" Plus", " +")
        self.game.data.save()
        self.mine, self.partners, self.right, self.asked = None, [], 0, 0
        self.say([say, f"The blending is done! You got a {name}!"], self.show if self.owned() else self.back)

    def back(self):
        if self.math_ui and self.math_ui in self.game.ui_manager.elements:
            self.game.ui_manager.elements.remove(self.math_ui)
        super().back()
