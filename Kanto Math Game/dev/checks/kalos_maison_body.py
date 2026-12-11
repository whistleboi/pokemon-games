# Kalos's Battle Maison (Kiloude City, 11-30; Jordan: build it - questions/KALOS.md "Battle Maison"): X's own building (zones
# 241 / 242) behind Kiloude's door, the singles and doubles receptionists running the Battle Frontier's streaks
# (src/world/frontier.py "kmaison" / "kmaison2"), Chatelaines Nita and Evelyn with X's Standard then Super teams, Battle
# Points for each win and X's Battle Shop (battle_points.py "xy_items" / "xy_tms"); its Multi Battles (12-11).
# Screenshots: dev/checks/out/kalos_maison_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_maison
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import battle_points as bpm, frontier

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_maison_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
flags.update({"received_starter_kalos": True, "kalos_version": "X", "beat_kalos_champion": True, "xy_home_champion": True,
              "move_offer_kalos": True})
story.player_team = [mk(658), mk(6), mk(149)]
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
KC = _tm["KILOUDE_CITY"]


def near(room, text):
    m = KC["rooms"][room]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == text for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def battle_once(room, who):
    st = town("KILOUDE_CITY", near(room, who), room=room)
    talk(st, who)
    settle(200)
    cur = until(BATTLES, 1500)
    inner = getattr(cur, "next_state", None) or cur
    t = team_of(cur)
    double = bool(getattr(inner, "is_doubles", False)) or type(inner).__name__ == "DoubleBattleState"
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(400)
    return t, double


print("1) the building")
check("maison" in KC["inside"].values() and {"maison", "maison_hall"} <= set(KC["rooms"]),
      "Kiloude's Battle Maison door: X's entrance (241) and hall (242)")
check(all("xy_ground/" in json.dumps(KC["rooms"][r].get("roofs") or {}) for r in ("maison", "maison_hall")), "drawn by X's own 3D rooms")
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: singles"), room="maison_hall")
shot("01_hall")

print("2) singles: the streak, Battle Points, Chatelaine Nita")
bp0 = bpm.bp(story)
for i in range(frontier.FIRST):
    t, _d = battle_once("maison_hall", "Receptionist: singles")
check(frontier.wins(g, "kmaison") == frontier.FIRST and bpm.bp(story) - bp0 == frontier.FIRST,
      f"{frontier.FIRST} wins in a row, a BP each ({bpm.bp(story) - bp0} BP)")
t, _d = battle_once("maison_hall", "Receptionist: singles")
check(sorted(s for s, _l in t) == sorted([40, 432, 326]) and flags.get("frontier_kmaison_silver"),
      f"Chatelaine Nita: X's Wigglytuff, Purugly and Grumpig ({t})")
check(bpm.bp(story) - bp0 == frontier.FIRST + bpm.BRAIN_BP, f"and {bpm.BRAIN_BP} BP for the Chatelaine ({bpm.bp(story) - bp0})")
flags["frontier_kmaison_wins"] = frontier.AGAIN
t, _d = battle_once("maison_hall", "Receptionist: singles")
check(sorted(s for s, _l in t) == sorted([645, 641, 642]) and flags.get("frontier_kmaison_gold"),
      f"after {frontier.AGAIN} more: her Super team, Landorus, Tornadus and Thundurus ({t})")

print("3) doubles: Chatelaine Evelyn")
t, d = battle_once("maison_hall", "Receptionist: doubles")
check(d and len(t) >= 2 and frontier.wins(g, "kmaison2") == 1, f"a double battle, its first win ({t})")
flags["frontier_kmaison2_wins"] = frontier.FIRST
t, d = battle_once("maison_hall", "Receptionist: doubles")
check(d and sorted(s for s, _l in t) == sorted([57, 53, 417, 457]) and flags.get("frontier_kmaison2_silver"),
      f"Chatelaine Evelyn's double battle: Primeape, Persian, Pachirisu, Lumineon ({t})")
check(not flags.get("hoenn_battle_frontier_cleared") and "kmaison" not in frontier.FRONTIER_SEVEN, "Hoenn's Symbols untouched")

print("4) the Battle Shop")
shops = {o.get("shop") for o in KC["rooms"]["maison"]["people"] for o in (o if isinstance(o, list) else [o]) if isinstance(o, dict)}
check({"xy_items", "xy_tms"} <= shops, "the entrance's two counters: items and TMs")
stock = dict(bpm.stock(g, "xy_tms"))
check(len(stock) == 12 and all(k.startswith("TM") for k in stock), f"X's twelve TMs ({len(stock)})")
items = dict(bpm.stock(g, "xy_items"))
check(items.get("PROTEIN") == 2 and items.get("LIFE_ORB") == 48 and items.get("RARE_CANDY") == 48, "X's prices: vitamins 2 BP, Life Orb 48")
story.story_flags[bpm.BP_FLAG] = 60
line = bpm.buy(g, "LIFE_ORB", 48)
check(story.inventory.get("LIFE_ORB", 0) >= 1 and bpm.bp(story) == 12, f"a Life Orb for 48 BP ({line})")

print("5) X's Maison arena")
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: singles"), room="maison_hall")
talk(st, "Receptionist: singles")
settle(200)
cur = until(BATTLES, 1500)
inner = getattr(cur, "next_state", None) or cur
from src.utils import Utils as _U
_arena = pygame.transform.scale(pygame.image.load("assets/graphics/battle_bg/KALOS/vs1.jpg").convert(), (g.width, _U.get_full_dialogue_rect(g).top))
bg = getattr(inner, "background", None)
check(bg is not None and all(bg.get_at(p_)[:3] == _arena.get_at(p_)[:3] for p_ in ((40, 40), (g.width // 2, 200), (g.width - 30, 100))),
      "the streak's battles stand in X's Maison arena (btl_G_vs1)")
g.current_state.draw()
pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_maison_arena.png")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)

print("6) Multi Battles: a partner, two Trainers, two Chatelaines at once (12-11)")
from src.world import kalos_story as ks
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: Multi"), room="maison_hall")
talk(st, "Receptionist: Multi")
settle(30)
check(type(g.current_state).__name__ != "PickListState" and not ks.maison_partner(g), "three Pokemon along: X's rule, two each - no battle")
story.player_team = [mk(658), mk(6)]
bp0 = bpm.bp(story)
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: Multi"), room="maison_hall")
talk(st, "Receptionist: Multi")
settle(30)
pick = g.current_state
check(type(pick).__name__ == "PickListState" and [v for _l, v in pick.choices] == ["Shauna", "Tierno", "Trevor"],
      "the counter asks for a partner: Shauna, Tierno or Trevor")
pick.pick("Tierno")
settle(200)
cur = until(BATTLES, 1500)
inner = getattr(cur, "next_state", None) or cur
shot("multi")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(frontier.wins(g, "kmaison_multi") == 1 and bpm.bp(story) - bp0 == 1, f"a Multi win: the streak and a BP ({frontier.wins(g, 'kmaison_multi')}, {bpm.bp(story) - bp0})")
info = ks.maison_multi_next(g)
opt = info.get("battle_options") or {}
check(info.get("double") and len(info["team"]) == 2 and len((opt.get("second_trainer") or {}).get("team") or []) == 2
      and (opt.get("partner") or {}).get("team") == [701, 663],
      f"two Trainers with two Pokemon each, Tierno beside you with X's Hawlucha and Talonflame ({info['team']}, {opt.get('partner', {}).get('team')})")
flags["frontier_kmaison_multi_wins"] = frontier.FIRST
info = ks.maison_multi_next(g)
two = (info.get("battle_options") or {}).get("second_trainer") or {}
ev = {p for p, _h, _m in ks.CHATELAINES["Evelyn"][1]}
check(info["name"] == "Chatelaine Evelyn" and set(info["team"]) <= ev and len(info["team"]) == 2
      and two.get("name") in ("Chatelaine Dana", "Chatelaine Morgan") and len(two.get("team") or []) == 2,
      f"the streak's end: Evelyn with {two.get('name')}, two of each Normal team ({info['team']}, {two.get('team')})")
flags["frontier_kmaison_multi_silver"] = True; flags["frontier_kmaison_multi_wins"] = frontier.AGAIN
info = ks.maison_multi_next(g)
two = (info.get("battle_options") or {}).get("second_trainer") or {}
sup = {p for p, _h, _m in ks.CHATELAINES["Dana"][2] + ks.CHATELAINES["Morgan"][2]}
check(info["name"] == "Chatelaine Nita" and set(info["team"]) <= {641, 642, 645} and set(two.get("team") or [0]) <= sup,
      f"after that: Nita with {two.get('name')}, their Super teams ({info['team']}, {two.get('team')})")
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: Multi"), room="maison_hall")
talk(st, "Receptionist: Multi")
settle(30)
if type(g.current_state).__name__ == "PickListState":
    g.current_state.pick("Shauna")
settle(200)
cur = until(BATTLES, 1500)
shot("multi_chatelaines")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(flags.get("frontier_kmaison_multi_gold") and frontier.wins(g, "kmaison_multi") == 0,
      "two Chatelaines beaten together: the Maison's grand champions")
check("kmaison_multi" not in frontier.FRONTIER_SEVEN and not flags.get("hoenn_battle_frontier_cleared"), "still no Hoenn Symbol")

print(f"##### {len(fails)} failures")
