"""The Pokeathlon (HeartGold / SoulSilver; Johto gaps 12-14): SoulSilver's own stars, rival teams and event art, Bulbapedia's
rules (kanto_handoff/johto_map_tools/j_athlon_rom.py reads the file; j_athlon_stats.py the Natures' swings).

The Dome west of Route 35 opens once Whitney is beaten. At its reception you pick a course and three of your Pokemon; four
teams of three (yours and three others) play the course's three events in a row, then the bonuses are added, and the best
score wins. Your score becomes Athlete Points (the Dome: "You may be the last team to finish, but your score will still
count!"); a win adds 100 more (the Supreme Cup's 300) and the course's medal for each of your three Pokemon's species.
The Supreme Cup: harder teams (SoulSilver's own, the 50 after the five courses'), once you have the National Pokedex and
have beaten all ten events' first records (the Potential Room's, Bulbapedia).

Every Pokemon has five performance stats, in stars: Speed, Power, Skill, Stamina, Jump - its species' usual stars, its most
and its least (assets/data/pokeathlon_stats.json, from SoulSilver's performance file). Day to day they move, as Bulbapedia's
"Personality value" page works it out: a day-of-the-month part (from a digit of the personality value - ours has none, so a
steady number made from the Pokemon stands in), its Nature (+/-35 on the stat it raises/lowers, +/-10 for the neutral ones)
and the last Aprijuice it drank (src/world/pokeathlon_dome.py); the sum is turned into -4..+4 stars, never past the species'
most or below its least.

The courses (Bulbapedia): Speed (Hurdle Dash, Pennant Capture, Relay Run), Power (Block Smash, Circle Push, Goal Roll), Skill
(Snow Throw, Goal Roll, Pennant Capture), Stamina (Ring Drop, Relay Run, Block Smash), Jump (Lamp Jump, Disc Catch, Hurdle
Dash). Built one course a batch: BUILT lists those open (all five). The events: src/states/systems/pokeathlon_events.py.
Bonuses: Challenge (75 - the team's stars, as the species have them), No-Miss (10 a Pokemon with no miss all course).
State: story flags "athlon_points", "athlon_medals" {species: [courses]}, "athlon_records" {course: best}, "athlon_wins",
"athlon_losses", "athlon_tally" {what: times} (the Data Cards), "athlon_event_best" {event: your own best score}.
The shops, Data Cards and the Aprijuice stand: src/world/pokeathlon_dome.py."""
import datetime
import json
import os
import random
import zlib

STATS = ("speed", "power", "skill", "stamina", "jump")
STAT_NAMES = {"speed": "Speed", "power": "Power", "skill": "Skill", "stamina": "Stamina", "jump": "Jump"}
COURSES = {"speed": ["hurdle", "pennant", "relay"], "power": ["block", "circle", "goal"], "skill": ["snow", "goal", "pennant"],
           "stamina": ["ring", "relay", "block"], "jump": ["lamp", "disc", "hurdle"]}
BUILT = ("speed", "power", "skill", "stamina", "jump")
EVENT_NAMES = {"hurdle": "Hurdle Dash", "pennant": "Pennant Capture", "relay": "Relay Run", "block": "Block Smash",
               "circle": "Circle Push", "goal": "Goal Roll", "snow": "Snow Throw", "ring": "Ring Drop", "lamp": "Lamp Jump",
               "disc": "Disc Catch"}
WIN_POINTS = 100
SUPREME_WIN_POINTS = 300
# the Potential Room's first records, to be beaten (not tied) - Bulbapedia's Pokeathlon Dome page (the Hurdle Dash: seconds, under)
FIRST_RECORDS = {"hurdle": 100.0, "pennant": 35, "circle": 40, "block": 80, "disc": 40, "lamp": 350, "relay": 12, "ring": 70,
                 "snow": 30, "goal": 3}
# a Nature's +10 / -10 when it's neutral (Bulbapedia), by performance stat
NEUTRAL_UP = {"HARDY": "power", "DOCILE": "stamina", "QUIRKY": "skill", "BASHFUL": "jump", "SERIOUS": "speed"}
NEUTRAL_DOWN = {"BASHFUL": "power", "QUIRKY": "stamina", "SERIOUS": "skill", "DOCILE": "jump", "HARDY": "speed"}
BATTLE_STAT = {"ATTACK": "power", "DEFENSE": "stamina", "SPDEF": "skill", "SPATK": "jump", "SPEED": "speed"}
ATTR_ORDER = ("power", "stamina", "skill", "jump", "speed")   # (the personality value's digits, lowest first; and the flavours'
#                                                              order: spicy, sour, dry, bitter, sweet)
OPEN_BADGE = "PLAIN"
_DATA = {}
_RIVALS = {}


def data():
    if not _DATA:
        _DATA.update(json.load(open(os.path.join("assets", "data", "pokeathlon_stats.json"), encoding="utf-8")))
    return _DATA


def species_stars(pid):
    """{stat: (usual, most, least)} for a species (an unlisted one: 2, at most 3, at least 1)."""
    st = data()["stats"].get(str(int(pid)))
    return {s: tuple(st[s]) if st else (2, 3, 1) for s in STATS}


def _pv(mon):
    """A steady stand-in for the personality value (ours have none): the same Pokemon, the same number."""
    key = f"{getattr(mon, 'id', 0)}:{getattr(mon, 'nature', '')}:{getattr(mon, 'gender', '')}:{getattr(mon, 'nickname', '') or ''}"
    key += ":" + ",".join(str(v) for v in sorted((getattr(mon, "ivs", None) or {}).items()))
    return zlib.crc32(key.encode())


def juice_factor(juice):
    """{stat: points} an Aprijuice adds (Bulbapedia): the strongest flavour floor(f x 1.5) + 10, the next floor(f x 1.5), the
    weakest minus a share of the two (the milder, the less)."""
    if not juice:
        return {}
    flav = list(juice.get("flav", [0] * 5))
    if not any(flav):
        return {}
    order = sorted(range(5), key=lambda k: (-flav[k], k))
    a, b = order[0], order[1]
    low = sorted(range(5), key=lambda k: (flav[k], -k))[0]
    mild = int(juice.get("mild", 0))
    x = 0.1 if mild >= 255 else 0.2 if mild >= 200 else 1 - 0.1 * (mild // 25)
    out = {s: 0 for s in STATS}
    out[ATTR_ORDER[a]] += int(flav[a] * 1.5) + 10
    out[ATTR_ORDER[b]] += int(flav[b] * 1.5)
    if low not in (a, b):
        out[ATTR_ORDER[low]] -= int(x * (flav[a] + flav[b]))
    return out


def to_stars(score):
    """Bulbapedia's table: -14..14 no change, 15 +1, 40 +2, 80 +3, 120 +4 (and the same below)."""
    n = abs(score)
    k = 4 if n >= 120 else 3 if n >= 80 else 2 if n >= 40 else 1 if n >= 15 else 0
    return k if score >= 0 else -k


def score_of(mon, s, date):
    """One stat's change for the day, before stars: the day, the Nature, the Aprijuice."""
    from src.pokemon import natures
    a = ATTR_ORDER.index(s)
    digit = _pv(mon) // 10 ** a % 10
    day = (((date.day + a + 3) * (date.day - a + 7) + digit) % 10) * 2 - 9
    nat = natures.norm(getattr(mon, "nature", None))
    nmod = 0
    if nat:
        ud = natures.stats_of(nat)
        if ud:
            nmod = 35 * ((BATTLE_STAT[ud[0]] == s) - (BATTLE_STAT[ud[1]] == s))
        else:
            nmod = 10 * ((NEUTRAL_UP.get(nat) == s) - (NEUTRAL_DOWN.get(nat) == s))
    juice = (getattr(mon, "__dict__", {}) or {}).get("aprijuice")
    return day + nmod + juice_factor(juice).get(s, 0)


def stars(mon, date=None):
    """{stat: stars} for a Pokemon today: its species' usual, moved by the day, its Nature and its Aprijuice."""
    date = date or datetime.date.today()
    base = species_stars(getattr(mon, "id", 0))
    out = {}
    for s in STATS:
        usual, most, least = base[s]
        out[s] = max(least, min(most, usual + to_stars(score_of(mon, s, date))))
    return out


def team_stars(mons):
    """The team's stars as the species have them (the Challenge bonus counts these)."""
    return sum(species_stars(getattr(m, "id", 0))[s][0] for m in mons for s in STATS)


def challenge_bonus(mons):
    return max(0, 75 - team_stars(mons))


def is_open(story):
    return bool(story.has_badge(OPEN_BADGE))


# ---------------------------------------------------------------- the other teams
class Athlete:
    """A rival team's Pokemon (just what the events need)."""
    def __init__(self, pid):
        self.id = int(pid)
        self.nature = ""
        self.gender = ""
        self.level = 30


def rivals():
    if not _RIVALS:
        _RIVALS.update(json.load(open(os.path.join("assets", "data", "pokeathlon_rivals.json"), encoding="utf-8")))
    return _RIVALS


def rival_teams(rng=random, course="speed", n=3, supreme=False):
    """Three other teams, as SoulSilver picks them: three of the course's own five (the Supreme Cup's: those + 50)."""
    rv = rivals()
    first = rv["courses"][course] * rv["per_course"] + (rv["supreme"] if supreme else 0)
    out = []
    for k in rng.sample(range(rv["per_course"]), n):
        t = rv["teams"][first + k]
        out.append({"name": f"Team {t['name']}", "leader": t["name"], "line": t["line"], "mons": [Athlete(p) for p in t["mons"]]})
    return out


# ---------------------------------------------------------------- results
def results(teams):
    """teams: [{"name", "mons", "events": [points, ...], "misses": [bool per mon]}] (yours first). Adds "bonus" and "total"
    to each; returns them best first."""
    for t in teams:
        nomiss = 10 * sum(1 for m in t.get("misses", [True] * 3) if not m)
        t["bonus"] = {"challenge": challenge_bonus(t["mons"]), "nomiss": nomiss}
        t["total"] = sum(t["events"]) + t["bonus"]["challenge"] + nomiss
    return sorted(teams, key=lambda t: -t["total"])


def finish(game, course, teams, supreme=False, tally=None, event_raw=None):
    """After the three events: the results, points, medals and records. Returns (place, lines)."""
    story = game.story_manager
    f = story.story_flags
    mine = teams[0]
    order = results(teams)
    place = order.index(mine) + 1
    lines = [f"{k + 1}. {t['name']}: {t['total']} points" for k, t in enumerate(order)]
    rec = f.setdefault("athlon_records", {})
    if mine["total"] > int(rec.get(course, 0)):
        rec[course] = mine["total"]
        lines.append(f"A new record for the {STAT_NAMES[course]} Course: {mine['total']}!")
    best = f.setdefault("athlon_event_best", {})
    for ev, raw in (event_raw or {}).items():
        old = best.get(ev)
        if old is None or (raw < old if ev == "hurdle" else raw > old):
            best[ev] = raw
    t = f.setdefault("athlon_tally", {})
    for k, v in (tally or {}).items():
        t[k] = t.get(k, 0) + v
    t["points"] = t.get("points", 0) + mine["total"]
    t["prizes"] = t.get("prizes", 0) + sum(1 for m in mine.get("misses", []) if not m)   # (a No-Miss: an individual prize)
    earned = mine["total"]
    if place == 1:
        bonus = SUPREME_WIN_POINTS if supreme else WIN_POINTS
        earned += bonus
        f["athlon_wins"] = int(f.get("athlon_wins", 0)) + 1
        medals = f.setdefault("athlon_medals", {})
        for m in mine["mons"]:
            got = medals.setdefault(str(m.id), [])
            if course not in got:
                got.append(course)
        lines.append(f"You won the {STAT_NAMES[course]} Course{' Supreme Cup' if supreme else ''}! {bonus} more Athlete Points, "
                     f"and a {STAT_NAMES[course]} Medal for each of your Pokemon!")
    else:
        f["athlon_losses"] = int(f.get("athlon_losses", 0)) + 1
        lines.append("So close! Train hard and try again!")
    f["athlon_points"] = int(f.get("athlon_points", 0)) + earned
    lines.append(f"Your score became Athlete Points: +{earned} (now {f['athlon_points']}).")
    return place, lines


def records_beaten(story):
    """The ten events whose first record you've beaten (not tied)."""
    best = story.story_flags.get("athlon_event_best", {})
    return [ev for ev, r in FIRST_RECORDS.items() if ev in best and (best[ev] < r if ev == "hurdle" else best[ev] > r)]


def supreme_open(story):
    from src.states.systems.pokedex import has_national_dex
    return has_national_dex(story) and len(records_beaten(story)) == len(FIRST_RECORDS)


# ---------------------------------------------------------------- the reception
EVENT_HANDLES = ("gift_item", "flag")


def event(state, ev, lines, show):
    """The Dome's door: once open, the reception - a course (the Supreme Cup's too, once open), then three Pokemon; or the
    Athlete Shop, the vending machine, the Data Card counter and its monitor. ev "part": "stand" - the Aprijuice stand."""
    game = state.game
    story = game.story_manager
    from src.world import pokeathlon_dome as dome
    if ev.get("part") == "stand":
        return dome.stand(state, show)
    if ev.get("part") == "jogger":
        return dome.jogger(state, show)
    if not is_open(story):
        return show(["A sign on the door: UNDER CONSTRUCTION.", "The Pokeathlon Dome isn't open yet. Come back another day!"])
    from src.states.systems.pick_list import PickListState
    rows = [(f"{STAT_NAMES[c].upper()} COURSE" + ("" if c in BUILT else " (SOON)"), c) for c in COURSES]
    rows += [("ATHLETE SHOP", "shop"), ("VENDING MACHINE", "vending"), ("DATA CARDS", "cards"), ("DATA MONITOR", "monitor")]

    def course_picked(c):
        if c is None:
            return show(["Come back any time! Points: " + str(int(story.story_flags.get("athlon_points", 0)))])
        if c in ("shop", "vending", "cards", "monitor"):
            return getattr(dome, c)(state, show)
        if supreme_open(story):
            return game.change_state(PickListState(game, state, f"{STAT_NAMES[c].upper()} COURSE",
                                                   [("POKEATHLON", False), ("SUPREME CUP", True)],
                                                   lambda sup: None if sup is None else entered(c, sup)))
        entered(c, False)

    def entered(c, supreme):
        if c not in BUILT:
            return show([f"The {STAT_NAMES[c]} Course isn't running yet. Try the {' or '.join(STAT_NAMES[b] for b in BUILT)} Course!"])
        team = [p for p in story.player_team if p is not None and not p.__dict__.get("is_egg")]
        if len(team) < 3:
            return show(["You need three Pokemon to enter the Pokeathlon!"])
        chosen = []

        def ask():
            mrows = []
            for k, p in enumerate(team):
                if k in chosen:
                    continue
                st = stars(p)
                mrows.append((f"{p.name}  " + " ".join(f"{STAT_NAMES[s][:2]}{st[s]}" for s in STATS), k))
            game.change_state(PickListState(game, state, f"POKEMON {len(chosen) + 1} OF 3", mrows, took))

        def took(k):
            if k is None:
                return show(["Come back any time!"])
            chosen.append(k)
            if len(chosen) < 3:
                return ask()
            from src.states.systems.pokeathlon_events import AthlonState
            game.change_state(AthlonState(game, state, c, [team[i] for i in chosen], supreme=supreme))
        ask()
    game.change_state(PickListState(game, state, "POKEATHLON", rows, course_picked))
