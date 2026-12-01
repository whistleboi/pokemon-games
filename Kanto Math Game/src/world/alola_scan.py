"""Island Scan (Sun and Moon / Ultra Sun and Ultra Moon; Alola batch 16c, 12-01; questions/ALOLA.md 10): after the first
grand trial, once a real day, at a Pokemon Center's scanner - today's Pokemon for the island you're on (the merged list:
Sun and Moon's in even weeks, Ultra Sun and Ultra Moon's in odd ones, alola_scan_data.SCAN). It waits in its own place
for an hour of play (real time): walk there and it is among the wild Pokemon, once (src/world/beast_hunt.py "scan").

Region hooks: event {"world": "alola_scan"} - scan; condition "world:alola_scan:waiting" - one is out there now.
"""
import datetime
import time

from src.world.alola_scan_data import SCAN, ISLAND_OF

FLAG = "al_scan_visitor"
HOUR = 3600
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def today_entry(island, date=None):
    date = date or __import__("src.world.game_clock", fromlist=["now"]).now().date()   # (the game's clock: the Moon side's day moves with its 12 hours, as USUM's)
    rows = [r for r in SCAN if r[0] == island and r[1] == date.weekday()]
    if not rows:
        return None
    want = "SM" if date.isocalendar()[1] % 2 == 0 else "USUM"
    return next((r for r in rows if r[5] == want), rows[0])


def waiting(story):
    v = story.story_flags.get(FLAG)
    return isinstance(v, dict) and float(v.get("until", 0)) > time.time()


def condition(story, arg):
    if arg == "waiting":
        return waiting(story)
    return False


def event(state, ev, lines, show):
    game = state.game
    story = game.story_manager
    flags = story.story_flags
    today = __import__("src.world.game_clock", fromlist=["now"]).now().date().isoformat()
    if flags.get("al_scan_date") == today:
        return show(list(lines or []) + ["Island Scan: one scan a day. Come back tomorrow!"])
    island = ISLAND_OF.get(story.current_area_key)
    row = today_entry(island) if island else None
    if row is None:
        return show(list(lines or []) + ["Island Scan: nothing special on this island today. Try again tomorrow!"])
    _isl, _day, area, sid, lv, _g = row
    flags["al_scan_date"] = today
    flags[FLAG] = {"area": area, "id": int(sid), "level": int(lv), "until": time.time() + HOUR}
    try:
        name = game.loader.fetch_specific(int(sid)).get("name", str(sid)).title()
    except Exception:
        name = "a rare Pokemon"
    try:
        where = game.loader.area_data["STORY_PROGRESSION"][area].get("route_name", area)
    except Exception:
        where = area
    show(list(lines or []) + ["Island Scan: today is %s! %s is in %s - for one hour." % (DAYS[_day], name, where)])
