"""The game's clock (12-01): the real clock, shifted where a game shifts it. Ultra Moon's side of Alola runs 12 hours
off the real time (src/world/alola_version.py VERSIONS "clock_shift": day is night and night is day), as Sun / Moon and
Ultra Sun / Ultra Moon do; everywhere else it is the real clock. Day / night wild Pokemon, "time:" story conditions,
time-of-day evolutions, the Dusk Ball, Shaymin's Sky Forme and the battle backgrounds all read it.

The Lakes' reverse world (12-09, ROADMAP_ALOLA A4): your own side's lake is reached only through the altar's Ultra
Wormhole - it lies in the other game's world (Lake of the Moone "can normally only be accessed in Sun", Bulbapedia), so
there the clock is the other side's: the Sun side at the Lake of the Sunne runs Moon's 12 hours off, the Moon side at
the Lake of the Moone runs the real clock.

The story manager binds itself here when it is made (the newest one is the game's)."""
import datetime

_story = None
# {a lake: the side for whom it is the reverse world (reached through the wormhole)}
REVERSE = {"LAKE_OF_THE_SUNNE_MOONE": "SUN", "LAKE_OF_THE_MOONE": "MOON"}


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
        shift = int((v or {}).get("clock_shift") or 0)
        if v and REVERSE.get(getattr(s, "current_area_key", None)) == v.get("key"):
            other = alola_version.VERSIONS["MOON" if v["key"] == "SUN" else "SUN"]
            shift = int(other.get("clock_shift") or 0)
        return shift
    except Exception:
        return 0


def now():
    return datetime.datetime.now() + datetime.timedelta(hours=shift_hours())
