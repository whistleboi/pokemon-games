"""The game's clock (12-01): the real clock, shifted where a game shifts it. Ultra Moon's side of Alola runs 12 hours
off the real time (src/world/alola_version.py VERSIONS "clock_shift": day is night and night is day), as Sun / Moon and
Ultra Sun / Ultra Moon do; everywhere else it is the real clock. Day / night wild Pokemon, "time:" story conditions,
time-of-day evolutions, the Dusk Ball, Shaymin's Sky Forme and the battle backgrounds all read it.

The story manager binds itself here when it is made (the newest one is the game's)."""
import datetime

_story = None


def bind(story):
    global _story
    _story = story


def shift_hours():
    s = _story
    if s is None:
        return 0
    try:
        if s.get_current_region() != "ALOLA":
            return 0
        from src.world import alola_version
        v = alola_version.info(s)
        return int((v or {}).get("clock_shift") or 0)
    except Exception:
        return 0


def now():
    return datetime.datetime.now() + datetime.timedelta(hours=shift_hours())
