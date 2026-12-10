# Kalos close-out (12-01, the encyclopedia's final pass): the Battle Chateau's walked title ladder (Hennessy, SIDE kalos_s5),
# the walked League rematch (the Four again, then Diantha; the Hall of Fame records your team again - SIDE kalos_s15), and
# the Hall of Fame's own flag (its travel to the parade used to end the scene first: no parade, no Z-A).
#   bash dev/checks/run.sh kalos_closeout
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X", "move_offer_kalos": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def beside(area, room, text):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and str(c.get("text", "")).rstrip() == text for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def fight(area, room, text):
    at = beside(area, room, text)
    if at is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    st = town(area, at, room=room)
    talk(st, text)
    cur = until(BATTLES, 800)
    t = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return t


print("1) the Battle Chateau's titles")
story.badges["KALOS"] = ["BUG"]
t = fight("BATTLE_CHATEAU", None, "Hennessy")
check(flags.get("xy_chateau_1") and t and t[0][0] == 661, f"Baron Moray first ({t})")
fight("BATTLE_CHATEAU", None, "Hennessy")
_ev = [c for o in _tm["BATTLE_CHATEAU"]["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "xy_chateau_2"]
check(flags.get("xy_chateau_2") and _ev and "Viscount" in json.dumps(_ev[0]["event"]["battle"]["dialogue"]),
      "Baroness Francine: the title of Viscount")
t = fight("BATTLE_CHATEAU", None, "Hennessy")
check(not flags.get("xy_chateau_3") and not t, "the Viscount's nobles wait for 3 Badges")
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
for n in range(3, 9):
    fight("BATTLE_CHATEAU", None, "Hennessy")
check(flags.get("xy_chateau_8") and not flags.get("xy_chateau_9"), "up to Duke with 8 Badges; Duke Wikstrom waits for the League")
flags["beat_kalos_champion"] = True
fight("BATTLE_CHATEAU", None, "Hennessy")
t = fight("BATTLE_CHATEAU", None, "Hennessy")
check(flags.get("battle_chateau_cleared") and t and t[0][0] == 668, f"Duchess Malva: battle_chateau_cleared, Grand Duke ({t})")

print("2) the Hall of Fame sets its own flag")
hof = _tm["KALOS_POKEMON_LEAGUE"]["rooms"]["hof"]["scenes"][0]
check(hof["event"].get("flag") == "xy_hall_of_fame" and hof["event"].get("travel") == "LUMIOSE_CENTRICO",
      "the Hall of Fame scene's event sets xy_hall_of_fame before its travel to the parade")

print("3) the League rematch")
flags.update({"xy_hall_of_fame": True, "xy_home_champion": True, "xy_parade": True, "xy_floette": True})
flags.update({"xy_e4_" + n: True for n in ("malva", "siebold", "wikstrom", "drasna")})
for n, ace in (("Malva", 663), ("Siebold", 689), ("Wikstrom", 681), ("Drasna", 715)):
    t = fight("KALOS_POKEMON_LEAGUE", n.lower(), n)
    check(flags.get("xy_e4r_" + n.lower()) and t and all(lv >= 70 for _s, lv in t), f"Elite Four {n} again, every Pokemon Lv. 70+ ({t})")
before = len(flags.get("hall_of_fame_records") or [])
t = fight("KALOS_POKEMON_LEAGUE", "radiant", "Diantha")
check(flags.get("xy_diantha_again") and t and t[-1][0] == 282 and t[-1][1] >= 85, f"Diantha again, Lv. 85 Gardevoir ({t})")
town("KALOS_POKEMON_LEAGUE", (9, 9), room="hof")
until(("HallOfFameState",), 300); settle(600)
recs = flags.get("hall_of_fame_records") or []
check(len(recs) > before and not flags.get("xy_diantha_again") and not flags.get("xy_e4r_malva"),
      f"the Hall of Fame records the team again ({before} -> {len(recs)}) and the round starts over")

print("4) the encyclopedia's four notes (12-01)")
_ad = json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]["FRIEND_SAFARI"]
check(not (_ad.get("wild_tables") or {}).get("ALL", {}).get("grass"), "the Friend Safari has no fixed table (today's Safari fills it)")
_rc = [c for o in _tm["LUMIOSE_NORTH_EAST"]["rooms"]["institute"]["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and c.get("text") == "Receptionist"]
check(any("not:beat_kalos_champion" in (c.get("condition") or []) for c in _rc), "the Battle Institute's receptionist talks before the League")
for _a, _who in (("KALOS_ROUTE_9", "Rhyhorn"), ("KALOS_ROUTE_17", "Mamoswine")):
    _ps = [c for o in _tm[_a]["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
    check(not any(c.get("text") == _who for c in _ps) and sum(r.count("N") for r in _tm[_a]["art"]) == len(_tm[_a]["people"]),
          f"{_a}: no standing {_who} (the enter scene mounts you), people still line up with the map")
from src.pokemon import items as _it
check("SPRINKLOTAD" in _it.STORY_TEXT and all(m in _it.VALUABLES for m in ("RICH_MULCH", "BOOST_MULCH", "SURPRISE_MULCH", "AMAZE_MULCH")),
      "the Sprinklotad and X's four Mulches have Bag data")
check('story.inventory.get("SPRINKLOTAD")' in open("src/world/kalos_story.py", encoding="utf-8").read(), "watering needs the Sprinklotad")

print(f"##### {len(fails)} failures")
