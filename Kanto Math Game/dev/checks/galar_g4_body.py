# Galar canon gaps, tip B (12-14, Jordan's picks - ROADMAP_GALAR "Canon gaps" G4-G6): the Battle Tower as Sword / Shield
# have it (ranks and tiers, Leon before each new tier, rank-up prizes and win milestones, the rental teams, the Mints
# counter and the whole item counter), Marnie's daily match at Spikemuth, the Maximizers' end credits; the Crown Tundra
# extras (the Galarian birds' own moves, the Reins untying Calyrex, full Star Tournament teams, Peony's calls); Sword's own
# wild tables and Route 6's fossil by version. Lean: a fresh Shield game, no save; one Tower battle started, none fought out.
#   bash dev/checks/run.sh galar_g4
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import galar_tower, battle_points
from src.pokemon import fusion, moves as movelib

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
flags = story.story_flags
flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
inv = story.inventory
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def people(m):
    ns = sorted((y, x) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N")
    return [((x, y), o) for (y, x), o in zip(ns, m["people"])]


def opts(o):
    return o if isinstance(o, list) else [o]


def find(m, test):
    return [((x, y), c) for (x, y), o in people(m) for c in opts(o) if isinstance(c, dict) and test(c)]


print("1) G4: the Battle Tower's ranks")
a = galar_tower.state(story)
rec = a["singles"]
check(rec["rank"] == 1 and not galar_tower.leon_next(rec), "a new record: rank 1, Beginner Tier")
_lines = []
for _ in range(2):
    _lines += galar_tower.after_battle(g, {"fmt": "singles", "leon": False}, True)
check(rec["rank"] == 2 and rec["wins"] == 2 and inv.get("RARE_CANDY") == 1, f"two wins: rank 2, its Rare Candy ({_lines[-2:]})")
check(battle_points.bp(story) == 2 + 2 + 3, f"2 BP a win and 3 for rank 2 ({battle_points.bp(story)})")
rec.update(rank=3, at=1)
check(galar_tower.leon_next(rec), "the last battle of rank 3: Leon (into the Poke Ball Tier)")
_lv = galar_tower._leon_info(g, "singles", 3)
check(_lv["team"][0] == 6 and len(_lv["team"]) == 3 and _lv["battle_options"].get("foe_dynamax") and _lv["is_boss_battle"],
      f"Leon: Charizard first (Gigantamaxing), three in all ({_lv['team']})")
check(len(galar_tower._leon_info(g, "doubles", 11)["team"]) == 4, "Leon in Double Battles: four")
_caps = inv.get("BOTTLE_CAP", 0)
_lines = galar_tower.after_battle(g, {"fmt": "singles", "leon": True}, True)
check(rec["rank"] == 4 and inv.get("BOTTLE_CAP", 0) == _caps + 1 and flags.get("gl_tower_leon_card"),
      f"Leon beaten: rank 4, a Bottle Cap, his rare League Card ({_lines})")
_r = rec["rank"]
galar_tower.after_battle(g, {"fmt": "singles", "leon": False}, False)
check(rec["rank"] == _r, "a loss never takes a rank away")
check(galar_tower.milestone(story, 10) == "PP_UP" and galar_tower.milestone(story, 250) == "LANSAT_BERRY"
      and galar_tower.milestone(story, 11) is None, "win milestones: a PP Up at 10, a Lansat Berry at 250")
rec.update(rank=11, master=9)
check(galar_tower.leon_next(rec), "MAX rank: Leon every tenth win")
galar_tower.after_battle(g, {"fmt": "singles", "leon": True}, True)
check(any("TOWER_MASTER" in (getattr(p, "ribbons", None) or []) for p in story.player_team if p),
      "Leon beaten at MAX: the Tower Master Ribbon")
check(a["doubles"]["rank"] == 1, "Double Battles keep a rank of their own")
check(len(galar_tower.RENTALS) == 5 and all(len(s) == 6 for s in galar_tower.RENTAL_SETS.values())
      and all(movelib.info(g, m) for s in galar_tower.RENTAL_SETS.values() for x in s for m in x["moves"]),
      "five rental teams of six, every move ours")
check(all(movelib.info(g, m) for t in galar_tower.LEON for x in t for m in x["moves"]), "Leon's rosters: every move ours")

print("2) G4: the lobby")
bt = _tm["WYNDON"]["rooms"]["battle_tower"]
_s = find(bt, lambda c: (c.get("event") or {}).get("world") == "galar_tower" and c["event"].get("desk") == "singles")
_d = find(bt, lambda c: (c.get("event") or {}).get("world") == "galar_tower" and c["event"].get("desk") == "doubles")
_rn = find(bt, lambda c: (c.get("event") or {}).get("rental"))
check(_s and _s[0][0] == (16, 5) and _d and _d[0][0] == (12, 8) and _rn and _rn[0][0] == (29, 7),
      f"the desks where they were: singles {_s[:1] and _s[0][0]}, doubles {_d[:1] and _d[0][0]}, rentals {_rn[:1] and _rn[0][0]}")
_m = find(bt, lambda c: c.get("shop") == "swsh_tower_mints")
check(bool(_m) and len(battle_points.SHOPS["swsh_tower_mints"][1]) == 21, f"the Mints counter: all 21 at 50 BP ({_m[:1] and _m[0][0]})")
_it = dict(battle_points.SHOPS["swsh_tower"][1])
check(_it.get("ABILITY_CAPSULE") == 50 and _it.get("BOTTLE_CAP") == 25 and _it.get("SNOWBALL") == 10 and len(_it) == 26,
      f"the item counter: Bulbapedia's whole list ({len(_it)})")
flags.update({"beat_galar_champion": True, "move_offer_galar": True})   # (Mom's moving call: not this suite's)
st = town("WYNDON", (16, 6), room="battle_tower")
_ok = talk(st, "Receptionist: singles")
cur = until(("TrainerIntroState", "TrainerBattleState"), 600)
b = getattr(cur, "next_state", None) or cur
check(_ok and type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState")
      and (getattr(b, "facility", None) or {}).get("world") == "galar_tower"
      and (getattr(b, "battle_options", None) or {}).get("level_cap") == 50,
      f"the singles desk: a Tower battle, Flat Rules Lv 50 ({type(cur).__name__}; {heard()[:80]})")
check(all(lv == 50 for _sp, lv in team_of(cur)), f"the foe's team at Lv 50 ({team_of(cur)})")
a["rental"] = "Basic Team"
galar_tower.state(story)["singles"].update(rank=1, at=0)
st = town("WYNDON", (16, 6), room="battle_tower")
talk(st, "Receptionist: singles")
cur = until(("TrainerIntroState", "TrainerBattleState"), 600)
b = getattr(cur, "next_state", None) or cur
check(len((getattr(b, "battle_options", None) or {}).get("rental") or []) == 6, "with a rental team lent: it battles for you")
a["rental"] = None

print("3) G4: Marnie's daily match, the credits")
sp = _tm["SPIKEMUTH"]
_mr = find(sp, lambda c: (c.get("event") or {}).get("daily") and (c["event"].get("battle") or {}).get("team") == [510, 454, 560, 877, 861])
_lvls = sorted(tuple(c["event"]["battle"]["levels"]) for _xy, c in _mr)
check(len(_mr) == 2 and _lvls == [(59, 59, 59, 60, 60), (73, 72, 72, 73, 74)],
      f"Marnie: once a day after the Champion, two sets of levels ({_lvls})")
_wp = _tm["WYNDON"]["rooms"].get("pitch") or {}
_sc = [s for r in [_tm["WYNDON"]] + list(_tm["WYNDON"]["rooms"].values()) for s in r.get("scenes", [])
       if s.get("flag") == "gl_credits_go"]
_hu = [s for s in _tm["HULBURY"].get("scenes", []) if s.get("then") == "event:galar_credits_home"]
check(len(_sc) == 1 and _sc[0].get("then") == "event:galar_credits", "the pitch after Leon: on to the credits")
check(len(_hu) == 1 and [c["sheet"] for c in _hu[0]["cast"]] == ["mon:849", "mon:849", "mon:862", "mon:812"],
      "Hulbury's harbour: the Maximizers - two Toxtricity, Obstagoon, Rillaboom")
from src.world import story_events
check(story_events.EVENTS["galar_credits_home"].get("travel") == "POSTWICK", "then home to Postwick")

print("4) G5: the Crown Tundra extras")
lv = json.load(open("assets/data/pokemon_levels.json", encoding="utf-8"))["learnsets"]
for _id, _sig in ((2027, "FREEZING-GLARE"), (2028, "THUNDEROUS-KICK"), (2029, "FIERY-WRATH")):
    check([45, _sig] in lv.get(str(_id), []), f"Galarian bird {_id}: its own moves ({_sig} at 45)")
from src.pokemon.data import Pokemon
_ar = Pokemon(g.loader.fetch_specific(2027), g.assets); _ar.level = 50; _ar.moves = []
check("FREEZING-GLARE" in movelib.ensure_moves(g, _ar), f"a Lv 50 Galarian Articuno knows Freezing Glare ({_ar.moves})")
story.player_team[:] = story.player_team[:1]
_cal = Pokemon(g.loader.fetch_specific(8006), g.assets); _cal.level = 80; _cal.moves = ["GLACIAL-LANCE", "PSYCHIC"]
story.player_team.append(_cal)
check(fusion.works("REINS_OF_UNITY", _cal, story.player_team), "the Reins on Ice Rider Calyrex: it can be untied")
_out = fusion.use(g, "REINS_OF_UNITY", 1)
check([int(p.id) for p in story.player_team] [1:] == [898, 896] and story.player_team[2].level == 80,
      f"untied: Calyrex and Glastrier, Lv 80 ({_out})")
_out = fusion.use(g, "REINS_OF_UNITY", 1)
check([int(p.id) for p in story.player_team][1:] == [8006] and "GLACIAL-LANCE" in story.player_team[1].moves,
      f"tied again: Ice Rider Calyrex, Glacial Lance ({_out})")
_gst = [c for _xy, c in find(_tm["WYNDON"]["rooms"]["stadium_lobby"] if "stadium_lobby" in _tm["WYNDON"]["rooms"] else {"art": [], "people": []},
                             lambda c: (c.get("event") or {}).get("battle"))]
if not _gst:
    _gst = [c for r in _tm["WYNDON"]["rooms"].values() for _xy, c in find(r, lambda c: (c.get("event") or {}).get("flag") in ("gl_gst_r1", "gl_gst_r2", "gl_gst_r3"))]
_teams = [len(c["event"]["battle"]["team"]) for c in _gst] + [len(c["event"]["battle"]["battle_options"]["second_trainer"]["team"]) for c in _gst]
check(len(_gst) == 12 and set(_teams) == {3}, f"the Star Tournament: 12 battles, every entrant three Pokemon ({len(_gst)}, {set(_teams)})")
_ct = [s for k in ("CROWN_TUNDRA", "CROWN_TUNDRA_SOUTH", "CROWN_TUNDRA_EAST") for s in _tm[k].get("scenes", [])
       if str(s.get("flag", "")).startswith("gl_ct_call")]
check(len(_ct) == 9, f"Peony's calls: three, heard on any of the tundra's three maps ({len(_ct)})")

print("5) G6: Sword's own tables, Route 6's fossil")
ad = json.load(open("assets/data/galar_area_data.json", encoding="utf-8"))
_sw = ad["STORY_PROGRESSION"]["WILD_AREA"]["wild_parts_sword"]["tables"]
check([s[0] for s in _sw["1"]["NONE"]["grass"]] == [659, 572, 761, 11], f"Sword's Rolling Fields: the file's own (Metapod) ({[s[0] for s in _sw['1']['NONE']['grass']]})")
check("273" in ad["GALAR_ROUTE_2_SWORD_PERCENTAGES"] and "270" not in ad["GALAR_ROUTE_2_SWORD_PERCENTAGES"]
      and "270" in ad["GALAR_ROUTE_2_SHIELD_PERCENTAGES"], "Route 2: Seedot in Sword, Lotad in Shield")
st_ = _tm["STOW_ON_SIDE"]
check(st_["hidden"].get("44,74") == "FOSSILIZED_DINO" and st_["hidden"].get("45,74") == "FOSSILIZED_FISH"
      and "version_sword" in json.dumps(st_["hidden_when"]["44,74"]) and "version_shield" in json.dumps(st_["hidden_when"]["45,74"]),
      "Route 6: Sword's hidden Dino, Shield's Fish")
_st = town("STOW_ON_SIDE", (44, 73))
check(set(_st._hidden_now()) >= {"45,74"} and "44,74" not in _st._hidden_now(), "in Shield: only the Fish to find")

print(f"##### {len(fails)} failures")
