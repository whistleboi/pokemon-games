# Galar canon gaps, G11 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): Watts - the wallet, the dens' daily Watts, the
# Wishing Piece thrown into a den, the nine Watt Traders and their stock by Bulbapedia's daily rule, the Digging Duo for
# 500 W. Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g11
import datetime
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_watts as gw
from src.world import galar_dig
from src.pokemon import items as itemlib, tms

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
F = story.story_flags
F.update({"starter_galar": 810, "galar_version": "SHIELD"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
day = [datetime.date(2026, 12, 15)]
gw.TODAY = lambda: day[0]


def people(m):
    ns = sorted((y, x) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N")
    return [((x, y), c) for (y, x), o in zip(ns, m.get("people", [])) for c in (o if isinstance(o, list) else [o])
            if isinstance(c, dict)]


print("1) the traders on the maps")
_where = {}
for t, m in _tm.items():
    if isinstance(m, dict) and "art" in m:
        for at, c in people(m):
            if (c.get("event") or {}).get("world") == "galar_watts":
                _where[c["event"]["trader"]] = (t, at)
check(set(_where) == set(gw.TRADERS), f"all nine Watt Traders placed ({sorted(_where)})")
check(_where.get("honor", ("",))[0] == "ISLE_OF_ARMOR" and _where.get("snowslide", ("",))[0] == "CROWN_TUNDRA",
      f"the Fields of Honor's and Snowslide Slope's ({_where.get('honor')}, {_where.get('snowslide')})")

print("2) the daily stock (Bulbapedia's rule)")
d0 = datetime.date.fromordinal(50 * 14000)   # (a day whose number is 0 mod 50: the Meetup Spot's first TR is TR00)
s = gw.wild_stock(g, "meetup", d0)
_moves = [tms.move_of(g, k) for k, _ in s[2:]]
check(s[0] == ("NET_BALL", 50) and s[1] == ("WISHING_PIECE", 3000) and _moves == ["SWORDS-DANCE", "OUTRAGE",
      "HYPER-VOICE", "EARTH-POWER", "POLLEN-PUFF"], f"TR00 day: a Net Ball, a Wishing Piece, TR00/24/42/67/96 ({_moves})")
s2 = gw.wild_stock(g, "axewell", d0)
check(tms.move_of(g, s2[2][0]) == "LOW-KICK" and s2[0][0] == "HEAL_BALL" and [p for _, p in s2[2:3]] == [3000],
      f"the next trader: seven on (TR07; 7 mod 9: a Heal Ball) ({s2[:3]})")
s3 = gw.wild_stock(g, "meetup", datetime.date.fromordinal(50 * 14000 + 47))
check(s3[0][0] == "REPEAT_BALL", "TR47 first: a Repeat Ball")
check(gw.wild_stock(g, "meetup", d0 + datetime.timedelta(days=1)) != s, "a new stock the next day")
check(gw.stock(g, "honor")[-1] == ("WISHING_PIECE", 3000) and len(gw.stock(g, "honor")) == 8, "the Fields of Honor's fixed stock")
_t = gw.stock(g, "snowslide")
check(len(_t) >= 13 and ("HYPER_POTION", 80) in _t and ("WISHING_PIECE", 3000) in _t, f"Snowslide Slope's: 3 balls, a Hyper Potion, a Wishing Piece, TRs ({len(_t)})")
_all = [k for k, _ in gw.HONOR + gw.BALLS + gw.TUNDRA_BALLS + gw.HIGHLIGHTS]
_none = [k for k in _all if not (itemlib.describe(k) or itemlib.describe_extra(g, k))]
check(not _none, f"every item they sell exists ({_none})")

print("3) dens and Wishing Pieces")
story.current_area_key = "WILD_AREA"
check(gw.raid_area(g), "the Wild Area has dens")
w0 = gw.watts(story)
lines = gw.at_den(story)
check(gw.watts(story) == w0 + 300 and lines, f"a den's Watts: 300 the day's first time ({gw.watts(story) - w0})")
check(gw.at_den(story) == [] and gw.watts(story) == w0 + 300, "not again the same day")
day[0] += datetime.timedelta(days=1)
gw.at_den(story)
check(gw.watts(story) == w0 + 600, "again the next day")
F["gl_eternatus"] = True
day[0] += datetime.timedelta(days=1)
gw.at_den(story)
check(gw.watts(story) == w0 + 2600, "2,000 W once Eternatus is caught")
story.inventory["WISHING_PIECE"] = 1
from src.states.systems.bag import BagState
bag = BagState(g, g.current_state); g.change_state(bag)
bag.selected_item = "WISHING_PIECE"
bag._use_field_item("WISHING_PIECE")
settle(5)
check(story.inventory.get("WISHING_PIECE") == 0 and F.get("gl_wish_star") in (4, 5)
      and "WILD_AREA" not in F.get("gl_watts_dens", {}), "a Wishing Piece: used, the den glows again, a 4-5 star raid promised")
check(gw.wish_star(story) in (4, 5) and gw.wish_star(story) is None, "the promise is used once")
story.current_area_key = "MOTOSTOKE"
story.inventory["WISHING_PIECE"] = 1
bag = BagState(g, g.current_state); g.change_state(bag)
bag._use_field_item("WISHING_PIECE")
check(story.inventory.get("WISHING_PIECE") == 1, "no den in a town: kept")

print("4) buying and digging")
gw.add(story, -gw.watts(story))
check(gw.buy(g, "NET_BALL", 50).startswith("You haven't") and not story.inventory.get("NET_BALL"), "no Watts, no sale")
gw.add(story, 5000)
k = gw.tr(g, 2)[0]
check(gw.buy(g, k, 5000).startswith("Here") and story.inventory.get(k) == 1 and gw.watts(story) == 0, "TR02 (Flamethrower) for 5,000 W")
story.inventory["NET_BALL"] = story.MAX_ITEMS
gw.add(story, 50)
check("can't hold" in gw.buy(g, "NET_BALL", 50) and gw.watts(story) == 50, "a full Bag: no sale, the Watts stay yours")
gw.add(story, -50); story.inventory.pop("NET_BALL")
check(galar_dig.PRICE == 500, "the Digging Duo: 500 W a dig")
gw.add(story, 500)
st = town("WILD_AREA_NORTH", (214, 236))
talk(st, "Digger")
until(["PickListState"]).pick(True); settle(40)
check(gw.watts(story) == 0 and "W." in heard(), f"a dig paid in Watts ({gw.watts(story)})")
t, at = _where["meetup"]
st = town(t, (at[0], at[1] + 1), face=(0, -1))
talk(st, "Watt Trader"); settle(5)
check(type(g.current_state).__name__ == "WattShopState", f"the Meetup Spot's trader opens his shop ({type(g.current_state).__name__})")

print(f"##### {len(fails)} failures")
