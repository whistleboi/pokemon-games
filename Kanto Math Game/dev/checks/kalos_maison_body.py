# Kalos's Battle Maison (Kiloude City, 11-30; Jordan: build it - questions/KALOS.md "Battle Maison"): X's own building (zones
# 241 / 242) behind Kiloude's door, the singles and doubles receptionists running the Battle Frontier's streaks
# (src/world/frontier.py "kmaison" / "kmaison2"), Chatelaines Nita and Evelyn with X's Standard then Super teams, Battle
# Points for each win and X's Battle Shop (battle_points.py "xy_items" / "xy_tms"); its Multi Battles (12-11); Dana's Triple
# and Morgan's Rotation Battles, and Lumiose's restaurants serving X's styles (12-11) - those three in kalos_maison_b
# (12-11, Checks: split for time).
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
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState", "TripleBattleState", "RotationBattleState")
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


def battle_once(room, who, choose=None):
    st = town("KILOUDE_CITY", near(room, who), room=room)
    talk(st, who)
    settle(30)
    if choose and type(g.current_state).__name__ == "PickListState":   # (Normal or Super, once the Super challenge is open)
        g.current_state.pick(choose)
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

print("2) singles: X's trainers and sets at Lv 50, 20 to Chatelaine Nita, then Super (12-11)")
KM = json.load(open("assets/data/kalos_maison.json", encoding="utf-8"))
check(len(KM["normal"]["trainers"]) == 110 and len(KM["super"]["trainers"]) == 190 and len(KM["super"]["sets"]) == 864,
      "X's own Maison Trainers: 110 Normal, 190 Super, 864 Super sets (Chatelaines and the rivals apart)")
info = frontier.next_trainer(g, "kmaison")
xs = {(t["class_name"] + " " + t["name"]): t for t in KM["normal"]["trainers"]}
mine = xs.get(info["name"], {})
pool = {KM["normal"]["sets"][str(i)]["species"] for i in mine.get("sets", [])}
check(mine and set(info["team"]) <= pool and len(set(info["team"])) == 3 and info["levels"] == [50] * 3
      and (info.get("battle_options") or {}).get("level_cap") == 50 and len(info["team_moves"]) == 3 and any(info["team_natures"]),
      f"a Normal Trainer from X's list, three from their own pool, Lv 50, X's moves and natures ({info['name']} {info['team']})")
story.player_team[1].level = 70
bp0 = bpm.bp(story)
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: singles"), room="maison_hall")
talk(st, "Receptionist: singles")
settle(200)
cur = until(BATTLES, 1500)
inner = getattr(cur, "next_state", None) or cur
check(all(l == 50 for _s, l in team_of(cur)) and story.player_team[1].level == 50, "in the battle: theirs Lv 50, your Lv 70 Charizard at 50")
win(cur)
settle(400)
check(story.player_team[1].level == 70, "and back to Lv 70 after")
for i in range(2):
    battle_once("maison_hall", "Receptionist: singles")
check(frontier.wins(g, "kmaison") == 3 and bpm.bp(story) - bp0 == 3, f"3 wins in a row, a BP each ({bpm.bp(story) - bp0} BP)")
check([frontier.kmaison_bp("kmaison", n, False) for n in (1, 10, 11, 19)] == [1, 1, 2, 2]
      and [frontier.kmaison_bp("kmaison_super", n, False) for n in (1, 11, 21, 31, 41, 49, 51, 200)] == [2, 3, 4, 5, 6, 6, 7, 7],
      "X's BP table: Normal 1 / 2, Super 2 up to 7 a win")
flags["frontier_kmaison_wins"] = 19
bp0 = bpm.bp(story)
t, _d = battle_once("maison_hall", "Receptionist: singles")
check(sorted(s for s, _l in t) == sorted([40, 432, 326]) and flags.get("frontier_kmaison_silver") and all(l == 50 for _s, l in t),
      f"the 20th: Chatelaine Nita, X's Wigglytuff, Purugly and Grumpig at Lv 50 ({t})")
check(bpm.bp(story) - bp0 == 20 and frontier.wins(g, "kmaison") == 0, f"20 BP for her, and the Normal streak ends ({bpm.bp(story) - bp0})")
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: singles"), room="maison_hall")
talk(st, "Receptionist: singles")
settle(30)
pick = g.current_state
check(type(pick).__name__ == "PickListState" and [v for _l, v in pick.choices] == ["kmaison", "kmaison_super"],
      "now the counter asks: Normal or Super")
pick.pick("kmaison_super")
settle(200)
cur = until(BATTLES, 1500)
info = frontier.next_trainer(g, "kmaison_super")
xs = {(t["class_name"] + " " + t["name"]) for t in KM["super"]["trainers"]}
check(type(cur).__name__ in BATTLES and info["name"] in xs, f"Super: one of X's Super Trainers ({info['name']})")
win(cur)
settle(400)
check(frontier.wins(g, "kmaison_super") == 1 and frontier.wins(g, "kmaison") == 0, "its own streak")
flags["frontier_kmaison_super_wins"] = 49
bp0 = bpm.bp(story)
t, _d = battle_once("maison_hall", "Receptionist: singles", "kmaison_super")
check(sorted(s for s, _l in t) == sorted([645, 641, 642]) and flags.get("frontier_kmaison_super_gold") and bpm.bp(story) - bp0 == 50,
      f"the 50th: her Super team, Landorus, Tornadus and Thundurus; 50 BP ({t})")
check(frontier.wins(g, "kmaison_super") == 50 and not frontier.brain_next(g, "kmaison_super")
      and frontier.next_trainer(g, "kmaison_super")["name"] in xs, "and the Super streak goes on after her")

print("3) doubles: Chatelaine Evelyn")
t, d = battle_once("maison_hall", "Receptionist: doubles")
check(d and len(t) == 4 and frontier.wins(g, "kmaison2") == 1, f"a double battle, four of X's sets, its first win ({t})")
flags["frontier_kmaison2_wins"] = 19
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
settle(30)
if type(g.current_state).__name__ == "PickListState":
    g.current_state.pick("kmaison")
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

print(f"##### {len(fails)} failures")
