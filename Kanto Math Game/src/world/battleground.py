"""The Battleground in the Survival Area (Pokemon Platinum, 11-24, Sinnoh S7a; built by kanto_handoff/sinnoh_map_tools/
s_s7_survival.py): Buck's house, open after Charon is arrested at Stark Mountain. Four trainers stand in it each day, out of
the eight Gym Leaders and Platinum's five walking partners, each battled once a day (their Platinum rematch teams). As
Platinum (12-13, Sinnoh G1): each day four of the thirteen are drawn at random (by the date, so the same four all day) and
stand at the room's four spots. Barry waits outside and battles on weekends (Platinum's), with his stronger team once
you've entered Sinnoh's Hall of Fame 20 times.

Conditions ("world:battleground:<arg>"): "<spot>:<key>" (that trainer stands at spot 0-3 today), a trainer's key (here
today), "weekend" / "weekday" (by the real clock), "hof20" / "hof_under20" (Sinnoh Hall of Fame entries)."""
import datetime
import hashlib

SPOTS = [["roark", "gardenia", "maylene"],          # (the old one-per-spot groups; kept for the builder's order)
         ["wake", "fantina", "byron"],
         ["candice", "volkner", "cheryl"],
         ["riley", "marley", "mira", "buck"]]
ALL = [k for group in SPOTS for k in group]
HOF_STRONG = 20


def _today():
    return datetime.date.today()


def picks(day=None):
    """The four standing in the Battleground on that day (today by default), in spot order: four of the thirteen."""
    d = (day or _today()).isoformat()
    order = sorted(ALL, key=lambda k: hashlib.md5(f"battleground:{d}:{k}".encode()).hexdigest())
    return order[:4]


def hof_entries(story):
    return sum(1 for r in (story.story_flags.get("hall_of_fame_records") or []) if str(r.get("region")).upper() == "SINNOH")


_SEEN = {}


def wins(story):
    """Battleground battles won (the Villa's Guest Set wants 50; Sinnoh G6, 12-14). A win leaves its day's flag
    "battleground_<who>@<date>", forgotten the next time that trainer is met: each is kept here first, in "battleground_won"."""
    f = story.story_flags
    sig = (len(f), next(reversed(f), None))   # (a new flag is the newest: nothing new since the last look, asked every frame)
    if _SEEN.get(id(f)) == sig:
        return len(f.get("battleground_won") or [])
    won = set(f.get("battleground_won") or [])
    new = {k for k, v in f.items() if k.startswith("battleground_") and "@" in k and v} - won
    if new:
        f["battleground_won"] = sorted(won | new)
    _SEEN[id(f)] = (len(f), next(reversed(f), None))
    return len(won | new)


def condition(story, arg):
    wins(story)   # (seen whenever who stands here today is asked: before a win's flag can be forgotten)
    if arg == "weekend":
        return _today().weekday() >= 5
    if arg == "weekday":
        return _today().weekday() < 5
    if arg == "hof20":
        return hof_entries(story) >= HOF_STRONG
    if arg == "hof_under20":
        return hof_entries(story) < HOF_STRONG
    if ":" in arg:
        spot, key = arg.split(":", 1)
        p = picks()
        return spot.isdigit() and int(spot) < len(p) and p[int(spot)] == key
    return arg in picks()
