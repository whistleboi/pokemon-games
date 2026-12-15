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


def own_shift(story, region):
    """Hours a save has moved a region's clock on itself (12-14, Jordan: Legends: Z-A's benches - resting moves Lumiose's
    clock forward to nightfall or morning, and it stays that far ahead; story_flags["clock_shift_minutes"] {region: minutes})."""
    return float(((getattr(story, "story_flags", None) or {}).get("clock_shift_minutes") or {}).get(region, 0)) / 60.0


def rest_until(story, region, hour):
    """Move the region's own clock forward to the next hour:00 (a bench's rest). The minutes moved."""
    s = _story
    try:
        reg = s.get_current_region() if s is not None else region
    except Exception:
        reg = region
    t = now() if reg == region else datetime.datetime.now() + datetime.timedelta(hours=own_shift(story, region))
    target = t.replace(hour=int(hour), minute=0, second=0, microsecond=0)
    if target <= t:
        target += datetime.timedelta(days=1)
    mins = (target - t).total_seconds() / 60.0
    shifts = story.story_flags.setdefault("clock_shift_minutes", {})
    shifts[region] = float(shifts.get(region, 0)) + mins
    return mins


def shift_hours():
    s = _story
    if s is None:
        return 0
    try:
        reg = s.get_current_region()
        own = own_shift(s, reg)
        if reg != "ALOLA":
            return own
        from src.world import alola_version
        v = alola_version.info(s)
        shift = int((v or {}).get("clock_shift") or 0)
        if v and REVERSE.get(getattr(s, "current_area_key", None)) == v.get("key"):
            other = alola_version.VERSIONS["MOON" if v["key"] == "SUN" else "SUN"]
            shift = int(other.get("clock_shift") or 0)
        return shift + own
    except Exception:
        return 0


def now():
    return datetime.datetime.now() + datetime.timedelta(hours=shift_hours())


# ---- The parts of the day (12-14, Jordan via the hub: one game-wide day / night that every region hooks into).
# One clock, now() above; these name its hours. Every region asks here - music, wild Pokemon, battle backgrounds,
# evolutions, story "time:" conditions, the phones, map tints - and keeps its own content (which tracks, which tables).
# The hours are the ones each of those used before, so nothing a player sees changed when they were folded in here:
#   late_night  0:00-3:59  (part of the night; Hisui's late-night music key)
#   morning     4:00-9:59  (HeartGold / SoulSilver's morning: Johto's morning tables, the phones)
#   day        10:00-16:59
#   evening    17:00-19:59 (the evening battle backgrounds and EVE music, the Gym Leaders' phone times)
#   night      20:00-23:59
# and "dark" (is_night): 20:00-5:59, the games' night for wild Pokemon, evolutions, the Dusk Ball, Shaymin and story
# "time:night" - it overlaps the first two hours of the morning, as it always has here.
PARTS = (("late_night", 0, 4), ("morning", 4, 10), ("day", 10, 17), ("evening", 17, 20), ("night", 20, 24))
NAMES = tuple(p[0] for p in PARTS)


def _hour(t=None):
    if isinstance(t, int):
        return t % 24
    return (t or now()).hour


def part(t=None):
    """The part of the day now (or at t: a datetime or an hour): late_night, morning, day, evening or night."""
    h = _hour(t)
    return next(n for n, a, b in PARTS if a <= h < b)


def is_night(t=None):
    """The games' night, 20:00-5:59: wild Pokemon's night tables, night evolutions, the Dusk Ball, story time:night."""
    h = _hour(t)
    return h < 6 or h >= 20


def battle_tag(t=None):
    """The battle backgrounds' and music's time: "night" (20:00-5:59), "eve" (17:00-19:59) or "" (day)."""
    h = _hour(t)
    return "night" if h < 6 or h >= 20 else "eve" if h >= 17 else ""


def three(t=None):
    """HeartGold / SoulSilver's three times: morning 4:00-9:59, day 10:00-19:59, night 20:00-3:59 (Johto's phone)."""
    h = _hour(t)
    return "morning" if 4 <= h < 10 else "day" if 10 <= h < 20 else "night"


def four(t=None):
    """Four times, the late night folded into the night: morning, day, evening, night (the Gym Leaders' phone)."""
    p = part(t)
    return "night" if p == "late_night" else p


def music_pick(variants, tag=None, t=None):
    """A place's track by the time of day, from its {KEY: track} variants. The plain keys as always - NIGHT, EVE (else
    DAY), DAY by battle_tag - and before them the part's own key where the region gave one: MORNING (4:00-9:59),
    LATE_NIGHT (0:00-3:59), EVENING. tag: battle_tag() already worked out (the music's own source)."""
    tag = battle_tag(t) if tag is None else tag
    p = part(t)
    own = {"morning": ("MORNING",) if tag in ("", "night") else (),
           "late_night": ("LATE_NIGHT",) if tag == "night" else (),
           "evening": ("EVENING",) if tag == "eve" else ()}.get(p, ())
    plain = {"night": ("NIGHT",), "eve": ("EVE", "DAY")}.get(tag, ("DAY",))
    for k in own + plain:
        if variants.get(k):
            return variants[k]
    return None


def wild_pool_keys(area_data, t=None):
    """The area's wild-Pokemon tables to try now, in order: its morning table in the morning (4:00-9:59, Johto's),
    its night or day table (night 20:00-5:59), then its plain one. Keys of area_data, not yet looked up."""
    h = _hour(t)
    out = []
    if 4 <= h < 10 and area_data.get("morning_pool_percentages"):
        out.append(area_data["morning_pool_percentages"])
    k = area_data.get("night_pool_percentages" if is_night(h) else "day_pool_percentages")
    if k:
        out.append(k)
    return out


def time_condition(value, t=None):
    """A story condition "time:<value>": night / day (dark or not, as always), or any part's name, or several
    joined by commas ("time:evening,night")."""
    want = [v.strip().lower() for v in str(value).split(",") if v.strip()]
    for v in want:
        if v == "night" and is_night(t) or v == "day" and not is_night(t) or v in NAMES and v not in ("night", "day") and part(t) == v:
            return True
    return False
