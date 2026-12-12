# Paldea's walked story, part 1 (12-06): Scarlet / Violet's opening on Scarlet's own maps (2 m a tile, rooms 1 m, live
# 3D), from a new game, played as Violet (Clavell's clothes, Uva Academy and Miraidon come from the pick). You wake at
# home in Cabo Poco (Mum), Director Clavell at the door, the three partners at Nemona's gate, Nemona's battle on her back
# court, Mum's send-off; Poco Path (Nemona's Poke Balls, the Lechonk, 10 more); the cry, the fall through the fence, the
# weak dragon on the beach; Inlet Grotto's Houndoom (the dragon steps in), the climb; Nemona's Swift; Arven and the
# dragon's Poke Ball; Los Platos (Nemona's money, the Center counter).
# Maps: dev/builders/town_maps/paldea.py; events src/world/story_events.py (paldea_*), src/world/paldea_story.py.
# Screenshots dev/checks/out/paldea_p*. Keep it under ~90 s.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the save: story_parts_lib)
import time as _t
_T0 = [_t.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_t.time() - _T0[0]:.1f} s)")
    _T0[0] = _t.time()


def where():
    t = g.current_state
    return (type(t).__name__, getattr(t, "area_key", None) or story.current_area_key, getattr(t, "room", None),
            getattr(getattr(t, "run", None), "player", None) or getattr(t, "player", None))


def npc_xy(area, label, near=(0, 0)):
    m = _tm[area]; art = m["art"]
    ns = sorted((y, x) for y, r in enumerate(art) for x, c in enumerate(r) if c == "N")
    hits = [(x, y) for (y, x), o in zip(ns, m["people"]) for c in (o if isinstance(o, list) else [o])
            if isinstance(c, dict) and c.get("text") == label]
    return min(hits, key=lambda t: abs(t[0] - near[0]) + abs(t[1] - near[1]))


def dtalk(area, label, near=(0, 0)):   # (someone on a route: stand beside them and step into them)
    x, y = npc_xy(area, label, near); art = _tm[area]["art"]
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        if art[y + dy][x + dx] in '.",s':
            walked(area, (x + dx, y + dy)); settle(100)
            said.clear(); g.current_state.step(-dx, -dy); settle(300)
            return True
    return False


print("1) the maps: Scarlet's own ground, live; joined where they touch")
for key in ("CABO_POCO", "PALDEA_ROUTE_1", "INLET_GROTTO", "PALDEA_AREA_ONE_ROAD", "LOS_PLATOS"):
    m = _tm.get(key) or {}
    check(bool(m.get("art")) and m["roofs"]["_picture"]["f"].startswith("sv_ground/"), f"{key} {len(m['art'][0])}x{len(m['art'])} exits {m.get('exits')}")
lap("maps")
print("2) a new game in Paldea (Violet): your room, Mum")
for _f in [k for k in flags if k.startswith("pd_") or k.endswith("_paldea")]:
    flags.pop(_f, None)
flags["paldea_version"] = "VIOLET"
story.player_team = []; story.current_area_key = None
g.walk_town_pos = None; g.walk_town_room = None
story.starting_region = "PALDEA"
from src.states.menus import StarterSelectionState as _SSS, region_opening_state
st = region_opening_state(g, "PALDEA"); g.change_state(st)
until(("WalkTownState",), 1500); settle(200)
check(where()[1] == "CABO_POCO" and where()[2] == "home", f"wake at home {where()}")
check(flags.get("pd_woke"), "morning scene"); shot("p1_home")
t = town("CABO_POCO", (10, 12), room="home")
check(talk(t, "Mum") and "Director" in heard(), f"Mum: {said[:2]}")
lap("home")
print("3) Clavell at the door; the three partners")
hd = [int(v) for v in next(k for k, r in _tm["CABO_POCO"]["inside"].items() if r == "home").split(",")]
t = town("CABO_POCO", (hd[0], hd[1] + 1)); settle(400)
check(flags.get("pd_clavell"), f"Clavell at the door ({said[:2]})"); check("Uva" in heard(), "Violet's academy name filled")
shot("p2_clavell")
t = town("CABO_POCO", (99, 38)); settle(400)
s = until(("StarterSelectionState",), 600)
if not isinstance(s, _SSS):
    t = town("CABO_POCO", (99, 38)); talk(t, "Director Clavell"); s = until(("StarterSelectionState",), 300)
check(isinstance(s, _SSS), f"starter screen ({type(s).__name__}) {said[:2]}")
if isinstance(s, _SSS):
    s.load_starters(); check(sorted(p.id for p in s.starters) == [906, 909, 912], f"three {[p.id for p in s.starters]}")
    s.selected_idx = [p.id for p in s.starters].index(912); s.complete_selection()
    if getattr(s, "dialogue_box", None) is not None and s.dialogue_box.callback: s.dialogue_box.callback()
settle(400)
check(flags.get("received_starter_paldea") and story.player_team and story.player_team[0].id == 912 and story.player_team[0].level == 5, f"Quaxly Lv5 {[(p.id,p.level) for p in story.player_team if p]} {where()}")
lap("partners")
print("4) Nemona's battle; Mum's send-off")
t = town("CABO_POCO", (134, 39)); settle(300)
cur = until(BATTLES, 600)
if type(cur).__name__ not in BATTLES:
    t = town("CABO_POCO", (134, 39)); talk(t, "Nemona"); cur = until(BATTLES, 600)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(909, 5)], f"Nemona's Fuecoco Lv5 (weak to your Quaxly) {team_of(cur)} {said[:3]}")
if type(cur).__name__ in BATTLES: win(cur)
check(flags.get("pd_nemona_battled"), "beat Nemona")
t = town("CABO_POCO", (88, 39)); settle(400)
if not flags.get("pd_sendoff"): talk(t, "Mum"); settle(200)
check(flags.get("pd_sendoff") and story.inventory.get("POTION", 0) >= 5, f"send-off: Pokedex, Potions ({said[:3]})")
lap("nemona")
print("5) Poco Path: Poke Balls, the Lechonk")
t = walked("PALDEA_ROUTE_1", (74, 86)); settle(400)
check(flags.get("pd_balls"), f"Nemona's 5 Poke Balls {where()} {said[:2]}")
shot("p3_poco_path")

dtalk("PALDEA_ROUTE_1", "Lechonk")
b = until(("WildBattleState",), 600)
check(type(b).__name__ == "WildBattleState" and int(b.opponent_pokemon.id) == 915, f"the Lechonk to catch ({type(b).__name__}) {said[:2]}")
if hasattr(b, "on_flee_complete"): b.on_flee_complete(); settle(200)
check(flags.get("pd_lechonk"), "Lechonk done")
dtalk("PALDEA_ROUTE_1", "Nemona", (75, 86)); settle(200)
check(flags.get("pd_more_balls"), f"10 more balls {said[:2]}")
lap("poco path")
print("6) the cry, the fall, the beach")
t = walked("INLET_GROTTO", (46, 82)); settle(600)
check(flags.get("pd_fell") and where()[1] == "PALDEA_ROUTE_1", f"fell to the beach {where()} {said[:3]}")
settle(300)
check(flags.get("pd_beach"), f"the beach: the weak dragon {said[-2:]}"); shot("p4_beach")
lap("fall")
print("7) Inlet Grotto: Houndoom; the climb; Swift; Arven")
t = walked("INLET_GROTTO", (47, 60)); settle(400)
b = until(("HoundoomBattle",), 600)
check(type(b).__name__ == "HoundoomBattle" and int(b.opponent_pokemon.id) == 229 and b.opponent_pokemon.level == 40, f"Houndoom Lv40 ({type(b).__name__}) {said[:2]}")
if type(b).__name__ == "HoundoomBattle":
    b.turn_count = b.turns - 1; b.chosen_move = b._battle_moves(b.player_pokemon)[0]; b.resolve_turn(True)
    check(b._legend_in in b.turn_actions, "after two turns the dragon steps in")
    b.turn_actions.clear(); b._legend_in(); settle(5)
    check("Miraidon" in " ".join(b.dialogue_box.text_lines or []), f"Violet: Miraidon {b.dialogue_box.text_lines}")
    b.dialogue_box.callback and b.dialogue_box.callback(); settle(600)
check(flags.get("pd_houndoom") and flags.get("pd_climbed"), f"carried up the cliff {where()} {said[-2:]}")
dtalk("INLET_GROTTO", "Nemona", (73, 47)); settle(200)
check(flags.get("pd_swift") and story.inventory.get("TM032"), f"Swift {said[:2]}")
t = walked("INLET_GROTTO", (80, 47)); settle(600)
check(flags.get("pd_legend"), f"Arven: the dragon's Poke Ball {said[-3:]}"); shot("p5_arven")
lap("grotto")
print("8) Los Platos")
m0 = story.money
t = town("LOS_PLATOS", (78, 47))
check(talk(t, "Nemona") and flags.get("pd_lp") and story.money == m0 and flags.get("league_points", 0) >= 5000, f"Nemona's 5,000 LP {said[:2]}")
check(talk(t, "Pokemon Center"), "the Center counter"); shot("p6_los_platos")
lap("los platos")
print("9) Scarlet's sky behind the 3D view")
# (12-07, Jordan via the hub: "tell all regions to add their sky and clouds" - Scarlet's noon sky from its master light
#  file (SkyGradationColor0-3, the cloud layer, the cumulus cards) baked by kanto_handoff/paldea_rom_tools/svsky.py into
#  assets/3d/paldea/_sky.png; live3d draws it round the camera outdoors, never in a room)
from src.dungeon import live3d as _l3
_p = _tm["LOS_PLATOS"]["roofs"]["_picture"]
_sc = _l3.scene_of(g, _p["f"], _p.get("at"))
_open = [(x, y) for y, r in enumerate(_tm["LOS_PLATOS"]["art"]) for x, c in enumerate(r) if c == "."]
_gx, _gy = _open[len(_open) // 2]   # (the middle of the town's walked ground)
_cam = _l3.play_cam(_gx + 0.5, _sc.ground_at(_gx, _gy), _gy + 0.5, _sc, zone=(6.0, 6.0))   # (looking out at the horizon)
_img = _sc.render((96, 64), _cam)
_px = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 20, 2)]
_blue = [q for q in _px if q[2] > 180 and q[2] > q[0] + 60 and q != (150, 190, 235)]
check(_sc.sky_pic and len(_blue) > 40 and (150, 190, 235) not in _px,
      f"Los Platos: Scarlet's own sky behind the scene, not the flat colour ({len(_blue)} / {len(_px)} sky blue)")
_flat = _sc.render((96, 64), _cam, backdrop=False)
check((150, 190, 235) in [tuple(_flat.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 20, 2)],
      "the edge tests still see the flat sky colour (backdrop=False)")
_rp = _tm["CABO_POCO"]["rooms"]["home"]["roofs"]["_picture"]
_rs = _l3.scene_of(g, _rp["f"], _rp.get("at"))
_ri = _rs.render((96, 64), _l3.play_cam(4.5, _rs.ground_at(4, 4) or 0.0, 4.5, _rs, indoor=True))
_rb = [tuple(_ri.get_at((x, y)))[:3] for x in range(0, 96, 4) for y in range(0, 64, 4)]
check(_rs.indoor and not [q for q in _rb if q[2] > 180 and q[2] > q[0] + 60], "your house: a room shows no sky")
gs_write_save(1)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
