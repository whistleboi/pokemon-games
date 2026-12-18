# Route dungeons (src/dungeon, src/states/overworld/dungeon.py): the walker itself - walking, battles, items, TM spots,
# story gates, followers, battle style, Mega on the map - on Kanto's first routes. Region parts: dungeon_kanto, dungeon_johto.
#   bash dev/checks/run.sh dungeon
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os



# ---- the old route menu screen is gone (Jordan 12-17): PlayState is the walked map, headless too
story.current_area_key = "KANTO_ROUTE_1"
check(isinstance(PlayState(g), DungeonState), "headless: PlayState is the walked map (no route menu)")
g.dungeon_routes = True

# ---- Route 1
p = kanto("KANTO_ROUTE_1")
check(isinstance(p, DungeonState), f"Route 1 is a dungeon ({type(p).__name__})")
f = p.run.floor
targets = sorted(set(f.exits.values()))  # (our own map, Jordan 11-07: a road's width of tiles each way)
check(targets == ["PALLET_TOWN", "VIRIDIAN_CITY"], f"Route 1 exits {targets}")
entry = [xy for xy, t in f.exits.items() if t == "PALLET_TOWN"][0]
check(abs(entry[0] - p.run.player[0]) + abs(entry[1] - p.run.player[1]) <= 12, "you start beside the way you came in")
check(sum(m.kind == "wild" for m in f.movers) >= 4, "wild Pokemon wander the floor")
check(sum(m.kind == "trainer" for m in f.movers) == 0, "Route 1: no trainers (as in the games)")
check(any(m.kind == "figure" and m.payload.get("text") == "POKE MART CLERK" for m in f.movers),
      "...the Poke Mart clerk stands there (a free Potion)")
check(p.uses_keyboard, "the map takes the arrow keys")
for _ in range(40):
    frames(p)
    p.step(*_rnd.choice(core.DIRS))
    for _ in range(core.Run.SIGHT):
        frames(p)
    if p.mode != "MAP":
        break
check(True, f"walked about (mode {p.mode}, turn {p.run.turn})")

# quick catch: MATH, right answer
p = kanto("KANTO_ROUTE_1")
m, d = beside(p, "wild")
p.step(*d)
check(p.mode == "CHOICE" and p.encounter is m, "bumping a wild Pokemon brings up MATH / BATTLE")
frames(p)
orig = catching.window_throw
catching.window_throw = lambda *a, **k: (True, 3, False)
balls = story.balls_left
party = len(story.player_team)
p._pick(0)
check(p.mode == "MATH" and len(p.options) == 3, f"MATH: {p.problem_str} {p.options}")
frames(p)
p._answer(p.options.index(p.correct_ans))
check(p.mode == "THROW" and story.balls_left == balls - 1, "a right answer throws a ball")
for _ in range(80):
    frames(p)
    if p.mode != "THROW":
        break
check(len(story.player_team) == party + 1, f"caught {m.payload.display_name} (party {len(story.player_team)})")
check(m not in p.run.floor.movers, "the caught Pokemon is gone from the map")
talk(p)
frames(p, 3)
check(g.current_state is p and p.mode == "MAP", f"back on the map ({type(g.current_state).__name__})")
catching.window_throw = orig

# quick catch: wrong answer -> it runs away
m, d = beside(p, "wild")
m.payload.is_shiny = False  # (a shiny is caught even on a wrong answer: not what this checks)
p.step(*d)
p._pick(0)
wrong = next(i for i, o in enumerate(p.options) if o != p.correct_ans)
party = len(story.player_team)
p._answer(wrong)
for _ in range(80):
    frames(p)
    if p.mode != "THROW":
        break
check(len(story.player_team) == party and m not in p.run.floor.movers, "a wrong answer: it runs away")
talk(p)

# BATTLE: the full battle, then back to the same walk
m, d = beside(p, "wild")
p.step(*d)
p._pick(1)
b = g.current_state
check(isinstance(b, WildBattleState), f"BATTLE opens the battle screen ({type(b).__name__})")
check(b.play_state_data.get("dungeon"), "the battle knows to come back to the map")
b.on_flee_complete()
check(g.current_state is p and p.mode == "MAP", f"fled: back to the same walk ({type(g.current_state).__name__})")
check(m not in p.run.floor.movers, "the wild Pokemon from the battle is gone")
frames(p, 3)

# trainers: bump -> trainer battle; beaten -> gone (Route 3's: Route 1 has none)
p = kanto("KANTO_ROUTE_3", came="PEWTER_CITY")
t, d = beside(p, "trainer")
p.step(*d)
check(type(g.current_state).__name__ in ("TrainerIntroState", "TrainerBattleState", "BattleTransitionState"),
      f"bumping a trainer starts a trainer battle ({type(g.current_state).__name__})")
story.mark_trainer_defeated("KANTO_ROUTE_3", t.payload[0])
back = PlayState(g, restore_data={"rounds_completed": 1})
check(back is p and t not in p.run.floor.movers, "a beaten trainer is gone when you come back")
g.change_state(p)
# line of sight
t = next(x for x in p.run.floor.movers if x.kind == "trainer")
t.facing = (1, 0)
f = p.run.floor
spot = None
for y in range(f.h):
    for x in range(f.w - 3):
        if all(f.walkable(x + k, y) and not f.occupied(x + k, y) for k in range(4)):
            spot = (x, y)
            break
    if spot:
        break
t.x, t.y = spot
p.run.player = (spot[0] + 3, spot[1])
ev = p.run.others_act()
check(any(e[0] == "spotted" for e in ev), "walking into a trainer's line of sight: spotted")

# items and Honey
p = kanto("KANTO_ROUTE_1")
f = p.run.floor
f.movers.clear()  # (no wild Pokemon jumping in)
px, py = p.run.player
d = next(dd for dd in core.DIRS if f.walkable(px + dd[0], py + dd[1]) and not f.occupied(px + dd[0], py + dd[1]))
f.items[(px + d[0], py + d[1])] = "POTION"
had = story.inventory.get("POTION", 0)
p.step(*d)
check(story.inventory.get("POTION", 0) == had + 1, "walking over an item picks it up")
frames(p, 10)  # (the step's walk animation)
story.inventory["HONEY"] = 1
check(p._scent_source() == "HONEY" and {"HONEY", "WAIT"} <= {b[1] for b in p._buttons()}
      and next(b for b in p._buttons() if b[1] == "HONEY")[4] and len(p._buttons()) >= 4,
      "HONEY in the Bag; the map's buttons: POKeMON, POKeDEX, HONEY (Jordan, 11-06: back), WAIT")
check(p.HONEY_PACK in [k for f in p.run.floors for k in f.items.values()] or
      any(p.HONEY_PACK in str(v) for f in p.run.floors for v in f.items.values()) or not p._get_wild_pool(p.area_data),
      "3 HONEY lying on the floor (where wild Pokemon live)")
from src.states.systems import BagState as _Bag
_bag = _Bag(g, p)
_bag._use_field_item("HONEY")  # used from the Bag: back to the map, and it draws them in
check(g.current_state is p, "HONEY from the Bag: back on the map")
talk(p)
for _ in range(600):   # (region/systems 11-23: the three walk up to you first, then the catch screen: walkup suite)
    if p.mode == "CATCH":
        break
    frames(p)
check(p.mode == "CATCH" and sum(x is not None for x in p.p_data) == 3,
      f"HONEY draws three wild Pokemon to catch ({[getattr(x, 'name', None) for x in p.p_data]})")
check(story.inventory.get("HONEY") == 0 and not p.uses_keyboard, "the Honey is used up; the catch screen takes the keys")
p.action_flee()
for _ in range(200):
    frames(p)
    talk(p, 2)
    if p.mode == "MAP":
        break
check(p.mode == "MAP" and g.current_state is p, "after the catch screen: back on the map")
p.scent_floor = -1
story.player_team[0].moves = ["SCRATCH", "SWEET-SCENT"]
check(p._scent_source() == "SWEET SCENT", "a Pokemon that knows Sweet Scent: once a floor")
p.scent_floor = p.run.index
check(p._scent_source() is None, "Sweet Scent used on this floor (and no Honey): nothing")

# leaving
p = kanto("KANTO_ROUTE_1")
f = p.run.floor
goal = [xy for xy, t in f.exits.items() if t == "VIRIDIAN_CITY"][0]
f.movers.clear()
for _ in range(400):
    if not isinstance(g.current_state, DungeonState):
        break
    f.movers.clear()  # (no wild Pokemon wandering in on the way)
    s = p.run.walk_toward(goal)
    p.anim = 0
    p.step(*s)
check(isinstance(g.current_state, AreaTransitionState), f"the far sign leads on ({type(g.current_state).__name__})")
for _ in range(400):
    g.current_state.update()
    if not isinstance(g.current_state, AreaTransitionState):
        break
    if getattr(g.current_state, "dialogue_box", None) and g.current_state.dialogue_box.visible:
        g.current_state.dialogue_box.is_finished = True
check(story.current_area_key == "VIRIDIAN_CITY" and story.last_area_key == "KANTO_ROUTE_1",
      f"now in {story.current_area_key}, came from {getattr(story, 'last_area_key', None)}")

# Route 2: entered from Viridian City, a TM spot
p = kanto("KANTO_ROUTE_2", came="VIRIDIAN_CITY")
check(isinstance(p, DungeonState), "Route 2 is a dungeon")
f = p.run.floor
check(len(f.tm_spots) == 1, f"Route 2 has its TM spot {list(f.tm_spots.values())}")
spot = list(f.tm_spots.values())[0]
f.tm_spots.clear()
px, py = p.run.player
d = next(dd for dd in core.DIRS if f.walkable(px + dd[0], py + dd[1]) and not f.occupied(px + dd[0], py + dd[1]))
f.tm_spots[(px + d[0], py + d[1])] = spot
owned = set(tms.owned(story))
p.step(*d)
got = story.story_flags.get(f"dungeon_tm_{spot}")
check(tms.is_tm(got) and got in tms.owned(story) and got not in owned, f"the TM spot gave {got}")
talk(p)
again = core.pick_tm(story.story_flags["dungeon_seed"], spot, tms.table(g), owned, 0)
check(again == got, "the same save picks the same TM there (no rerolls)")
p2 = kanto("KANTO_ROUTE_2", came="VIRIDIAN_CITY")
check(not p2.run.floor.tm_spots, "a taken TM spot stays taken")

# Viridian Forest: laid out from FireRed's own map (11-11), one floor; both its gates open onto Route 2, which runs on south to Viridian
p = kanto("VIRIDIAN_FOREST", came="KANTO_ROUTE_2")
check(p.run.n_floors == 1 and {"KANTO_ROUTE_2"} == set(p.run.floor.exits.values()),
      "Viridian Forest: one open map, out to Route 2 by its north gate and its south gate")
check(sum(m.kind == "trainer" for m in p.run.floor.movers) == 7, "...its five Bug Catchers (and the school kids), and Pokemon Yellow's two")
for mode in ("MAP", "CHOICE", "MATH", "THROW", "SPOTTED"):
    m = next((x for x in p.run.floor.movers if x.kind == ("trainer" if mode == "SPOTTED" else "wild")), None)
    p.encounter, p.mode = m, mode
    p.problem_str, p.correct_ans, p.options = p.generate_math_set(0, num_options=3)
    p.throw_result, p.throw_timer = "caught", 30
    try:
        p.draw()
        ok = True
    except Exception as e:
        ok = False
        print(e)
    check(ok, f"draws in {mode}")
p.mode = "MAP"

# the map replaces the route menu everywhere (Jordan, 11-05): no CLASSIC button
check(not any(b[1] == "CLASSIC" for b in p._buttons()), "no CLASSIC button: the map is the way")
story.current_area_key = "KANTO_ROUTE_1"
check(isinstance(PlayState(g), DungeonState) and isinstance(PlayState(g, classic=True), DungeonState),
      "PlayState(game) is the map, classic=True too: no route menu underneath")
story.current_area_key = "PALLET_TOWN"
_helper = PlayState(g)
g.change_state(_helper)
check(type(_helper) is PlayState and isinstance(g.current_state, _CS) and g.current_state is not _helper,
      f"in a town: a bare PlayState is only the battles' helper - put on screen, the town takes over ({type(g.current_state).__name__})")
story.current_area_key = "RUINS_OF_ALPH"
_alph = _CS(g)
_alph.action_explore_ruins()
check(isinstance(g.current_state, WildBattleState) and g.current_state.opponent_pokemon.id == 201 and g.current_state.back_to_town,
      "Ruins of Alph, Explore Ruins: a wild Unown battle, back to the town after (was the route menu's catch screen)")
story.current_area_key = "KANTO_ROUTE_1"


# Story gates on the map (Jordan, 11-06): what's in the way stands on the locked way out
_inv = dict(story.inventory)
story.inventory.pop("POKE_FLUTE", None)
_r12 = kanto("KANTO_ROUTE_12", came="LAVENDER_TOWN")
check(_r12._boss_spot() == (14, 70) and _r12.run.floor.exits.get((14, 70)) == "BOSS" and not any(
    m.kind == "figure" and m.payload.get("action") == "BOSS" for f in _r12.run.floors for m in f.movers),
      "Route 12: Snorlax asleep on the pier where FireRed has him, in the way south and west (11-11; not a figure somewhere else on the map)")
_r12._try_exit("BOSS")
check(_r12.dialogue_box.visible and "asleep" in " ".join(_r12.dialogue_box.text_lines), "walking into it: it's sound asleep")
frames(_r12, 2)
story.player_team = [mk(4)]
# (Rusturf Tunnel's cracked rock: dev/checks/hoenn_maps_body.py)
story.inventory.clear(); story.inventory.update(_inv)

# Overworld Pokemon (Everlasting X's following Pokemon): your partner and the wild ones walk on the map
_p = kanto("KANTO_ROUTE_1")
_img = _p._follower_img(story.player_team[0], (0, 1))
check(_img is not None and _img.get_height() >= 40, "the partner's overworld sprite, at the trainer's scale")

# Hyperspace Lumiose (Jordan, 11-06): a donut opens a zone; big open floors, a clock
from src.world import donuts as _dn
_d = _dn.bake(["PECHA_BERRY"] * 3)
check(_d["recipe"] == "perfect" and _d["stars"] == 1 and _dn.zone_for(g, _d) == "HYPERSPACE_VERDANT",
      "a Perfect Sweet donut (1 star) opens the Verdant Rift")
_r = _dn.bake(["CHERI_BERRY", "PECHA_BERRY", "ASPEAR_BERRY"])
check(_r["recipe"] == "rainbow" and _r["bonus_seconds"] == 30, "a Rainbow donut: 30 more seconds (three times that in its rift)")
check(_dn.zone_for(g, _dn.bake(["CHESTO_BERRY"] * 3)) is None and
      _dn.zone_for(g, _dn.bake(["CHESTO_BERRY", "NANAB_BERRY", "CHESTO_BERRY"], burnt=False) | {"stars": 2}) == "HYPERSPACE_FROST",
      "the Frost Rift needs 2 stars (star berries)")
story.player_team = [mk(4)]
story.player_team[0].level = 10  # (under the level cap: the win's XP shows)
story.story_flags[_dn.FLAG] = _d
_start = _dn.start_run(g, "HYPERSPACE_VERDANT", _d)   # (12-01: one Hyperspace Lumiose, the rift its theme, a core to reach)
_run = story.story_flags.get(_dn.RUN) or {}
check(_start.startswith("HYPERSPACE_LUMIOSE_") and story.story_flags.get(_dn.FLAG) is None and _run.get("left") == 600
      and _run.get("core") and _run["core"][0] != _start, f"a run: the donut eaten, ten minutes, the core in another district ({_run.get('core')})")
story.current_area_key = _start
_h = PlayState(g); g.change_state(_h)
check(type(_h).__name__ == "HyperspaceState" and _h.run.fog is False and _h.run.floor.w >= 40 and _h._enemies()
      and _h.area_data.get("trainer_pool") == _dn.themes(g)["HYPERSPACE_VERDANT"]["trainer_pool"],
      "into Hyperspace Lumiose: a whole district, the Verdant Rift's own trainers and Pokemon")
check(not _h._stairs_blocked() and _h.hs_run.get("left") == 600 and _h.clock > 0 and getattr(_h, "gaps", None) is not None,
      f"no floor to clear: the core's the goal; tears in the street ({len(_h.gaps)})")
_pc = getattr(_h, "pieces", [])
check(len(_pc) >= 3 and all(_h._piece(p["name"]) for p in _pc) and any(p["odd"] for p in _pc)
      and all(not _h.run.floor.walkable(*p["at"]) for p in _pc if not p["odd"])
      and {p["name"] for p in _pc} <= set(_dn.themes(g)["HYPERSPACE_VERDANT"]["hyperspace"]["props"]),
      f"the theme's pieces cut from X's scenes stand about ({len(_pc)}: in the way, some floating out of place)")
_w = next(m for m in _h.run.floor.movers if m.kind == "wild")
_h._meet_wild(_w)
check(_h.mode == "CHOICE", "a wild one: the usual catch-or-battle choice (battles are turn-based, Jordan 11-07)")
_h.mode, _h.encounter = "MAP", None
_h.clock = 1
_h.update()
check(_h.dialogue_box.visible, "the clock runs out: back to the hub")


def fight(b, n=8000):
    """Play a turn-based battle as a player would: each turn the first move and the right answer; tap through
    its text. Returns how many math questions were answered."""
    asked = 0
    for _k in range(n):
        if g.current_state is not b:
            break
        if b.phase == "SWITCH_PROMPT" and b.btn_no.visible and b.btn_no.callback:
            b.btn_no.callback()  # ("Change Pokemon?" NO, as a player would)
        elif b.phase == "MENU" and not b.dialogue_box.visible:
            b.open_move_menu()
            b.choose_move(b.move_buttons[0].text.replace(" ", "-"))
            b.math_ui.on_click(b.options.index(b.correct_ans))
            asked += 1
        elif b.dialogue_box.visible:
            b.dialogue_box.is_finished = True
            if b.phase in ("OUTRO", "VICTORY_TEXT", "REWARD_TEXT"):
                b.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            else:
                _cb = b.dialogue_box.callback
                if _cb:
                    b.dialogue_box.callback = None
                    _cb()
                else:
                    b.dialogue_box.advance()
        b.feedback_timer = 0
        if g.current_state is b:
            b.update()
            b.draw()
    return asked


# Options > BATTLE STYLE (Jordan, 11-07): CLASSIC or OVERWORLD, trainer battles only; the same turns and math
from src.states.battle import TrainerBattleState, TrainerIntroState, WildBattleState
story.battle_style = "TRADITIONAL"
_p = kanto("KANTO_ROUTE_3", came="PEWTER_CITY")
_t = next((m for f in _p.run.floors for m in f.movers if m.kind == "trainer"), None)
_p._battle_trainer(_t)
check(isinstance(g.current_state, TrainerIntroState), "CLASSIC: a trainer battle on the battle screen (its intro first)")
story.battle_style = "OVERWORLD"
_p = kanto("KANTO_ROUTE_3", came="PEWTER_CITY")
_ow = mk(6)  # (a sure win: a Lv 100 Charizard; two Lv 2s keep the team's level, which foes follow, near 51)
_ow.level = 100
_ow.moves = ["FLAMETHROWER", "AIR-SLASH"]
_ow.heal_full()
story.player_team = [_ow, mk(132), mk(128)]  # (Ditto, Tauros: their shared XP starts no evolution)
for _pp in story.player_team[1:]:
    _pp.level = 2
    _pp.heal_full()
_t = next((m for f in _p.run.floors for m in f.movers if m.kind == "trainer"), None)
_money = story.money
from src.pokemon import items as _it
from src.states.overworld.route_encounters import _story_badges
_prize = _it.trainer_prize(_story_badges(g))
_inv0, _bl = {k: story.inventory.get(k, 0) for k in _prize}, story.balls_left
_p._battle_trainer(_t)
check(_p.dialogue_box.visible and g.current_state is _p, "OVERWORLD: the trainer's lines first, in the map's text box")
while _p.dialogue_box.visible:
    _p.dialogue_box.advance()
    _p.update()
for _ in range(600):   # (a walk over first, when they need room to stand side by side: map_attacks suite; Jordan 11-24)
    if g.current_state is not _p:
        break
    _p.update()
_b = g.current_state
check(isinstance(_b, TrainerBattleState) and getattr(_b, "overworld", None) is not None,
      "...then the turn-based battle, drawn on the map")
_ov = _b.overworld
check(_ov.spot != _ov.mine and _p.run.player not in (_ov.spot, _ov.mine) and (_t.x, _t.y) not in (_ov.spot, _ov.mine),
      "...the two Pokemon on their own tiles (no one standing on anyone)")
# a send-out on the map (Jordan 12-17: "a small thrown pokeball when people swap pokemon"): a small ball flies from the
# trainer, and from you, to the spot; the Pokemon grows out of it once it opens (OverworldView._draw_sendouts)
_SO = os.path.join(S, "sendout"); os.makedirs(_SO, exist_ok=True)
_seen, _flying, _shot = set(), set(), set()
_ph = [_b.phase]
for _i in range(240):
    _b.update(); _b.draw()
    if _b.phase != _ph[-1]: _ph.append(_b.phase)
    for _side, _tt in list(_ov.throws.items()):
        _seen.add(_side)
        if _tt < _ov.FLY:
            _flying.add((_side, _ov._hidden(_side)))
            if _side not in _shot and _tt >= _ov.FLY // 2:
                _shot.add(_side); pygame.image.save(g.screen, os.path.join(_SO, f"sendout_{_side}.png"))
    if _b.phase == "MENU" and not _ov.throws and _i > 10:
        break
print("   phases seen:", _ph, sorted(_seen), sorted(_flying))
check({"foe", "me"} <= _seen and all(h for _s, h in _flying),
      f"the first send-outs: a ball from the trainer and from you, each Pokemon hidden till it opens ({sorted(_seen)})")
_b.perform_switch(1)
_seen2 = set(); _ph2 = [_b.phase]
for _i in range(240):
    if g.current_state is not _b:
        _ph2.append("LEFT:" + type(g.current_state).__name__); break
    _b.update(); _b.draw()
    if _b.phase != _ph2[-1]: _ph2.append(_b.phase)
    if "me" in _ov.throws:
        _seen2.add("me")
        if _ov.throws["me"] == _ov.FLY // 2:
            pygame.image.save(g.screen, os.path.join(_SO, "swap_me.png"))
    if _b.phase == "MENU" and not _ov.throws and _seen2:
        break
print("   swap phases:", _ph2)
check("me" in _seen2 and _b.player_pokemon is story.player_team[1], f"a swap: the new one comes out of a thrown ball ({_b.player_pokemon.display_name})")
_b.perform_switch(0)
for _i in range(240):
    if g.current_state is not _b or (_b.phase == "MENU" and not _ov.throws and _b.player_pokemon is _ow):
        break
    _b.update()
_asked = fight(_b)
check(_asked >= 1 and g.current_state is _p and story.is_trainer_defeated("KANTO_ROUTE_3", _t.payload[0])
      and story.money > _money, f"...a math question every turn ({_asked}), won: back on the map, the trainer beaten, paid")
check(all(story.inventory.get(k, 0) == _inv0[k] + n for k, n in _prize.items()) and story.balls_left == _bl,
      f"...a route trainer's prize: healing items ({_prize}), no Poke Balls")
check(_it.route_rewards(1, {"balls": 3}) == {"POTION": 2, "balls": 0}
      and _it.route_rewards(3, None) == {"POTION": 1, "SUPER_POTION": 1, "balls": 0}
      and _it.route_rewards(5, {"balls": 2, "TM_X": 1}) == {"TM_X": 1, "SUPER_POTION": 2, "REVIVE": 1, "balls": 0}
      and _it.route_rewards(8, {}) == {"HYPER_POTION": 2, "REVIVE": 1, "balls": 0}
      and not any("MAX_REVIVE" in _it.route_rewards(b, {}) for b in range(9)),
      "prizes grow with the badges: Potions, Super Potions and Revives, Hyper Potions (never a Max Revive)")
# (Jordan 11-24: the important story battles stay on the battle screen - Leaders, bosses, the rival, the League)
from src.states.overworld.dungeon import DungeonState as _DS
check(all(_DS.story_battle(i) for i in ({"class": "RIVAL"}, {"class": "ROCKET_LEADER"}, {"class": "GYM_LEADER"}, {"class": "ELITE_FOUR"},
                                       {"class": "CHAMPION"}, {"class": "GRUNT", "is_boss_battle": True}, {"class": "ADMIN", "villain": "leader"}))
      and not _DS.story_battle({"class": "YOUNGSTER"}), "story battles: Leaders, bosses, the rival, the Elite Four and the Champion (not a Youngster)")
_p = kanto("KANTO_ROUTE_3", came="PEWTER_CITY")
_t = next((m for f in _p.run.floors for m in f.movers if m.kind == "trainer" and not story.is_trainer_defeated("KANTO_ROUTE_3", m.payload[0])), None)
if _t is not None:
    _t.payload = (_t.payload[0], dict(_t.payload[1] or {}, **{"class": "RIVAL"}))
    _p._battle_trainer(_t)
    check(isinstance(g.current_state, TrainerIntroState) and not _p.dialogue_box.visible,
          f"OVERWORLD: a rival on a route map still battles on the battle screen ({type(g.current_state).__name__})")
_p = kanto("KANTO_ROUTE_1")
_ww, _ = beside(_p, "wild")
_p._meet_wild(_ww)
check(_p.mode == "CHOICE", "OVERWORLD: a wild one is still the catch-or-battle choice")
_p._pick(1)
for _ in range(600):   # (a walk over first, when they need room)
    if g.current_state is not _p:
        break
    _p.update()
check(isinstance(g.current_state, WildBattleState) and getattr(g.current_state, "overworld", None) is not None,
      "...and its battle is on the map too")
story.battle_style = "TRADITIONAL"

# Mega Evolution on the map (Legends: Z-A): a minute of walking, into battles that way, then the Key Stone rests
from src.pokemon import mega_clock, forms as _forms
from src.states.systems import PokemonPartyMenuState
_p = kanto("KANTO_ROUTE_3", came="PEWTER_CITY")
story.player_team = [mk(3)]
_v = story.player_team[0]
_v.level = 60
_v.moves = ["PETAL-BLIZZARD", "SLUDGE-BOMB"]
_v.heal_full()
story.inventory["MEGA_BRACELET"] = story.inventory["VENUSAURITE"] = 1
_img0 = _v.image
g.rt_mega = None
_mb = _p._map_mega_button()
check(_mb is not None and _mb[4] and _mb in _p._buttons(), "on the map: MEGA (the Venusaur following you can)")
_p.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=_mb[0].center)])
check(_v.form == "mega" and mega_clock.active(g), "...tapped: it Mega Evolves right there")
_mb = _p._map_mega_button()
check(_mb is not None and not _mb[4] and "left" in _mb[5], f"...the button counts its minute down ({_mb and _mb[5]})")
_party = PokemonPartyMenuState(g, _p, context="normal")
g.change_state(_party)
_party.update(); _party.draw()
check(_v.image is not _img0 and _v.display_name.upper().startswith("MEGA"), "the party menu shows the Mega")
g.change_state(_p)
_t = next((m for f in _p.run.floors for m in f.movers if m.kind == "trainer"), None)
_p._battle_trainer(_t)  # (CLASSIC)
_intro = g.current_state
_b = _intro.next_state
check(_b.mega_used["player"], "a battle: it comes in a Mega (that's the battle's one Mega)")
g.change_state(_b)
_left = mega_clock.state(g)["left"]
for _k in range(60):
    mega_clock.tick(g)
check(mega_clock.state(g)["left"] == _left, "...its minute waits while you battle")
fight(_b)
check(g.current_state is _p and _v.form == "mega" and mega_clock.active(g), "the battle won: still a Mega on the map")
for _k in range(mega_clock.SECONDS * 25):
    mega_clock.tick(g)
check(_v.form == "normal" and mega_clock.cooling(g), "a minute on: back to normal, the Key Stone resting")
check(story._pokemon_record(_v)["form"] == "normal", "(saved as its normal form)")
for _k in range(mega_clock.COOLDOWN * 25 + 2):
    mega_clock.tick(g)
check(not mega_clock.cooling(g), "30 seconds on: MEGA is ready again")
g.rt_mega = None
story.player_team = [mk(25), _v]
check(_p._map_mega_button() is None, "a Pokemon with no Mega Stone following you: no MEGA button")
# the POKEMON list on the map: tap one to have it follow you; right-click (or its potion) heals it, strongest first
_p.qp_open = True
_pk = story.player_team[1]
_p.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=_p._qp_rects()[1].center)])
check(story.player_team[0] is _pk and _p.lead() is _pk and not _p.qp_open, "on the map: tap one, it follows you")
story.inventory.update({"POTION": 3, "HYPER_POTION": 1})
_pk.current_hp = 5
_p.qp_open = True
_p.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=3, pos=_p._qp_rects()[0].center)])
check(story.inventory.get("HYPER_POTION", 0) == 0 and story.inventory.get("POTION") == 3 and _pk.current_hp > 5,
      "right-click: healed with the strongest potion (the Hyper Potion)")
_pk.current_hp = 5
_p.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=_p._qp_heal_rect(_p._qp_rects()[0]).center)])
check(story.inventory.get("POTION") == 2 and _pk.current_hp > 5, "...or tap its potion (now a Potion)")
story.player_team[1].current_hp = 0
story.inventory["REVIVE"] = 1
_p._quick_heal(1)
check(story.player_team[1].current_hp > 0 and not story.inventory.get("REVIVE"), "a fainted one: a Revive")
_p.qp_open = False
story.inventory.pop("VENUSAURITE", None); story.inventory.pop("MEGA_BRACELET", None)
story.battle_style = "TRADITIONAL"

# playtest fixes (Jordan, 11-07): a story battle on the map brings you back where you were
story.story_flags.pop("mt_moon_nerd_defeated", None)
_mm = kanto("MT_MOON", came="KANTO_ROUTE_3")
story.player_team[0].level = 40
while _mm.run.index < _mm.run.n_floors - 1:
    _mm._descend()
_nerd = next(m for m in _mm.run.floor.movers if m.kind == "figure" and m.payload.get("text") == "SUPER NERD")
_mm.run.player = _spot = (_nerd.x, _nerd.y - 1)
_mm._get_route_callback(_nerd.payload)()
_b = g.current_state.next_state
_b.player_won = True
_b.exit_battle()
check(g.current_state is _mm and _mm.run.index == _mm.run.n_floors - 1 and _mm.run.player == _spot,
      "the Super Nerd beaten: back where you were (not Mt. Moon's entrance)")
_fm = [m for m in _mm.run.floor.movers if m.kind == "figure" and "FOSSIL" in str(m.payload.get("text"))]   # (11-14: FireRed's item balls lie about too)
_fos = sorted(m.payload.get("text") for m in _fm)
check(_fos == ["TAKE DOME FOSSIL", "TAKE HELIX FOSSIL"]
      and max(abs(a.x - b.x) + abs(a.y - b.y) for a in _fm for b in _fm) <= 4, "...the two fossils side by side to pick from")
story.story_flags.pop("defeated_rival_nugget_bridge", None)
_bd = dict(story.badges)
story.badges["KANTO"] = ["BOULDER"]
_r24 = kanto("KANTO_ROUTE_24", came="CERULEAN_CITY")
_riv = next(m for f in _r24.run.floors for m in f.movers if m.kind == "figure" and m.payload.get("action") == "ARRIVAL")
_r24._use_figure(_riv)
_b = g.current_state.next_state
check(_b.background is not None, "the rival after Nugget Bridge: a battle background")
_b.player_won = True
_b.exit_battle()
check(g.current_state is _r24, "...and back on Route 24 where you were")
story.badges.clear(); story.badges.update(_bd)
_p = kanto("KANTO_ROUTE_3", came="PEWTER_CITY")
story.tracked_mission = None
check(_p._journal_rect() is not None and _p._minimap_rect().y > _p._journal_rect().bottom,
      "the Journal's mission stays on screen under MENU (the mini-map under it)")


print("several floors with a way back to one place: in by the kind of way you left by, sea or land (Sinnoh 11-24)")
from src.states.overworld.dungeon import way_on_water
_r = {"art": {"floors": [{"art": ["ooooo", "oooo>", "ooooo"], "exits": {">": "PASTORIA"}},
                         {"art": ["..T..", "....>", "....."], "exits": {">": "PASTORIA"}, "indoors": True}]}}
check([way_on_water(_r, i, "PASTORIA") for i in (0, 1)] == [True, False] and way_on_water(_r, 4, "PASTORIA") is None,
      "the sea edge's way is on the water, the gatehouse room's on land")

print("a room with its own wild Pokemon (Relic Castle's Baltoy rooms, Black 2; 11-24)")
from src.states.overworld.dungeon import with_rooms, art_recipe
from src.dungeon import core as _core
_bt = {"ALL": {"grass": [[343, 0, 100, 25, 27]]}}
_m = with_rooms({"art": ["#####", "#.D.#", "#...#", "##v##"], "exits": {"v": "PALLET_TOWN"}, "inside": {"2,1": "baltoy"},
                 "rooms": {"baltoy": {"art": ["#####", "#...#", "#...#", "##v##"], "exits": {"v": "OUT:2,1"}, "wild_tables": _bt},
                           "plain": {"art": ["###", "#.#", "#v#"], "exits": {"v": "OUT:9,9"}}}})
_lay = art_recipe(_m)["layout"]
check(_lay[1].get("indoors") and _lay[1].get("wild_tables") == _bt and _lay[1].get("pool") is None,
      "its floor keeps the room's own table (no 'nothing wild indoors' pool)")
_dsx = DungeonState.__new__(DungeonState)
_dsx.recipe = {"layout": _lay}
_core.CURRENT_FLOOR, _was = 1, _core.CURRENT_FLOOR
check(_dsx._floor_tables() == _bt, "in that room the wild Pokemon come from its table")
_core.CURRENT_FLOOR = 0
check(_dsx._floor_tables() is None, "...outside it, from the area's")
_core.CURRENT_FLOOR = _was

print("in by a door inside a walked map, with no menu buttons and no stand-in landing spot (Unova 11-24)")
_rf = _dg.recipe_for
def _no_arrive(game, key):
    r = _rf(game, key)
    if isinstance(r.get("art"), dict) and r["art"].get("arrive"):
        r = dict(r, art={k: v for k, v in r["art"].items() if k != "arrive"})
    return r
_dg.recipe_for = _no_arrive
story.enter_region("UNOVA")
for _from in ("UNOVA_ROUTE_6", "MISTRALTON_CAVE_2F"):
    if "MISTRALTON_CAVE" not in g.loader.area_data["STORY_PROGRESSION"]:
        break
    _pm = kanto("MISTRALTON_CAVE", came=_from)
    _f, (_x, _y) = _pm.run.floor, _pm.run.player
    _near = [t for t, v in _f.exits.items() if v == _from and abs(t[0] - _x) + abs(t[1] - _y) <= 1]
    check(bool(_near), f"Mistralton Cave from {_from}: you stand beside its way back ({(_x, _y)})")
_dg.recipe_for = _rf

print("a dark cave: black but a small light round you; Flash - the HM, or in Unova a Pokemon that knows the TM's move - lights it (11-24)")
story.enter_region("UNOVA")
if "MISTRALTON_CAVE" in g.loader.area_data["STORY_PROGRESSION"]:
    story.inventory.pop("HM_FLASH", None)
    _pc = kanto("MISTRALTON_CAVE", came="UNOVA_ROUTE_6")
    check(_pc.recipe.get("dark_radius") == 3 and not _pc.run.fog, f"Mistralton Cave: a light 3 tiles round you ({_pc.recipe.get('dark_radius')})")
    import pygame as _pg
    _sf = _pg.Surface((600, 600))
    _sf.fill((200, 200, 200))
    _pc._draw_cave_light(_sf, (300, 300))
    check(sum(_sf.get_at((10, 10))[:3]) < 30 and sum(_sf.get_at((300, 300))[:3]) > 300, "...drawn black away from you, lit where you stand")
    frames(_pc)   # (a frame of the map with the light drawn)
    story.player_team = [mk(4)]
    story.player_team[0].level = 12
    story.player_team[0].moves = list(story.player_team[0].moves or [])[:3] + ["FLASH"]
    story.current_area_key, story.last_area_key = "MISTRALTON_CAVE", "UNOVA_ROUTE_6"
    _pl = PlayState(g)
    check(not _pl.recipe.get("dark_radius") and not _pl.run.fog, "a Pokemon that knows Flash lights the whole cave")

print("stones you push, 3 x 3, sliding till they stop (Black 2's Chargestone Cave; Unova 11-24)")
if "CHARGESTONE_CAVE" in g.loader.area_data["STORY_PROGRESSION"]:
    _own = (_rf(g, "CHARGESTONE_CAVE").get("art") or {}).get("stones")   # (the map's own, since Unova moved them 11-24)
    _objs = [o for o in ((_rf(g, "CHARGESTONE_CAVE").get("art") or {}).get("roofs") or {}).get("_objects", []) if str(o.get("k", "")).endswith("_110_0")]
    _cs = [[int(c[0]), int(c[1])] for c in _own] if _own else [[int(o["at"][0]), int(o["at"][1])] for o in _objs]
    def _with_stones(game, key):
        r = _rf(game, key)
        if key == "CHARGESTONE_CAVE" and isinstance(r.get("art"), dict) and not _own:
            r = dict(r, art=dict(r["art"], stones=_cs, stone_model=_objs[0]["k"] if _objs else None))
            if r.get("layout"):
                r["layout"] = [dict(r["layout"][0], **{})] + list(r["layout"][1:])
        return r
    _dg.recipe_for = _with_stones
    story.story_flags.pop("stones_CHARGESTONE_CAVE_0", None)
    _ps = kanto("CHARGESTONE_CAVE", came="CHARGESTONE_CAVE_ENTRANCE")
    frames(_ps)   # (the stones are set down as the floor is shown)
    _f = _ps.run.floor
    check(len(_cs) == 10 and all(str(_f.decor.get(tuple(c), "")).startswith("stone:") for c in _cs),
          f"its 10 stones stand on the map, each 3 x 3 ({len(_cs)})")
    _done = None
    for _i, (_cx, _cy) in enumerate(_ps._stone_spots()):
        for _dx, _dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            _stand = (_cx - 2 * _dx, _cy - 2 * _dy)
            if _f.walkable(*_stand) and not str(_f.decor.get(_stand, "")).startswith("stone:"):
                _ps.run.player = _stand
                _ps.anim = 0
                _before = _ps._stone_spots()[_i]
                _ps.step(_dx, _dy)
                _after = _ps._stone_spots()[_i]
                if _after != _before:
                    _done = (_i, _before, _after, (_dx, _dy))
                    break
        if _done:
            break
    check(_done is not None and (_done[2][0] - _done[1][0]) * _done[3][0] + (_done[2][1] - _done[1][1]) * _done[3][1] >= 1,
          f"walk into one: it slides that way till it stops ({_done})")
    if _done:
        _i, _b, _a, _d = _done
        check(all(not str(_f.decor.get((_b[0] + a, _b[1] + b), "")).startswith(f"stone:{_i}:") for a in (-1, 0, 1) for b in (-1, 0, 1) if abs(_a[0] - _b[0] - a) > 1 or abs(_a[1] - _b[1] - b) > 1)
              and _f.tile(*_a) == _dg.core.WALL, "...its old place is open floor, its new one rock")
        check(story.story_flags.get("stones_CHARGESTONE_CAVE_0", [None] * 99)[_i] == list(_a), "...and where it stopped is kept")
        _ps2 = kanto("CHARGESTONE_CAVE", came="CHARGESTONE_CAVE_ENTRANCE")
        frames(_ps2)
        check(_ps2._stone_spots()[_i] == tuple(_a) and str(_ps2.run.floor.decor.get(tuple(_a), "")).startswith("stone:"), "...still there on the next visit")
    _dg.recipe_for = _rf
    story.story_flags.pop("stones_CHARGESTONE_CAVE_0", None)

print("dark grass: now and then two wild Pokemon at once, a wild double battle (Gen 5; Unova 11-24)")
story.enter_region("UNOVA")
if "UNOVA_ROUTE_20" in g.loader.area_data["STORY_PROGRESSION"]:
    from src.states.battle_wild_double import WildDoubleBattleState as _WDB
    _pd = kanto("UNOVA_ROUTE_20", came="ASPERTIA_CITY")
    _dk = sorted(_pd._dark_tiles())
    _ww = next((m for m in _pd.run.floor.movers if m.kind == "wild"), None)
    check(bool(_dk) and _ww is not None, f"Route 20 has dark grass ({len(_dk)} tiles) and a wild Pokemon")
    if _dk and _ww is not None:
        _ww.x, _ww.y = _dk[0]
        _was_r = _dg.DungeonState.DARK_DOUBLE
        _dg.DungeonState.DARK_DOUBLE = 1.0
        _pd._battle_wild(_ww)
        _b = g.current_state
        check(isinstance(_b, _WDB) and len([p for p in _b.o_slots if p]) == 2 and not _b.partner_team,
              f"...met in the dark grass: two wild Pokemon, you alone ({type(_b).__name__})")
        g.change_state(_pd)
        _pd = kanto("UNOVA_ROUTE_20", came="ASPERTIA_CITY")
        _ww = next((m for m in _pd.run.floor.movers if m.kind == "wild"), None)
        _ww.x, _ww.y = _dk[0]
        _dg.DungeonState.DARK_DOUBLE = 0.0
        _pd._battle_wild(_ww)
        check(not isinstance(g.current_state, _WDB), "...the other nine times in ten, one")
        _lt = next((t for t in [(x, y) for y in range(_pd.run.floor.h) for x in range(_pd.run.floor.w)] if _pd.run.floor.walkable(*t) and t not in _dk), None)
        g.change_state(_pd)
        _pd = kanto("UNOVA_ROUTE_20", came="ASPERTIA_CITY")
        _ww = next((m for m in _pd.run.floor.movers if m.kind == "wild"), None)
        _ww.x, _ww.y = _lt
        _dg.DungeonState.DARK_DOUBLE = 1.0
        _pd._battle_wild(_ww)
        check(not isinstance(g.current_state, _WDB), "...and never in ordinary grass")
        _dg.DungeonState.DARK_DOUBLE = _was_r
        g.change_state(_pd)

print("a landing spot with loot on it: you still land there, the item moves aside (Kanto 11-24)")
_pw = kanto("KANTO_ROUTE_1")
_fw = _pw.run.floor
_spot = next((x, y) for y in range(_fw.h) for x in range(_fw.w) if _fw.walkable(x, y) and not _fw.occupied(x, y)
             and any(_fw.walkable(x + dx, y + dy) and not _fw.occupied(x + dx, y + dy) for dx, dy in core.DIRS))
_fw.items[_spot] = "POTION"
_pw.run.warp(_pw.run.index, _spot[0], _spot[1], land=True)
check(tuple(_pw.run.player) == _spot and _spot not in _fw.items and "POTION" in _fw.items.values(),
      f"landed on the very spot, the Potion beside it ({_pw.run.player})")

print(f"##### {fails} failures")
