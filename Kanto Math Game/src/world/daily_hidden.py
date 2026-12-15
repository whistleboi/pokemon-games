"""Hidden items, found once - or, in Paldea, new each day as in Scarlet (F9, 12-12): the glints on the ground come back
the next day, each with something new from what that map hides. The found flag holds the day it was found (True: found for
good; an older save's Paldea finds come back too).
FireRed's Berry Forest: its hidden Berries are "recurring" - FireRed has no clock, so they come back every 1,500 steps (Kanto
loose ends, 12-14). The found flag holds "s<steps walked then>"."""
import datetime
import random

DAILY = ("PALDEA",)
RECUR = {"BERRY_FOREST": 1500}   # (area: steps till its hidden items come back)


def _recur(flag):
    for area, n in RECUR.items():
        if str(flag).startswith(f"hidden_{area}_"):
            return n
    return 0


def steps(story):
    """Steps walked, every region together (the Feats' count: src/world/feats.py)."""
    return sum(int((c or {}).get("steps", 0)) for c in (getattr(story, "feat_counts", None) or {}).values())


def _day():
    return datetime.date.today().toordinal()


def daily(story):
    return getattr(story, "get_current_region", lambda: "")() in DAILY


def found(story, flag):
    v = story.story_flags.get(flag)
    n = _recur(flag)
    if n and v:
        return steps(story) - (int(v[1:]) if isinstance(v, str) and v.startswith("s") else 0) < n
    return v == _day() if v and daily(story) else bool(v)


def mark(story, flag):
    if _recur(flag):
        story.story_flags[flag] = f"s{steps(story)}"
        return
    story.story_flags[flag] = _day() if daily(story) else True


def today(story, hidden, flag, item):
    """What's there: the spot's own item the first time, then (Paldea) the day's pick from all this map hides."""
    if not daily(story) or not story.story_flags.get(flag):
        return item
    return random.Random(f"{flag}@{_day()}").choice(sorted(str(v) for v in hidden.values()))
