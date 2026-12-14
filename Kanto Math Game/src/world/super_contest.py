"""Sinnoh's Super Contest, as Platinum's (Sinnoh canon gap G8, 12-14).

Hearthome's Contest Hall runs this instead of the shared Hoenn-style contest (src/states/contest.py, which Hoenn and
the other regions keep). The rules, with the screen in src/states/super_contest.py:

  - Four ranks (Normal, Great, Ultra, Master) in five categories. A rank opens when you win the one below it in
    that category.
  - Visual round (G8-2): red hearts for condition (the contest's condition, half of the two beside it on the wheel and
    half the sheen; a matching scarf +10%, a neighbour's +5%) and pink hearts for dress-up: Accessories scored against
    the theme (5 at Normal up to 20 at Master; src/world/accessories.py).
  - Dance round (G8-3): each Pokemon leads two measures. The lead puts up to 3 steps (Normal) or 4 (other ranks)
    into the first half of a measure - Jump, Front, Left, Right - and the others copy them in the second half.
    Excellent 2, Good 1, Miss 0 per step; the lead scores its own steps too, so 48 (3 steps) or 64 (4) is the most.
    16 beats a measure; 12 in Platinum's Cool and Beauty at Ultra and Master.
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
RIVAL_CONDITION = {"NORMAL": (20, 70), "GREAT": (100, 200), "ULTRA": (190, 340), "MASTER": (340, 560)}   # (condition scores, by the hearts table)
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


# -- the Visual round ---------------------------------------------------------------------------------------------------
def _acc():
    from src.world import accessories
    return accessories.data()


def pick_theme(rank, rng=random):
    """A theme from this rank's and every lower rank's (Bulbapedia's Visual Competition)."""
    rt = _acc()["rank_themes"]
    return rng.choice([t for r in RANKS[:RANKS.index(rank) + 1] for t in rt[r]])


def slots(rank):
    return _acc()["rank_slots"][rank]


def condition_score(mon, category):
    """The contest's condition + half of each neighbour's + half the sheen; a scarf of the category +10%, of a
    neighbour +5%."""
    from src.pokemon.contest import SCARVES
    cond = getattr(mon, "condition", None) or {}
    near = _NEIGHBOURS[category]
    score = int(cond.get(category, 0)) + sum(int(cond.get(c, 0)) for c in near) / 2 + int(getattr(mon, "sheen", 0) or 0) / 2
    scarf = SCARVES.get(getattr(mon, "held_item", None))
    if scarf == category:
        score *= 1.10
    elif scarf in near:
        score *= 1.05
    return int(score)


def _hearts(value, table):
    return sum(1 for t in table if value >= t)


def condition_hearts(score, rank):
    return _hearts(score, _acc()["condition_hearts"][rank])


def dress_points(names, theme):
    acc = _acc()["accessories"]
    return sum(acc[n]["scores"][theme] for n in (names or []) if n in acc)


def dress_hearts(points, rank):
    return _hearts(points, _acc()["dress_hearts"][rank])


def rival_dress(rank, theme, rng=random):
    """A rival's outfit: its rank's number of Accessories, a fitting one (worth 2) as often as its skill."""
    acc = _acc()["accessories"]
    by = {v: [n for n, a in acc.items() if a["scores"][theme] == v] for v in (0, 1, 2)}
    out = []
    for _ in range(slots(rank)):
        r = rng.random()
        v = 2 if r < RIVAL_FIT[rank] else (1 if r < RIVAL_FIT[rank] + (1 - RIVAL_FIT[rank]) * 0.6 else 0)
        out.append(rng.choice(by[v] or by[1]))
    return out


def prize(category, rank):
    """The Accessory for winning this rank of this category the first time."""
    return _acc()["prizes"][category][RANKS.index(rank)]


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
        self.dress = None           # accessory names (None: a rival, dressed by visual_round)
        self.red = self.pink = 0
        self.visual = 0             # this round's raw score
        self.acting = 0             # points, Acting round
        self.dance = 0              # points, Dance round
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
        self.theme = None

    # Visual round: condition hearts + dress-up hearts
    def visual_round(self, theme=None):
        self.theme = theme or self.theme or pick_theme(self.rank, self.rng)
        for e in self.entries:
            if e.dress is None:                      # (a rival dresses up by its rank's skill)
                e.dress = rival_dress(self.rank, self.theme, self.rng)
            e.red = condition_hearts(e.condition, self.rank)
            e.pink = dress_hearts(dress_points(e.dress, self.theme), self.rank)
            e.visual = e.red + e.pink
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
        """[(entry, visual33, dance33, acting33, total)] best first."""
        def scale(vals):
            top = max(vals) or 1
            return [round(v * ROUND_TOP / top) for v in vals]
        vis = scale([e.visual for e in self.entries])
        dan = scale([e.dance for e in self.entries])
        act = scale([e.acting for e in self.entries])
        rows = [(e, v, d, a, v + d + a) for e, v, d, a in zip(self.entries, vis, dan, act)]
        rows.sort(key=lambda r: (r[4], self.rng.random()), reverse=True)
        return rows


# -- the Dance round (G8-3) ----------------------------------------------------------------------------------------
STEPS = ("JUMP", "FRONT", "LEFT", "RIGHT")      # Platinum's red, blue, green and yellow castanets
STEP_COLOR = {"JUMP": (220, 60, 60), "FRONT": (60, 110, 230), "LEFT": (60, 170, 80), "RIGHT": (230, 190, 40)}
EXCELLENT, GOOD = 0.15, 0.35                    # beats off the step and still Excellent / Good (OURS)
TEMPO = {"NORMAL": 100, "GREAT": 110, "ULTRA": 120, "MASTER": 130}     # beats a minute (OURS)
FOLLOW_ODDS = {"NORMAL": (45, 30, 25), "GREAT": (55, 30, 15), "ULTRA": (65, 25, 10), "MASTER": (80, 15, 5)}
#   (rivals copying a lead: Excellent / Good / Miss in 100 - higher ranks miss less, as Platinum's; OURS numbers)


def dance_steps(rank):
    return 3 if rank == "NORMAL" else 4


def dance_beats(category, rank):
    """Beats in a measure: the lead has the first half, the copy the second."""
    return 12 if category in ("COOL", "BEAUTY") and rank in ("ULTRA", "MASTER") else 16


def grade(off):
    """How far (in beats) a step was from where it should be."""
    off = abs(off)
    return 2 if off <= EXCELLENT else 1 if off <= GOOD else 0


def lead_pattern(category, rank, rng):
    """A rival's lead: always the most steps, at beats in the first half. Higher ranks crowd them and use
    half beats, so they're harder to copy."""
    half = dance_beats(category, rank) // 2
    gap, step = {"NORMAL": (2, 1), "GREAT": (1, 1), "ULTRA": (1, 0.5), "MASTER": (0.5, 0.5)}[rank]
    slots = [k * step for k in range(int(half / step))]
    for _ in range(200):
        at = sorted(rng.sample(slots, dance_steps(rank)))
        if all(b - a >= gap for a, b in zip(at, at[1:])):
            break
    return [(a, rng.choice(STEPS)) for a in at]


def follow_grades(pattern, taps):
    """Your copy: taps [(beat from the start of the copy half, step)] against the lead's pattern.
    Each step takes the nearest unused tap of its kind."""
    used, out = set(), []
    for at, step in pattern:
        best = min((i for i, (t, s) in enumerate(taps) if s == step and i not in used),
                   key=lambda i: abs(taps[i][0] - at), default=None)
        if best is None or grade(taps[best][0] - at) == 0:
            out.append(0)
            continue
        used.add(best)
        out.append(grade(taps[best][0] - at))
    return out


def lead_from_taps(taps, category, rank):
    """Your lead: the first steps you tapped in the first half, set on the nearest half beat."""
    half = dance_beats(category, rank) / 2
    out = []
    for t, s in taps:
        if 0 <= t < half and len(out) < dance_steps(rank):
            out.append((min(round(t * 2) / 2, half - 0.5), s, grade(t - round(t * 2) / 2)))
    return out


def rival_follow(rank, n, rng):
    ex, gd, _ = FOLLOW_ODDS[rank]
    out = []
    for _ in range(n):
        r = rng.randrange(100)
        out.append(2 if r < ex else 1 if r < ex + gd else 0)
    return out


def dance_order(contest):
    """Who leads which measure: each Pokemon two measures running, in the Visual round's order (worst first)."""
    first = sorted(contest.entries, key=lambda e: e.visual)
    return [e for e in first for _ in range(2)]


def score_measure(contest, lead, pattern, lead_grades, copies):
    """pattern [(beat, step)]; lead_grades for the lead's own steps; copies {entry: [grades]} for the others.
    Returns {entry: points}."""
    got = {lead: sum(lead_grades)}
    for e in contest.entries:
        if e is not lead:
            got[e] = sum(copies.get(e, [0] * len(pattern))) if pattern else 0
    for e, n in got.items():
        e.dance += n
    return got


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


# Platinum's Master Rank guests, once you're in Sinnoh's Hall of Fame (G8-4): one of Fantina, Johanna and Jasmine is in
# every Master contest of a category she enters; Kristin and Casey can come too (OURS: half the time each).
GUESTS = [
    {"name": "Fantina", "nick": "Loony", "species": 426, "cats": ("COOL", "BEAUTY", "SMART", "TOUGH"), "big": True,
     "moves": ["FOCUS-ENERGY", "OMINOUS-WIND", "CONSTRICT", "EXPLOSION"]},
    {"name": "Johanna", "nick": "Jumpy", "species": 115, "cats": ("COOL", "CUTE", "TOUGH"), "big": True,
     "moves": ["FAKE-OUT", "ENDURE", "REVERSAL", "DIZZY-PUNCH"]},
    {"name": "Jasmine", "nick": "Rusty", "species": 208, "cats": ("BEAUTY", "CUTE", "SMART", "TOUGH"), "big": True,
     "moves": ["SCREECH", "FIRE-FANG", "STONE-EDGE", "MUD-SPORT"]},
    {"name": "Reporter Kristin", "nick": "Jolt", "species": 82, "cats": ("BEAUTY", "SMART"), "big": False,
     "moves": ["SUPERSONIC", "GYRO-BALL", "METAL-SOUND", "MAGNET-RISE"]},
    {"name": "Nurse Casey", "nick": "Pinky", "species": 113, "cats": ("CUTE", "TOUGH"), "big": False,
     "moves": ["DOUBLE-EDGE", "MINIMIZE", "HEALING-WISH", "FLING"]},
]
GUEST_FLAG = "beat_sinnoh_champion"


def guests_for(story, category, rank, rng):
    """The guests in this contest (GUESTS rows)."""
    if rank != "MASTER" or not story.story_flags.get(GUEST_FLAG):
        return []
    big = [g for g in GUESTS if g["big"] and category in g["cats"]]
    out = [rng.choice(big)] if big else []
    return out + [g for g in GUESTS if not g["big"] and category in g["cats"] and rng.random() < 0.5]


def add_guests(game, category, rank, rivals, rng=None):
    """Swap rivals for the guests (their own Pokemon, nicknames and moves). Returns the guest Entries."""
    from src.pokemon.data import Pokemon
    rng = rng or random.Random()
    out = []
    for k, gst in enumerate(guests_for(game.story_manager, category, rank, rng)[:len(rivals)]):
        mon = Pokemon(game.loader.fetch_specific(gst["species"]), game.assets, size_mult=3.0)
        mon.nickname = gst["nick"]
        e = Entry(gst["name"], mon, list(gst["moves"]), RIVAL_CONDITION[rank][1])
        e.guest = True
        rivals[k] = e
        out.append(e)
    return out


COORDINATORS = ["Coordinator Ivy", "Coordinator Ren", "Lady Mia", "Pokefan Jo", "Idol Mae", "Artist Paz",
                "Gentleman Lu", "Socialite Vi", "Coordinator Sol", "Beauty Ana", "Ace Rin", "Lass Kai"]
