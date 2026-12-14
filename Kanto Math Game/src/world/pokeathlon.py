"""The Pokeathlon (HeartGold / SoulSilver; Johto gaps 12-14): SoulSilver's own stars, rival teams and event art, Bulbapedia's
rules (kanto_handoff/johto_map_tools/j_athlon_rom.py reads the file; j_athlon_stats.py the Natures' swings).

The Dome west of Route 35 opens once Whitney is beaten. At its reception you pick a course and three of your Pokemon; four
teams of three (yours and three others) play the course's three events in a row, then the bonuses are added, and the best
score wins. A win: 100 Athlete Points, and the course's medal for each of your three Pokemon's species.

Every Pokemon has five performance stats, in stars: Speed, Power, Skill, Stamina, Jump - its species' usual stars, its most
and its least (assets/data/pokeathlon_stats.json, from SoulSilver's performance file). Day to day its Nature moves them up or
down (Bulbapedia's table, "natures": how far each can swing), never past the species' most or below its least. Ours has no personality value, so which way today goes comes from the day of the month and the
Pokemon itself.

The courses (Bulbapedia): Speed (Hurdle Dash, Pennant Capture, Relay Run), Power (Block Smash, Circle Push, Goal Roll), Skill
(Snow Throw, Goal Roll, Pennant Capture), Stamina (Ring Drop, Relay Run, Block Smash), Jump (Lamp Jump, Disc Catch, Hurdle
Dash). Built one course a batch: BUILT lists those open (Speed, Power, Skill, Stamina). The events: src/states/systems/pokeathlon_events.py.
Bonuses: Challenge (75 - the team's stars, as the species have them), No-Miss (10 a Pokemon with no miss all course).
State: story flags "athlon_points", "athlon_medals" {species: [courses]}, "athlon_records" {course: best}, "athlon_wins"."""
import datetime
import json
import os
import random

STATS = ("speed", "power", "skill", "stamina", "jump")
STAT_NAMES = {"speed": "Speed", "power": "Power", "skill": "Skill", "stamina": "Stamina", "jump": "Jump"}
COURSES = {"speed": ["hurdle", "pennant", "relay"], "power": ["block", "circle", "goal"], "skill": ["snow", "goal", "pennant"],
           "stamina": ["ring", "relay", "block"], "jump": ["lamp", "disc", "hurdle"]}
BUILT = ("speed", "power", "skill", "stamina")
EVENT_NAMES = {"hurdle": "Hurdle Dash", "pennant": "Pennant Capture", "relay": "Relay Run", "block": "Block Smash",
               "circle": "Circle Push", "goal": "Goal Roll", "snow": "Snow Throw", "ring": "Ring Drop", "lamp": "Lamp Jump",
               "disc": "Disc Catch"}
WIN_POINTS = 100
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


def _seed(mon):
    return sum(ord(c) for c in f"{getattr(mon, 'id', 0)}{getattr(mon, 'nature', '')}{getattr(mon, 'gender', '')}"
                                   f"{getattr(mon, 'nickname', '') or ''}{getattr(mon, 'level', 0)}")


def stars(mon, date=None):
    """{stat: stars} for a Pokemon today: its species' usual, moved by its Nature's swing for the day."""
    date = date or datetime.date.today()
    base = species_stars(getattr(mon, "id", 0))
    swing = data().get("natures", {}).get(str(getattr(mon, "nature", "") or "").upper(), [0] * 5)
    out = {}
    for k, s in enumerate(STATS):
        usual, most, least = base[s]
        w = swing[k] if k < len(swing) else 0
        step = 0
        if w:
            step = ((_seed(mon) * 7 + date.day * (2 * k + 3) + k) % (abs(w) + 1)) * (1 if w > 0 else -1)
        out[s] = max(least, min(most, usual + step))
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


def finish(game, course, teams):
    """After the three events: the results, points, medals and record. Returns (place, lines)."""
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
    if place == 1:
        f["athlon_points"] = int(f.get("athlon_points", 0)) + WIN_POINTS
        f["athlon_wins"] = int(f.get("athlon_wins", 0)) + 1
        medals = f.setdefault("athlon_medals", {})
        for m in mine["mons"]:
            got = medals.setdefault(str(m.id), [])
            if course not in got:
                got.append(course)
        lines.append(f"You won the {STAT_NAMES[course]} Course! {WIN_POINTS} Athlete Points, and a {STAT_NAMES[course]} Medal for each of your Pokemon!")
    else:
        lines.append("So close! Train hard and try again!")
    return place, lines


# ---------------------------------------------------------------- the reception
EVENT_HANDLES = ("gift_item", "flag")


def event(state, ev, lines, show):
    """The Dome's door: once open, the reception - a course, then three Pokemon."""
    game = state.game
    story = game.story_manager
    if not is_open(story):
        return show(["A sign on the door: UNDER CONSTRUCTION.", "The Pokeathlon Dome isn't open yet. Come back another day!"])
    from src.states.systems.pick_list import PickListState
    rows = [(f"{STAT_NAMES[c].upper()} COURSE" + ("" if c in BUILT else " (SOON)"), c) for c in COURSES]

    def course_picked(c):
        if c is None:
            return show(["Come back any time! Points: " + str(int(story.story_flags.get("athlon_points", 0)))])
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
            game.change_state(AthlonState(game, state, c, [team[i] for i in chosen]))
        ask()
    game.change_state(PickListState(game, state, "POKEATHLON", rows, course_picked))
