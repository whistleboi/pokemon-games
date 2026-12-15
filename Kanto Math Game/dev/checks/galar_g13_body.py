# Galar canon gaps, G13 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): the Cram-o-matic (Hyde's 500 W, Apricorn balls,
# special and standard recipes), Armorite Ore (Isle raids, Digging Ma, the Dojo's move tutor, Digging Pa, the EV reset).
# Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g13
import json
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_cram as gc, galar_armorite as ga, galar_watts as gw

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


def people(m):
    out = []
    for r in [m] + [v for v in (m.get("rooms") or {}).values() if isinstance(v, dict)]:
        for o in r.get("people", []):
            out += [c for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
    return out


def ev_of(area, world, **kw):
    return [c for c in people(_tm[area]) if isinstance(c.get("event"), dict) and c["event"].get("world") == world
            and all(c["event"].get(k) == v for k, v in kw.items())]


def mk(pid, lv=50):
    from src.pokemon.data import Pokemon
    q = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=3.125)
    q.level = lv
    q.current_hp = q.get_max_hp()
    return q


print("1) the Cram-o-matic's tables")
check(len(gc.INPUT_KEYS) == 295 and len(gc.data.OUTPUTS) == 18, "Bulbapedia's 295 inputs, 18 types' outputs")
check(gc.key("King's Rock") == "KINGS_ROCK" and gc.key("Black Apricorn") == "BLK_APRICORN" and gc.key("Health Feather") == "HEALTH_WING"
      and gc.key("Exp. Candy L") == "EXP_CANDY_L" and gc.key("Never-Melt Ice") == "NEVER_MELT_ICE", "names to our item keys")
check([gc.column(t) for t in (8, 20, 22, 30, 32, 152, 160)] == [0, 0, 1, 1, 2, 14, 14], "the total's columns")
check(gc.result(g, ["BOTTLE_CAP", "POTION" if "POTION" in gc.INPUT_KEYS else "ORAN_BERRY", "BOTTLE_CAP", "BOTTLE_CAP"]) == ("GOLD_BOTTLE_CAP", 1),
      "three Bottle Caps (1st, 3rd, 4th): a Gold Bottle Cap")
check(gc.result(g, ["ARMORITE_ORE", "ORAN_BERRY", "ARMORITE_ORE", "ARMORITE_ORE"]) == ("PP_UP", 1), "three Armorite Ore: a PP Up")
balls = {gc.result(g, ["RED_APRICORN"] * 4, random.Random(s))[0] for s in range(400)}
check(balls <= {"POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "REPEAT_BALL", "LEVEL_BALL", "SAFARI_BALL", "SPORT_BALL"}
      and {"POKE_BALLS", "GREAT_BALL", "ULTRA_BALL", "REPEAT_BALL"} <= balls, f"four Red Apricorns: Red's balls ({sorted(balls)})")
# Charcoal (Fire 32) + three Cheri (Fire 2) = 38 -> Fire's 3rd column (32-40): TR41 Blaze Kick
_o = gc.result(g, ["CHARCOAL", "CHERI_BERRY", "CHERI_BERRY", "ORAN_BERRY"])
check(_o == ((gw.tr(g, 41) or ("STAR_PIECE",))[0], 1), f"standard: Charcoal first, total 38 -> TR41 as our TM ({_o})")
_o = gc.result(g, ["ORAN_BERRY", "CHERI_BERRY", "ORAN_BERRY", "CHERI_BERRY"])   # (Poison, 8 -> Black Sludge)
check(_o == ("BLACK_SLUDGE", 1), f"the first item's type picks the row: Oran (Poison), total 8 -> Black Sludge ({_o})")

print("2) Hyde and the machine")
_cm = ev_of("ISLE_OF_ARMOR", "galar_cram")
check(len(_cm) == 1, "the Cram-o-matic in the Master Dojo")
story.inventory.update({"ORAN_BERRY": 3, "CHERI_BERRY": 2})
gw.add(story, 600)
st = town("ISLE_OF_ARMOR", (20, 18), room="dojo")
_picks = []
import src.world.galar_jobs as gj
_real_pick = gj._pick
gj._pick = lambda s, title, rows, chose, lines=(): _picks.append((title, rows, chose))
gc.event(st, _cm[0]["event"], [], lambda ls: None)
_picks[-1][2]("pay")
check(F.get(gc.ON_FLAG) and gw.watts(story) == 100, "Hyde: 500 W and it works")
gc.event(st, _cm[0]["event"], [], lambda ls: None)
for k in ("ORAN_BERRY", "CHERI_BERRY", "ORAN_BERRY", "CHERI_BERRY"):
    _picks[-1][2](k)
check(story.inventory.get("BLACK_SLUDGE") == 1 and story.inventory.get("ORAN_BERRY") == 1 and not story.inventory.get("CHERI_BERRY"),
      "four fed in, one out (the picked items leave the Bag)")

print("3) Armorite Ore")
check(g.assets.get_item_image("ARMORITE_ORE") is not None, "Shield's own icon")
_tu, _pa, _ma = ev_of("ISLE_OF_ARMOR", "galar_armorite", who="tutor"), ev_of("ISLE_OF_ARMOR_NORTH", "galar_armorite", who="pa"), \
    ev_of("ISLE_OF_ARMOR_NORTH", "galar_armorite", who="ma")
_ev = ev_of("ISLE_SEA_SOUTHEAST", "galar_armorite", who="evs")
check(len(_tu) == len(_pa) == len(_ma) == len(_ev) == 1, "the tutor, Digging Pa and Ma, the EV woman are on the maps")
story.current_area_key = "ISLE_OF_ARMOR"
n0 = ga.have(story)
ga.raid_ore(story, random.Random(1))
check(1 <= ga.have(story) - n0 <= 3, "a won Isle raid: 1-3 ore")
story.current_area_key = "WILD_AREA"
check(ga.raid_ore(story) == [], "not elsewhere")
gw.add(story, 500)
n0 = ga.have(story)
check(ga.ma_dig(story) and ga.have(story) > n0 and gw.watts(story) == 100, "Digging Ma: 500 W for ore")
check(ga.ma_dig(story) is None, "...not without the Watts")
story.inventory["ARMORITE_ORE"] = 7
w0 = gw.watts(story)
check(ga.pa_dig(story) and gw.watts(story) > w0 and not ga.have(story), "Digging Pa: seven ore for Watts")
stock = ga.tutor_stock(g)
check(len(stock) == 14 and stock[0][1] == "GRASSY-GLIDE", f"the tutor's moves with TMs here ({len(stock)})")
story.inventory["ARMORITE_ORE"] = 6
ga.event(st, _tu[0]["event"], [], lambda ls: None)
_picks[-1][2](stock[0][0])
check(story.inventory.get(stock[0][0]) and ga.have(story) == 1, "five ore: the move's TM")
p = mk(25); p.evs = {"SPEED": 252, "ATTACK": 100}
story.player_team = [p]
story.inventory["ARMORITE_ORE"] = 10
ga.event(st, _ev[0]["event"], [], lambda ls: None)
_picks[-1][2](0)
check(p.evs == {} and not ga.have(story), "ten ore: its EVs reset")
check(("ARMORITE_ORE", 1980) in gw.HIGHLIGHTS, "Snowslide Slope's highlight list has it")
gj._pick = _real_pick

print(f"##### {len(fails)} failures")
