"""Hidden items, found once - or, in Paldea, new each day as in Scarlet (F9, 12-12): the glints on the ground come back
the next day, each with something new from what that map hides. The found flag holds the day it was found (True: found for
good; an older save's Paldea finds come back too)."""
import datetime
import random

DAILY = ("PALDEA",)


def _day():
    return datetime.date.today().toordinal()


def daily(story):
    return getattr(story, "get_current_region", lambda: "")() in DAILY


def found(story, flag):
    v = story.story_flags.get(flag)
    return v == _day() if v and daily(story) else bool(v)


def mark(story, flag):
    story.story_flags[flag] = _day() if daily(story) else True


def today(story, hidden, flag, item):
    """What's there: the spot's own item the first time, then (Paldea) the day's pick from all this map hides."""
    if not daily(story) or not story.story_flags.get(flag):
        return item
    return random.Random(f"{flag}@{_day()}").choice(sorted(str(v) for v in hidden.values()))
