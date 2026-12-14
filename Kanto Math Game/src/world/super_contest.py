"""Sinnoh's Super Contest, as Platinum's (Sinnoh canon gap G8, 12-14).

Hearthome's Contest Hall runs this instead of the shared Hoenn-style contest (src/states/contest.py, which Hoenn and
the other regions keep). The rules, with the screen in src/states/super_contest.py:

  - Four ranks (Normal, Great, Ultra, Master) in five categories. A rank opens when you win the one below it in
    that category.
  - Visual round: for now the Judges look at condition only (dress-up comes in G8-2). The Dance round comes in G8-3.
  - Acting round: four turns. Each turn every Pokemon picks a move and one of the three Judges. A move of the
    contest's category raises that Judge's Voltage; a move of a clashing category lowers it. The fifth star
    gives +5 hearts (+8 from Dexter) and the Voltage goes back to 0. After the turn, each Judge gives +3 to a
    Pokemon that came alone, +2 each to two, +1 each to three, nothing to four. Every move has its own
    Platinum effect (assets/data/super_contest_moves.json, read from the game's own move table).
    A move can't be used two turns running, unless its effect allows it (then at most twice).
    The worst score so far goes first; the best goes last. One heart is 10 points.
  - Results: each round is scaled so its best score is 33; the totals are added and the highest wins
    (a tie is settled at random).
Our math is the heart of it: an appeal only works with a right answer. A wrong one is a nervous flop - no hearts
and no Voltage - but the Judge was still chosen.

This module is the rules only (no drawing), so the checks can play whole contests.
"""
import json
import os
import random

CATEGORIES = ("COOL", "BEAUTY", "CUTE", "SMART", "TOUGH")
RANKS = ("NORMAL", "GREAT", "ULTRA", "MASTER")
JUDGES = ("Keira", "Dexter", "Jordan")
STAR_BONUS = (5, 8, 5)            # hearts for filling a Judge's fifth star (Dexter gives more)
VOLTAGE_MAX = 5
TURNS = 4
POINTS_PER_HEART = 10             # (pokeplatinum: POINTS_PER_APPEAL_HEART)
ROUND_TOP = 33                    # each round's best score, once scaled
SHARE_BONUS = {1: 3, 2: 2, 3: 1, 4: 0}   # a Judge's bonus to each Pokemon that chose them, by how many did
AVOID = {"NORMAL": 0.9, "GREAT": 0.5, "ULTRA": 0.2, "MASTER": 0.0}   # chance a rival keeps off a Judge already picked
RIVAL_CONDITION = {"NORMAL": (10, 60), "GREAT": (50, 110), "ULTRA": (100, 170), "MASTER": (150, 230)}
RIVAL_FIT = {"NORMAL": 0.4, "GREAT": 0.55, "ULTRA": 0.7, "MASTER": 0.85}   # chance a rival picks a move of the category
RIVAL_RIGHT = {"NORMAL": 0.75, "GREAT": 0.82, "ULTRA": 0.9, "MASTER": 0.95}  # chance a rival's appeal works

# A category clashes with the two that aren't beside it on the wheel Cool-Beauty-Cute-Smart-Tough.
_NEIGHBOURS = {c: {CATEGORIES[(i - 1) % 5], CATEGORIES[(i + 1) % 5]} for i, c in enumerate(CATEGORIES)}

# Moves this table doesn't know (newer than Platinum) take a category from their type and a basic effect.
TYPE_CATEGORY = {"FIRE": "COOL", "ELECTRIC": "COOL", "FIGHTING": "COOL", "DRAGON": "COOL",
                 "ICE": "BEAUTY", "WATER": "BEAUTY", "FLYING": "BEAUTY", "PSYCHIC": "BEAUTY", "FAIRY": "BEAUTY",
                 "NORMAL": "CUTE", "GRASS": "CUTE",
                 "BUG": "SMART", "GHOST": "SMART", "DARK": "SMART", "POISON": "SMART",
                 "ROCK": "TOUGH", "GROUND": "TOUGH", "STEEL": "TOUGH"}

_DATA = None


def data():
    global _DATA
    if _DATA is None:
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "..", "..", "assets", "data", "super_contest_moves.json")
        with open(path, encoding="utf-8") as fh:
            _DATA = json.load(fh)
    return _DATA


def move_info(move, battle_type=None):
    """(category, effect, base hearts, description) of a move in a Super Contest."""
    d = data()
    key = str(move).upper().replace(" ", "-").replace("_", "-")
    cat, eff = d["moves"].get(key) or (TYPE_CATEGORY.get(str(battle_type or "").upper(), "CUTE"), "BASIC")
    hearts, text = d["effects"][eff]
    return cat, eff, hearts, text


def voltage_change(contest, move_cat):
    """+1 for a move of the contest's category, -1 for a clashing one, 0 for one beside it."""
    if move_cat == contest:
        return 1
    return 0 if move_cat in _NEIGHBOURS[contest] else -1


# -- ranks and ribbons -----------------------------------------------------------------------------------------
def won_flag(category, rank):
    return f"sc_won_{category}_{rank}"


def rank_open(story, category, rank):
    i = RANKS.index(rank)
    return i == 0 or bool(story.story_flags.get(won_flag(category, RANKS[i - 1])))


def ribbon_id(category, rank):
    return f"SC_{category}_{rank}"


def ribbon_name(category, rank):
    """Platinum's own names: Cool Ribbon, Cool Ribbon Great, ... Cool Ribbon Master."""
    return f"{category.title()} Ribbon" + ("" if rank == "NORMAL" else f" {rank.title()}")


def can_enter(moves):
    """A Pokemon needs at least two moves to act."""
    return len([m for m in moves if m]) >= 2


# -- the contest -------------------------------------------------------------------------------------------------
class Entry:
    def __init__(self, name, mon, moves, condition, is_player=False):
        self.name, self.mon, self.moves = name, mon, [m for m in moves if m][:4]
        self.condition, self.is_player = int(condition), is_player
        self.visual = 0             # this round's raw score
        self.acting = 0             # points, Acting round
        self.last_move, self.streak = None, 0
        self.first_next = self.last_next = self.double_next = False

    def usable(self, move):
        """Not twice running, unless the move allows it (then not three times)."""
        if move != self.last_move:
            return True
        return move_info(move)[1] == "CONSECUTIVE_USE" and self.streak < 2

    def mon_name(self):
        mon = self.mon
        return str(getattr(mon, "display_name", None) or getattr(mon, "name", None) or self.name).upper()

    def usable_moves(self):
        return [m for m in self.moves if self.usable(m)] or list(self.moves)


class Contest:
    def __init__(self, category, rank, entries, rng=None):
        self.category, self.rank, self.entries = category, rank, list(entries)
        self.rng = rng or random.Random()
        self.voltage = [0, 0, 0]
        self.turn = 0
        self.order = []
        self.totals = {}

    # Visual round (condition only until G8-2)
    def visual_round(self):
        for e in self.entries:
            e.visual = e.condition
        self.order = sorted(self.entries, key=lambda e: (e.visual, self.rng.random()))   # best goes last
        return self.order

    # Acting round
    def rival_pick(self, entry, taken):
        """A rival's move and Judge. taken: Judges already picked this turn by those before it."""
        moves = entry.usable_moves()
        fit = [m for m in moves if move_info(m)[0] == self.category]
        move = self.rng.choice(fit if fit and self.rng.random() < RIVAL_FIT[self.rank] else moves)
        free = [j for j in range(3) if j not in taken]
        judge = self.rng.choice(free) if free and self.rng.random() < AVOID[self.rank] else self.rng.randrange(3)
        ok = self.rng.random() < RIVAL_RIGHT[self.rank]
        return move, judge, ok

    def play_turn(self, picks):
        """picks: [(entry, move, judge, ok)] in this turn's order. Returns (lines, {entry: hearts}).
        Adds the points to each entry's acting score and sets the next turn's order."""
        self.turn += 1
        lines, hearts = [], {}
        suppress = no_down = False
        prev_raised = prev_maxed = False
        raised_by = {}
        random_next = False
        n = len(picks)
        for pos, (e, move, judge, ok) in enumerate(picks):
            cat, eff, base, _ = move_info(move)
            e.streak = e.streak + 1 if move == e.last_move else 1
            e.last_move = move
            double = e.double_next
            e.double_next = False
            name = e.mon_name()
            if not ok:
                lines.append(f"{name} got nervous! The {move.replace('-', ' ').title()} fell flat...")
                hearts[e] = 0
                prev_raised = prev_maxed = False
                continue
            h, maxed, raised = base, False, False
            if eff == "NO_VOLTAGE_DOWN":
                no_down = True
            delta = voltage_change(self.category, cat)
            if delta > 0 and not suppress:
                self.voltage[judge] += 1
                raised = True
                lines.append(f"{JUDGES[judge]}'s Voltage went up!")
                if self.voltage[judge] >= VOLTAGE_MAX:
                    h += STAR_BONUS[judge]
                    maxed = True
                    self.voltage[judge] = 0
                    lines.append(f"{JUDGES[judge]} is thrilled! +{STAR_BONUS[judge]}!")
            elif delta < 0 and not no_down and self.voltage[judge] > 0:
                self.voltage[judge] -= 1
                lines.append(f"{JUDGES[judge]}'s Voltage went down.")
            v = self.voltage[judge]
            if eff == "2_HEARTS_WHEN_VOLTAGE_UP" and raised:
                h += 2
            elif eff == "VOLTAGE":
                h += v
            elif eff == "LOWERS_VOLTAGE":
                self.voltage = [max(0, x - 1) for x in self.voltage]
            elif eff == "DOUBLE_NEXT_TURN":
                e.double_next = True
            elif eff == "STEAL_VOLTAGE" and pos:
                h += self.voltage[picks[pos - 1][2]]
            elif eff == "SUPPRESS_VOLTAGE":
                suppress = True
            elif eff == "RANDOM_ORDER":
                random_next = True
            elif eff == "LOW_VOLTAGE_ADVANTAGE":
                h += max(0, 4 - v)
            elif eff == "FIRST_PERFORMANCE_ADVANTAGE" and pos == 0:
                h += 2
            elif eff == "FINAL_PERFORMANCE_ADVANTAGE" and pos == n - 1:
                h += 2
            elif eff == "TWO_VOLTAGE_IN_A_ROW_ADVANTAGE" and raised and prev_raised:
                h += 3
            elif eff == "HIGH_SCORE_LATER_TURN":
                h += pos + 1
            elif eff == "MAX_VOLTAGE_ADVANTAGE" and prev_maxed:
                h += 3
            elif eff == "FIRST_NEXT_TURN":
                e.first_next = True
            elif eff == "LAST_NEXT_TURN":
                e.last_next = True
            if double or (eff == "DOUBLE_FINAL_ACT" and self.turn == TURNS):
                h *= 2
            hearts[e] = h
            raised_by[e] = raised
            prev_raised, prev_maxed = raised, maxed
        # The Judges' shares, and the effects that look at the whole turn.
        counts = [0, 0, 0]
        for e, move, judge, ok in picks:
            counts[judge] += 1
        for e, move, judge, ok in picks:
            share = SHARE_BONUS.get(counts[judge], 0)
            eff = move_info(move)[1]
            if ok and eff == "UNIQUE_JUDGE" and counts[judge] == 1:
                share += 3
            if ok and eff == "ALL_SAME_JUDGE" and counts[judge] == n:
                share += 15
            hearts[e] = hearts.get(e, 0) + share
        for e in hearts:
            e.acting += hearts[e] * POINTS_PER_HEART
        low = min(e.acting for e in self.entries)
        for e, move, judge, ok in picks:
            if ok and move_info(move)[1] == "PITY_POINTS" and e.acting == low:
                e.acting += 3 * POINTS_PER_HEART
                hearts[e] += 3
        self._next_order(random_next)
        return lines, hearts

    def _next_order(self, shuffle):
        order = sorted(self.entries, key=lambda e: (e.acting, self.rng.random()))   # worst first, best last
        if shuffle:
            self.rng.shuffle(order)
        first = [e for e in order if e.first_next and not e.last_next]
        last = [e for e in order if e.last_next and not e.first_next]
        self.order = first + [e for e in order if e not in first and e not in last] + last
        for e in self.entries:
            e.first_next = e.last_next = False

    # Results
    def results(self):
        """[(entry, visual33, acting33, total)] best first."""
        def scale(vals):
            top = max(vals) or 1
            return [round(v * ROUND_TOP / top) for v in vals]
        vis = scale([e.visual for e in self.entries])
        act = scale([e.acting for e in self.entries])
        rows = [(e, v, a, v + a) for e, v, a in zip(self.entries, vis, act)]
        rows.sort(key=lambda r: (r[3], self.rng.random()), reverse=True)
        return rows


def make_rivals(game, category, rank, rng=None, names=None):
    """Three rivals of the rank: Sinnoh Pokemon whose own moves suit the category."""
    from src.pokemon.data import Pokemon
    from src.pokemon import moves as moves_mod
    rng = rng or random.Random()
    movesets = game.assets.movesets
    pool = []
    for pid in range(387, 494):
        ms = movesets.get(str(pid), {})
        if (ms.get("capture_rate") or 45) <= 3:          # no Legendaries
            continue
        pool.append(pid)
    rng.shuffle(pool)
    out, names = [], list(names or COORDINATORS)
    rng.shuffle(names)
    lo, hi = RIVAL_CONDITION[rank]
    for pid in pool:
        mon = Pokemon(game.loader.fetch_specific(pid), game.assets, size_mult=3.0)
        mv = list(moves_mod.ensure_moves(game, mon) or [])
        if not can_enter(mv):
            continue
        out.append(Entry(names[len(out)], mon, mv, rng.randint(lo, hi)))
        if len(out) == 3:
            break
    return out


COORDINATORS = ["Coordinator Ivy", "Coordinator Ren", "Lady Mia", "Pokefan Jo", "Idol Mae", "Artist Paz",
                "Gentleman Lu", "Socialite Vi", "Coordinator Sol", "Beauty Ana", "Ace Rin", "Lass Kai"]
