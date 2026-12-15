# Galar canon gaps, G13 batches 1-2 (12-15, ROADMAP_GALAR "Canon gaps"): the Cram-o-matic (Hyde's 500 W, Apricorn balls,
# special and standard recipes), Armorite Ore (Isle raids, Digging Ma, the Dojo's move tutor, Digging Pa, the EV reset); batch 2:
# Restricted Sparring, the rival's and Honey's daily rematches, Watt donations + the vending machine, Regina's trades.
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

print("4) Restricted Sparring (batch 2)")
from src.world import galar_dojo as gd, battle_points as bpts
from src.pokemon import data as _pd
check(len(ev_of("ISLE_OF_ARMOR", "galar_dojo", who="spar")) == 1 and len(ev_of("ISLE_OF_ARMOR", "galar_dojo", who="rival")) == 2
      and len(ev_of("ISLE_OF_ARMOR", "galar_dojo", who="honey")) == 1 and len(ev_of("ISLE_OF_ARMOR", "galar_dojo", who="vending")) == 1,
      "the Sparring student, the rival, Honey and the vending student in the Dojo")
check(len(ev_of("ISLE_SEA_SOUTHEAST", "galar_dojo", who="regina")) + len(ev_of("ISLE_OF_ARMOR_NORTH", "galar_dojo", who="regina")) == 3,
      "Regina's three spots")
_tm = __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))
check(not [1 for k, m in _tm.items() if k.startswith("ISLE_SEA") for p in m["people"] if p.get("text") == "Townsperson"],
      "...and no Townspeople at her other spots on the sea maps (12-15)")
fire = [mk(4, 60), mk(37, 40), mk(58, 30), mk(150, 70), mk(5, 20)]
story.player_team = fire
pool = gd.able(story, "FIRE")
check([i for i, _p in pool] == [0, 1, 2, 4], "Fire types, Mewtwo never")
fire[0].held_item = fire[1].held_item = "CHARCOAL"
check(not gd.fits(story, [0], 1) and gd.fits(story, [0], 2), "no two holding the same item")
fire[1].held_item = None
fire[0].current_hp = 1
run = gd.start(story, "FIRE", [0, 1, 2])
check(fire[0].current_hp == fire[0].get_max_hp() and run["heals"] == 2, "begun healed, two rests")
bp0 = bpts.bp(story)
lines = [gd.won(story) for _ in range(4)]
check(bpts.bp(story) - bp0 == 12, "3 BP a win")
l5 = gd.won(story)
check(bpts.bp(story) - bp0 == 12 + 20 + 30 and "FIRE" in gd.spar(story)["five"], "the fifth: 20 BP, and 30 more the first time")
gd.won(story); gd.won(story); gd.won(story); gd.won(story); bp1 = bpts.bp(story); gd.won(story)
check(bpts.bp(story) - bp1 == 20, "the tenth: 20 BP, no bonus again")
fire[2].current_hp = 3
gd.spar(story)["run"]["snap"] = gd._snap([fire[i] for i in run["idx"]])
check(gd.heal(story) and fire[2].current_hp == fire[2].get_max_hp() and gd.heal(story) and not gd.heal(story), "two rests, no third")
# a real battle: only the three go in, at Lv 50, the record kept when it's lost
gd.battle(g)
bs = g.current_state
bs = getattr(bs, "next_state", None) or bs
check(len(story.player_team) == 3 and getattr(bs, "facility", {}).get("world") == "galar_dojo"
      and bs.battle_options.get("level_cap") == 50, "the battle: the three only, Lv 50 cap")
out = gd.after_battle(g, {"world": "galar_dojo", "spar": True}, False)
check(len(story.player_team) == 5 and gd.spar(story)["run"] is None and gd.spar(story)["best"]["FIRE"] == 10
      and "ends at 10" in out[0], "lost: the team back, the streak's 10 kept")
gd.spar(story)["five"] = list(gd.TYPES[:-1])
gd.spar(story)["run"] = {"type": "FAIRY", "idx": [0, 1, 2], "streak": 4, "heals": 2, "snap": gd._snap(fire[:3])}
gd.won(story)
check(story.story_flags.get(gd.TEE), "all eighteen: the Casual Tee")

print("5) the daily rematches")
F["galar_version"] = "SHIELD"
ri = gd.rival_info(story)
check(ri["name"] == "Avery" and ri["team"] == [2021, 528, 65, 2023] and ri["battle_options"]["foe_dynamax_slot"] == 3,
      "Avery's rematch team (Bulbapedia), Slowbro Dynamaxes")
F["gl_gst_won"] = True
check(gd.rival_info(story)["team"][-1] == 2030 and gd.rival_info(story)["levels"][-1] == 70, "after the Star Tournament: Slowking, Lv 70")
F["gl_ioa_gift"] = 1
check(gd.honey_info(story)["team"][-1] == 9, "Honey: Blastoise when you took Bulbasaur")
gd.TODAY = "2026-12-15"
gd.after_battle(g, {"world": "galar_dojo", "day": gd.RIVAL_DAY}, True)
check(gd.done_today(story, gd.RIVAL_DAY), "won: done for today")
gd.TODAY = "2026-12-16"
check(not gd.done_today(story, gd.RIVAL_DAY), "...tomorrow again")

print("6) donations, the vending machine, Regina")
gw.add(story, 40000)
got = gd.donate(story, 35000)
check(gd.donated(story) == 35000 and any("Fresh Water" in l for l in got) and [k for k, _p in gd.drinks(story)] == ["FRESH_WATER"],
      "35,000 W: the vending machine with Fresh Water")
check(gd.donate(story, 10000) is None, "not more than you have")
F[gd.DONATED] = 1000000
check(gd.vitamins(story) == ["PROTEIN", "IRON", "CALCIUM", "ZINC", "HP_UP", "CARBOS"], "the vitamins")
F.pop(gd.REGINA_WANT, None)
want, give = gd.regina_ask(story, random.Random(3))
check((want, give) in [t[:2] for t in gd.regina_list(story)] and all(t[2] != "SW" for t in gd.regina_list(story)),
      f"Regina asks for a Galar-native one, Shield's list ({want} -> {give})")
story.player_team = [mk(want, 30)]
r = gd.regina_trade(g)
check(r and int(story.player_team[0].id) == give and story.player_team[0].level == 15 and F.get("gl_regina_1"),
      "traded: hers at Lv 15, and she moves on")
check(gd.regina_trade(g) is None, "nothing she wants: no trade")

print(f"##### {len(fails)} failures")
