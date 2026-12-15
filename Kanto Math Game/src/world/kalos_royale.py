"""Legends: Z-A's Royale nights (12-14 canon gap G11, Jordan's picks): every promotion match - and each of the Infinite
Royale's reward matches - needs a Challenger's Ticket, bought with points won in the night's Battle Zone.

- Night: 20:00-5:59 on Lumiose's own clock (src/world/game_clock.py - a bench's rest moves it on to nightfall or morning,
  and the Wild Zone gates, night Pokemon and all follow it, Jordan).
- The Battle Zone: one boulevard a night, by turns (the five Wild Zone gates' boulevards); five Trainers there, each once a
  night, their Pokemon from the Wild Zones the story has opened, a little below the next promotion match.
- Points: Z-A's ticket costs (Bulbapedia's walkthrough: 1,000 for Rank Y up to 45,000 for Rank A, 50,000 a reward match),
  each win worth the cost over a few wins - 3 early on, 6 by Rank A (Jordan: "Z-A's costs, wins scaled").
- Bonus Cards: three a night - win with a certain type of Pokemon leading, win with none of yours fainting, win three
  tonight; now and then a shiny card pays double. Each pays once a night.
- The ticket comes as soon as the points are there (the points spent on it)."""
import random

# (the match's flag, the rank it's for, Z-A's cost, wins it takes here, the Battle Zone's level then)
TICKETS = [("za_mm04", "Rank Y", 1000, 3, 6), ("za_mm06", "Rank X", 3000, 3, 13), ("za_mm07", "Rank W", 4000, 3, 18),
           ("za_mm08", "Rank V", 5000, 4, 22), ("za_vinnie", "Vinnie's match", 6000, 4, 28),
           ("za_mm14", "Rank E", 36000, 5, 35), ("za_mm19", "Rank D", 35000, 5, 43), ("za_mm24", "Rank C", 38000, 5, 48),
           ("za_mm30_canari", "Rank B (Jacinthe's tournament)", 41000, 6, 51), ("za_mm35", "Rank A", 45000, 6, 59)]
TICKETS += [("za_mm39_battle" if n == 15 else "za_royale_%d" % n, "Reward match %d" % n, 50000, 6, 65) for n in range(1, 21)]
FLAGS = [t[0] for t in TICKETS]
STARTS = "za_mm03"   # (the Royale app: Team MZ, MM03)

# (the Battle Zone's Trainers: X's people, their battle pictures as Z-A's street Trainers have them)
ROSTER = [("Hiker", "kx_hiker.png", "HIKER", "exdy_hiker.png"), ("Bird Keeper", "b2_c71.png", "BIRD_KEEPER", "exdy_birdkeeper.png"),
          ("School Kid", "kx_schoolgirl.png", "SCHOOL_KID", "exdy_schoolgirl.png"),
          ("Pokefan", "kx_woman.png", "POKEFAN", "exdy_pokefan_f.png"), ("Artist", "kx_artist_f.png", "ARTIST", "exdy_artistf.png"),
          ("Worker", "kx_worker_1.png", "WORKER", "exdy_worker.png"), ("Backpacker", "kx_backpacker.png", "BACKPACKER", "exdy_backpacker.png"),
          ("Fairy Tale Girl", "kx_fairy_tale_girl.png", "FAIRY_TALE_GIRL", "exdy_fairytalegirl.png"),
          ("Punk", "kx_punk_m.png", "PUNK", "exdy_punktrainer_m.png"), ("Veteran", "kx_veteran_f.png", "VETERAN", "exdy_veteran_f.png")]
NAMES = ["Alain", "Bastien", "Celeste", "Damien", "Elise", "Fabien", "Gisele", "Hugo", "Ines", "Jules", "Killian", "Lou",
         "Maelle", "Noe", "Oriane", "Pascal", "Quitterie", "Remi", "Solene", "Thibault", "Ulysse", "Victoire", "Wendy",
         "Xavier", "Yanis"]
SPOTS = 5   # (Trainers in a night's Battle Zone)
TYPES = ["FIRE", "WATER", "GRASS", "ELECTRIC", "FIGHTING", "PSYCHIC", "DARK", "FAIRY", "DRAGON", "STEEL", "FLYING", "BUG"]


def _flags(story):
    return story.story_flags


def now():
    from src.world import game_clock
    return game_clock.now()


def night_id(t=None):
    """Which night it is (the day it began, as a day number), or None by day (20:00-5:59 is night)."""
    t = t or now()
    if t.hour >= 20:
        return t.date().toordinal()
    if t.hour < 6:
        return t.date().toordinal() - 1
    return None


def gate_tonight(t=None):
    n = night_id(t)
    return None if n is None else n % 5


def done(story, flag):
    return bool(_flags(story).get(flag))


def has_ticket(story, flag):
    return done(story, flag) or bool(_flags(story).get("za_ticket_" + flag))


def next_ticket(story):
    """The next match a ticket is wanted for (its TICKETS row), or None."""
    for row in TICKETS:
        if not has_ticket(story, row[0]):
            return row
    return None


def per_win(story):
    row = next_ticket(story)
    return 0 if not row else max(100, -(-row[2] // (row[3] * 100)) * 100)   # (rounded up: the wins planned are enough)


def points(story):
    return int(_flags(story).get("za_points") or 0)


def is_open(story, t=None):
    """The Battle Zone's open: it's night, the Royale's begun, a ticket is still to be had."""
    return night_id(t) is not None and done(story, STARTS) and next_ticket(story) is not None


def beaten_flag(gate, k, t=None):
    return "za_bz_%d_%d@%d" % (gate, k, night_id(t) or 0)


def stands(story, gate, k, t=None):
    """A Battle Zone Trainer is out: tonight's boulevard, not yet beaten tonight."""
    return is_open(story, t) and gate_tonight(t) == int(gate) and not _flags(story).get(beaten_flag(gate, k, t))


def trainer(gate, k):
    """(title, walk sheet, class, battle picture, name) of the Battle Zone's k-th spot on gate's boulevard."""
    title, sheet, cls, spr = ROSTER[(gate * SPOTS + k) % len(ROSTER)]
    return title, sheet, cls, spr, "%s %s" % (title, NAMES[(gate * SPOTS + k) % len(NAMES)])


def cards(t=None):
    """Tonight's three Bonus Cards: [(kind, arg, shiny)]."""
    n = night_id(t)
    if n is None:
        return []
    rng = random.Random(n * 7919)
    return [("type", rng.choice(TYPES), rng.random() < 0.25), ("clean", None, rng.random() < 0.25),
            ("three", 3, rng.random() < 0.25)]


def card_text(c):
    kind, arg, shiny = c
    txt = {"type": "Win with a %s-type Pokemon leading" % str(arg).title(), "clean": "Win with none of your Pokemon fainting",
           "three": "Win %s battles tonight" % arg}[kind]
    return ("(shiny) " if shiny else "") + txt


def status_lines(story):
    row = next_ticket(story)
    if not row:
        return ["Royale app: Every ticket's yours. The Infinite Royale's done - congratulations!"]
    out = ["Royale app: %d points. Next: a Challenger's Ticket for %s - %d points (about %d a win)." % (
        points(story), row[1], row[2], per_win(story))]
    if night_id() is None:
        out.append("Royale app: The Battle Zone opens at nightfall. Rest on the lobby seat at Hotel Z to get there sooner.")
    else:
        out.append("Royale app: Tonight's Battle Zone: %s. Bonus Cards: %s." % (
            BOULEVARDS[gate_tonight()], "; ".join(card_text(c) for c in cards())))
    return out


BOULEVARDS = ["South Boulevard", "South Boulevard's west side", "North Boulevard", "North Boulevard's east side", "the plazas"]


def team_for(story, gate, k, t=None):
    """A Battle Zone Trainer's team: 2-3 Pokemon from the Wild Zones the story has opened, at the night's level."""
    from src.world import kalos_wild_zones as wz
    row = next_ticket(story)
    lv = row[4] if row else 65
    pool = sorted({pid for n, z in wz.ZONES.items() if wz.opened(story, n) for pid, _lo, _hi in z["mons"]})
    pool = pool or [16, 661, 659]
    rng = random.Random((night_id(t) or 0) * 101 + gate * 11 + k)
    size = 2 if lv < 20 else 3
    team = rng.sample(pool, min(size, len(pool)))
    return team, [max(2, lv - 1 + (i == size - 1)) for i in range(len(team))]


def battle_info(story, gate, k):
    title, _sheet, cls, spr, name = trainer(gate, k)
    team, levels = team_for(story, gate, k)
    return {"name": name, "class": cls, "sprite": spr, "team": team, "levels": levels, "rewards": {"balls": 0},
            "dialogue": {"player_won": ["%s: You're Royale material, all right." % name]},
            "_intro_lines": ["%s: Battle Zone rules - winner takes the points!" % name]}


def win(story, gate, k, lead_types, fainted):
    """A Battle Zone win: its points, tonight's Bonus Cards it meets, and a ticket once the points are there. Lines."""
    f = _flags(story)
    n = night_id()
    f[beaten_flag(gate, k)] = True
    f["za_bz_wins@%d" % (n or 0)] = int(f.get("za_bz_wins@%d" % (n or 0)) or 0) + 1
    got = per_win(story)
    out = ["(+%d points)" % got]
    for i, c in enumerate(cards()):
        key = "za_bz_card%d@%d" % (i, n or 0)
        if f.get(key):
            continue
        kind, arg, shiny = c
        met = (kind == "type" and arg in lead_types) or (kind == "clean" and not fainted) or \
              (kind == "three" and f["za_bz_wins@%d" % (n or 0)] >= int(arg))
        if met:
            f[key] = True
            pay = per_win(story) * (2 if shiny else 1)
            got += pay
            out.append("(Bonus Card: %s - +%d points!)" % (card_text(c), pay))
    f["za_points"] = points(story) + got
    row = next_ticket(story)
    if row and points(story) >= row[2]:
        f["za_points"] = points(story) - row[2]
        f["za_ticket_" + row[0]] = True
        out.append("(You've earned a Challenger's Ticket for %s!)" % row[1])
    return out


# ---- bench rests (the Lumiose clock: src/world/game_clock.rest_until)
def rest(story, to_night):
    from src.world import game_clock
    try:   # (Lumiose City's own clock while Z-A is played: its region is LUMIOSE then, story.shared_region)
        region = story.get_current_region()
    except Exception:
        region = "LUMIOSE"
    game_clock.rest_until(story, region, 20 if to_night else 6)
    return ["(You sit back and watch the city go by...)",
            "(Night falls over Lumiose. Somewhere a Battle Zone lights up.)" if to_night else "(Morning comes to Lumiose.)"]


def condition(story, arg):
    """world:kalos_royale:<arg> - ticket:<flag> (held or the match done), bz:<gate>:<k> (a Battle Zone Trainer's out),
    night (Lumiose's night)."""
    if arg.startswith("ticket:"):
        return has_ticket(story, arg[7:])
    if arg.startswith("bz:"):
        _b, g, k = arg.split(":")
        return stands(story, int(g), int(k))
    if arg == "night":
        return night_id() is not None
    if arg.startswith("zone:"):   # (tonight's Battle Zone is on this gate's boulevard)
        return is_open(story) and gate_tonight() == int(arg[5:])
    return False

