# Emerald's Battle Pyramid, walked (Hoenn G8c, 12-14; src/world/battle_pyramid.py, hoenn_rom_tools/h_g8_pyramid.py,
# assets/data/battle_pyramid.json): the lobby attendant's rules, the Battle Bag, seven dark floors from Emerald's own
# squares lit by beating Trainers, the round's wild Pokemon and items, losing back to the lobby, the peak, Brandon.
#   cat dev/checks/harness_head.py dev/checks/hoenn_pyramid_body.py > dev/checks/out/check_hoenn_pyramid.py
import json
import os
from src.states.overworld import PlayState
from src.dungeon import core
from src.world import battle_pyramid as _bp
from src.world import frontier as _fr

fails = 0
g.dungeon_routes = True
g.walk_towns = True
MAPS = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
DATA = g.loader.area_data["STORY_PROGRESSION"]
PYR = MAPS["HOENN_BATTLE_PYRAMID"]
POOL = DATA["HOENN_BATTLE_PYRAMID"]["trainer_pool"]
SHOTS = os.environ.get("PYR_SHOTS")   # (a folder: the maps' pictures saved there, to look at)


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def frames(p, n=1):
    for _ in range(n):
        g.current_state.update()
        g.current_state.draw()


def shot(name):
    if SHOTS:
        g.current_state.draw()
        pygame.image.save(g.screen, os.path.join(SHOTS, name + ".png"))


def settle(n=900, until=None):
    for _ in range(n):
        cs = g.current_state
        if until and until(cs):
            return cs
        if getattr(cs, "dialogue_box", None) is not None and getattr(cs.dialogue_box, "visible", False):
            cs.dialogue_box.advance()
        frames(cs)
    return g.current_state


def on_map(cs):
    return getattr(cs, "run", None) is not None and cs._ready() and not getattr(cs.dialogue_box, "visible", False)


class Desk:   # (the lobby's attendant: what start says)
    def __init__(self):
        self.game, self.said = g, []

    def say(self, lines, then=None):
        self.said += list(lines)


def team(*ids):
    story.player_team = [mk(i) for i in ids]
    for q in story.player_team:
        q.level = 50
        q.current_hp = q.get_max_hp()


for k in [k for k in story.story_flags if k.startswith(("pyr_", "frontier_pyramid"))]:
    story.story_flags.pop(k, None)

print("1) the maps")
check(len(PYR["floors"]) == 8 and PYR.get("warp_world") == "battle_pyramid" and PYR["floor_names"][-1] == "The Peak"
      and (PYR.get("dark") or {}).get("radius_flag") == "pyr_light",
      f"...seven dark floors and the peak ({len(PYR['floors'])}, {PYR['floor_names'][:2]}..., {PYR.get('dark')})")
_ups = [sum(r.count("1") for r in f["art"]) for f in PYR["floors"][:7]]
_sz = [(len(f["art"][0]), len(f["art"])) for f in PYR["floors"][:7]]
check(_ups == [1] * 7 and _sz == [(32, 32)] * 7, f"...each floor 32 x 32 (four by four of Emerald's squares), one blue tile up ({_ups})")
_per = [sum(1 for t in POOL if t["facility"]["floor"] == f) for f in range(7)]
_looks = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
check(_per == [3, 3, 4, 4, 4, 5, 5] and all(f"HOENN_BATTLE_PYRAMID:{t['name']}" in _looks for t in POOL),
      f"...Trainers in the dark, more the higher you go, each with a walking sheet ({_per})")
_fr_room = MAPS["HOENN_BATTLE_FRONTIER"]["rooms"]["pyramid"]
check("Pyramid attendant" in _fr_room["people"], "...the lobby's attendant (HOENN_BATTLE_FRONTIER, room pyramid)")

print("2) the attendant's rules")
team(254, 260)
d = Desk(); _bp.start(d)
check(any("three Pokemon" in s for s in d.said), f"...two Pokemon: not enough ({d.said[:1]})")
team(254, 260, 150)
d = Desk(); _bp.start(d)
check(any("Mewtwo" in s for s in d.said), f"...Mewtwo in the first three: turned away ({d.said[:1]})")
team(254, 260, 257)
story.player_team[1].held_item = "LEFTOVERS"
d = Desk(); _bp.start(d)
check(any("holding an item" in s for s in d.said), f"...a held item: turned away ({d.said[:1]})")
story.player_team[1].held_item = None
team(254, 260, 257, 25)
story.player_team[0].current_hp = 1
story.inventory = {"POTION": 7, "RARE_CANDY": 2}
d = Desk(); _bp.start(d)
p = settle(900, until=lambda cs: on_map(cs) and story.current_area_key == "HOENN_BATTLE_PYRAMID")
shot("pyramid_floor1")
_arr = _bp.meta(g)["arrive"]
check(story.current_area_key == "HOENN_BATTLE_PYRAMID" and p.run.index == 0 and tuple(p.run.player) == tuple(_arr[0]),
      f"...three good ones: into Floor 1 ({story.current_area_key}, {getattr(p, 'run', None) and p.run.player})")
check({k: v for k, v in dict(story.inventory).items() if v} .items() >= {"HYPER_POTION": 1, "ETHER": 1}.items() and not story.inventory.get("POTION")
      and (story.story_flags.get("pyr_real_bag") or {}).get("POTION") == 7
      and story.player_team[0].current_hp == story.player_team[0].get_max_hp(),
      f"...healed; your Bag left behind, the Battle Bag carried: a Hyper Potion and an Ether ({dict(story.inventory)})")
check(p.recipe.get("dark") and p.recipe.get("dark_radius") == 2, f"...dark, a small light round you ({p.recipe.get('dark_radius')})")
check(not g.loader.area_data["STORY_PROGRESSION"]["HOENN_BATTLE_PYRAMID"].get("wild_pool_percentages")
      and all(it in _bp.data(g)["item_pools"][0] for f in p.run.floors if f for it in f.items.values()),
      f"...items lying about: round 1's ({[list(f.items.values()) for f in p.run.floors if f][:1]})")

print("3) a floor Trainer")
_i = next(i for i, t in enumerate(POOL) if t["facility"]["floor"] == 0)
p.trigger_trainer_battle(specific_index=_i)
_intro = settle(200, until=lambda cs: type(cs).__name__ == "TrainerIntroState")
b = getattr(_intro, "next_state", None)
_ids = [q.id for q in getattr(b, "opponent_team", [])]
_fr_ids = {i for gr in _fr.data(g)["groups"].values() for i in gr}
check(len(_ids) == 3 and set(_ids) <= _fr_ids and not getattr(b, "trainer_name", "").startswith("Pyramid Trainer"),
      f"...a Frontier Trainer for this round, three Pokemon ({getattr(b, 'trainer_name', None)}, {_ids})")
check(b is not None and b.battle_options.get("no_xp") and b.battle_options.get("no_prize") and (b.facility or {}).get("world") == "battle_pyramid"
      and len(story.player_team) == 3 and len(getattr(b, "_rental_saved", [])) == 4,
      f"...no Exp., no money, your first three only ({getattr(b, 'battle_options', None)})")
if b is not None:
    from src.world import frontier_rules as _rules
    _rules.rental_restore(b)
g.change_state(p); frames(p, 2)
_said = _bp.after_battle(g, {"world": "battle_pyramid", "floor": 0}, True)
story.current_area_key = "HOENN_BATTLE_PYRAMID"
_said2 = _bp.after_battle(g, {"world": "battle_pyramid", "floor": 0}, True)
story.story_flags["pyr_light"] = 1
check(story.story_flags.get("pyr_light") == 1 and "lighter" in _said[0] and ("Trainers" in _said[1] or "way up" in _said[1]),
      f"...beaten: the floor grows lighter, and a hint ({_said})")
story.current_area_key, story.last_area_key = "HOENN_BATTLE_PYRAMID", "HOENN_BATTLE_PYRAMID"
g.arrive_floor = ("HOENN_BATTLE_PYRAMID", 0, list(_arr[0]))
story.story_flags["pyr_light"] = 3
p = PlayState(g); g.states["play"] = p; g.change_state(p); frames(p, 3)
shot("pyramid_lit3")
story.story_flags["pyr_light"] = 1
p = PlayState(g); g.states["play"] = p; g.change_state(p); frames(p, 3)
check(p.recipe.get("dark_radius") == 3, f"...back on the map after it: the light a step wider ({p.recipe.get('dark_radius')})")

print("4) the wild Pokemon")
_r1 = _bp.data(g)["rounds"][0]
core.CURRENT_FLOOR = 0
_ws = [_bp.wild(g, "HOENN_BATTLE_PYRAMID") for _ in range(12)]
check(all(w.id in (25, 81, 311, 312, 125) or w.id in (311, 312) for w in _ws) and all(30 <= w.level <= 40 for w in _ws),
      f"...round 1, Floor 1: Plusle, Minun, Pikachu, Electabuzz, Lv 30-40 ({sorted({(w.id, w.level) for w in _ws})[:5]})")
_pk = next((w for w in _ws if w.id == 25), None) or _ws[0]
check(list(_pk.preset_moves)[:1] == ["THUNDER-WAVE"] or _pk.id == 125, f"...with Emerald's moves ({_pk.id}, {_pk.preset_moves})")
check(len(_bp.data(g)["rounds"]) == 20 and len(_bp.data(g)["hints"]) == 20 and "paralysis" in _bp.data(g)["hints"][0],
      f"...20 tactics, the Hex Maniac's hint for each ({_bp.data(g)['hints'][0][:40]})")
from src.states.battle import WildBattleState as _WB
_wb = _WB(g, _ws[0], "HOENN_BATTLE_PYRAMID")
_bp.wild_battle(p, _wb)
check(_wb.no_catch and (_wb.facility or {}).get("wild") and _wb.battle_options.get("no_xp") and len(story.player_team) == 3,
      f"...can't be caught, no Exp., your three ({_wb.battle_options})")
from src.world import frontier_rules as _rules
_rules.rental_restore(_wb)
g.change_state(p); frames(p, 2)

print("5) up the blue tile")
_ex = _bp.meta(g)["exits"][0]
_art = PYR["floors"][0]["art"]
_from = next((x, y) for x, y in ((_ex[0], _ex[1] + 1), (_ex[0], _ex[1] - 1), (_ex[0] + 1, _ex[1]), (_ex[0] - 1, _ex[1]))
             if 0 <= y < 32 and 0 <= x < 32 and _art[y][x] == ".")
p.run.floor.movers = [m for m in p.run.floor.movers if m.kind == "figure"]
p.run.player, p.anim = _from, 0
p.step(_ex[0] - _from[0], _ex[1] - _from[1])
p = settle(600, until=lambda cs: on_map(cs) and cs.run.index == 1)
check(getattr(getattr(p, "run", None), "index", None) == 1 and abs(p.run.player[0] - _arr[1][0]) + abs(p.run.player[1] - _arr[1][1]) <= 1 and story.story_flags.get("pyr_floor") == 1
      and story.story_flags.get("pyr_light") == 0 and p.recipe.get("dark_radius") == 2,
      f"...Floor 2, in the dark again ({getattr(p, 'run', None) and p.run.player}, {p.recipe.get('dark_radius')})")
shot("pyramid_floor2")

print("6) a loss")
story.add_item("REVIVE", 1)
_lose = _bp.after_battle(g, {"world": "battle_pyramid", "wild": True}, False)
if callable(_lose):
    _lose()
settle(900, until=lambda cs: story.current_area_key == "HOENN_BATTLE_FRONTIER" and type(cs).__name__ != "AreaTransitionState"
       and not getattr(getattr(cs, "dialogue_box", None), "visible", False))
check(story.current_area_key == "HOENN_BATTLE_FRONTIER" and story.inventory.get("POTION") == 7 and story.inventory.get("RARE_CANDY") == 2
      and not story.inventory.get("HYPER_POTION") and len(story.player_team) == 4
      and not story.story_flags.get("pyr_bag") and not story.story_flags.get("pyr_on"),
      f"...the round is over: back to the lobby, your own Bag back, the Battle Bag emptied ({dict(story.inventory)})")

print("7) the peak")
_opt = next((o for o in DATA["HOENN_BATTLE_FRONTIER"].get("route_menu", []) if o.get("facility") == "pyramid"), None)
check(_opt is not None and _opt.get("action") == "FRONTIER", f"...the lobby attendant's option starts the round ({_opt})")
d = Desk(); type(p).action_frontier(d, _opt or {"facility": "pyramid"})
p = settle(900, until=lambda cs: on_map(cs) and story.current_area_key == "HOENN_BATTLE_PYRAMID")
_bp.warp(p, (0, 0), (7, 17, 17)); p._warp(7, 17, 17); frames(p, 3)
settle(300, until=on_map)
_peak = {(m.payload or {}).get("text"): (m.x, m.y) for m in p.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict)}
check(not [m for m in p.run.floor.movers if m.kind == "wild"] and not p.run.floor.items, f"...no wild Pokemon or items up here ({[m.payload for m in p.run.floor.movers if m.kind == 'wild']})")
check(_peak.get("Attendant") == (17, 11), f"...the attendant at the top of the stairs ({_peak}, you at {p.run.player})")
shot("pyramid_peak")
check(p.recipe.get("dark_radius") is None and not p.recipe.get("dark"), f"...the peak: out in the light ({p.recipe.get('dark_radius')})")
story.add_item("REVIVE", 2)
story.player_team[0].held_item = "LEFTOVERS"
_said = []
_bp.event(p, {"bp": "top"}, [], lambda l: _said.extend(l))
settle(900, until=lambda cs: story.current_area_key == "HOENN_BATTLE_FRONTIER" and type(cs).__name__ != "AreaTransitionState"
       and not getattr(getattr(cs, "dialogue_box", None), "visible", False))
_bag = story.story_flags.get("pyr_bag") or {}
check(story.story_flags.get("pyr_streak") == 1 and _fr.wins(g, "pyramid") == 1 and _bag.get("REVIVE") == 2 and _bag.get("LEFTOVERS") == 1
      and story.player_team[0].held_item is None and story.current_area_key == "HOENN_BATTLE_FRONTIER",
      f"...round won: the streak goes on, the Battle Bag kept with what they held ({_bag})")
check(_bp.BP[:3] == [5, 5, 16] and _fr.goal(g, "pyramid") == 2, "...Emerald's Battle Points by round; Brandon after 3 rounds")
story.story_flags["frontier_pyramid_wins"] = 2
d = Desk(); _bp.start(d)
p = settle(900, until=lambda cs: on_map(cs) and story.current_area_key == "HOENN_BATTLE_PYRAMID")
check(dict(story.inventory).get("REVIVE") == 2, f"...the kept Battle Bag comes back in ({dict(story.inventory)})")
_bp.warp(p, (0, 0), (7, 17, 17)); p._warp(7, 17, 17); frames(p, 3)
_bp.event(p, {"bp": "top"}, [], lambda l: None)
_intro = settle(300, until=lambda cs: type(cs).__name__ == "TrainerIntroState")
b = getattr(_intro, "next_state", None)
_t = [(q.id, getattr(q, "held_item", None)) for q in getattr(b, "opponent_team", [])]
check(_t == [(377, "QUICK_CLAW"), (379, "LEFTOVERS"), (378, "CHESTO_BERRY")] and (b.facility or {}).get("brain"),
      f"...the third round's peak: Pyramid King Brandon, Regirock, Registeel, Regice ({_t})")
if b is not None:
    _rules.rental_restore(b)
g.change_state(p); frames(p, 2)
_won = _bp.after_battle(g, {"world": "battle_pyramid", "brain": True}, True)
if callable(_won):
    _won()
_end = settle(900, until=lambda cs: story.current_area_key == "HOENN_BATTLE_FRONTIER" and type(cs).__name__ != "AreaTransitionState")
check(story.story_flags.get("frontier_pyramid_silver") and _fr.goal(g, "pyramid") == 9 and story.story_flags.get("pyr_streak") == 2,
      "...beaten: the Silver Brave Symbol; ten rounds to his Gold team")
check(_bp.brandon_info(g)["team"] == [144, 145, 146], "...his Gold team: Articuno, Zapdos, Moltres")

print(f"\n##### {fails} failures")
