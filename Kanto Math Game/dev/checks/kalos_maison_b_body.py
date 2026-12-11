# Part b (12-11, Checks: kalos_maison split for time) - the Multi, Triple and Rotation streaks and the restaurants; part a
# (kalos_maison) is the building, singles, doubles, the shop and the arena. Kalos's Battle Maison (Kiloude City, 11-30; Jordan: build it - questions/KALOS.md "Battle Maison"): X's own building (zones
# 241 / 242) behind Kiloude's door, the singles and doubles receptionists running the Battle Frontier's streaks
# (src/world/frontier.py "kmaison" / "kmaison2"), Chatelaines Nita and Evelyn with X's Standard then Super teams, Battle
# Points for each win and X's Battle Shop (battle_points.py "xy_items" / "xy_tms"); its Multi Battles (12-11); Dana's Triple
# and Morgan's Rotation Battles, and Lumiose's restaurants serving X's styles (12-11).
# Screenshots: dev/checks/out/kalos_maison_*.png (shot names kept). Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_maison_b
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
flags["frontier_kmaison_multi_wins"] = 19
info = ks.maison_multi_next(g)
two = (info.get("battle_options") or {}).get("second_trainer") or {}
ev = {p for p, _h, _m in ks.CHATELAINES["Evelyn"][1]}
check(info["name"] == "Chatelaine Evelyn" and set(info["team"]) <= ev and len(info["team"]) == 2
      and two.get("name") in ("Chatelaine Dana", "Chatelaine Morgan") and len(two.get("team") or []) == 2,
      f"the streak's end: Evelyn with {two.get('name')}, two of each Normal team ({info['team']}, {two.get('team')})")
flags["frontier_kmaison_multi_silver"] = True; flags["frontier_kmaison_multi_super_wins"] = 49
info = ks.maison_multi_next(g, "kmaison_multi_super")
two = (info.get("battle_options") or {}).get("second_trainer") or {}
sup = {p for p, _h, _m in ks.CHATELAINES["Dana"][2] + ks.CHATELAINES["Morgan"][2]}
check(info["name"] == "Chatelaine Nita" and set(info["team"]) <= {641, 642, 645} and set(two.get("team") or [0]) <= sup,
      f"after that: Nita with {two.get('name')}, their Super teams ({info['team']}, {two.get('team')})")
st = town("KILOUDE_CITY", near("maison_hall", "Receptionist: Multi"), room="maison_hall")
talk(st, "Receptionist: Multi")
settle(30)
if type(g.current_state).__name__ == "PickListState":   # (Normal or Super)
    g.current_state.pick("kmaison_multi_super")
settle(30)
if type(g.current_state).__name__ == "PickListState":
    g.current_state.pick("Shauna")
settle(200)
cur = until(BATTLES, 1500)
shot("multi_chatelaines")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(flags.get("frontier_kmaison_multi_super_gold") and frontier.wins(g, "kmaison_multi_super") == 50,
      "two Chatelaines beaten together at the 50th: the Maison's grand champions, and the Super streak goes on")
check("kmaison_multi" not in frontier.FRONTIER_SEVEN and not flags.get("hoenn_battle_frontier_cleared"), "still no Hoenn Symbol")

print("7) Dana's Triple Battles and Morgan's Rotation Battles (12-11)")
for fac, who, kind, size, normal, sup in (("kmaison3", "Receptionist: Triple", "TripleBattleState", 6, [221, 691, 547, 82, 203, 219],
                                           [144, 145, 146, 377, 378, 379]),
                                          ("kmaison4", "Receptionist: Rotation", "RotationBattleState", 4, [226, 586, 317, 707],
                                           [638, 639, 640, 380])):
    story.player_team = [mk(658), mk(6)]
    st = town("KILOUDE_CITY", near("maison_hall", who), room="maison_hall")
    talk(st, who)
    settle(60)
    check(type(g.current_state).__name__ not in BATTLES and frontier.wins(g, fac) == 0, f"{who}: two Pokemon aren't enough (three at least)")
    story.player_team = [mk(658), mk(6), mk(149), mk(448)]
    bp0 = bpm.bp(story)
    st = town("KILOUDE_CITY", near("maison_hall", who), room="maison_hall")
    shot("hall_" + fac)
    talk(st, who)
    settle(200)
    cur = until(BATTLES, 1500)
    inner = getattr(cur, "next_state", None) or cur
    check(type(inner).__name__ == kind and len(inner.opponent_team) == size,
          f"{who}: a {kind} against {size} ({type(inner).__name__}, {len(getattr(inner, 'opponent_team', []))})")
    for _ in range(400):   # (into the battle for the picture)
        if g.current_state is inner and getattr(inner, "phase", "") == "MENU":
            break
        b = g.current_state
        if getattr(b, "dialogue_box", None) is not None and b.dialogue_box.visible and not b.dialogue_box.is_finished:
            b.dialogue_box.advance()
        b.update()
    shot(fac)
    win(cur)
    settle(400)
    check(frontier.wins(g, fac) == 1 and bpm.bp(story) - bp0 == 1, f"a win: the streak and a BP ({frontier.wins(g, fac)})")
    flags[f"frontier_{fac}_wins"] = 19
    info = frontier.next_trainer(g, fac)
    check(info["name"] == frontier.BRAINS[fac][0] and info["team"] == normal and info.get(kind[:-11].lower()),
          f"the streak's end: {info['name']}, X's Normal team ({info['team']})")
    flags[f"frontier_{fac}_silver"] = True; flags[f"frontier_{fac}_super_wins"] = 49
    info = frontier.next_trainer(g, fac + "_super")
    check(info["team"] == sup and len(info.get("held") or []) == size, f"after that: her Super team, held items ({info['team']})")

print("8) Lumiose's restaurants: pick the battle style, as X (12-11)")
from src.states.overworld import walk_town as _wt
story.player_team = [mk(658), mk(6), mk(149)]
story.money = 1000000
LP = _tm["LUMIOSE_PLAZAS"]["rooms"]


def host_spot(room, host):
    m = LP[room]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == host for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] in ".")
    return None


for room, host, styles, fee in (("le_yeah", "Host", ["triple", "rotation"], 15000),
                                ("le_wow", "Maitre d'", ["double", "triple", "rotation"], 100000),
                                ("sushi", "Owner", ["double", "triple", "rotation"], 500000)):
    m0 = story.money
    st = town("LUMIOSE_PLAZAS", host_spot(room, host), room=room)
    talk(st, host)
    settle(60)
    pick = g.current_state
    check(type(pick).__name__ == "PickListState" and [v for _l, v in pick.choices] == styles,
          f"{room}: the host asks which style ({[v for _l, v in getattr(pick, 'choices', [])]})")
    if type(pick).__name__ != "PickListState":
        continue
    pick.pick(styles[-1 if room == "le_yeah" else 1])
    settle(60)
    check(story.money == m0 - fee and flags.get(f"xy_{room}_seated"), f"{room}: ${fee:,} paid, seated")
    st = town("LUMIOSE_PLAZAS", host_spot(room, host), room=room)
    talk(st, host)
    settle(200)
    cur = until(BATTLES, 1500)
    inner = getattr(cur, "next_state", None) or cur
    want = "RotationBattleState" if room == "le_yeah" else "TripleBattleState"
    check(type(inner).__name__ == want and len(inner.opponent_team) == 3, f"{room}: the first course is a {want} against three ({type(inner).__name__})")
    if room == "le_yeah":
        shot("le_yeah_rotation")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
    check(flags.get(f"xy_{room}_c0"), f"{room}: course 1 served")
    if room != "le_yeah":   # (the whole meal once - Le Yeah's; the others to their first course, to keep the suite short)
        continue
    for c in (1, 2):
        st = town("LUMIOSE_PLAZAS", host_spot(room, host), room=room)
        talk(st, host)
        settle(200)
        cur = until(BATTLES, 1500)
        if type(cur).__name__ in BATTLES:
            win(cur)
        settle(300)
    inv0 = dict(story.inventory)
    st = town("LUMIOSE_PLAZAS", host_spot(room, host), room=room)
    talk(st, host)
    settle(120)
    got = {k: v - inv0.get(k, 0) for k, v in story.inventory.items() if v != inv0.get(k, 0)}
    check(got and not flags.get(f"xy_{room}_seated") and not any(flags.get(f"xy_{room}_{x}") for x in styles),
          f"{room}: the prize after three courses, and the table's cleared for next time ({got})")

print("9) X's Battler Ribbons, the little girl's Berries, the lobby's monuments (12-11)")
story.player_team = [mk(658), mk(6), mk(149)]
flags["frontier_kmaison_wins"] = 19
said_ = frontier.after_battle(g, "kmaison", True)
check(all("SKILLFUL_BATTLER" in p.ribbons for p in story.player_team) and any("Skillful Battler Ribbon" in x for x in said_),
      "a Chatelaine beaten (Normal): the whole team gets X's Skillful Battler Ribbon")
flags["frontier_kmaison_super_wins"] = 49
said_ = frontier.after_battle(g, "kmaison_super", True)
check(all("EXPERT_BATTLER" in p.ribbons for p in story.player_team) and flags.get("frontier_kmaison_super_gold"),
      "...and in Super, the Expert Battler Ribbon")
from src.pokemon.contest import ribbon_label
check(ribbon_label("EXPERT_BATTLER") == "Expert Battler Ribbon", "named on the Summary's ribbon list")
flags.pop("frontier_kmaison_super_best", None); flags.pop("frontier_kmaison_best", None)
for f_ in frontier.KMAISON:
    flags.pop(f"frontier_{f_}_best", None)
inv0 = dict(story.inventory)
st = town("KILOUDE_CITY", near("maison", "Little girl"), room="maison")
talk(st, "Little girl")
check(story.inventory.get("LANSAT_BERRY", 0) == inv0.get("LANSAT_BERRY", 0), "the little girl: nothing till 100 wins in a row")
flags["frontier_kmaison3_super_best"] = 104
st = town("KILOUDE_CITY", near("maison", "Little girl"), room="maison")
talk(st, "Little girl")
check(story.inventory.get("LANSAT_BERRY", 0) == inv0.get("LANSAT_BERRY", 0) + 1, "100 wins in a row (any challenge): a Lansat Berry")
flags["frontier_kmaison_multi_super_best"] = 200
st = town("KILOUDE_CITY", near("maison", "Little girl"), room="maison")
talk(st, "Little girl")
talk(st, "Little girl")
check(story.inventory.get("STARF_BERRY", 0) == inv0.get("STARF_BERRY", 0) + 1 and story.inventory.get("LANSAT_BERRY", 0) == inv0.get("LANSAT_BERRY", 0) + 1,
      "200: a Starf Berry, once each")
for f_ in ("kmaison2", "kmaison3", "kmaison4", "kmaison_multi"):
    flags.pop(f"frontier_{f_}_super_gold", None)
flags["frontier_kmaison_multi_super_gold"] = True
st = town("KILOUDE_CITY", (11, 10), room="maison", face=(0, -1))
bars = getattr(st, "barred", {})
check(bars.get((11, 8), {}).get("look") == "prop:xy_monument1" and bars.get((13, 8), {}).get("look") == "prop:xy_monument5"
      and (12, 8) not in bars and (10, 8) not in bars and (9, 8) not in bars,
      f"the lobby's monuments: Super Singles' in the middle, Super Multi's at the end - only those won ({sorted(bars)})")
from src.dungeon import live3d as _l3
check(_l3.prop(g, "xy_monument1") is not None, "X's own monument model (c09_bm_monument01)")
g.current_state.draw()
pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_maison_monuments.png")
said.clear()
st._step_tile(0, -1); settle(5); st._step_tile(0, -1); settle(30)
check(any("Super Single Battles" in str(x) for x in said) or "Super Single" in str(getattr(getattr(st, "dialogue_box", None), "text", "")),
      f"walk up to it: X's words, a monument to 50 wins in a row ({said[-1:] if said else ''})")

print(f"##### {len(fails)} failures")
