"""The Great Marsh's Pokemon of the day (Sinnoh G3, 12-13), Platinum's way (pokeplatinum
src/overlay006/great_marsh_daily_encounters.c, great_marsh_binoculars.c, res/field/maps/encounters_great_marsh_lookout.json):

Each day one random number picks a Pokemon for each of the six areas (5 bits an area, an index 0-31 into a list of 32);
before the National Pokedex the list is BEFORE, after it AFTER (Kangaskhan, Kecleon, Drapion, Paras, Exeggcute...). That
Pokemon takes the area's grass slots 6 and 7 (5% each: a tenth of the encounters), which in the game's own table are
Wooper's - so here a tenth moves from Wooper to it (adjust(), called from route_encounters.py for GREAT_MARSH's zones).

The Observatory's binoculars in Pastoria (event {"world": "great_marsh", "binoculars": true}) look over random spots of
the marsh, a Pokemon from that area's grass each time (Platinum: BINOCULARS_CYCLE_COUNT looks, each a random slot)."""
import datetime
import hashlib
import random

AREA = "GREAT_MARSH"
WOOPER = "194"
SHARE = 10   # (slots 6 and 7: 5% + 5% of a pool that adds up to 100)
LOOKS = 4
BEFORE = [194, 194, 194, 455, 451, 453, 195, 194, 451, 453, 195, 194, 194, 194, 194, 194, 451, 453, 451, 455, 193, 194, 194,
          194, 194, 357, 194, 194, 451, 455, 453, 114]
AFTER = [454, 352, 352, 455, 451, 453, 195, 452, 451, 453, 195, 115, 46, 452, 102, 102, 451, 453, 451, 455, 193, 285, 46, 115,
         316, 357, 316, 285, 451, 455, 453, 114]


def _today():
    return datetime.date.today()


def area_number(zone_key):
    """0-5 for the zones "area_1".."area_6", else None."""
    try:
        n = int(str(zone_key or "").rsplit("_", 1)[1]) - 1
    except (IndexError, ValueError):
        return None
    return n if 0 <= n < 6 else None


def daily(story, n, date=None):
    """Today's Pokemon (a species id) for area n (0-5)."""
    seed = int(hashlib.md5(f"great_marsh:{(date or _today()).isoformat()}".encode()).hexdigest(), 16)
    table = AFTER if story.story_flags.get("unlocked_national_dex") else BEFORE
    return table[(seed >> (5 * n)) & 31]


def adjust(game, pool, area_key, zone_key, date=None):
    """A Great Marsh area's grass with today's Pokemon in slots 6 and 7 (a tenth, taken from Wooper's share)."""
    n = area_number(zone_key)
    if area_key != AREA or n is None or not pool or pool.get(WOOPER, 0) < SHARE:
        return pool
    pool = dict(pool)
    sp = str(daily(game.story_manager, n, date))
    pool[WOOPER] -= SHARE
    pool[sp] = pool.get(sp, 0) + SHARE
    if not pool[WOOPER]:
        del pool[WOOPER]
    return pool


def _name(game, sp):
    try:
        return str(game.loader.fetch_specific(int(sp)).get("name", sp)).title()
    except Exception:
        return str(sp)


def look(game, rng=None, date=None):
    """The binoculars: [(area 1-6, species)] for LOOKS random spots of the marsh, each a Pokemon of that area's grass."""
    rng = rng or random.Random()
    data = game.loader.area_data
    zones = (data.get("STORY_PROGRESSION", {}).get(AREA) or {}).get("zone_pools") or {}
    out = []
    for _ in range(LOOKS):
        z = rng.choice(sorted(zones))
        pool = adjust(game, data.get(zones[z]) or {}, AREA, z, date)
        if not pool:
            continue
        sp = rng.choices(list(pool), weights=list(pool.values()))[0]
        out.append((area_number(z) + 1, int(sp)))
    return out


def event(state, ev, lines, show):
    game = state.game
    if ev.get("binoculars"):
        seen = look(game)
        out = ["You looked through the binoculars..."]
        out += [f"Area {a}: a wild {_name(game, sp)} is out in the marsh!" for a, sp in seen]
        out.append("The Pokemon in the Great Marsh seem to change from day to day.")
        return show(out)
    return show(lines or ["..."])
